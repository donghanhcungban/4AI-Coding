#!/usr/bin/env python3
# baseline-file: base-ai-coding
"""SubagentStop: subagent executor* dừng mà báo cáo cuối không có "lệnh + exit code" → chặn một lần để bổ sung.

Luật "bằng chứng, không lời khai" (AGENTS.md §2): "xanh" phải kèm exit code thật. Báo cáo lấy từ
`last_assistant_message`, thiếu thì từ lượt assistant cuối của `agent_transcript_path`. Chặn MỘT lần: lượt do chính
hook này kích (`stop_hook_active`) thì cho dừng — phiên chính vẫn chạy lại lệnh kiểm. Subagent khác, payload rác,
không đọc được báo cáo → không in gì (fail-open). Chỉ thư viện chuẩn; luôn exit 0. Lấy từ X-Templates (AUTO-02).
"""
import json
import re
import sys

EXIT_RE = re.compile(r"\b(?:exit(?:[ _-]?(?:code|status))?|rc|mã thoát)\b\W{0,3}-?\d+", re.IGNORECASE)
EXECUTORS = {"executor", "executor-deep", "executor-mech"}
REASON = ("Báo cáo executor thiếu lệnh + exit code (AGENTS.md §2): ghi từng lệnh đã chạy kèm exit code thật "
          "(vd `bash scripts/gate.sh test → exit 0`); chưa chạy được thì ghi rõ lý do và exit code của lần thử.")


def transcript_text(path):
    text = ""
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            m = e.get("message") if isinstance(e, dict) and e.get("type") == "assistant" else None
            parts = m.get("content") if isinstance(m, dict) else None
            got = [p.get("text", "") for p in parts if isinstance(p, dict) and p.get("type") == "text"] \
                if isinstance(parts, list) else []
            text = "\n".join(got) or text
    return text


def main():
    try:
        d = json.load(sys.stdin)
        if not isinstance(d, dict) or d.get("stop_hook_active"):
            return
        if str(d.get("agent_type") or "").split(":")[-1] not in EXECUTORS:
            return
        msg = d.get("last_assistant_message")
        if not isinstance(msg, str) or not msg.strip():
            msg = transcript_text(str(d.get("agent_transcript_path") or ""))
    except Exception:  # noqa: BLE001 — fail-open có chủ đích: hook lỗi không được làm kẹt subagent
        return
    if msg.strip() and not EXIT_RE.search(msg):
        print(json.dumps({"decision": "block", "reason": REASON}, ensure_ascii=False))


if __name__ == "__main__":
    main()
