# Tối ưu token và context

Context là tài nguyên hữu hạn, **chất lượng giảm trước khi đầy**. Nguyên tắc cơ bản:

1. **Trạng thái sống trên đĩa, không trong context.** `PROGRESS.md` (≤ 8 KB, 4 mục: Đang làm · Tiếp theo · Quyết định · Bàn giao). Hook SessionStart nạp lại sau khi nén (compaction) hay mở phiên mới.
2. **Think-in-code.** Không `cat` file > 300 dòng hay đổ output > 40 dòng. Viết `grep`/`jq`/script lọc, đọc 20–40 dòng kết quả. Log CI → ghi file, grep.
3. **`AGENTS.md` ≤ 200 dòng.** Nó tốn token mỗi lượt; chi tiết để ở `docs/` và link tới, đọc khi cần.
4. **Lập kế hoạch một lần.** Ghi PLAN ra file, mỗi vòng chỉ đọc task kế tiếp; đổi task phải ghi lý do.
5. **Giao việc đọc dài cho subagent** (`explore` haiku). Chỉ nhận lại bản tóm tắt ≤ 25 dòng; transcript subagent ở ngoài context chính.
6. **Cache prompt.** Phần ổn định (system, luật, tool schema) đứng trước; phần biến đổi chỉ append. **Đổi model/effort giữa phiên làm mất cache** — đặt `model`/`effort` ở frontmatter agent. Đo bằng `cache_read_input_tokens`, không bằng cảm giác.
7. **Effort theo loại việc**: thấp cho cơ học (đổi tên, format), cao cho thiết kế/debug khó.
8. **Chọn model theo độ khó**: haiku (tra cứu chỉ đọc) → sonnet (code theo spec) → opus (kiến trúc, rà code). Không giao haiku viết logic/rà code/bảo mật.

## Cài đặt Claude Code liên quan
| Cài đặt | Tác dụng |
|---|---|
| `autoCompactWindow` (settings, ≥ 100000) | Cửa sổ nén tự động; repo đặt 400000 |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` (env, 1–100) | % context kích nén; chỉ hạ được, không nâng |
| `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` | Không cho subagent lồng subagent |
| `--max-turns`, `--max-budget-usd` (headless `-p`) | Trần lượt/tiền; xem `total_cost_usd` trong JSON |
| `maxTurns` trong frontmatter agent | Trần lượt cho mỗi subagent |

## Ngân sách
| Đã dùng | Chế độ |
|---|---|
| < 50% | Làm việc bình thường |
| 50–80% | Tiết kiệm: không mở file > 300 dòng nguyên văn, giao đọc dài cho `explore` |
| ≥ 80% | Bàn giao: xong hoặc ghi rõ chỗ dở → `/handover` → commit + push, không mở task mới |
| 100% | Dừng |
Ước lượng token từng task khi lập kế hoạch, nhân 1.5 dự phòng; vượt ngân sách thì thu hẹp phạm vi, không "cố thêm một task".

## Bẫy
- `cat` lockfile/log 5000 dòng "để xem" → script lọc.
- PROGRESS phình 40 KB → 4 mục, lịch sử để git log.
- Nhét cả tài liệu vào `CLAUDE.md` → tốn token cố định mỗi lượt.
- Lập lại kế hoạch mỗi lượt → drift và tốn token.
