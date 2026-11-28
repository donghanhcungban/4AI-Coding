# baseline-file: base-ai-coding
"""Smoke test scripts/install.sh: cài vào dự án trống, cổng của dự án đích phải xanh. Chạy: python3 -m unittest discover -s tests"""
import json
import os
import re
import runpy
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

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

    def test_existing_git_hook_runs_after_install(self):
        for path in ("", "custom-hooks"):
            with self.subTest(path=path):
                self.assertEqual(sh("git", "config", "core.hooksPath", path, cwd=self.dst).returncode, 0)
                hook_dir = Path(self.dst) / path
                hook_dir.mkdir(exist_ok=True)
                hook = hook_dir / "pre-commit"
                hook.write_text("#!/bin/sh\ntouch ran-pre-commit\n", encoding="utf-8")
                hook.chmod(0o755)
                before = sh("git", "config", "--show-origin", "--get", "core.hooksPath", cwd=self.dst)
                p = sh(BASH, INSTALL, self.dst)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertIn("Tích hợp commit-msg và pre-push", p.stdout)
                after = sh("git", "config", "--show-origin", "--get", "core.hooksPath", cwd=self.dst)
                self.assertEqual(before.stdout, after.stdout)
                if path:
                    commit = sh("git", "-c", "user.name=Test", "-c", "user.email=test@example.test",
                                "commit", "--allow-empty", "-m", "test: kiểm hook", cwd=self.dst)
                    self.assertEqual(commit.returncode, 0, commit.stderr)
                    self.assertTrue((Path(self.dst) / "ran-pre-commit").is_file())

    def test_existing_default_hook_is_preserved(self):
        hooks = Path(self.dst) / ".git/hooks"
        existing = hooks / "commit-msg"
        existing.write_bytes(b"#!/bin/sh\nexit 0\n")
        existing.chmod(0o751)
        before = existing.stat().st_mode
        first = sh(BASH, INSTALL, self.dst)
        again = sh(BASH, INSTALL, self.dst)
        self.assertEqual((first.returncode, again.returncode), (0, 0), first.stderr + again.stderr)
        self.assertIn("đã cài hook: pre-push", first.stdout)
        self.assertNotIn("đã cài hook:", again.stdout)
        self.assertEqual(existing.read_bytes(), b"#!/bin/sh\nexit 0\n")
        self.assertEqual(existing.stat().st_mode, before)
        commit = sh("git", "-c", "user.name=Test", "-c", "user.email=test@example.test",
                    "commit", "--allow-empty", "-m", "test: kiểm hook", cwd=self.dst)
        self.assertEqual(commit.returncode, 0, commit.stderr)

    def test_claude_settings_preserved_and_missing_hooks_reported(self):
        settings = Path(self.dst) / ".claude/settings.json"
        settings.parent.mkdir()
        contents = b'{"env":{"PROJECT":"test"}}\n'
        settings.write_bytes(contents)
        settings.chmod(0o640)
        plan = sh(BASH, INSTALL, self.dst, "--plan")
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertIn("sẽ chép: .claude/hooks/post-compact.sh", plan.stdout)
        self.assertIn("PostCompact", plan.stderr)
        self.assertEqual(sorted(os.listdir(self.dst)), [".claude", ".git"])
        for _ in range(2):
            p = sh(BASH, INSTALL, self.dst)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(p.stderr.count("cần đối chiếu đăng ký"), 5)
        self.assertEqual(settings.read_bytes(), contents)
        self.assertEqual(settings.stat().st_mode & 0o777, 0o640)
        g = sh(BASH, "scripts/gate.sh", "config", cwd=self.dst)
        self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
        self.assertEqual(g.stderr.count("cần đối chiếu đăng ký"), 5)
        settings.write_text("invalid JSON", encoding="utf-8")
        g = sh(BASH, "scripts/gate.sh", "config", cwd=self.dst)
        self.assertEqual(g.returncode, 1, g.stdout + g.stderr)

    def test_strict_hook_check_and_equivalent_commands(self):
        self.assertEqual(sh(BASH, INSTALL, self.dst).returncode, 0)
        settings = Path(self.dst) / ".claude/settings.json"
        original = settings.read_text(encoding="utf-8")
        script = Path(self.dst) / ".claude/hooks/post-compact.sh"
        checker = ("python3", "scripts/check_claude_hooks.py", ".", "--strict")
        for event, change, expected in (
            ("SessionStart", lambda h: h.pop("SessionStart"), "SessionStart"),
            ("wrong event", lambda h: h.update(Other=h.pop("PreCompact")), "PreCompact"),
            ("matcher", lambda h: h["PreToolUse"][1].update(matcher="Edit"), "pre-edit-guard.py"),
            ("wrong command", lambda h: h["PreToolUse"][0]["hooks"][0].update(command="echo wrapper"), "pre-bash-guard.py"),
        ):
            with self.subTest(event=event):
                data = json.loads(original)
                change(data["hooks"])
                settings.write_text(json.dumps(data), encoding="utf-8")
                p = sh(*checker, cwd=self.dst)
                self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
                self.assertIn(expected, p.stderr)
        data = json.loads(original)
        group = data["hooks"]["PreToolUse"][1]
        group["matcher"] = "NotebookEdit|MultiEdit|Write|Edit"
        group["hooks"][0]["command"] = group["hooks"][0]["command"].replace("python3 ", "'python3'   ").replace('}/', '}"/').removesuffix('"')
        group["hooks"].append({"type": "command", "command": "echo extra"})
        settings.write_text(json.dumps(data), encoding="utf-8")
        p = sh(*checker, cwd=self.dst)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        script.unlink()
        p = sh(*checker, cwd=self.dst)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("post-compact.sh: thiếu script", p.stderr)

    def test_hook_registration_rejects_malformed_entries(self):
        checker = Path(ROOT) / "scripts/check_claude_hooks.py"
        registered = runpy.run_path(str(checker))["registered"]
        entries = [
            None,
            {"hooks": {}},
            {"matcher": "SessionStart", "hooks": []},
            {"hooks": []},
            {"hooks": [
                "command",
                {"type": "prompt", "command": "bash"},
                {"type": "command", "command": None},
                {"type": "command", "command": "bash\ntrue"},
                {"type": "command", "command": 'bash "unterminated'},
                {"type": "command", "command": "bash another-script.sh"},
            ]},
        ]
        args = ("", "session-start.sh", ("bash",))
        self.assertFalse(registered(entries, *args))
        entries[-1]["hooks"].append({
            "type": "command",
            "command": 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/session-start.sh"',
        })
        self.assertTrue(registered(entries, *args))

    def test_hook_checker_missing_settings_and_non_object_json(self):
        checker = str(Path(ROOT) / "scripts/check_claude_hooks.py")
        result = sh("python3", checker, self.dst, "--strict")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stderr.count("cần đối chiếu đăng ký"), 5)
        self.assertEqual(result.stderr.count("thiếu script"), 5)

        settings = Path(self.dst) / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text("[]", encoding="utf-8")
        result = sh("python3", checker, self.dst)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("phải là một đối tượng JSON", result.stderr)

        settings.write_text("{", encoding="utf-8")
        result = sh("python3", checker, self.dst)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Không đọc được JSON hợp lệ", result.stderr)

    def test_pr_workflows_match_ruleset_for_any_target(self):
        root = Path(ROOT) / ".github"
        checks = {}
        for name, check in (("ci", "quality"), ("pr-title", "pr-title"), ("secret-scan", "gitleaks")):
            text = (root / "workflows" / f"{name}.yml").read_text(encoding="utf-8")
            events = text.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
            pr = re.search(r"(?m)^  pull_request:[^\n]*(?:\n    [^\n]*)*", events)
            self.assertIsNotNone(pr)
            self.assertNotIn("branches", pr.group(0))
            self.assertRegex(text, rf"(?m)^    name: {check}$")
            checks[check] = name
            if name != "pr-title":
                self.assertIn("  push:\n    branches: [main]", events)
            else:
                self.assertIn("edited", pr.group(0))
            if name == "secret-scan":
                self.assertIn("  schedule:", events)
        rules = json.loads((root / "rulesets/main.json").read_text(encoding="utf-8"))
        self.assertIn("~DEFAULT_BRANCH", rules["conditions"]["ref_name"]["include"])
        required = next(r["parameters"]["required_status_checks"] for r in rules["rules"]
                        if r["type"] == "required_status_checks")
        self.assertEqual({rule["context"] for rule in required}, set(checks))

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
        self.assertIn("đủ 5 đăng ký", g.stdout)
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
