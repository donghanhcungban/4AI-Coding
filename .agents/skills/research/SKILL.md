---
name: research
description: Nghiên cứu trước khi đề xuất — xác minh phiên bản, chuẩn, luật, trạng thái repo từ NGUỒN SỐNG và ghi ngày; chọn công nghệ với lý do và phương án thay thế. Dùng khi chọn thư viện/dịch vụ mới, khi người dùng hỏi "nên dùng gì", hoặc gõ /research.
argument-hint: "<chủ đề hoặc danh sách công nghệ cần xác minh>"
---

# /research — nghiên cứu trước, đề xuất sau

Không chọn theo trí nhớ. Không xác minh được → ghi **(chưa xác minh)**.

1. **Đặt câu hỏi đúng:** cần gì (năng lực), ràng buộc (giấy phép, chi phí, đội, hạ tầng, pháp lý), quy mô.
2. **Xác minh sống** (nhiều mục → giao `researcher`, ≤ 4 song song):
   - Phiên bản: `https://registry.npmjs.org/<pkg>/latest`, `https://pypi.org/pypi/<pkg>/json`, `https://endoflife.date/api/<product>.json`, trang release chính thức, `git ls-remote --tags`.
   - Trạng thái repo: archive? đổi tên? license đổi? telemetry mặc định? Đọc `install.sh`/hook trước khi khuyên cài.
   - Chuẩn/luật: trang chuẩn (owasp.org, w3.org, ietf.org), văn bản luật chính thức, số hiệu + ngày hiệu lực.
   - Giấy phép: OSI? SSPL/BSL/ELv2/AGPL → cảnh báo.
   - Bên thứ ba: ghi commit SHA đã đọc; "chính chủ" = ai viết (`git log`); số tự công bố ghi "tuyên bố → chưa tự đo"; shields.io là chữ tĩnh; `?ref=` = affiliate.
3. **So sánh theo tiêu chí có trọng số** (đúng › an toàn › ít hơn › kiểm được › nhanh): trưởng thành, bảo trì, giấy phép, chi phí vận hành, lock-in, lỗ hổng đã biết.
4. **Đề xuất:** mặc định + lý do + 1–2 thay thế + điều kiện đổi; quyết định lớn → `/adr`.

## Đầu ra
| Thành phần | Chọn | Phiên bản | Nguồn + ngày xác minh | Thay thế | Lý do/điều kiện |
|---|---|---|---|---|---|

Kèm mục **Chưa xác minh** và **Rủi ro giấy phép/trạng thái**.
