---
name: debug
description: Gỡ lỗi có hệ thống — chưa có lệnh tái hiện ĐỎ thì chưa sửa; lập 3–5 giả thuyết bác bỏ được, khoanh vùng tới nguyên nhân gốc, sửa kèm test hồi quy; 3 lần sửa hỏng thì xem lại thiết kế. Dùng khi test/CI đỏ không rõ vì sao, bug người dùng báo, lỗi chập chờn, hồi quy sau một commit, hoặc gõ /debug.
argument-hint: "<mô tả lỗi | lệnh đang đỏ | link issue>"
---

# /debug — nguyên nhân gốc trước, bản sửa sau

Không vá cho xanh: không skip/disable test, không hạ ngưỡng, không nuốt lỗi.

## Pha 1 — Tái hiện (cổng: có lệnh ĐỎ)
1. Viết **một lệnh** cho ra lỗi trên máy (test mới, script nhỏ, `curl`, lệnh CI chép về). Chạy, ghi exit code và dòng lỗi.
2. Lỗi chập chờn: chạy ≥ 10 lần, ghi tỉ lệ; khoá nguồn bất định (thời gian, seed, thứ tự, mạng) trước khi đoán.
3. **Chưa có lệnh đỏ thì không sang pha 2.** Không tái hiện được → ghi điều đã thử, hỏi người.

## Pha 2 — Khoanh vùng
4. Đọc lỗi đầy đủ (stack, log liền trước) và diff gần nhất chạm vùng đó (`git log -p -- <file>`).
5. Lập **3–5 giả thuyết bác bỏ được**, mỗi cái kèm một phép thử rẻ cho kết quả khác nhau nếu giả thuyết sai.
6. Thử rẻ trước: hồi quy → `git bisect start <bad> <good> && git bisect run <lệnh đỏ>` (thoát 125 = bỏ qua commit); dữ liệu → thu nhỏ đầu vào tới ca nhỏ nhất còn đỏ; tích hợp → gọi thẳng từng tầng. Log tạm có tiền tố `DEBUG:`, xoá trước commit.
7. Dừng khi **một** giả thuyết giải thích hết triệu chứng (kể cả vì sao trước đây không lỗi).

## Pha 3 — Sửa
8. Lệnh đỏ pha 1 thành **test hồi quy** ở tầng thấp nhất bắt được lỗi; xem nó đỏ vì đúng lý do.
9. Sửa **nguyên nhân gốc**, không chặn triệu chứng (try/except nuốt lỗi, tăng timeout). Diff nhỏ nhất.
10. Chạy lại lệnh pha 1, test hồi quy, rồi cổng (`/gate`); `grep` mẫu lỗi tương tự chỗ khác.
11. **Ba lần sửa không xanh** → dừng vá: giả định kiến trúc sai; ghi ≥ 2 phương án cho người quyết hoặc giao `executor-deep`.

## Ghi lại
Commit `fix(<scope>): …` nêu nguyên nhân gốc một câu. Báo cáo: lệnh tái hiện · giả thuyết đã loại · nguyên nhân · test hồi quy · exit code trước/sau.
