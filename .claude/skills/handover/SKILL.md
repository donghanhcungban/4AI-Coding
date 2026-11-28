---
name: handover
description: Bàn giao phiên khi gần hết ngân sách hoặc kết thúc ngày — cập nhật PROGRESS.md (≤ 8 KB, 4 mục), commit + push để phiên sau chỉ cần nhắn "tiếp tục". Dùng khi người dùng nói "bàn giao", "dừng ở đây" hoặc gõ /handover.
---

# /handover

1. Hoàn tất việc dở ở **điểm an toàn gần nhất** (test xanh hoặc WIP ghi rõ); không để file nửa chừng phá build.
2. Cập nhật `PROGRESS.md`, **≤ 8 KB**, đúng 4 mục:
   - **Đang làm:** task hiện tại, tới đâu, file nào.
   - **Tiếp theo:** 1–5 bước cụ thể (lệnh / file / tiêu chí xong).
   - **Quyết định:** quyết định mới + giả định đang dùng.
   - **Bàn giao phiên:** ngày, SHA commit cuối **đã có trên nhánh chính** (squash-merge xoá SHA nhánh PR), nhánh, trạng thái CI, điều cần người quyết.
3. Lịch sử dài → `CHANGELOG.md`/git log, không giữ trong PROGRESS. Không ghi secret.
4. Commit `chore(progress): bàn giao <ngày>` → push nhánh làm việc. **Không mở PR riêng chỉ cho commit này**: gộp vào PR của việc đang/sắp làm (`AGENTS.md` §6); nhánh đã merge hết thì để commit nằm trên nhánh, phiên sau gộp vào PR của việc mới.
5. Trả lời ≤ 10 dòng: đã xong gì, dở ở đâu, câu hỏi cần người quyết.
