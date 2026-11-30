#!/usr/bin/env python3
# baseline-file: base-ai-coding
"""Đối chiếu đăng ký hook Claude cấp repo mà không thực thi lệnh trong settings."""

import argparse
import json
import shlex
import sys
from pathlib import Path

HOOKS = (
    ("SessionStart", "", "session-start.sh", ("bash",)),
    ("PreToolUse", "Bash", "pre-bash-guard.py", ("python3", "-I", "-B")),
    ("PreToolUse", "Edit|Write|MultiEdit|NotebookEdit", "pre-edit-guard.py", ("python3", "-I", "-B")),
    ("PreToolUse", "mcp__.*[Mm]erge.*", "pre-mcp-guard.py", ("python3", "-I", "-B")),
    ("PreCompact", "", "pre-compact.sh", ("bash",)),
    ("PostCompact", "", "post-compact.sh", ("bash",)),
    ("SubagentStop", "", "subagent-stop.py", ("python3", "-I", "-B")),
)


def registered(groups, matcher, script, launcher):
    if not isinstance(groups, list):
        return False
    expected = set(matcher.split("|")) if matcher else {"*"}
    path = f".claude/hooks/{script}"
    roots = ("${CLAUDE_PROJECT_DIR}", "$CLAUDE_PROJECT_DIR")
    paths = tuple(spelling for root in roots for spelling in
                  (f'"{root}/{path}"', f'"{root}"/{path}', f'"{root}""/{path}"'))
    for group in groups:
        if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
            continue
        actual = group.get("matcher", "")
        if actual == "":
            actual = "*"
        if not isinstance(actual, str) or set(actual.split("|")) != expected:
            continue
        for hook in group["hooks"]:
            if not isinstance(hook, dict) or hook.get("type") != "command":
                continue
            command = hook.get("command")
            if not isinstance(command, str) or "\n" in command or "\r" in command:
                continue
            try:
                tokens = shlex.split(command, posix=False)
                words = shlex.split(command)
            except ValueError:
                continue
            # Biến thư mục cần được mở rộng trong nháy kép để hỗ trợ đường dẫn có khoảng trắng.
            raw_path = "".join(tokens[len(launcher):])
            if raw_path in paths and len(words) == len(launcher) + 1 and tuple(words[:-1]) == launcher:
                return True
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--plan-source", type=Path)
    args = parser.parse_args()
    settings = args.root / ".claude/settings.json"
    if args.plan_source and not settings.exists() and not settings.is_symlink():
        settings = args.plan_source / ".claude/settings.json"
    try:
        config = json.loads(settings.read_text(encoding="utf-8"))
    except FileNotFoundError:
        config = {}
    except (OSError, ValueError):
        print("✗ Không đọc được JSON hợp lệ tại .claude/settings.json", file=sys.stderr)
        return 1
    if not isinstance(config, dict):
        print("✗ .claude/settings.json phải là một đối tượng JSON", file=sys.stderr)
        return 1

    hooks = config.get("hooks")
    hooks = hooks if isinstance(hooks, dict) else {}
    issues = []
    for event, matcher, script, launcher in HOOKS:
        relative = Path(".claude/hooks") / script
        target = args.root / relative
        label = f"{event} [{matcher or '*'}] {relative.as_posix()}"
        if not registered(hooks.get(event), matcher, script, launcher):
            issues.append(f"{label}: cần đối chiếu đăng ký trong .claude/settings.json")
        if not target.is_file():
            if args.plan_source and not target.exists() and not target.is_symlink() and (args.plan_source / relative).is_file():
                print(f"  sẽ chép: {relative.as_posix()}")
            else:
                issues.append(f"{label}: thiếu script")
    for issue in issues:
        print(f"{'✗' if args.strict else '⚠'} {issue}. Xem docs/cai-dat.md.", file=sys.stderr)
    if not issues:
        print(f"✓ Cấu hình đủ {len(HOOKS)} đăng ký hook Claude Code")
    return int(args.strict and bool(issues))


if __name__ == "__main__":
    sys.exit(main())
