---
name: incident
description: Xử lý sự cố và phân tích nguyên nhân gốc — giảm thiệt hại trước (rollback, tắt feature flag), ghi dòng thời gian và mọi lệnh đã chạy, tìm nguyên nhân gốc bằng bằng chứng, viết post-mortem không đổ lỗi với hành động khắc phục có chủ và hạn. Dùng khi production lỗi/chậm/sập, cảnh báo SLO, dữ liệu sai, cần viết post-mortem/RCA, hoặc gõ /incident.
argument-hint: "<triệu chứng | cảnh báo | link sự cố>"
---

# /incident — cầm máu trước, hiểu sau, không đổ lỗi

Chạm dữ liệu thật, tiền thật, khoá/dịch vụ trả phí là việc **người quyết**: đề xuất lệnh, không tự chạy. Mẫu: `docs/templates/POST-MORTEM.md`, `RUNBOOK.md`.

## 1. Phân loại và mở bản ghi (≤ 5 phút)
1. Mức độ SEV theo định nghĩa của dự án; phạm vi: ai bị ảnh hưởng, từ lúc nào, còn tiếp diễn không.
2. Mở bản ghi: giờ phát hiện, triệu chứng, người điều phối. Mọi lệnh/thay đổi từ đây ghi kèm giờ.

## 2. Giảm thiệt hại trước khi tìm nguyên nhân
3. Có deploy/đổi cấu hình gần thời điểm bắt đầu → **rollback** hoặc tắt feature flag theo runbook là phương án đầu.
4. Không rollback được: giảm tải, chặn đường lỗi, chuyển chế độ chỉ đọc. Thao tác lên dữ liệu thật cần snapshot ngay trước.
5. Xác nhận đã cầm máu bằng **chính tín hiệu** đã báo động (metric/SLO/log), không bằng cảm giác.

## 3. Nguyên nhân gốc (sau khi ổn định)
6. Dòng thời gian từ dữ liệu: deploy, đổi cấu hình, đột biến metric, log lỗi đầu tiên.
7. Tái hiện ngoài production rồi khoanh vùng theo `/debug`.
8. Hỏi "vì sao lọt" cho từng lớp bảo vệ (test, review, cảnh báo, rollout). Nguyên nhân là **điều kiện hệ thống**, không phải một người.

## 4. Post-mortem và khắc phục
9. Viết theo `POST-MORTEM.md`, không đổ lỗi: tác động, dòng thời gian, nguyên nhân, điều đã tốt, điều may mắn.
10. Mỗi hành động khắc phục có chủ + hạn, ưu tiên **cổng máy** (test hồi quy, cảnh báo mới, guard, kiểm trong CI); ít nhất một hàng rào mới (P12).
11. Runbook thiếu bước → sửa trong cùng PR.

## Báo cáo
Mức độ · phát hiện → cầm máu → khôi phục (thời gian) · hành động giảm thiệt hại · nguyên nhân gốc + bằng chứng · danh sách khắc phục (chủ, hạn) · việc chờ người.
