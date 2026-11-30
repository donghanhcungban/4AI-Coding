# baseline-file: base-ai-coding
"""Kiểm subagent-stop.py và pre-mcp-guard.py. Chạy: python3 -m unittest tests/test_agent_hooks.py"""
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
STOP = os.path.join(ROOT, ".claude", "hooks", "subagent-stop.py")
MCP = os.path.join(ROOT, ".claude", "hooks", "pre-mcp-guard.py")
SHA1 = "a" * 40


def run(script, payload):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    p = subprocess.run([sys.executable, "-I", "-B", script], input=raw, capture_output=True, text=True, check=False)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout) if p.stdout.strip() else None


class SubagentStop(unittest.TestCase):
    def test_block_executor_without_exit_code(self):
        for agent in ["executor", "executor-deep", "executor-mech", "plugin:executor"]:
            out = run(STOP, {"agent_type": agent, "last_assistant_message": "Đã sửa xong, test xanh."})
            self.assertEqual(out["decision"], "block", agent)

    def test_pass_with_exit_code(self):
        for msg in ["gate.sh test → exit 0", "exit code: 1", "rc=0", "Exit status 2", "mã thoát 0"]:
            self.assertIsNone(run(STOP, {"agent_type": "executor", "last_assistant_message": msg}), msg)

    def test_pass_other_agent_reentry_and_garbage(self):
        self.assertIsNone(run(STOP, {"agent_type": "explore", "last_assistant_message": "xong"}))
        self.assertIsNone(run(STOP, {"agent_type": "executor", "stop_hook_active": True, "last_assistant_message": "xong"}))
        self.assertIsNone(run(STOP, "không phải json"))
        self.assertIsNone(run(STOP, [1, 2]))
        self.assertIsNone(run(STOP, {"agent_type": "executor", "agent_transcript_path": "/không/tồn/tại"}))

    def test_transcript_fallback(self):
        lines = ["rác", json.dumps({"type": "user", "message": {"content": "exit 0"}}),
                 json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "chạy test → exit 0"}]}}),
                 json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use"}, "x"]}}),
                 json.dumps({"type": "assistant", "message": "x"})]
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
            f.write("\n".join(lines))
        self.addCleanup(os.unlink, f.name)
        self.assertIsNone(run(STOP, {"agent_type": "executor", "last_assistant_message": "", "agent_transcript_path": f.name}))
        with open(f.name, "a", encoding="utf-8") as g:
            g.write("\n" + json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "xong rồi"}]}}))
        self.assertEqual(run(STOP, {"agent_type": "executor", "agent_transcript_path": f.name})["decision"], "block")

    def test_empty_report_passes(self):
        self.assertIsNone(run(STOP, {"agent_type": "executor", "last_assistant_message": "  "}))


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

    def test_main_entrypoints(self):
        for script, payload in [(STOP, {"agent_type": "executor", "last_assistant_message": "xong"}),
                                (MCP, {"tool_name": "mcp__x__enable_auto_merge", "tool_input": {}})]:
            buf = StringIO()
            with unittest.mock.patch.object(sys, "stdin", StringIO(json.dumps(payload))), redirect_stdout(buf):
                runpy.run_path(script, run_name="__main__")
            self.assertIn("deny" if script == MCP else "block", buf.getvalue())
            self.assertIn("main", runpy.run_path(script, run_name="nạp"))  # nạp như module: không chạy main


if __name__ == "__main__":
    unittest.main()
