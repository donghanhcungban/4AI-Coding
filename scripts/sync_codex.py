#!/usr/bin/env python3
# baseline-file: base-ai-coding
"""Sinh bản Codex từ nguồn Claude — nguồn duy nhất là `.claude/`, không sửa tay bản sinh (lấy từ X-Templates, ADR-0082).

  .claude/skills/<tên>/SKILL.md → .agents/skills/<tên>/SKILL.md   (chép nguyên byte; Codex đọc skill ở `.agents/skills`)
  .claude/agents/<tên>.md       → .codex/agents/<tên>.toml        (name, description, model_reasoning_effort, developer_instructions)
  (cố định)                     → .codex/hooks.json               (PreToolUse → .claude/hooks/codex-adapter.py → các guard)

Không ghi `model`: tên model Claude (haiku/sonnet/opus) không dùng được ở Codex; Codex dùng model của phiên.
Dùng: python3 scripts/sync_codex.py [root] [--check]   --check: chỉ so, lệch/thiếu → exit 1. Frontmatter lạ → exit 2.
Chỉ thư viện chuẩn.
"""
import argparse
import json
import re
import sys
from pathlib import Path

EFFORTS = ("low", "medium", "high", "xhigh")  # model_reasoning_effort Codex nhận; `max` của Claude không ánh xạ
FM_LINE = re.compile(r"([A-Za-z_][\w-]*):(?: (.*))?")
# Codex không có CLAUDE_PROJECT_DIR; docs Codex khuyên lấy gốc bằng git. Hook dự án chỉ chạy sau khi tin cậy bằng /hooks.
# Thiếu git/python3/adapter → exit 0 không in gì (fail-open, như phía Claude); không để exit 2 (Codex coi là chặn mọi lệnh).
HOOKS_JSON = {"hooks": {"PreToolUse": [{
    "matcher": "^(Bash|apply_patch|mcp__.*[Mm]erge.*)$",
    "hooks": [{"type": "command", "timeout": 30, "statusMessage": "Baseline guard",
               "command": 'f="$(git rev-parse --show-toplevel 2>/dev/null)/.claude/hooks/codex-adapter.py"; '
                          '[ -f "$f" ] && python3 -I -B "$f"; exit 0'}]}]}}
ESC = {"\\": "\\\\", '"': '\\"', "\b": "\\b", "\t": "\\t", "\n": "\\n", "\f": "\\f", "\r": "\\r"}


def toml_char(c):
    if c in ESC:
        return ESC[c]
    return f"\\u{ord(c):04X}" if ord(c) < 0x20 or ord(c) == 0x7F else c


def toml_string(s):
    return '"' + "".join(map(toml_char, s)) + '"'


def toml_multiline(s):
    # Thoát mọi `"` nên nội dung không bao giờ tạo dấu đóng `"""`; giữ xuống dòng và tab cho dễ đọc.
    return '"""\n' + "".join(c if c in "\n\t" else toml_char(c) for c in s) + '"""'


def frontmatter(text, source):
    """Tập con YAML phẳng `khoá: giá trị` (giá trị trơn hoặc trong cặp nháy). Ngoài tập này → ValueError (fail-closed)."""
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.DOTALL)
    if not m:
        raise ValueError(f"{source}: thiếu frontmatter")
    meta = {}
    for line in m.group(1).split("\n"):
        fm = FM_LINE.fullmatch(line)
        if not fm:
            raise ValueError(f"{source}: frontmatter không phẳng: {line!r}")
        value = (fm.group(2) or "").strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[fm.group(1)] = value
    for key in ("name", "description"):
        if not meta.get(key):
            raise ValueError(f"{source}: thiếu {key}")
    return meta, m.group(2).lstrip("\n")


def agent_toml(text, source):
    meta, body = frontmatter(text, source)
    out = [f"# Sinh từ {source} bởi scripts/sync_codex.py — sửa tệp nguồn rồi chạy lại, không sửa tay.",
           f"name = {toml_string(meta['name'])}", f"description = {toml_string(meta['description'])}"]
    if meta.get("effort") in EFFORTS:
        out.append(f"model_reasoning_effort = {toml_string(meta['effort'])}")
    out.append(f"developer_instructions = {toml_multiline(body)}")
    return ("\n".join(out) + "\n").encode("utf-8")


def plan(root):
    jobs = {}
    for src in sorted(root.glob(".claude/skills/*/SKILL.md")):
        jobs[f".agents/skills/{src.parent.name}/SKILL.md"] = src.read_bytes()
    for src in sorted(root.glob(".claude/agents/*.md")):
        rel = src.relative_to(root).as_posix()
        jobs[f".codex/agents/{src.stem}.toml"] = agent_toml(src.read_text(encoding="utf-8"), rel)
    jobs[".codex/hooks.json"] = (json.dumps(HOOKS_JSON, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    return jobs


def main(argv=None):
    ap = argparse.ArgumentParser(description="Sinh .agents/skills và .codex/agents từ .claude/")
    ap.add_argument("root", nargs="?", default=".", type=Path)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    try:
        jobs = plan(args.root)
    except (ValueError, UnicodeDecodeError) as exc:
        print(f"✗ sync_codex: {exc}", file=sys.stderr)
        return 2
    stale = [rel for rel, data in jobs.items()
             if not (args.root / rel).is_file() or (args.root / rel).read_bytes() != data]
    if args.check:
        for rel in stale:
            print(f"✗ bản Codex lệch nguồn .claude/: {rel} — chạy python3 scripts/sync_codex.py", file=sys.stderr)
        if not stale:
            print(f"✓ bản Codex khớp nguồn ({len(jobs)} tệp)")
        return int(bool(stale))
    for rel in stale:
        dst = args.root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(jobs[rel])
    print(f"✓ sync_codex: ghi {len(stale)}/{len(jobs)} tệp")
    return 0


if __name__ == "__main__":
    sys.exit(main())
