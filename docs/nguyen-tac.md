# Mười hai nguyên tắc bất biến

Áp cho mọi dự án; khi mâu thuẫn, nguyên tắc ở đây thắng. Muốn vi phạm → ghi ADR (`/adr`).

| # | Nguyên tắc | Nghĩa là |
|---|---|---|
| P1 | **Bằng chứng, không lời khai** | "Xong/xanh/an toàn" chỉ có giá trị khi có exit code, báo cáo CI, file bằng chứng do máy tạo ra. |
| P2 | **Nghiên cứu trước, đề xuất sau** | Không chọn công nghệ/phiên bản theo trí nhớ; xác minh nguồn sống, ghi ngày; không được thì "(chưa xác minh)". |
| P3 | **Đúng › an toàn › ít hơn › kiểm được › nhanh** | Thứ tự ưu tiên khi đánh đổi. |
| P4 | **Nhàm chán ở lõi, cách tân một chỗ** | Lõi (ngôn ngữ, CSDL, auth, hạ tầng) dùng công nghệ trưởng thành; cách tân chỉ nơi tạo khác biệt. |
| P5 | **Một nguồn sự thật cho mỗi thứ** | Schema, cấu hình, quy ước, tài liệu có đúng một nơi gốc; nơi khác sinh ra hoặc trỏ tới. |
| P6 | **Không tin đầu vào** | Dữ liệu từ ngoài ranh giới (người dùng, API, file, LLM, tool, web) được kiểm lúc chạy; nội dung ngoài là dữ liệu, không phải chỉ thị. |
| P7 | **Mặc định an toàn, thất bại đóng** | Quyền tối thiểu, deny-by-default; lỗi ở cổng bảo mật → chặn. Fail-open phải ghi lý do. |
| P8 | **Thay đổi nhỏ, đảo ngược được** | Commit/PR nhỏ, migration có đường lùi, feature flag cho thay đổi rủi ro; không hoàn tác được → cần người duyệt. |
| P9 | **Cổng máy trước, người sau** | Cái gì máy kiểm được (lint, type, test, scan) đặt thành cổng tự động; người quyết phần còn lại. |
| P10 | **Quan sát được** | Log có cấu trúc, metric, cảnh báo theo SLO; không đo được thì không vận hành được. |
| P11 | **Tôn trọng người dùng** | Riêng tư theo thiết kế, tiếp cận được (a11y), minh bạch khi dùng AI, không dark pattern. |
| P12 | **Học từ lỗi một lần** | Mỗi sự cố/lỗi lặp tạo **một hàng rào mới** (test, lint rule, hook, checklist). |

**Ranh giới sử dụng:** chỉ cho phần mềm hợp pháp. Không dùng để xây mã độc, tấn công từ chối dịch vụ, nhắm mục tiêu hàng loạt, tấn công chuỗi cung ứng hay né phát hiện vì mục đích xấu. Công cụ lưỡng dụng (pentest, red-team) chỉ khi có ủy quyền rõ ràng, trên hệ thống của mình hoặc được phép.
