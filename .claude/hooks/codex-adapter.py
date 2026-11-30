#!/usr/bin/env python3
# baseline-file: base-ai-coding
"""PreToolUse của Codex (`.codex/hooks.json`) → chạy đúng các guard của Claude Code, trả quyết định theo giao thức Codex.

  Bash          → pre-bash-guard.py (lệnh ở `tool_input.command`)
  apply_patch   → pre-edit-guard.py cho TỪNG file trong thân patch (`*** Add/Update/Delete File:`, `*** Move to:`);
                  một file bị chặn là chặn cả lời gọi
  mcp__*        → pre-mcp-guard.py
Payload Codex (đọc learn.chatgpt.com/docs/hooks 2026-11-30): `tool_name`, `tool_input`, `cwd`. Chặn bằng
`hookSpecificOutput.permissionDecision: "deny"`; Codex chưa hỗ trợ `ask` nên `ask` của guard đổi thành `deny`.
Codex không có `CLAUDE_PROJECT_DIR`: gốc dự án = `git rev-parse --show-toplevel` từ `cwd`. Payload lạ, guard thiếu hoặc
guard lỗi → không in gì (fail-open, như hook phía Claude). Chỉ thư viện chuẩn; luôn exit 0. Ý tưởng từ X-Templates
(`xt_adapter.py`, ADR-0064).
"""
import json
import os
import re
import subprocess
import sys

HOOKS = os.path.dirname(os.path.abspath(__file__))
PATCH_PATH = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+?)\s*$", re.MULTILINE)


def project_root(cwd):
    try:
        r = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                           timeout=10, check=False)
    except (OSError, subprocess.SubprocessError):
        return cwd
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else cwd


def run_guard(script, payload, root):
    """Lý do chặn (chuỗi) hoặc "" nếu guard cho qua/không chạy được."""
    path = os.path.join(HOOKS, script)
    if not os.path.isfile(path):
        return ""
    try:
        p = subprocess.run([sys.executable, "-I", "-B", path], input=json.dumps(payload), capture_output=True,
                           text=True, timeout=20, check=False, env=dict(os.environ, CLAUDE_PROJECT_DIR=root))
    except (OSError, subprocess.SubprocessError):
        return ""
    if p.returncode == 2:  # pre-bash-guard: exit 2 + lý do ở stderr
        return p.stderr.strip() or f"{script} chặn"
    try:
        out = json.loads(p.stdout)["hookSpecificOutput"]
    except (ValueError, KeyError, TypeError):
        return ""
    if isinstance(out, dict) and out.get("permissionDecision") in ("deny", "ask"):
        return str(out.get("permissionDecisionReason") or f"{script} chặn")
    return ""


def decide(data):
    tool = str(data.get("tool_name") or "")
    ti = data.get("tool_input")
    ti = ti if isinstance(ti, dict) else {}
    cwd = str(data.get("cwd") or os.getcwd())
    root = project_root(cwd)
    if tool == "Bash":
        return run_guard("pre-bash-guard.py", {"tool_input": {"command": ti.get("command")}}, root)
    if tool == "apply_patch":
        patch = ti.get("command")
        if not isinstance(patch, str):
            return ""
        for rel in PATCH_PATH.findall(patch):
            why = run_guard("pre-edit-guard.py", {"tool_input": {"file_path": os.path.join(cwd, rel), "content": patch},
                                                  "cwd": root}, root)
            if why:
                return why
        return ""
    if tool.startswith("mcp__"):
        return run_guard("pre-mcp-guard.py", {"tool_name": tool, "tool_input": ti}, root)
    return ""


def main():
    try:
        data = json.load(sys.stdin)
        why = decide(data) if isinstance(data, dict) else ""
    except Exception:  # noqa: BLE001 — fail-open có chủ đích, như hook phía Claude
        return
    if why:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": why}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
