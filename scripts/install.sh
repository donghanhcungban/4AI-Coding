#!/usr/bin/env bash
# baseline-file: base-ai-coding
# Cài Base-AI-Coding vào một dự án: chép tệp thiếu và bổ sung luật điều phối. Dùng: install.sh <dự-án> [--plan]
set -euo pipefail
src="$(CDPATH='' cd -- "$(dirname "$0")/.." && pwd -P)"
if [ "$#" -lt 1 ] || [ "$#" -gt 2 ] || { [ "$#" -eq 2 ] && [ "$2" != "--plan" ]; }; then
  echo "dùng: install.sh <thư-mục-dự-án> [--plan]" >&2
  exit 2
fi
dst="$1"
plan="${2:-}"
[ -d "$dst" ] || { echo "không có thư mục $dst" >&2; exit 2; }
case "$dst" in /*) ;; *) dst="./$dst";; esac
dst="$(CDPATH='' cd -- "$dst" && pwd -P)"
if [ "$dst" = "$src" ]; then
  echo "chọn dự án đích khác checkout Base-AI-Coding" >&2
  exit 2
fi
files=()
while read -r -a group; do files+=("${group[@]}"); done <<'FILES'
  AGENTS.md CLAUDE.md GEMINI.md .gitattributes .gitignore
  .claude/settings.json .codex/hooks.json
  .claude/hooks/pre-bash-guard.py .claude/hooks/pre-edit-guard.py .claude/hooks/pre-mcp-guard.py .claude/hooks/codex-adapter.py
  git-hooks/commit-msg git-hooks/pre-push scripts/check_claude_hooks.py scripts/gate.sh scripts/token_usage.py
  .github/rulesets/main.json .github/workflows/ci.yml .github/workflows/pr-title.yml .github/workflows/secret-scan.yml .github/lint/requirements.txt
  docs/cai-dat.md docs/git-merge.md docs/phien-dai.md docs/dieu-phoi.md
FILES

# Kiểm tra thư mục cha trước khi ghi, kể cả ở chế độ --plan.
for f in "${files[@]}" PROGRESS.md .baseline-installed; do
  if { [ -e "$dst/$f" ] || [ -L "$dst/$f" ]; } && [ ! -f "$dst/$f" ]; then
    echo "không thể cài: $f phải là tệp thường" >&2
    exit 2
  fi
  parent="$f"
  while [[ "$parent" == */* ]]; do
    parent="${parent%/*}"
    if [ -L "$dst/$parent" ] || { [ -e "$dst/$parent" ] && [ ! -d "$dst/$parent" ]; }; then
      echo "không thể cài: $parent phải là thư mục thật trong dự án" >&2
      exit 2
    fi
  done
done

checker=scripts/check_claude_hooks.py
if [ -e "$dst/$checker" ] || [ -L "$dst/$checker" ]; then
  if ! cmp -s "$src/$checker" "$dst/$checker"; then
    echo "⚠ $checker đã có nội dung khác. Đối chiếu và tích hợp trình kiểm tra trước khi chạy gate config." >&2
  fi
fi
# Cập nhật đúng một luật ở các tệp chỉ dẫn đã có. Tệp chưa có sẽ được chép bên dưới.
python3 - "$src" "$dst" "$plan" <<'PYROUTE'
import os
import re
import sys
from pathlib import Path

try:
    from fcntl import flock, LOCK_EX
except ImportError:  # Python trên Windows không có fcntl.
    flock = None

source, target = map(Path, sys.argv[1:3])
preview = sys.argv[3] == "--plan"
names = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")
rule, = (line for line in (source / names[0]).read_bytes().splitlines()
         if line.endswith(b"(docs/dieu-phoi.md)"))


def active_lines(data):
    """Các dòng chỉ dẫn ngoài ví dụ mã và comment, cùng phần đóng Markdown nếu thiếu."""
    lines = set()
    fence = b""
    comment = False
    for line in data.removeprefix(b"\xef\xbb\xbf").splitlines():
        if fence:
            close = line.lstrip(b" ").rstrip()
            if (len(line) - len(line.lstrip(b" ")) <= 3 and len(close) >= len(fence)
                    and not close.strip(fence[:1])):
                fence = b""
            continue
        if not comment:
            if re.match(rb"^(?: {4}| {0,3}\t)", line):
                continue
            match = re.match(rb"^ {0,3}(`{3,}|~{3,})(.*)$", line)
            if match and not (match[1].startswith(b"`") and b"`" in match[2]):
                fence = match[1]
                continue
        if comment:
            _, end, line = line.partition(b"-->")
            if not end:
                continue
            comment = False
        line = re.sub(rb"<!--.*?-->", b"", line)
        line, start, _ = line.partition(b"<!--")
        comment = bool(start)
        lines.add(line.strip())
    return lines, fence or (b"-->" if comment else b"")


pending = []
instructions = {target / name for name in names}
shared = (target / "AGENTS.md").resolve()
for name in names:
    path = target / name
    if not path.exists():
        continue
    if path.is_symlink() and path.resolve() in instructions:
        continue  # Tệp chỉ dẫn thực trong cùng bộ ba được xử lý ở lượt riêng.
    with path.open("rb") as file:
        info = os.fstat(file.fileno())
        data = file.read()
    lines, closing = active_lines(data)
    if rule in lines or (path.resolve() != shared and lines.intersection({b"@AGENTS.md", b"@./AGENTS.md"})):
        continue
    if path.is_symlink() or info.st_nlink > 1:
        sys.exit(f"không thể bổ sung điều phối qua tệp liên kết: {path}")
    if b"\0" in data:
        sys.exit(f"cần tệp chỉ dẫn dạng văn bản UTF-8: {path}")
    try:
        data.decode("utf-8-sig")
    except UnicodeDecodeError:
        sys.exit(f"cần tệp chỉ dẫn dạng văn bản UTF-8: {path}")
    newline = b"\r\n" if b"\r\n" in data else b"\n"
    addition = (newline + closing if closing else b"") + newline * 2 + rule + newline
    pending.append((path, addition, info))

for path, addition, info in pending:
    print(f"bổ sung luật điều phối: {path.name}")
    if not preview:
        with path.open("r+b") as file:
            if flock:
                flock(file, LOCK_EX)
            current = os.fstat(file.fileno())
            if (not os.path.samestat(info, current) or current.st_nlink != 1
                    or current.st_size != info.st_size or current.st_mtime_ns != info.st_mtime_ns):
                sys.exit(f"tệp vừa thay đổi, chạy lại installer: {path}")
            file.seek(0, os.SEEK_END)
            file.write(addition)
PYROUTE
for f in "${files[@]}"; do
  if [ -e "$dst/$f" ] || [ -L "$dst/$f" ]; then echo "đã có      : $f"; continue; fi
  echo "chép       : $f"
  [ "$plan" = "--plan" ] && continue
  if [[ "$f" == */* && ! -d "$dst/${f%/*}" ]]; then
    mkdir -p "$dst/${f%/*}"
  fi
  cp -p "$src/$f" "$dst/$f"
done
hook_args=()
if [ "$plan" = "--plan" ]; then hook_args+=(--plan-source "$src"); fi
if ! python3 "$src/$checker" "$dst" "${hook_args[@]}"; then
  echo "⚠ kiểm tra cấu hình hook chưa hoàn tất. Xem docs/cai-dat.md." >&2
fi
if [ -e "$dst/PROGRESS.md" ] || [ -L "$dst/PROGRESS.md" ]; then
  echo "giữ nguyên : PROGRESS.md"
else
  echo "tạo mới    : PROGRESS.md"
  if [ "$plan" != "--plan" ]; then
    printf '%s\n' '# Bàn giao' '' 'Mục tiêu và tiêu chí hoàn tất, kết quả kiểm gần nhất, bước tiếp theo và trở ngại.' > "$dst/PROGRESS.md"
  fi
fi
if [ -e "$dst/.baseline-installed" ] || [ -L "$dst/.baseline-installed" ]; then
  echo "giữ nguyên : .baseline-installed"
else
  echo "tạo mới    : .baseline-installed"
  [ "$plan" = "--plan" ] || echo "Đánh dấu dự án đã cài Base-AI-Coding." > "$dst/.baseline-installed"
fi
# git hook: chỉ cài khi dự án là repo git và chưa có hook riêng. Có core.hooksPath (cục bộ hoặc TOÀN CỤC) thì
# không đụng: thư mục đó có thể dùng chung cho mọi repo của người dùng.
if top="$(git -C "$dst" rev-parse --show-toplevel 2>/dev/null)" && [ "$top" = "$dst" ]; then
  if git -C "$dst" config --get core.hooksPath >/dev/null 2>&1; then
    echo "bỏ qua hook: core.hooksPath đã đặt. Tích hợp commit-msg và pre-push vào cơ chế hiện tại."
    git -C "$dst" config --show-origin --get core.hooksPath
    git -C "$dst" rev-parse --git-path hooks
  elif [ "$(git -C "$dst" rev-parse --git-dir)" != "$(git -C "$dst" rev-parse --git-common-dir)" ]; then
    echo "bỏ qua hook: linked worktree dùng chung thư mục hook."
  else
    hd="$(git -C "$dst" rev-parse --git-path hooks)"; case "$hd" in /*) ;; *) hd="$dst/$hd";; esac
    if [ -L "$hd" ]; then
      echo "bỏ qua hook: thư mục hook là liên kết. Xem docs/cai-dat.md để tích hợp."
    else
      for h in commit-msg pre-push; do
        if [ -e "$hd/$h" ] || [ -L "$hd/$h" ]; then
          echo "giữ hook   : $h (đã có). Đối chiếu và tích hợp Baseline nếu cần."
          continue
        fi
        if [ "$plan" = "--plan" ]; then echo "sẽ cài hook: $h"; continue; fi
        mkdir -p "$hd"
        cp -p "$src/git-hooks/$h" "$hd/$h"
        echo "đã cài hook: $h"
      done
    fi
  fi
fi
echo "Tiếp theo: điền project_checks trong scripts/gate.sh, kiểm hook và CI. Xem docs/cai-dat.md."
