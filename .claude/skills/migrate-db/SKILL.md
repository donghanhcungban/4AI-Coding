---
name: migrate-db
description: Thay đổi schema/dữ liệu cơ sở dữ liệu an toàn khi đang phục vụ — expand/contract thay cho sửa tại chỗ, DDL có lock_timeout, index CONCURRENTLY, ràng buộc NOT VALID rồi VALIDATE, backfill theo lô lũy đẳng, đường lùi đã thử, backup trước khi chạm dữ liệu thật. Dùng khi thêm/đổi/xoá bảng, cột, index, ràng buộc, viết migration, hoặc gõ /migrate-db.
argument-hint: "<thay đổi schema/dữ liệu cần làm>"
---

# /migrate-db — không khoá bảng, không mất dữ liệu, luôn lùi được

Migration đã áp lên môi trường chung **không sửa**; muốn đổi → tạo migration mới. (Hook `pre-edit-guard` chỉ hỏi lại khi sửa file migration đã có nếu bật `BASELINE_EDIT_GUARD_ASK=1`; mặc định tắt — đây là kỷ luật của bạn.)

## 1. Thiết kế
1. Ghi thay đổi đích và **mọi chỗ đọc/ghi** cột/bảng đó (`grep` code, job, báo cáo, view).
2. Chia **expand/contract**: (a) thêm cấu trúc mới, tương thích code cũ → (b) code ghi cả hai/đọc mới → (c) backfill → (d) chuyển đọc hoàn toàn → (e) xoá cũ ở bản phát hành **sau**. Mỗi bước một migration, deploy được độc lập.
3. Ước lượng kích thước bảng; bảng lớn → mọi bước phải không khoá lâu.

## 2. Viết migration
4. File có phiên bản, áp bằng công cụ của dự án, lũy đẳng (`IF NOT EXISTS`, kiểm trước khi chèn).
5. DDL trên bảng đang phục vụ: `SET lock_timeout` ngắn + `statement_timeout`; `CREATE INDEX CONCURRENTLY` ngoài transaction; FK/CHECK `NOT VALID` rồi `VALIDATE CONSTRAINT` ở bước sau.
6. Backfill theo lô có giới hạn + nghỉ, lũy đẳng, tiếp tục được khi đứt; không gom vào migration DDL.
7. Ghi **đường lùi**: migration down đã chạy thử, hoặc lùi bằng bước tiến kèm lý do.
8. Migration chạy tách khỏi khởi động app.

## 3. Kiểm
9. Chạy toàn bộ migration trên CSDL sạch → chạy lần hai (lũy đẳng) → down rồi up. Test của code ở cả trạng thái trước và sau từng bước.
10. Dữ liệu mẫu cỡ thật: đo thời gian và khoá (`pg_locks`/`EXPLAIN`) trên bản sao; vượt ngưỡng → chia nhỏ hơn.
11. Trước khi chạm dữ liệu production: backup/snapshot mới hoặc PITR đã kiểm. Áp lên dữ liệu người dùng thật là việc **người quyết**: đưa kế hoạch, không tự chạy.

## Báo cáo
Các bước expand/contract + PR · lệnh kiểm + exit code (up, up lần 2, down→up) · thời gian/khoá đo được · đường lùi · việc chờ người.
