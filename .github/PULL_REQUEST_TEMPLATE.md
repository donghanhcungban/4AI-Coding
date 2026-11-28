## Mô tả
<!-- Thay đổi gì, TẠI SAO. Link issue nếu có. Tiêu đề PR theo Conventional Commits (squash lấy tiêu đề PR). -->

## Mức rủi ro
- [ ] Thấp (≤ 150 dòng, một gói, có test)
- [ ] Trung bình (CI/phụ thuộc/nhiều gói/> 150 dòng)
- [ ] Cao (xác thực, phân quyền, thanh toán, mật mã, PII, migration, hook/workflow) → cần review độc lập ở đúng head

## Danh sách kiểm tra
- [ ] Cổng cục bộ xanh (test/lint) — dán lệnh + exit code
- [ ] PR ≤ ~400 dòng, một thay đổi logic
- [ ] Không bí mật; không nới cấu hình để làm cổng xanh (nếu chạm CI/hook: nêu lý do)
- [ ] Merge ghim head: `gh pr merge <N> --squash --match-head-commit <SHA>`
