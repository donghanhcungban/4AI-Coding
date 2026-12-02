# baseline-file: base-ai-coding
"""Kiểm pre-mcp-guard.py. Chạy: python3 -m unittest tests/test_agent_hooks.py"""
import json
import os
import runpy
import subprocess
import sys
import unittest.mock
from contextlib import redirect_stdout
from io import StringIO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MCP = os.path.join(ROOT, ".claude", "hooks", "pre-mcp-guard.py")
SHA1 = "a" * 40


def run(script, payload):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    p = subprocess.run([sys.executable, "-I", "-B", script], input=raw, capture_output=True, text=True, check=False)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout) if p.stdout.strip() else None


class McpGuard(unittest.TestCase):
    def test_deny_enable_auto_merge(self):
        for tool in ["mcp__github__enable_pr_auto_merge", "mcp__gh__enable_auto_merge", "mcp__x__enable_automerge",
                     "mcp__x__Enable_Auto_Merge"]:
            out = run(MCP, {"tool_name": tool, "tool_input": {"sha": SHA1}})
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny", tool)

    def test_merge_requires_pinned_head(self):
        tool = "mcp__github__merge_pull_request"
        for inp in [{}, {"expectedHeadSha": "abc"}, {"expectedHeadSha": "A" * 40}, {"expectedHeadSha": 1}, "rác",
                    {"sha": SHA1}, {"expected_head_sha": SHA1}, {"head_sha": SHA1}]:  # server chỉ đọc expectedHeadSha
            self.assertEqual(run(MCP, {"tool_name": tool, "tool_input": inp})["hookSpecificOutput"]["permissionDecision"],
                             "deny", inp)
        for name in [tool, "mcp__gitlab__merge_merge_request", "mcp__x__merge_pr", "mcp__x__Merge_Pull_Request"]:
            self.assertEqual(run(MCP, {"tool_name": name, "tool_input": {}})["hookSpecificOutput"]["permissionDecision"],
                             "deny", name)
            self.assertIsNone(run(MCP, {"tool_name": name, "tool_input": {"expectedHeadSha": SHA1}}), name)
        self.assertIsNone(run(MCP, {"tool_name": tool, "tool_input": {"expectedHeadSha": "b" * 64}}))

    def test_pass_disable_other_and_garbage(self):
        self.assertIsNone(run(MCP, {"tool_name": "mcp__github__disable_pr_auto_merge", "tool_input": {}}))
        self.assertIsNone(run(MCP, {"tool_name": "mcp__github__get_merge_status", "tool_input": {}}))
        self.assertIsNone(run(MCP, "không phải json"))
        self.assertIsNone(run(MCP, [1]))


class InProcess(unittest.TestCase):
    """Chạy trong tiến trình để coverage đo được nhánh `__main__`."""

    def test_main_entrypoint(self):
        buf = StringIO()
        payload = {"tool_name": "mcp__x__enable_auto_merge", "tool_input": {}}
        with unittest.mock.patch.object(sys, "stdin", StringIO(json.dumps(payload))), redirect_stdout(buf):
            runpy.run_path(MCP, run_name="__main__")
        self.assertIn("deny", buf.getvalue())
        self.assertIn("main", runpy.run_path(MCP, run_name="nạp"))


if __name__ == "__main__":
    unittest.main()
