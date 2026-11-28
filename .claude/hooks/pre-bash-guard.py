#!/usr/bin/env python3
"""PreToolUse(Bash): chặn hành động không đảo ngược. Chỉ dùng thư viện chuẩn. Fail-open khi payload lỗi.

Exit 2 + stderr = chặn và báo lý do cho agent. Bị chặn là kết luận: không thử lệnh khác cho cùng hiệu ứng.
Đây là lớp chặn theo mẫu chuỗi, không phải sandbox; hàng rào chính vẫn là permissions.deny và ruleset GitHub.
"""
import json
import re
import sys

RULES = [
    (r"\bgit\s+push\b[^;&|]*(\s--force\b|\s-f\b|--force-with-lease|--mirror|--delete\b|\s:\w)", "force-push/xoá nhánh từ xa bị cấm"),
    (r"\bgit\s+push\b[^;&|]*(\s|:)(main|master)(\s|$)", "không đẩy thẳng main/master — mở PR từ nhánh khác"),
    (r"\bgit\s+(commit|push|merge|rebase)\b[^;&|]*--no-verify", "không bỏ qua hook (--no-verify)"),
    (r"\bgh\s+pr\s+merge\b[^;&|]*--auto\b", "không bật auto-merge; merge ghim head sau khi CI xanh"),
    (r"\bgh\s+pr\s+merge\b(?![^;&|]*--match-head-commit)(?![^;&|]*--disable-auto)", "gh pr merge phải kèm --match-head-commit <SHA> (merge ghim head)"),
    (r"\bgh\s+pr\s+merge\b[^;&|]*--admin\b", "không merge bằng quyền admin để vượt cổng"),
    (r"\bsudo\b", "không dùng sudo"),
    (r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?[a-zA-Z]*\s+(/|~|\$HOME)(\s|/?\*|$)", "không xoá đệ quy gốc/home"),
    (r"\bmkfs\b|\bdd\s+[^;&|]*of=/dev/", "lệnh phá huỷ thiết bị"),
    (r"(curl|wget)\b[^;&|]*\|\s*(ba|z)?sh\b", "không pipe mạng vào shell"),
]


def main() -> int:
    try:
        cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    except Exception:
        return 0
    if not isinstance(cmd, str):
        return 0
    for pattern, reason in RULES:
        if re.search(pattern, cmd):
            print(f"✗ guard: {reason}. Bị chặn là kết luận — ghi vào PROGRESS và hỏi người, đừng đổi lệnh để lách.", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
