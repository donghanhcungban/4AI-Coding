#!/usr/bin/env python3
# baseline-file: base-ai-coding
"""PreToolUse(mcp__.*merge.*): giữ luật merge của AGENTS.md §2/§4 khi agent đi qua tool MCP thay vì `gh`.

  deny: tool bật auto-merge (tên có `enable` và `auto_merge`, mọi server) — không bao giờ bật auto-merge.
  deny: tool merge PR (`merge_pull_request`) không ghim head (thiếu `sha`/`expectedHeadSha` dạng SHA hex 40/64).
Tool tắt auto-merge và tool khác: cho qua. Payload rác → cho qua (pre-bash-guard + CI + ruleset là lớp còn lại).
Chỉ thư viện chuẩn; luôn exit 0. Lấy từ X-Templates (pre-mcp-guard, ADR-0036).
"""
import json
import re
import sys

SHA = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?")
HEAD_KEYS = ("sha", "expectedHeadSha", "expected_head_sha", "head_sha")


def decide(tool, inp):
    name = tool.lower()
    if "enable" in name and "auto_merge" in name:
        return "không bật auto-merge (AGENTS.md §2); merge ghim head sau khi CI xanh"
    if "merge_pull_request" in name:
        heads = [inp.get(k) for k in HEAD_KEYS] if isinstance(inp, dict) else []
        if not any(isinstance(h, str) and SHA.fullmatch(h) for h in heads):
            return ("merge PR phải ghim head (AGENTS.md §4): truyền SHA head đã CI xanh, "
                    "hoặc dùng `gh pr merge <N> --squash --match-head-commit <SHA>`")
    return ""


def main():
    try:
        d = json.load(sys.stdin)
        why = decide(str(d.get("tool_name") or ""), d.get("tool_input"))
    except Exception:  # noqa: BLE001 — fail-open có chủ đích: lớp chặn cuối là ruleset + CI
        return
    if why:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": why}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
