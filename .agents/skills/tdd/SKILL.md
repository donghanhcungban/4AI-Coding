---
name: tdd
description: Phát triển hướng test theo lát dọc — viết một test hành vi, XEM nó đỏ vì đúng lý do, viết code tối thiểu cho xanh, refactor khi xanh; lặp từng hành vi. Dùng khi làm logic nghiệp vụ, parser, tính tiền/quyền, API mới, sửa bug tái hiện được bằng test, hoặc gõ /tdd.
argument-hint: "<task | hành vi cần làm>"
---

# /tdd — đỏ thật, xanh tối thiểu, refactor khi xanh

Lệnh test thật lấy ở `AGENTS.md` §7; không suy diễn.

## Vòng cho mỗi hành vi (một lát dọc nhỏ nhất còn có giá trị)
1. **Chọn hành vi kế tiếp** (Given/When/Then), ghi một dòng.
2. **Đỏ:** viết một test gọi code như người dùng nó gọi (API công khai) và kiểm kết quả họ thấy. Chạy, **đọc thông báo đỏ**: phải đỏ vì thiếu hành vi, không vì lỗi cú pháp/import/fixture. Xanh ngay = test sai hoặc hành vi đã có.
3. **Xanh:** viết code ít nhất để test xanh; không thêm nhánh/tuỳ chọn chưa có test đòi.
4. **Refactor** khi mọi test xanh: bỏ trùng lặp, đặt tên, tách hàm; chạy lại sau mỗi bước; không đổi hành vi.
5. Ca biên mỗi ca một vòng: rỗng, một phần tử, null vs 0, off-by-one, tiền không dùng float, chia 0, múi giờ (UTC).

## Luật
- Test phải **fail được**: xoá thân hàm mà test vẫn xanh = test vô dụng. Vùng tiền/quyền/parser: chạy mutation testing.
- Code viết trước khi có test đỏ: bỏ đi, làm lại vòng.
- Test tất định: đồng hồ giả, seed cố định, không mạng thật.
- Mock chỉ ở ranh giới hệ thống (mạng, thời gian, dịch vụ ngoài).
- Không nới coverage / skip test để xanh.

## Kết thúc
Báo cáo: hành vi đã phủ · lệnh test + exit code · ca biên đã thêm · phần cố ý chưa phủ + lý do.
