# Bàn giao

- Tối ưu GitHub Actions từ `dd5e827`. Lượt PR #37 chạy `quality` 24 giây, Gitleaks 4 giây và CodeQL 52 giây.
- Hủy lượt kiểm toàn snapshot khi có lượt mới hơn. Gitleaks quét commit mới theo PR/push, có quét toàn bộ định kỳ hoặc theo yêu cầu. Installer mang cấu hình mới sang dự án đích.
- API cập nhật cách merge trả HTTP 403 với token tích hợp hiện tại. Ruleset GitHub vẫn thực thi squash và ba check bắt buộc.
- Xem [cách áp dụng cấu hình GitHub](docs/cai-dat.md#github-actions-và-ruleset).
