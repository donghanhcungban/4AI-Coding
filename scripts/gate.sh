#!/usr/bin/env bash
# Cổng chất lượng — MỘT nguồn cho cả cục bộ và CI (.github/workflows/ci.yml gọi đúng lệnh này).
# Dùng: bash scripts/gate.sh [shell|config|lint|test|all]   (mặc định all). Exit ≠ 0 nếu có phần đỏ.
# Dự án cài Baseline: thêm lệnh test/lint của dự án vào hàm project_checks bên dưới.
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0
step() { echo "── $*"; }
bad() { echo "✗ $*" >&2; fail=1; }

# Chỉ file của Baseline: script riêng của dự án đích (scripts/*.py, *.sh khác) kiểm trong project_checks.
BASELINE_SH=(.claude/hooks/*.sh scripts/gate.sh scripts/install.sh git-hooks/*)
BASELINE_PY=(.claude/hooks/*.py scripts/jobs.py)

shell_checks() {
  step "shell: bash -n cho hook, script, git hook của Baseline"
  for f in "${BASELINE_SH[@]}"; do
    [ -f "$f" ] || continue
    bash -n "$f" || bad "cú pháp bash: $f"
  done
  for f in "${BASELINE_SH[@]}" "${BASELINE_PY[@]}"; do
    [ -f "$f" ] && [ ! -x "$f" ] && bad "thiếu quyền chạy (chmod +x): $f"
  done
}

config_checks() {
  step "config: JSON hợp lệ, giới hạn kích thước, frontmatter agent/skill"
  for f in .claude/settings.json .github/rulesets/*.json; do
    [ -f "$f" ] || continue
    python3 -c "import json,sys; json.load(open(sys.argv[1], encoding='utf-8'))" "$f" || bad "JSON lỗi: $f"
  done
  [ "$(wc -l < AGENTS.md)" -le 200 ] || bad "AGENTS.md > 200 dòng"
  [ "$(wc -c < PROGRESS.md)" -le 8192 ] || bad "PROGRESS.md > 8 KB"
  python3 - <<'PY' || fail=1
import glob, re, sys
bad = 0
for f in sorted(glob.glob(".claude/agents/*.md") + glob.glob(".claude/skills/*/SKILL.md")):
    m = re.match(r"---\n(.*?)\n---\n", open(f, encoding="utf-8").read(), re.DOTALL)
    if not m or not re.search(r"^name:", m.group(1), re.M) or not re.search(r"^description:", m.group(1), re.M):
        print(f"✗ {f}: thiếu name/description", file=sys.stderr); bad = 1
    elif "/agents/" in f and not re.search(r"^maxTurns:", m.group(1), re.M):
        print(f"✗ {f}: agent thiếu maxTurns", file=sys.stderr); bad = 1
sys.exit(bad)
PY
  step "config: tệp được nhắc trong AGENTS.md/CLAUDE.md phải tồn tại"
  # Bỏ chỗ giữ chỗ (<…>) và hậu tố :dòng.
  for ref in $(grep -ohE '`(docs|scripts|\.claude|\.github)/[^`*< ]+`' AGENTS.md CLAUDE.md | tr -d '`' | sed -E 's/:[0-9]+$//' | sort -u); do
    [ -e "$ref" ] || bad "tham chiếu chết: $ref"
  done
}

test_checks() {
  step "test: unittest (guard, edit-guard, jobs.py)"
  if [ -d tests ]; then python3 -m unittest discover -s tests || bad "unittest đỏ"; else echo "(không có tests/)"; fi
}

lint_checks() {
  step "lint: ruff (luật mặc định) cho Python của Baseline"
  # Chỉ file của Baseline; Python của dự án đích lint trong project_checks theo cấu hình riêng.
  local targets=() t
  for t in "${BASELINE_PY[@]}" tests/test_guard.py tests/test_edit_guard.py tests/test_commit_msg.py tests/test_install.py; do
    [ -f "$t" ] && targets+=("$t")
  done
  [ ${#targets[@]} -gt 0 ] || { echo "(không có file Python của Baseline)"; return; }
  if command -v ruff >/dev/null 2>&1; then
    ruff check --output-format concise "${targets[@]}" || bad "ruff đỏ"
  elif [ -n "${CI:-}" ]; then
    bad "CI thiếu ruff (job lint phải cài ruff theo RUFF_VERSION trong .github/workflows/ci.yml)"
  else
    echo "⚠ bỏ qua lint cục bộ: chưa cài ruff (cài đúng RUFF_VERSION trong .github/workflows/ci.yml) — CI vẫn chạy"
  fi
}

project_checks() {
  :  # Dự án thật: thêm lệnh test/lint ở đây, ví dụ `npm test` hoặc `pytest -q`.
}

case "${1:-all}" in
  shell) shell_checks ;;
  config) config_checks ;;
  lint) lint_checks ;;
  test) test_checks; project_checks ;;
  all) shell_checks; config_checks; lint_checks; test_checks; project_checks ;;
  *) echo "dùng: gate.sh [shell|config|lint|test|all]" >&2; exit 2 ;;
esac
[ "$fail" = 0 ] && echo "✓ gate xanh" || echo "✗ gate đỏ" >&2
exit "$fail"
