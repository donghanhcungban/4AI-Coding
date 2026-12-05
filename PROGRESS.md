# Bàn giao

- Tinh gọn bộ nền từ `37a54e0`. Hướng dẫn chung, guard Claude/Codex, Git hooks và các check bắt buộc của GitHub vẫn là phần cốt lõi.
- Bàn giao phiên qua ghi chú ngắn. CI chạy một lần cổng kiểm dùng chung. Installer yêu cầu điền lệnh kiểm dự án trước khi cổng xanh.
- `CI=1 bash scripts/gate.sh` với Ruff 0.17.6 đã qua 75 test, mã thoát 0.
- Việc tiếp theo: duyệt PR theo [quy trình merge](docs/git-merge.md).
