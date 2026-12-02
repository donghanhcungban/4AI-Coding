# PROGRESS.md — Base-AI-Coding

> Nhánh làm việc: `chore/minimal-baseline` · Mốc nguồn: `5b58d4b`

## Đang làm
- Tinh gọn Baseline: bỏ agent/skill đóng gói, công cụ chia tài nguyên và tài liệu mở rộng. Installer cài trực tiếp cấu hình hook Codex.

## Tiếp theo
- Các thay đổi đã qua cổng cục bộ. Theo dõi nợ mở trong `DEBT.md`.

## Quyết định
- Giữ guard Claude/Codex, cổng CI, ruleset, luật nợ review, quy trình merge ghim head và checkpoint UACM-lite.

## Bàn giao phiên
- `bash scripts/gate.sh`: exit 0, 129 test. `bash scripts/gate.sh coverage`: exit 0, 100% dòng và nhánh Python. `python3 .github/coverage/bash_report.py`: exit 0, 181/181 dòng. Cài mới và đăng ký guard Codex được kiểm bằng bộ test.
