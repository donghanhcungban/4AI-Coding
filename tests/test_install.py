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

    def test_install_without_a_git_repository_uses_relative_destination(self):
        directory = Path(self.tmp.name)
        target = directory / "project"
        other = directory / "other"
        target.mkdir()
        (other / target.name).mkdir(parents=True)
        env = clean_env(CDPATH=str(other), GIT_CEILING_DIRECTORIES=str(directory))
        p = sh(BASH, INSTALL, target.name, cwd=directory, env=env)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue((target / "scripts/gate.sh").is_file())
        self.assertTrue((target / "PROGRESS.md").is_file())
        self.assertFalse((target / ".git").exists())
        self.assertEqual(list((other / target.name).iterdir()), [])

    def test_install_inside_repository_does_not_register_parent_git_hooks(self):
        parent = Path(self.dst)
        child = parent / "child"
        child.mkdir()
        p = sh(BASH, INSTALL, child)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue((child / "scripts/gate.sh").is_file())
        for name in ("commit-msg", "pre-push"):
            self.assertFalse((parent / ".git/hooks" / name).exists())

    def test_install_in_linked_worktree_preserves_shared_hooks(self):
        linked = Path(self.tmp.name) / "linked"
        p = sh("git", "-c", "user.name=Test", "-c", "user.email=test@example.test",
               "commit", "--allow-empty", "-m", "test: tạo repo", cwd=self.dst)
        self.assertEqual(p.returncode, 0, p.stderr)
        p = sh("git", "worktree", "add", "-qb", "topic", linked, cwd=self.dst)
        self.assertEqual(p.returncode, 0, p.stderr)
        hooks = Path(self.dst) / ".git/hooks"
        before = sorted(hooks.iterdir())
        p = sh(BASH, INSTALL, linked)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("linked worktree dùng chung thư mục hook", p.stdout)
        self.assertEqual(sorted(hooks.iterdir()), before)
        self.assertTrue((linked / "git-hooks/pre-push").is_file())

    def test_install_with_separate_git_directory_registers_hooks_there(self):
        target = Path(self.tmp.name) / "separate"
        metadata = Path(self.tmp.name) / "metadata"
        p = sh("git", "init", "-qb", "main", "--separate-git-dir", metadata, target)
        self.assertEqual(p.returncode, 0, p.stderr)
        p = sh(BASH, INSTALL, target)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue((target / ".git").is_file())
        for name in ("commit-msg", "pre-push"):
            hook = metadata / "hooks" / name
            self.assertIn(f"đã cài hook: {name}", p.stdout)
            self.assertTrue(hook.is_file())
            self.assertTrue(os.access(hook, os.X_OK))

    def test_install_skips_symlinked_git_hooks_directory(self):
        external = Path(self.tmp.name) / "external"
        external.mkdir()
        hooks = Path(self.dst) / ".git/hooks"
        hooks.rename(hooks.with_name("hooks-default"))
        hooks.symlink_to(external, target_is_directory=True)
        p = sh(BASH, INSTALL, self.dst)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("thư mục hook là liên kết", p.stdout)
        self.assertEqual(hooks.readlink(), external)
        self.assertEqual(list(external.iterdir()), [])

    def test_install_preserves_dangling_git_hook_symlink(self):
        missing = Path(self.tmp.name) / "unavailable-hook"
        hook = Path(self.dst) / ".git/hooks/commit-msg"
        hook.symlink_to(missing)
        p = sh(BASH, INSTALL, self.dst)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("giữ hook   : commit-msg", p.stdout)
        self.assertEqual(hook.readlink(), missing)
        self.assertFalse(missing.exists())
        self.assertTrue(hook.with_name("pre-push").is_file())

    def test_install_reports_checker_collision_without_touching_project_file(self):
        checker = Path(self.dst) / "scripts/check_claude_hooks.py"
        checker.parent.mkdir()
        contents = b'"""Existing project utility."""\n'
        checker.write_bytes(contents)
        for args in (("--plan",), ()):
            with self.subTest(args=args):
                p = sh(BASH, INSTALL, self.dst, *args)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertIn("scripts/check_claude_hooks.py đã có nội dung khác", p.stderr)
                self.assertEqual(checker.read_bytes(), contents)

    def test_claude_settings_preserved_and_missing_hooks_reported(self):
        settings = Path(self.dst) / ".claude/settings.json"
        settings.parent.mkdir()
        contents = b'{"env":{"PROJECT":"test"}}\n'
        settings.write_bytes(contents)
        settings.chmod(0o640)
        plan = sh(BASH, INSTALL, self.dst, "--plan")
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertIn("sẽ chép: .claude/hooks/pre-mcp-guard.py", plan.stdout)
        self.assertIn("pre-mcp-guard.py", plan.stderr)
        self.assertEqual(sorted(os.listdir(self.dst)), [".claude", ".git"])
        for _ in range(2):
            p = sh(BASH, INSTALL, self.dst)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(p.stderr.count("cần đối chiếu đăng ký"), 3)
        self.assertEqual(settings.read_bytes(), contents)
        self.assertEqual(settings.stat().st_mode & 0o777, 0o640)
        g = sh(BASH, "scripts/gate.sh", "config", cwd=self.dst)
        self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
        self.assertEqual(g.stderr.count("cần đối chiếu đăng ký"), 3)
        settings.write_text("invalid JSON", encoding="utf-8")
        p = sh(BASH, INSTALL, self.dst, "--plan")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("kiểm tra cấu hình hook chưa hoàn tất", p.stderr)
        self.assertEqual(settings.read_text(encoding="utf-8"), "invalid JSON")
        g = sh(BASH, "scripts/gate.sh", "config", cwd=self.dst)
        self.assertEqual(g.returncode, 1, g.stdout + g.stderr)

    def test_strict_hook_check_and_equivalent_commands(self):
        self.assertEqual(sh(BASH, INSTALL, self.dst).returncode, 0)
        settings = Path(self.dst) / ".claude/settings.json"
        original = settings.read_text(encoding="utf-8")
        script = Path(self.dst) / ".claude/hooks/pre-mcp-guard.py"
        checker = ("python3", "scripts/check_claude_hooks.py", ".", "--strict")
        for event, change, expected in (
            ("wrong event", lambda h: h.update(Other=h.pop("PreToolUse")), "PreToolUse"),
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
        self.assertIn("pre-mcp-guard.py: thiếu script", p.stderr)

    def test_hook_registration_rejects_malformed_entries(self):
        checker = Path(ROOT) / "scripts/check_claude_hooks.py"
        registered = runpy.run_path(str(checker))["registered"]
        entries = [
            None,
            {"hooks": {}},
            {"matcher": "Edit", "hooks": []},
            {"hooks": []},
            {"matcher": "Bash", "hooks": [
                "command",
                {"type": "prompt", "command": "python3"},
                {"type": "command", "command": None},
                {"type": "command", "command": "python3\ntrue"},
                {"type": "command", "command": 'python3 "unterminated'},
                {"type": "command", "command": "python3 another-script.py"},
            ]},
        ]
        args = ("Bash", "pre-bash-guard.py", ("python3", "-I", "-B"))
        self.assertFalse(registered(entries, *args))
        entries[-1]["hooks"].append({
            "type": "command",
            "command": 'python3 -I -B "$CLAUDE_PROJECT_DIR/.claude/hooks/pre-bash-guard.py"',
        })
        self.assertTrue(registered(entries, *args))

    def test_hook_checker_missing_settings_and_non_object_json(self):
        checker = str(Path(ROOT) / "scripts/check_claude_hooks.py")
        result = sh("python3", checker, self.dst, "--strict")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stderr.count("cần đối chiếu đăng ký"), 3)
        self.assertEqual(result.stderr.count("thiếu script"), 3)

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

    def test_installs_gitignore_without_overwriting_project_rules(self):
        ignore = Path(self.dst) / ".gitignore"
        self.assertEqual(sh(BASH, INSTALL, self.dst).returncode, 0)
        for name, expected in ((".env", 0), ("nested/.env.local", 0), (".env.example", 1)):
            self.assertEqual(sh("git", "check-ignore", name, cwd=self.dst).returncode, expected)
        ignore.write_text("/dist/\n", encoding="utf-8")
        self.assertEqual(sh(BASH, INSTALL, self.dst).returncode, 0)
        self.assertEqual(ignore.read_text(encoding="utf-8"), "/dist/\n")

    def test_install_list_complete_and_exists(self):
        """Danh sách files của install.sh: mọi mục có thật; đủ mọi script Baseline (trừ chính install.sh)."""
        with open(INSTALL, encoding="utf-8") as f:
            m = re.search(r"<<'FILES'\n(.*?)\nFILES$", f.read(), re.DOTALL | re.MULTILINE)  # đọc tĩnh, không eval script
        self.assertIsNotNone(m)
        listed = shlex.split(m.group(1))
        self.assertIn("AGENTS.md", listed)
        self.assertEqual([f for f in listed if not os.path.exists(os.path.join(ROOT, f))], [])
        tracked = sh("git", "ls-files", ".claude/hooks", "scripts", "git-hooks", ".github", cwd=ROOT,
                     env=dict(os.environ)).stdout.split()
        need = [t for t in tracked if t != "scripts/install.sh"
                and t != ".github/workflows/codeql.yml"
                and (t.startswith(("git-hooks/", ".github/workflows/", ".github/lint/")) or t.endswith((".sh", ".py")))]
        self.assertEqual(sorted(set(need) - set(listed)), [])
        self.assertTrue(set(listed).isdisjoint({
            ".github/workflows/codeql.yml", ".github/dependabot.yml", ".github/PULL_REQUEST_TEMPLATE.md",
        }))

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
        """Fail-closed: xoá dòng đánh dấu ở cả ba file nguồn → cổng vẫn đỏ."""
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
        g = sh(BASH, "scripts/gate.sh", "config", cwd=copy)
        self.assertEqual(g.returncode, 1, g.stdout + g.stderr)
        self.assertIn("thiếu dòng", g.stderr)

    def test_plan_writes_nothing(self):
        p = sh(BASH, INSTALL, self.dst, "--plan")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("chép       : AGENTS.md", p.stdout)
        self.assertIn("sẽ cài hook: commit-msg", p.stdout)
        self.assertIn("sẽ cài hook: pre-push", p.stdout)
        self.assertEqual(sorted(os.listdir(self.dst)), [".git"])
        self.assertFalse((Path(self.dst) / ".git/hooks/commit-msg").exists())

    def test_routing_upgrade_preserves_custom_instructions_and_repeats_cleanly(self):
        root = Path(self.dst)
        original = {"AGENTS.md": b"# Existing project\r\nKeep my rules.",
                    "CLAUDE.md": b"# Claude\n\n@./AGENTS.md\nA local rule.\n",
                    "GEMINI.md": b"# Gemini\n    @AGENTS.md\n\n```md\n@AGENTS.md\n`````\n"}
        for name, data in original.items():
            (root / name).write_bytes(data)
        rule, = (line for line in (Path(ROOT) / "AGENTS.md").read_bytes().splitlines()
                 if line.endswith(b"(docs/dieu-phoi.md)"))
        plan = sh(BASH, INSTALL, self.dst, "--plan")
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertIn("bổ sung luật điều phối: AGENTS.md", plan.stdout)
        self.assertIn("bổ sung luật điều phối: GEMINI.md", plan.stdout)
        for name, data in original.items():
            self.assertEqual((root / name).read_bytes(), data)
        for _ in range(2):
            run = sh(BASH, INSTALL, self.dst)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual((root / "CLAUDE.md").read_bytes(), original["CLAUDE.md"])
            for name, newline in (("AGENTS.md", b"\r\n"), ("GEMINI.md", b"\n")):
                self.assertEqual((root / name).read_bytes(), original[name] + newline * 2 + rule + newline)
        self.assertTrue((root / "docs/dieu-phoi.md").is_file())

    def test_routing_upgrade_closes_unterminated_markdown_before_adding_rule(self):
        root = Path(self.dst)
        for name, opening in (("CLAUDE.md", b"~~~md"), ("GEMINI.md", b"<!--")):
            (root / name).write_bytes(opening + b"\n@AGENTS.md")
        for _ in range(2):
            result = sh(BASH, INSTALL, self.dst)
            self.assertEqual(result.returncode, 0, result.stderr)
        for name, closing in (("CLAUDE.md", b"~~~"), ("GEMINI.md", b"-->")):
            content = (root / name).read_bytes()
            self.assertIn(b"@AGENTS.md\n" + closing + b"\n\n- ", content)
            self.assertEqual(content.count(b"(docs/dieu-phoi.md)"), 1)

    def test_routing_upgrade_does_not_edit_external_links(self):
        root = Path(self.dst)
        external = root.parent / "personal.md"
        external.write_bytes(b"personal rules\n")
        (root / "CLAUDE.md").symlink_to(external)
        (root / "AGENTS.md").write_bytes(b"my project")
        for args in (("--plan",), ()):
            result = sh(BASH, INSTALL, self.dst, *args)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(external.read_bytes(), b"personal rules\n")
            self.assertEqual((root / "AGENTS.md").read_bytes(), b"my project")
            self.assertFalse((root / "GEMINI.md").exists())

    def test_install_then_gate_green_and_idempotent(self):
        p = sh(BASH, INSTALL, self.dst)
        self.assertEqual(p.returncode, 0, p.stderr)
        for rel in ["AGENTS.md", "GEMINI.md", "PROGRESS.md", "docs/dieu-phoi.md", "docs/phien-dai.md", ".gitignore", ".baseline-installed", ".claude/settings.json", "scripts/gate.sh", ".github/workflows/ci.yml"]:
            self.assertTrue(os.path.exists(os.path.join(self.dst, rel)), rel)
        self.assertTrue(os.access(os.path.join(self.dst, ".git", "hooks", "commit-msg"), os.X_OK))
        with open(os.path.join(self.dst, "PROGRESS.md"), encoding="utf-8") as f:
            progress = f.read()
        self.assertIn("bước tiếp theo", progress)
        # Python riêng của dự án đích trong scripts/ không được làm đỏ lint của Baseline.
        with open(os.path.join(self.dst, "scripts", "app.py"), "w", encoding="utf-8") as f:
            f.write("import os\n")
        with open(os.path.join(self.dst, "scripts", "deploy.sh"), "w", encoding="utf-8") as f:
            f.write("echo không +x, không phải việc của Baseline\n")
        # tests/ kiểu pytest/jest của dự án đích không bị cổng Baseline chạy.
        os.makedirs(os.path.join(self.dst, "tests"))
        with open(os.path.join(self.dst, "tests", "test_app.py"), "w", encoding="utf-8") as f:
            f.write("def test_x():\n    assert 1\n")
        # File trùng tên với file của Baseline nhưng là của dự án đích (không có dòng đánh dấu) → bỏ qua.
        with open(os.path.join(self.dst, "tests", "test_install.py"), "w", encoding="utf-8") as f:
            f.write("def test_x():\n    assert 1\n")
        with open(os.path.join(self.dst, "scripts", "install.sh"), "w", encoding="utf-8") as f:
            f.write("if then  # cú pháp sai, không +x: không phải việc của Baseline\n")
        g = sh(BASH, "scripts/gate.sh", cwd=self.dst)
        self.assertEqual(g.returncode, 1, g.stdout + g.stderr)
        self.assertIn("Chưa cấu hình project_checks", g.stderr)
        gate = Path(self.dst) / "scripts/gate.sh"
        configured = re.sub(
            r'(?m)^  echo "Chưa cấu hình project_checks.*\n  return 2$',
            "  touch ran-project-checks",
            gate.read_text(encoding="utf-8"),
        )
        gate.write_text(configured, encoding="utf-8")
        g = sh(BASH, "scripts/gate.sh", cwd=self.dst)
        self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
        self.assertIn("đủ 3 đăng ký", g.stdout)
        self.assertTrue((Path(self.dst) / "ran-project-checks").is_file())
        again = sh(BASH, INSTALL, self.dst)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertNotIn("chép       :", again.stdout)
        with open(os.path.join(self.dst, "PROGRESS.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), progress)

    def test_install_rejects_directory_in_place_of_file_before_copy(self):
        target = Path(self.dst)
        (target / "scripts/gate.sh").mkdir(parents=True)
        for args in (("--plan",), ()):
            result = sh(BASH, INSTALL, self.dst, *args)
            self.assertEqual(result.returncode, 2)
            self.assertIn("scripts/gate.sh", result.stderr)
            self.assertFalse((target / "AGENTS.md").exists())

    def test_invalid_options_leave_target_untouched(self):
        for args in (("--plna",), ("",), ("--plan", "extra")):
            with self.subTest(args=args):
                self.assertEqual(sh(BASH, INSTALL, self.dst, *args).returncode, 2)
                self.assertEqual(os.listdir(self.dst), [".git"])

    def test_install_stops_before_writing_to_linked_directories(self):
        external = Path(self.tmp.name) / "shared-settings"
        external.mkdir()
        (Path(self.dst) / ".claude").symlink_to(external, target_is_directory=True)
        for args in (("--plan",), ()):
            with self.subTest(args=args):
                result = sh(BASH, INSTALL, self.dst, *args)
                self.assertEqual(result.returncode, 2)
                self.assertIn(".claude phải là thư mục thật", result.stderr)
                self.assertEqual(list(external.iterdir()), [])
                self.assertFalse((Path(self.dst) / "AGENTS.md").exists())

    def test_missing_target(self):
        self.assertEqual(sh(BASH, INSTALL, os.path.join(self.tmp.name, "khong-co")).returncode, 2)


class Gate(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name) / "project"
        self.root.mkdir()
        install = sh(BASH, INSTALL, str(self.root))
        self.assertEqual(install.returncode, 0, install.stderr)
        self.bin = Path(scratch.name) / "bin"
        self.bin.mkdir()
        # Chạy gate gốc trên thư mục test mà không sửa file của repo nguồn.
        self.tool("dirname", 'printf "%s/scripts\n" "$GATE_TEST_ROOT"')
        self.env = clean_env(GATE_TEST_ROOT=str(self.root), PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}")

    def tool(self, name, script):
        tool = self.bin / name
        tool.write_text("#!/bin/sh\n" + script + "\n", encoding="utf-8")
        tool.chmod(0o755)

    def gate(self, mode, **env):
        return sh(BASH, str(Path(ROOT) / "scripts/gate.sh"), mode, cwd=ROOT, env=dict(self.env, **env))

    def assert_gate(self, mode, status, message, **env):
        result = self.gate(mode, **env)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, status, output)
        self.assertIn(message, output)
        return result

    def test_shell_reports_syntax_and_permission_errors(self):
        script = self.root / "git-hooks/pre-push"
        script.write_text("# baseline-file: base-ai-coding\nif then\n", encoding="utf-8")
        script.chmod(0o644)
        result = self.assert_gate("shell", 1, "cú pháp bash")
        self.assertIn("thiếu quyền chạy", result.stderr)

    def test_install_registers_codex_guard_and_config_checks_json(self):
        self.assertEqual(sh("git", "init", "-q", str(self.root)).returncode, 0)
        config = self.root / ".codex/hooks.json"
        expected = (Path(ROOT) / ".codex/hooks.json").read_bytes()
        self.assertEqual(config.read_bytes(), expected)
        rules = json.loads(expected)["hooks"]["PreToolUse"]
        rule, = rules
        self.assertIsNotNone(re.fullmatch(rule["matcher"], "Bash"))
        hook, = rule["hooks"]
        payload = {"tool_name": "Bash", "tool_input": {"command": "git push " + "--force origin x"},
                   "cwd": str(self.root), "hook_event_name": "PreToolUse"}
        result = subprocess.run([BASH, "-c", hook["command"]], cwd=self.root,
                                input=json.dumps(payload), capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

        config.write_bytes(expected + b"\n")
        install = sh(BASH, INSTALL, str(self.root))
        self.assertEqual(install.returncode, 0, install.stderr)
        self.assertEqual(config.read_bytes(), expected + b"\n")
        data = json.loads(expected)
        data["hooks"]["PreToolUse"][:0] = [
            {"matcher": "Other", "hooks": []},
            {"matcher": rule["matcher"], "hooks": [{"type": "prompt"}, {"type": "command", "command": "true"}]},
        ]
        config.write_text(json.dumps(data), encoding="utf-8")
        self.assert_gate("config", 0, "Cấu hình có guard Codex")
        checker = ("python3", str(Path(ROOT) / "scripts/check_claude_hooks.py"), str(self.root), "--strict")
        check = sh(*checker)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        adapter = self.root / ".claude/hooks/codex-adapter.py"
        adapter.unlink()
        self.assert_gate("config", 0, "Thiếu đăng ký PreToolUse hoặc adapter Codex")
        config.write_text("{}", encoding="utf-8")
        install = sh(BASH, INSTALL, str(self.root))
        self.assertEqual(install.returncode, 0, install.stderr)
        self.assertIn("Thiếu đăng ký PreToolUse hoặc adapter Codex", install.stderr)
        self.assertEqual(config.read_text(encoding="utf-8"), "{}")
        check = sh(*checker)
        self.assertEqual(check.returncode, 1, check.stdout + check.stderr)
        config.write_text("{", encoding="utf-8")
        self.assert_gate("config", 1, "JSON lỗi hoặc sai cấu trúc: .codex/hooks.json")
        check = sh(*checker)
        self.assertEqual(check.returncode, 1, check.stdout + check.stderr)
        config.unlink()
        self.assert_gate("config", 1, "thiếu cấu hình Codex")

    def test_config_reports_missing_helper_and_broken_reference(self):
        (self.root / "scripts/check_claude_hooks.py").unlink()
        (self.root / ".github/rulesets/main.json").write_text("{", encoding="utf-8")
        agents = self.root / "AGENTS.md"
        with agents.open("a", encoding="utf-8") as file:
            file.write("\nXem `docs/khong-co.md` và [cài đặt](docs/missing.md#setup).\n")
        result = self.assert_gate("config", 1, "thiếu trình kiểm tra Baseline")
        self.assertIn("JSON lỗi", result.stderr)
        self.assertIn("tham chiếu chết: docs/khong-co.md", result.stderr)
        self.assertIn("tham chiếu chết: docs/missing.md", result.stderr)

    def test_lint_distinguishes_missing_ruff_from_failure(self):
        (self.bin / "grep").symlink_to(shutil.which("grep"))
        self.assert_gate("lint", 0, "bỏ qua lint cục bộ", PATH=str(self.bin))
        self.assert_gate("lint", 1, "CI thiếu ruff", PATH=str(self.bin), CI="1")
        self.tool("ruff", "exit 1")
        self.assert_gate("lint", 1, "ruff đỏ", PATH=str(self.bin))
        empty = self.root.parent / "empty"
        (empty / "scripts").mkdir(parents=True)
        self.assert_gate("lint", 0, "không có file Python", GATE_TEST_ROOT=str(empty))

    def test_test_mode_and_invalid_arguments(self):
        self.assert_gate("test", 1, "Chưa cấu hình project_checks")
        self.assert_gate("unknown", 2, "dùng: gate.sh")
        self.assert_gate("shell", 1, "No such file or directory", GATE_TEST_ROOT=str(self.root / "missing"), LC_ALL="C")
        tests = self.root / "tests"
        tests.mkdir()
        (tests / "test_install.py").write_text("# baseline-file: base-ai-coding\n", encoding="utf-8")
        self.tool("python3", "exit 2")
        self.assert_gate("test", 1, "unittest đỏ")

    def test_all_checks_require_project_configuration(self):
        self.tool("ruff", "exit 0")
        self.assert_gate("all", 1, "Chưa cấu hình project_checks")


if __name__ == "__main__":
    unittest.main()
