---
name: adr
description: Tạo bản ghi quyết định kiến trúc (ADR) mới, đánh số tăng dần, không sửa ADR cũ (đổi ý → ADR mới + đổi trạng thái ADR cũ). Dùng khi chốt quyết định kiến trúc/công nghệ lớn hoặc gõ /adr.
argument-hint: "<tiêu đề quyết định>"
---

# /adr — một quyết định, một bản ghi

1. File: `docs/adr/NNNN-<slug>.md` (4 chữ số, tăng dần; `ls docs/adr` để lấy số kế). Mẫu: `docs/adr/0000-mau.md`.
2. Viết đủ: **Bối cảnh** (vấn đề + ràng buộc + bằng chứng, có ngày) · **Yếu tố quyết định** (3–5 điều đo được) · **Phương án đã xét** (≥ 2, luôn có "giữ nguyên hiện trạng") · **Quyết định** (một câu) · **Hệ quả** (tốt/xấu/nợ) · **Xác nhận** (test/hook/luật bảo vệ quyết định; chưa có thì ghi "chưa có hàng rào — nợ") · **Điều kiện đọc lại** · **Status** (Proposed/Accepted/Superseded by NNNN/Deprecated).
3. Quyết định dính phiên bản/chuẩn/luật → `/research` trước, ghi nguồn + ngày; không xác minh được → "(chưa xác minh)". Quyết định hiệu năng/chi phí → có số đo hoặc PoC.
4. **Không sửa nội dung ADR đã Accepted.** Đổi ý → ADR mới; ADR cũ chỉ đổi `Status: Superseded by NNNN`.
5. Link ADR từ PR và mục **Quyết định** của `PROGRESS.md`. Commit `docs(adr): NNNN <tiêu đề>`.
