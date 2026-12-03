# baseline-file: base-ai-coding
"""Kiểm codex-adapter.py với payload kiểu Codex (tool_name/tool_input/cwd). Chạy: python3 -m unittest tests/test_codex_adapter.py"""
import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest.mock
from contextlib import redirect_stdout
from io import StringIO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADAPTER = os.path.join(ROOT, ".claude", "hooks", "codex-adapter.py")
mod = runpy.run_path(ADAPTER)
FORCE = "git push " + "--force origin x"  # ghép chuỗi: lệnh mẫu để guard chặn, không phải lệnh chạy thật


def run(payload, cwd=None, env=None):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    p = subprocess.run([sys.executable, "-I", "-B", ADAPTER], input=raw, capture_output=True, text=True, check=False,
                       cwd=cwd, env=env)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)["hookSpecificOutput"] if p.stdout.strip() else None


def patch(*paths):
    return "*** Begin Patch\n" + "".join(f"*** Add File: {p}\n+x\n" for p in paths) + "*** End Patch\n"


class CodexAdapter(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = os.path.realpath(tmp.name)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.sub = os.path.join(self.repo, "a", "b")
        os.makedirs(self.sub)

    def p(self, tool, ti, cwd=None):
        return {"tool_name": tool, "tool_input": ti, "cwd": cwd or self.sub, "session_id": "s",
                "hook_event_name": "PreToolUse"}

    def test_bash(self):
        out = run(self.p("Bash", {"command": FORCE}))
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn("force-push", out["permissionDecisionReason"])
        self.assertIsNone(run(self.p("Bash", {"command": "ls -la"})))

    def test_apply_patch_checks_every_file(self):
        out = run(self.p("apply_patch", {"command": patch("ok.txt", ".env")}))
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIsNone(run(self.p("apply_patch", {"command": patch("ok.txt", "src/x.py")})))
        moved = "*** Begin Patch\n*** Update File: a.txt\n*** Move to: secrets/k.txt\n*** End Patch\n"
        self.assertEqual(run(self.p("apply_patch", {"command": moved}))["permissionDecision"], "deny")
        self.assertIsNone(run(self.p("apply_patch", {"command": 1})))

    def test_indented_crlf_and_heredoc_headers(self):
        for body in ["*** Begin Patch\n  *** Add File: .env\n+K=1\n*** End Patch",
                     "*** Begin Patch\r\n\t*** Add File: secrets/k.txt\r\n+K=1\r\n*** End Patch\r\n"]:
            self.assertEqual(run(self.p("apply_patch", {"command": body}))["permissionDecision"], "deny", body)
        heredoc = "apply_patch <<'EOF'\n" + patch(".env") + "EOF"
        self.assertEqual(run(self.p("Bash", {"command": heredoc}))["permissionDecision"], "deny")
        self.assertIsNone(run(self.p("Bash", {"command": "echo '*** x'"})))
        # header patch trong lệnh không gọi apply_patch (echo, commit message) không bị chặn nhầm (DEBT 2026-11-30)
        self.assertIsNone(run(self.p("Bash", {"command": 'echo "*** Delete File: .env"'})))
        # tên lệnh che bằng nháy nhưng có khung patch: vẫn xét từng file
        hidden = "ap\"\"ply_patch <<'EOF'\n" + patch(".env") + "EOF"
        self.assertEqual(run(self.p("Bash", {"command": hidden}))["permissionDecision"], "deny")

    def test_cd_prefix_before_apply_patch(self):
        def bash(prefix, path="k.txt", cwd=None):
            cmd = f"{prefix}apply_patch <<'EOF'\n" + patch(path) + "EOF"
            return run(self.p("Bash", {"command": cmd}, cwd))

        # `cd` đổi thư mục áp patch: mẫu theo thư mục phải thấy đường thật
        for prefix in ["cd secrets && ", "cd 'secrets' && ", 'cd "secrets" && ', "cd ./secrets&&", "cd  secrets  &&  "]:
            self.assertEqual(bash(prefix, cwd=self.repo)["permissionDecision"], "deny", prefix)
        self.assertEqual(bash("cd .. && ", "secrets/k.txt", cwd=self.sub)["permissionDecision"], "deny")
        self.assertEqual(bash(f"cd {self.repo}/secrets && ", cwd=self.sub)["permissionDecision"], "deny")
        env = dict(os.environ, BASELINE_EDIT_GUARD_ASK="1")
        cmd = "cd .github/workflows && apply_patch <<'EOF'\n" + patch("x.yml") + "EOF"
        self.assertEqual(run(self.p("Bash", {"command": cmd}, self.repo), env=env)["permissionDecision"], "deny")
        for name in ["applypatch", "apply_patch"]:  # Codex nhận cả hai tên
            cmd = f"cd secrets && {name} <<'EOF'\n" + patch("k.txt") + "EOF"
            self.assertEqual(run(self.p("Bash", {"command": cmd}, self.repo))["permissionDecision"], "deny", name)
        # cho qua: không tiền tố, hoặc cd tới thư mục thường
        self.assertIsNone(bash("", cwd=self.repo))
        self.assertIsNone(bash("cd src && ", cwd=self.repo))
        self.assertIsNone(bash("cd 'my dir' && ", cwd=self.repo))
        # tiền tố không phân tích chắc được → chặn, kể cả đường file vô hại
        for prefix in ["cd $D && ", "cd ~/x && ", "cd src; ", "cd a && cd b && ", "set -e\ncd src && ", "FOO=1 ", "cd 'a && ",
                       "cd src* && ", "cd a b && "]:
            out = bash(prefix, "ok.txt", cwd=self.repo)
            self.assertEqual(out["permissionDecision"], "deny", prefix)
            self.assertIn("không phân tích chắc được", out["permissionDecisionReason"])

    def test_patch_files_split_per_file(self):
        body = ("*** Begin Patch\n*** Update File: a.py\n@@\n-old\n+new\n context\n"
                "*** Update File: b.py\n*** Move to: c.py\n+x\n*** Delete File: d.py\n*** End Patch")
        self.assertEqual(mod["patch_files"](body), [("a.py", "old", "new"), ("b.py", "", "x"), ("c.py", "", "x"),
                                                    ("d.py", "", "")])
        self.assertEqual(mod["patch_files"]("+orphan\n"), [])

    def test_ask_only_adding_assert_passes(self):
        test_file = os.path.join(self.repo, "tests", "test_x.py")
        os.makedirs(os.path.dirname(test_file))
        with open(test_file, "w", encoding="utf-8") as f:
            f.write("assert 1\nassert 2\nassert 3\n")
        env = dict(os.environ, BASELINE_EDIT_GUARD_ASK="1")
        add = "*** Begin Patch\n*** Update File: tests/test_x.py\n@@\n assert 3\n+assert 4\n*** End Patch"
        self.assertIsNone(run(self.p("apply_patch", {"command": add}, self.repo), env=env))
        drop = "*** Begin Patch\n*** Update File: tests/test_x.py\n@@\n-assert 3\n*** End Patch"
        self.assertEqual(run(self.p("apply_patch", {"command": drop}, self.repo), env=env)["permissionDecision"], "deny")

    def test_ask_becomes_deny(self):
        env = dict(os.environ, BASELINE_EDIT_GUARD_ASK="1")
        out = run(self.p("apply_patch", {"command": patch(".github/workflows/ci.yml")}, self.repo), env=env)
        self.assertEqual(out["permissionDecision"], "deny")

    def test_mcp_and_other_tools(self):
        out = run(self.p("mcp__github__merge_pull_request", {"pullNumber": 1}))
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIsNone(run(self.p("mcp__github__merge_pull_request", {"expectedHeadSha": "a" * 40})))
        self.assertIsNone(run(self.p("Read", {"file_path": ".env"})))

    def test_garbage_passes(self):
        self.assertIsNone(run("không phải json"))
        self.assertIsNone(run([1]))
        self.assertIsNone(run({"tool_name": "Bash", "tool_input": "x"}, cwd=self.repo))  # thiếu cwd: dùng cwd tiến trình

    def test_root_outside_git_and_git_missing(self):
        outside = tempfile.mkdtemp()
        self.addCleanup(os.rmdir, outside)
        self.assertEqual(mod["project_root"](outside), outside)
        with unittest.mock.patch("subprocess.run", side_effect=OSError):
            self.assertEqual(mod["project_root"](self.sub), self.sub)

    def test_run_guard_edges(self):
        rg = mod["run_guard"]
        self.assertEqual(rg("không-có.py", {}, self.repo), "")
        done = subprocess.CompletedProcess
        cases = [(done([], 2, "", ""), "x.py chặn"),
                 (done([], 0, "rác", ""), ""),
                 (done([], 0, '{"hookSpecificOutput": 1}', ""), ""),
                 (done([], 0, '{"hookSpecificOutput": {"permissionDecision": "allow"}}', ""), ""),
                 (done([], 0, '{"hookSpecificOutput": {"permissionDecision": "deny"}}', ""), "x.py chặn")]
        with unittest.mock.patch("os.path.isfile", return_value=True):
            for result, want in cases:
                with unittest.mock.patch("subprocess.run", return_value=result):
                    self.assertEqual(rg("x.py", {}, self.repo), want)
            with unittest.mock.patch("subprocess.run", side_effect=subprocess.TimeoutExpired("x", 1)):
                self.assertEqual(rg("x.py", {}, self.repo), "")

    def test_main_entrypoint(self):
        buf = StringIO()
        payload = json.dumps(self.p("Bash", {"command": "sudo ls"}))
        with unittest.mock.patch.object(sys, "stdin", StringIO(payload)), redirect_stdout(buf):
            runpy.run_path(ADAPTER, run_name="__main__")
        self.assertIn('"deny"', buf.getvalue())
        self.assertIn("main", runpy.run_path(ADAPTER, run_name="nạp"))


if __name__ == "__main__":
    unittest.main()
