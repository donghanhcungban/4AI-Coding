---
name: upgrade
description: Nâng nền phần mềm lên bản ỔN ĐỊNH mới nhất có bằng chứng — kiểm kê runtime, gói, action CI, base image; tra bản stable từ nguồn sống (không alpha/beta/rc); nâng theo nhóm nhỏ, đọc changelog cho major, sửa breaking change, cổng xanh, ghi đường lùi. Dùng khi có PR Dependabot/Renovate, runtime sắp hết hỗ trợ, quét lỗ hổng báo bản vá, hoặc gõ /upgrade.
argument-hint: "[all | <gói/runtime/action> | PR <N>]"
---

# /upgrade — bản ổn định mới nhất, từng nhóm nhỏ, có đường lùi

## 1. Kiểm kê
1. Liệt kê runtime (`.python-version`, `.nvmrc`, `go.mod`, `rust-toolchain`), gói (manifest + lockfile), action CI (`uses:`), base image (`FROM`). Ghi bản hiện tại.
2. Tra bản **ổn định mới nhất** từ registry/trang phát hành chính thức (PyPI, npm, endoflife.date, GitHub Releases không đánh dấu pre-release). Loại alpha/beta/rc/canary/nightly. Bản ra < 3 ngày thì chờ (cooldown).
3. Bảng: thành phần · hiện tại · ổn định mới nhất · loại (patch/minor/major) · nguồn + ngày.

## 2. Nâng theo nhóm nhỏ (mỗi nhóm một PR nháp)
4. Thứ tự: bản vá bảo mật → patch/minor gom theo hệ sinh thái → từng major một PR riêng → runtime sau cùng.
5. Đổi bản bằng công cụ của hệ sinh thái, **cập nhật lockfile và hash**; action/image ghim theo SHA/digest, comment ghi tag.
6. **Major:** đọc changelog/hướng dẫn migration từ bản hiện tại tới bản đích; liệt kê breaking change chạm repo (`grep` API bị bỏ/đổi); sửa code; thêm test cho hành vi đổi; link changelog vào PR.
7. Chạy `/gate`. Đỏ do breaking change → sửa; đỏ không giải thích được → `/debug`; không hạ ngưỡng, không ghim ngược lặng lẽ.

## 3. Quyết và merge
8. Mỗi major ghi: rủi ro · cách kiểm · **đường lùi** (revert PR; runtime: giữ bản cũ trong CI một vòng).
9. Runtime, engine CSDL, thư viện auth/mật mã: coi là rủi ro cao → review độc lập ở đúng head (xem `docs/git-merge.md`).
10. Chỉ có pre-release: không dùng, trừ khi ADR nêu lý do và ngày bỏ.

## Báo cáo
Bảng kiểm kê · nhóm đã nâng (PR) · breaking change đã xử lý · lệnh cổng + exit code · thành phần giữ lại + lý do · lần rà kế tiếp.
