# Bàn giao

- Đã đo `AGENTS.md` bằng `o200k_base` qua ba bản Git, lần lượt 1.017, 277 và 251 token.
- Đã lưu [bốn phiên kiểm tra cache cục bộ](benchmarks/prompt-cache.json) cùng [mã tái lập](benchmarks/prompt-cache.py). Mỗi phiên có 24 lượt và thay lịch sử bằng bản tóm tắt ở lượt 13.
- [Hướng dẫn đo trên dự án đích](docs/phien-dai.md) dùng `scripts/token_usage.py`. Phép thử Codex CLI ở môi trường này trả HTTP 401 trước khi có usage. Chưa có mẫu thực tế từ Codex hoặc Claude Code.
