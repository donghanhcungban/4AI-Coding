---
name: gate
description: Chạy cổng chất lượng cục bộ trước khi commit/đẩy/mở PR và báo bằng chứng (lệnh + exit code). Dùng trước khi nói "xong", trước khi mở PR, hoặc gõ /gate.
---

# /gate — bằng chứng trước khi nói "xong"

1. Lấy lệnh từ `AGENTS.md` §7 (test, lint, cổng trước khi đẩy). Chưa điền → hỏi người, không đoán.
2. Chạy **từng lệnh một**, đọc output thật. Output > 40 dòng: ghi file, `grep`/`tail`; không đổ vào context.
3. Đỏ → sửa nguyên nhân gốc (xem `/debug`); **không** skip test, hạ ngưỡng, `--no-verify`. Cùng lỗi 3 lần → dừng, báo người.
4. Chạy đủ bộ kiểm của CI cục bộ khi có (`python3 -m unittest discover -s tests`, lint, kiểm định dạng).
5. Báo cáo ≤ 8 dòng: lệnh · exit code · số test · việc còn đỏ. Chỉ nói "xanh" khi mọi lệnh exit 0.
