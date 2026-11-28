#!/usr/bin/env python3
"""PreToolUse(Bash): chặn hành động không đảo ngược. Chỉ dùng thư viện chuẩn. Fail-open khi payload lỗi.

Exit 2 + stderr = chặn và báo lý do cho agent. Bị chặn là kết luận: không thử lệnh khác cho cùng hiệu ứng.
Đây là lớp chặn theo mẫu chuỗi, không phải sandbox; hàng rào chính vẫn là permissions.deny và ruleset GitHub.

Trước khi so khớp, nối dòng kết thúc bằng dấu gạch ngược, rồi bỏ phần VĂN BẢN chắc chắn không chạy — theo DANH SÁCH AN TOÀN, không đoán:
  - thân heredoc của lệnh nhận dữ liệu (`git commit -F -`, `gh … --body-file -`, `cat > f`, `tee f`), không pipe,
    và thân không bị thay thế lệnh (`<<'EOF'`, hoặc `<<EOF` không chứa `$(`/backtick);
  - giá trị trong nháy sau cờ thông điệp (-m/--message/--body/--title…) và đối số echo/printf — CHỈ khi cả lệnh
    không có đường chạy chữ (pipe, `$(`, backtick, eval, `sh -c`, xargs, watch…). Có → kiểm nguyên văn.
Mục đích: `git commit -m "docs: cấm git push --force"` không bị chặn nhầm, mà không mở đường lách.
"""
import json
import re
import sys

_Q = r"""(?:"(?:[^"\\]|\\.)*"|'[^']*')"""
_MSG = re.compile(r"""(\s(?:-m|-t|-b|--message|--body|--title|--notes|--subject)(?:\s+|=))""" + _Q)
_ECHO = re.compile(r"""(\b(?:echo|printf)\s+)((?:""" + _Q + r"""\s*)+)""")
# Thân heredoc: <<EOF … EOF, <<'EOF', <<-EOF. group(1)=nháy quanh dấu kết thúc.
_HEREDOC = re.compile(r"""<<-?\s*(['"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\s*(?:\n|$)""", re.DOTALL)
_HEREDOC_SAFE = re.compile(r"""^\s*(git\s+(commit|tag)\b.*\s-F\s*-|gh\s+\S+\s+\S+.*--body-file\s+-|"""
                           r"""cat\s*>>?\s*[\w./-]+|tee\s+(-a\s+)?[\w./-]+)""")
_RUNS = re.compile(r"""\||\$\(|`|\beval\b|\b(exec|source|xargs|watch|env|nohup|timeout|ssh)\b|\b\w*sh\s+-\w*c""")
_SUBST = re.compile(r"\$\(|`")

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


def _heredoc(m: re.Match) -> str:
    line_start = m.string.rfind("\n", 0, m.start()) + 1
    line_end = m.string.find("\n", m.start())
    line = m.string[line_start:line_end if line_end != -1 else len(m.string)]
    expands = m.group(1) == "" and _SUBST.search(m.group(0))  # <<EOF không nháy: $(…) trong thân vẫn chạy
    if _HEREDOC_SAFE.search(line) and "|" not in line and not expands:
        return "<<HEREDOC\n"
    return m.group(0)


def strip_text(cmd: str) -> str:
    cmd = cmd.replace("\\\n", " ")  # nối dòng xuống bằng `\`
    cmd = _HEREDOC.sub(_heredoc, cmd)
    # Chuỗi trong nháy không có $(…)/backtick là chữ thuần: bỏ đi rồi mới tìm pipe/eval/sh -c ở phần còn lại.
    outside = re.sub(_Q, lambda q: q.group(0) if _SUBST.search(q.group(0)) else '""', cmd.replace("<<HEREDOC\n", ""))
    if _RUNS.search(outside):
        return cmd  # có đường chạy chữ: kiểm nguyên văn phần còn lại
    cmd = _MSG.sub(lambda m: m.group(1) + '""', cmd)
    return _ECHO.sub(lambda m: m.group(1) + '"" ', cmd)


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
