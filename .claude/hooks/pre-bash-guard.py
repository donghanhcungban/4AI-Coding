#!/usr/bin/env python3
"""PreToolUse(Bash): chặn hành động không đảo ngược. Chỉ dùng thư viện chuẩn. Fail-open khi payload lỗi.

Exit 2 + stderr = chặn và báo lý do cho agent. Bị chặn là kết luận: không thử lệnh khác cho cùng hiệu ứng.
Đây là lớp chặn theo mẫu chuỗi, không phải sandbox; hàng rào chính vẫn là permissions.deny và ruleset GitHub.

Trước khi so khớp, nối dòng kết thúc bằng dấu gạch ngược. Chữ chỉ được bỏ khi CẢ lệnh là MỘT lệnh đơn ghi thông
điệp (`git commit|tag`, `gh pr|issue|release create|edit|comment|review`), không nối/chuyển hướng/chạy lệnh khác
(`;`, `&`, `|`, `>`, `<(`, `$(`, backtick, eval, `sh -c`…). Khi đó bỏ: giá trị trong nháy sau -m/--message/--body/
--title…, và thân heredoc của `git commit -F -`/`gh … --body-file -` nếu heredoc là phần cuối và thân không bị thay
thế lệnh. Mọi trường hợp khác kiểm NGUYÊN VĂN (chặn nhầm còn hơn lọt) — ghi file có chữ lệnh cấm thì dùng công cụ Write.
"""
import json
import re
import sys

_Q = r"""(?:"(?:[^"\\]|\\.)*"|'[^']*')"""
_MSG = re.compile(r"""(\s(?:-m|-t|-b|--message|--body|--title|--notes|--subject)(?:\s+|=))""" + _Q)
# Thân heredoc: <<EOF … EOF, <<'EOF', <<-EOF. group(1)=nháy quanh dấu kết thúc.
_HEREDOC = re.compile(r"""<<-?\s*(['"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\s*(?:\n|$)""", re.DOTALL)
_HEREDOC_SAFE = re.compile(r"""^\s*(git\s+(commit|tag)\b.*\s-F\s*-|gh\s+\S+\s+\S+.*--body-file\s+-)""")
_RUNS = re.compile(r"""\||\$\(|`|\beval\b|\b(exec|source|xargs|watch|env|nohup|timeout|ssh)\b|\b\w*sh\s+-\w*c""")
_SUBST = re.compile(r"\$\(|`")
# Lệnh được phép bỏ chữ: chỉ lệnh ghi thông điệp commit/tag/PR/issue/release.
_MSG_CMD = re.compile(r"""^\s*(git\s+(commit|tag)|gh\s+(pr|issue|release)\s+(create|edit|comment|review))\b""")
# Nối lệnh, chuyển hướng, process substitution, xuống dòng: có thì không bỏ chữ.
_CHAIN = re.compile(r"""[;&\n>]|<\(""")

# Đường dẫn file bí mật (mẫu .env.example/.sample/.template/.dist được phép).
_SECRET = (r"""(\.env(\.(?!example\b|sample\b|template\b|dist\b)[\w-]+)?|[\w.-]*\.pem|[\w.-]*\.key|"""
           r"""id_rsa|id_ed25519|\.netrc|\.npmrc|\.pypirc)""")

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
    ((r"""\b(cat|less|more|head|tail|bat|base64|xxd|od|hexdump|strings|scp|source|grep|rg|egrep|fgrep|awk|gawk|sed|cut|"""
      r"""sort|uniq|nl|tac|rev|diff|cmp|python[\d.]*|node|perl|ruby|jq|yq|curl|wget|nc|tar|zip|gzip|openssl|gpg)\b"""
      r"""[^;&|\n]*(^|[\s/'"=@<])"""
      + _SECRET + r"""(['"]|\s|$)"""),
     "không đọc/chép file bí mật qua shell (permissions.deny đã cấm Read)"),
    # cp/mv/rsync/ln: chặn khi file bí mật là NGUỒN (còn đối số theo sau); `cp .env.example .env` vẫn được.
    ((r"""\b(cp|mv|rsync|ln|install)\b[^;&|\n]*(^|[\s/'"=])""" + _SECRET + r"""['"]?\s+\S"""),
     "không chép/di chuyển file bí mật qua shell"),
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
    """Bỏ chữ CHỈ khi cả lệnh là MỘT lệnh đơn ghi thông điệp; mọi trường hợp khác trả nguyên văn."""
    joined = cmd.replace("\\\n", " ")  # nối dòng xuống bằng `\`
    body_free = _HEREDOC.sub(_heredoc, joined).rstrip()
    if body_free.endswith("<<HEREDOC"):
        body_free = body_free[: -len("<<HEREDOC")]  # heredoc an toàn phải là phần cuối, sau nó không còn lệnh
    elif "<<HEREDOC" in body_free:
        return joined
    if not _MSG_CMD.match(body_free):
        return joined
    # Chuỗi trong nháy không có $(…)/backtick là chữ thuần; phần còn lại không được nối/chuyển/chạy lệnh khác.
    outside = re.sub(_Q, lambda q: q.group(0) if _SUBST.search(q.group(0)) else '""', body_free)
    if _CHAIN.search(outside) or _RUNS.search(outside):
        return joined
    return _MSG.sub(lambda m: m.group(1) + '""', body_free)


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
