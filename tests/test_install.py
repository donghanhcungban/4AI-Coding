# baseline-file: base-ai-coding
"""Smoke test scripts/install.sh: cài vào dự án trống, cổng của dự án đích phải xanh. Chạy: python3 -m unittest discover -s tests"""
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(ROOT, "scripts", "install.sh")
BASH = shutil.which("bash")


def clean_env(**extra):
    """Cô lập khỏi cấu hình git của máy (core.hooksPath toàn cục, GIT_DIR…) và biến CI."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "CI"}
    env.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", **extra})
    return env


def sh(*args, cwd=None, env=None):
    return subprocess.run(list(args), cwd=cwd, env=env or clean_env(), capture_output=True, text=True, check=False)


class Install(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dst = os.path.join(self.tmp.name, "du-an")
        os.makedirs(self.dst)
        self.assertEqual(sh("git", "init", "-q", "-b", "main", self.dst).returncode, 0)

    def test_respects_existing_hooks_path(self):
        """core.hooksPath (vd. toàn cục, dùng chung mọi repo) → install không chép hook vào đó."""
        shared = os.path.join(self.tmp.name, "hooks-chung")
        os.makedirs(shared)
        cfg = os.path.join(self.tmp.name, "gitconfig")
        with open(cfg, "w", encoding="utf-8") as f:
            f.write(f"[core]\n\thooksPath = {shared}\n")
        p = sh(BASH, INSTALL, self.dst, env=clean_env(GIT_CONFIG_GLOBAL=cfg))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("bỏ qua hook", p.stdout)
        self.assertEqual(os.listdir(shared), [])

    def test_keeps_existing_dependabot_yaml(self):
        """Dự án đã có .github/dependabot.yaml → không chép thêm dependabot.yml (hai cấu hình song song)."""
        os.makedirs(os.path.join(self.dst, ".github"))
        with open(os.path.join(self.dst, ".github", "dependabot.yaml"), "w", encoding="utf-8") as f:
            f.write("version: 2\nupdates: []\n")
        p = sh(BASH, INSTALL, self.dst)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.dst, ".github", "dependabot.yml")))

    def test_install_list_complete_and_exists(self):
        """Danh sách files của install.sh: mọi mục có thật; đủ mọi script Baseline (trừ chính install.sh)."""
        with open(INSTALL, encoding="utf-8") as f:
            m = re.search(r"^files=\((.*?)\)$", f.read(), re.DOTALL | re.MULTILINE)  # đọc tĩnh, không eval script
        self.assertIsNotNone(m)
        listed = shlex.split(m.group(1))
        self.assertIn("AGENTS.md", listed)
        self.assertEqual([f for f in listed if not os.path.exists(os.path.join(ROOT, f))], [])
        tracked = sh("git", "ls-files", ".claude/hooks", "scripts", "git-hooks", ".github", cwd=ROOT,
                     env=dict(os.environ)).stdout.split()
        need = [t for t in tracked if t != "scripts/install.sh"
                and (t.startswith(("git-hooks/", ".github/workflows/", ".github/lint/")) or t.endswith((".sh", ".py")))]
        self.assertEqual(sorted(set(need) - set(listed)), [])

    def test_gate_covers_every_baseline_script(self):
        """Mọi script/test Baseline có trong repo phải nằm trong BASELINE_SH/PY/TESTS của gate.sh (không bị bỏ qua)."""
        listed = sh(BASH, "-c", 'eval "$(grep -E "^BASELINE_(SH|PY|TESTS)=" scripts/gate.sh)"; '
                    'printf "%s\\n" "${BASELINE_SH[@]}" "${BASELINE_PY[@]}" "${BASELINE_TESTS[@]}"', cwd=ROOT).stdout.split()
        tracked = sh("git", "ls-files", ".claude/hooks", "scripts", "git-hooks", "tests", cwd=ROOT,
                     env=dict(os.environ)).stdout.split()
        scripts = [t for t in tracked if t.startswith("git-hooks/") or t.endswith((".sh", ".py"))]
        self.assertIn("tests/test_guard.py", scripts)
        self.assertTrue(scripts)
        self.assertEqual(sorted(set(scripts) - set(listed)), [])
        # gate.sh chỉ kiểm file có dòng đánh dấu → mọi file Baseline phải mang nó, không thì bị bỏ qua âm thầm.
        unmarked = []
        for t in scripts:
            with open(os.path.join(ROOT, t), encoding="utf-8") as f:
                if "# baseline-file: base-ai-coding" not in f.read().splitlines():
                    unmarked.append(t)
        self.assertEqual(unmarked, [])

    def test_source_repo_unmarked_file_is_red(self):
        """Ở repo nguồn, bỏ dòng đánh dấu khỏi một file Baseline → cổng đỏ (không bỏ qua im lặng)."""
        copy = os.path.join(self.tmp.name, "nguon")
        for rel in sh("git", "ls-files", cwd=ROOT, env=dict(os.environ)).stdout.split():
            os.makedirs(os.path.dirname(os.path.join(copy, rel)), exist_ok=True)
            shutil.copy2(os.path.join(ROOT, rel), os.path.join(copy, rel))
        victim = os.path.join(copy, "tests", "test_guard.py")
        with open(victim, encoding="utf-8") as f:
            kept = [ln for ln in f.read().splitlines(keepends=True) if ln.strip() != "# baseline-file: base-ai-coding"]
        with open(victim, "w", encoding="utf-8") as f:
            f.write("".join(kept))
        g = sh(BASH, "scripts/gate.sh", "config", cwd=copy)
        self.assertEqual(g.returncode, 1, g.stdout + g.stderr)
        self.assertIn("thiếu dòng", g.stderr)

    def test_source_repo_stripping_all_marks_still_red(self):
        """Fail-closed: xoá dòng đánh dấu ở cả ba file nguồn + agent thiếu maxTurns → cổng vẫn đỏ."""
        self.assertFalse(os.path.exists(os.path.join(ROOT, ".baseline-installed")))
        copy = os.path.join(self.tmp.name, "nguon2")
        for rel in sh("git", "ls-files", cwd=ROOT, env=dict(os.environ)).stdout.split():
            os.makedirs(os.path.dirname(os.path.join(copy, rel)), exist_ok=True)
            shutil.copy2(os.path.join(ROOT, rel), os.path.join(copy, rel))
        for rel in ("scripts/install.sh", "tests/test_install.py", "tests/test_guard.py"):
            victim = os.path.join(copy, rel)
            with open(victim, encoding="utf-8") as f:
                kept = [ln for ln in f.read().splitlines(keepends=True)
                        if ln.strip() != "# baseline-file: base-ai-coding"]
            with open(victim, "w", encoding="utf-8") as f:
                f.write("".join(kept))
        with open(os.path.join(copy, ".claude", "agents", "x.md"), "w", encoding="utf-8") as f:
            f.write("---\nname: x\ndescription: thiếu maxTurns\n---\n")
        g = sh(BASH, "scripts/gate.sh", "config", cwd=copy)
        self.assertEqual(g.returncode, 1, g.stdout + g.stderr)
        self.assertIn("thiếu maxTurns", g.stderr)

    def test_plan_writes_nothing(self):
        p = sh(BASH, INSTALL, self.dst, "--plan")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("chép       : AGENTS.md", p.stdout)
        self.assertEqual(sorted(os.listdir(self.dst)), [".git"])

    def test_install_then_gate_green_and_idempotent(self):
        p = sh(BASH, INSTALL, self.dst)
        self.assertEqual(p.returncode, 0, p.stderr)
        for rel in ["AGENTS.md", "PROGRESS.md", "DEBT.md", ".baseline-installed", ".claude/settings.json", "scripts/gate.sh", ".github/workflows/ci.yml"]:
            self.assertTrue(os.path.exists(os.path.join(self.dst, rel)), rel)
        self.assertTrue(os.access(os.path.join(self.dst, ".git", "hooks", "commit-msg"), os.X_OK))
        with open(os.path.join(self.dst, "PROGRESS.md"), encoding="utf-8") as f:
            progress = f.read()
        self.assertIn("Nhánh: main", progress)
        # Python riêng của dự án đích trong scripts/ không được làm đỏ lint của Baseline.
        with open(os.path.join(self.dst, "scripts", "app.py"), "w", encoding="utf-8") as f:
            f.write("import os\n")
        with open(os.path.join(self.dst, "scripts", "deploy.sh"), "w", encoding="utf-8") as f:
            f.write("echo không +x, không phải việc của Baseline\n")
        # tests/ kiểu pytest/jest và agent riêng thiếu maxTurns của dự án đích không làm đỏ cổng Baseline.
        os.makedirs(os.path.join(self.dst, "tests"))
        with open(os.path.join(self.dst, "tests", "test_app.py"), "w", encoding="utf-8") as f:
            f.write("def test_x():\n    assert 1\n")
        # File trùng tên với file của Baseline nhưng là của dự án đích (không có dòng đánh dấu) → bỏ qua.
        with open(os.path.join(self.dst, "tests", "test_install.py"), "w", encoding="utf-8") as f:
            f.write("def test_x():\n    assert 1\n")
        with open(os.path.join(self.dst, "scripts", "install.sh"), "w", encoding="utf-8") as f:
            f.write("if then  # cú pháp sai, không +x: không phải việc của Baseline\n")
        with open(os.path.join(self.dst, ".claude", "agents", "mine.md"), "w", encoding="utf-8") as f:
            f.write("---\nname: mine\ndescription: agent riêng\n---\nviệc riêng\n")
        g = sh(BASH, "scripts/gate.sh", cwd=self.dst)
        self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
        self.assertIn("mine.md: agent thiếu maxTurns", g.stdout)
        again = sh(BASH, INSTALL, self.dst)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertNotIn("chép       :", again.stdout)
        with open(os.path.join(self.dst, "PROGRESS.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), progress)

    def test_missing_target(self):
        self.assertEqual(sh(BASH, INSTALL, os.path.join(self.tmp.name, "khong-co")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
