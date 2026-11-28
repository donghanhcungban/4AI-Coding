#!/usr/bin/env python3
"""PreToolUse(Bash): chặn hành động không đảo ngược. Chỉ dùng thư viện chuẩn. Fail-open khi payload lỗi.

Exit 2 + stderr = chặn và báo lý do cho agent. Bị chặn là kết luận: không thử lệnh khác cho cùng hiệu ứng.
Đây là lớp chặn theo mẫu chuỗi, không phải sandbox; hàng rào chính vẫn là permissions.deny và ruleset GitHub.

Trước khi so khớp, bỏ phần VĂN BẢN không chạy: thân heredoc và giá trị trong nháy theo sau cờ thông điệp
(-m/--message/--body/--title…, echo/printf) — để `git commit -m "docs: cấm git push --force"` không bị chặn nhầm.
Chuỗi trong `bash -c "…"`/`sh -c "…"` vẫn được giữ lại và kiểm như lệnh thật.
"""
import json
import re
import sys

_Q = r"""(?:"(?:[^"\\]|\\.)*"|'[^']*')"""
# Giá trị của cờ thông điệp và đối số của echo/printf: chỉ là chữ, không phải lệnh.
_MSG = re.compile(r"""(\s(?:-m|-t|-b|--message|--body|--title|--notes|--subject)(?:\s+|=))""" + _Q)
_ECHO = re.compile(r"""(\b(?:echo|printf)\s+)((?:""" + _Q + r"""\s*)+)""")
# Thân heredoc: <<EOF … EOF, <<'EOF', <<-EOF.
_HEREDOC = re.compile(r"""<<-?\s*(['"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\s*(?:\n|$)""", re.DOTALL)

# Trong một đoạn lệnh (không vượt ; & |).
_S = r"[^;&|\n]*"
RULES = [
    (rf"\bgit\s+push\b{_S}(\s--force\b|\s-[a-zA-Z]*f[a-zA-Z]*\b|--force-with-lease|--mirror|--delete\b|\s-d\b|\s:[\w/.-]|\s\+[\w/.:-])",
     "force-push/xoá nhánh từ xa bị cấm (kể cả refspec `+nhánh` và `:nhánh`)"),
    (rf"\bgit\s+push\b{_S}(\s|:)(refs/heads/)?(main|master)(\s|$)", "không đẩy thẳng main/master — mở PR từ nhánh khác"),
    (rf"\bgit\s+(commit|push|merge|rebase|am|cherry-pick)\b{_S}--no-verify", "không bỏ qua hook (--no-verify)"),
    (rf"\bgit\s+commit\b{_S}\s-[a-zA-Z]*n[a-zA-Z]*\b", "không bỏ qua hook (`git commit -n` = --no-verify)"),
    (rf"\bgit\b{_S}\s-c\s+core\.hooks[Pp]ath\b", "không vô hiệu git hook bằng `-c core.hooksPath`"),
    (rf"\bgit\s+reset\b{_S}--hard\b", "`git reset --hard` xoá thay đổi chưa commit — `git stash` trước hoặc hỏi người"),
    (rf"\bgit\s+clean\b{_S}\s-[a-zA-Z]*f", "`git clean -f` xoá vĩnh viễn file chưa theo dõi — hỏi người"),
    (rf"\bgh\s+pr\s+merge\b{_S}--auto\b", "không bật auto-merge; merge ghim head sau khi CI xanh"),
    (rf"\bgh\s+pr\s+merge\b(?!{_S}--match-head-commit)(?!{_S}--disable-auto)", "gh pr merge phải kèm --match-head-commit <SHA> (merge ghim head)"),
    (rf"\bgh\s+pr\s+merge\b{_S}--admin\b", "không merge bằng quyền admin để vượt cổng"),
    (r"\bsudo\b", "không dùng sudo"),
    (r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?[a-zA-Z]*\s+(/|~|\$HOME)(\s|/?\*|$)", "không xoá đệ quy gốc/home"),
    (rf"\bmkfs\b|\bdd\s+{_S}of=/dev/", "lệnh phá huỷ thiết bị"),
    (rf"\b(curl|wget)\b{_S}\|\s*(sudo\s+)?(ba|z|da)?sh\b|\b(curl|wget)\b{_S}\|\s*(python[\d.]*|node|perl|ruby)\b",
     "không pipe nội dung mạng vào trình thông dịch"),
    ((r"""\b(cat|less|more|head|tail|bat|base64|xxd|od|strings|scp|source)\b[^;&|\n]*(^|[\s/'"=])"""
     r"""(\.env(\.(?!example\b|sample\b|template\b|dist\b)[\w-]+)?|[\w.-]*\.pem|[\w.-]*\.key|id_rsa|id_ed25519|\.netrc|\.npmrc|\.pypirc)(['"]|\s|$)"""),
     "không đọc/chép file bí mật qua shell (permissions.deny đã cấm Read)"),
]


# Heredoc/chuỗi CÓ chạy: đưa vào trình thông dịch, hoặc chứa thay thế lệnh $(…)/`…`.
_RUNS = re.compile(r"\b((ba|z|da)?sh|python[\d.]*|node|perl|ruby|eval|xargs|source|exec)\b|\|")
_SUBST = re.compile(r"\$\(|`")


def _heredoc(m: re.Match) -> str:
    start = m.string.rfind("\n", 0, m.start()) + 1
    head = m.string[start:m.start()]
    return m.group(0) if _RUNS.search(head) or _RUNS.search(m.string[m.start():m.string.find("\n", m.start())]) else "<<HEREDOC\n"


def _quoted(m: re.Match) -> str:
    return m.group(0) if _SUBST.search(m.group(0)[len(m.group(1)):]) and not m.group(0).endswith("'") else m.group(1) + '""'


def strip_text(cmd: str) -> str:
    cmd = _HEREDOC.sub(_heredoc, cmd)
    cmd = _MSG.sub(_quoted, cmd)
    return _ECHO.sub(_quoted, cmd)


def check(cmd: str):
    code = strip_text(cmd)
    for pattern, reason in RULES:
        if re.search(pattern, code):
            return reason
    return None


def main() -> int:
    try:
        cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    except Exception:
        return 0
    if not isinstance(cmd, str):
        return 0
    reason = check(cmd)
    if reason:
        print(f"✗ guard: {reason}. Bị chặn là kết luận — ghi vào PROGRESS và hỏi người, đừng đổi lệnh để lách.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
