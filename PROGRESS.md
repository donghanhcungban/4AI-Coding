# Bàn giao

- Luật phiên dài dùng chung qua `AGENTS.md`. Hướng dẫn `/goal`, nén ngữ cảnh và đo cache nằm trong [tài liệu cho dự án đích](docs/phien-dai.md).
- Riêng `AGENTS.md` giảm từ 277 token ở `e5fefa3` xuống 251 khi đếm bằng `o200k_base`.
- Đã kiểm luồng cài và ca kiểm tự động. Phép đo thử bằng Codex CLI dừng ở HTTP 401 trước khi nhận số liệu token. Cần phiên CLI đã xác thực để đo tỷ lệ đọc cache thực tế.
