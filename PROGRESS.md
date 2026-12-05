# Bàn giao

- Đã đo `AGENTS.md` bằng `o200k_base` ở ba bản Git trước khi cập nhật quy tắc kế hoạch, lần lượt 1.017, 277 và 251 token.
- Đã lưu [bốn phiên kiểm tra cache cục bộ](benchmarks/prompt-cache.json) cùng [mã tái lập](benchmarks/prompt-cache.py). Mỗi phiên có 24 lượt và thay lịch sử bằng bản tóm tắt ở lượt 13.
- [Hướng dẫn đo trên dự án đích](docs/phien-dai.md) dùng `scripts/token_usage.py`. Phép thử Codex CLI ở môi trường này trả HTTP 401 trước khi có usage. Chưa có mẫu thực tế từ Codex hoặc Claude Code.
- Việc còn chờ quyền GitHub Administration của tích hợp: áp dụng mẫu ruleset lên repo và đồng bộ tùy chọn squash. Yêu cầu bật Dependabot Alerts cũng trả HTTP 403. Khi quyền phù hợp đã có, đọc lại cấu hình hiện hành, áp dụng phần còn thiếu rồi xác minh qua API.
