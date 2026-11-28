#!/usr/bin/env bash
# baseline-file: base-ai-coding
# PreCompact: stdout (exit 0) là chỉ dẫn cho bản tóm tắt nén — bảo toàn đúng những thứ cần để làm tiếp.
# LUÔN exit 0 và không in quyết định chặn (exit 2 / "decision":"block" sẽ chặn nén, phiên kẹt vì context đầy).
root="${CLAUDE_PROJECT_DIR:-.}"
cat <<'MSG'
Chỉ dẫn tóm tắt: giữ nguyên văn (1) task đang làm và chỗ dừng (file:dòng), (2) lệnh kiểm cuối cùng + exit code,
(3) lỗi đang xử lý và giả thuyết đã loại, (4) danh sách file chưa commit, (5) các quyết định đã chốt và giả định đang dùng,
(6) PR/nhánh đang mở và SHA head đã kiểm. Trạng thái bền nằm ở PROGRESS.md — ghi vào đó trước khi làm tiếp nếu chưa cập nhật.
MSG
if git -C "$root" rev-parse --git-dir >/dev/null 2>&1; then
  echo "Nhánh: $(git -C "$root" rev-parse --abbrev-ref HEAD 2>/dev/null) · SHA: $(git -C "$root" rev-parse --short HEAD 2>/dev/null)"
  git -C "$root" status --porcelain 2>/dev/null | head -20 | sed 's/^/chưa commit: /'
fi
exit 0
