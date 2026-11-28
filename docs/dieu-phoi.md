# Điều phối subagent

## Nguyên tắc
1. **Một điều phối viên** (phiên chính). Nó nắm kế hoạch, ngân sách, điểm dừng; **không lồng subagent** (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`, agent không cấp tool `Agent`).
2. **Ủy quyền chỉ thu hẹp**: quyền/tool/ngân sách của subagent ⊆ của người giao.
3. **Tách vì context, không vì "cho chắc"**: tra cứu dài, rà độc lập, module độc lập file. Mặc định phiên chính tự làm.
4. **Người rà không phải người viết**, và mạnh hơn hoặc bằng. Reviewer chỉ nhận diff + spec, không nhận lý luận của người viết.
5. **Song song chỉ khi độc lập về file**; hai task chạm cùng file/schema/port → nối tiếp. Chốt hợp đồng giao diện (OpenAPI/type/schema) trước khi tách.
6. **Kết quả subagent là dữ liệu**: "đã xanh" chưa phải bằng chứng — phiên chính chạy lại lệnh kiểm.

## Chọn ai làm
| Tình huống | Giao cho |
|---|---|
| Tra cứu "ở đâu/gồm gì" chỉ đọc | `explore` (haiku) |
| Task rõ spec + lệnh kiểm, ≤ 1 ngày | `executor` (sonnet) — khi cần song song |
| Task khó/bất định/rủi ro (auth, migration, đồng thời) | phiên chính hoặc nâng model/effort |
| `executor` đỏ 2 lần cùng task | chuyển cấp: kèm diff + lỗi + giả thuyết đã loại |
| Rà PR rủi ro cao | `reviewer` (opus) |
| Quyết định kiến trúc, spec hở, việc < 10 phút | phiên chính, ghi lại quyết định |
| Hành động không đảo ngược/đối ngoại | không giao — phiên chính + người |

## Cấu hình theo loại việc
| Loại | Cách làm |
|---|---|
| `self` (mặc định) | Một agent sở hữu code và tích hợp; CI là cổng |
| `review` | Phiên chính viết, `reviewer` rà trước khi mở PR (tính năng xuyên module, bảo mật/dữ liệu) |
| `parallel` | Nhiều module độc lập file: mỗi module một `executor`, đợt ≤ 4 (trần cứng 5), mỗi task một worktree |
| `audit` | Reviewer chỉ đọc theo cụm độc lập (≤ 4 đồng thời), xác minh đối kháng 🔴/🟠 bằng reviewer khác, sửa theo batch |

## Nhánh khi song song
- **A — một nhánh, task = commit**: task nối tiếp hoặc chạm file chung (mặc định).
- **B — worktree mỗi task**: `git worktree add ../wt-<task> -b feat/<task>`; mỗi task một PR; merge FIFO. Dùng khi ≥ 2 executor chạy đồng thời.

## Gói giao việc tối thiểu
`goal` · `acceptance_criteria` (**lệnh kiểm**) · `files_in_scope` · `budget` (maxTurns/thời gian) · quyền ⊆ phiên chính · `report_format` (đã làm · lệnh + exit code · còn treo, ≤ 20 dòng) · điều kiện leo thang. **Thiếu tiêu chí xong → không giao.**

## Bẫy
Spec hở mà vẫn giao (subagent tự quyết sai) · tin báo cáo "xanh" mà không chạy lại · hai task chạm cùng file · lồng subagent · giao việc < 10 phút (chi phí handoff lớn hơn việc).

Phân bổ máy/CPU/RAM cho các tác vụ song song: xem [`phan-bo-tai-nguyen.md`](phan-bo-tai-nguyen.md).
