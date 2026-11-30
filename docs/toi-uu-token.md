# Tối ưu token mà giữ chất lượng code — dùng chung cho mọi AI coding

> Xác minh từ nguồn sống ngày 2026-11-28 (bảng **Bằng chứng** cuối file). Số của nhà cung cấp ghi "tuyên bố NCC — chưa tự đo".
> Áp dụng cho Claude Code, Codex, Copilot, Cursor, Gemini CLI, Aider, Windsurf/Devin. Luật tối thiểu bắt buộc: `AGENTS.md` §3.

## 0. Đo đúng thứ cần giảm
**Chi phí trên mỗi task hoàn thành đúng**, không phải token mỗi lượt (cách đo của Weinberger & Hozez 2026). Một nguồn lãng phí lớn
được nêu là *thất bại đắt*: agent kẹt ở việc không giải được và cứ thử tiếp (SWE-Effi 2025). Vì vậy nên ưu tiên **dừng sớm khi
kẹt** và **kiểm bằng lệnh tất định** trước khi cắt chữ trong prompt.

## 1. Mười đòn bẩy (thứ tự ưu tiên đề xuất, không phải xếp hạng đã đo)
| # | Làm gì | Vì sao (bằng chứng) |
|---|---|---|
| 1 | **Kiểm bằng lệnh** (test/lint/typecheck) sau mỗi thay đổi; đỏ thì đọc đúng dòng lỗi | Khi được cấp test viết tay, TDFlow đạt 88,8% SWE-bench Lite (so với hệ khác, không phải thí nghiệm có/không test). Lệnh tất định rẻ hơn bắt model đọc lại để tự rà |
| 2 | **Dừng khi kẹt**: 3 lần sửa cùng lỗi vẫn đỏ → dừng vá, ghi giả thuyết đã loại vào `PROGRESS.md`, ghi ≥ 2 phương án cho người quyết hoặc giao `executor-deep` (`/debug`) | SWE-Effi nêu "expensive failures" và "token snowball": agent tiêu nhiều tài nguyên khi kẹt (abstract không cho tỉ trọng) |
| 3 | **Effort thấp trước, leo thang khi thất bại đã kiểm chứng**; không đặt mức cao nhất làm mặc định | Effort cao nhất tốn tới 42× trên task dễ; bắt đầu ở mức thấp nhất rồi leo thang sau thất bại kiểm chứng ngang hoặc tốt hơn effort cao cố định, và rẻ hơn với đa số model thương mại (Sun et al. 2026) |
| 4 | **Context tập trung**: phiên mới hoặc `/clear` giữa các task không liên quan; nén có chỉ dẫn (`docs/context-lifecycle.md`) | Mọi model kém đi khi input dài; bản tập trung ~300 token thắng bản đầy đủ ~113k (Chroma 2025, báo cáo NCC). `/clear` không tốn gì (docs Claude Code) |
| 5 | **Lọc output trước khi đọc** (think-in-code): `grep`/`jq`/`head`, log ghi ra file rồi lọc; không `cat` file > 300 dòng | Output tool đi vào context và ở lại mọi lượt sau. Claude Code cắt Bash ở 30.000 ký tự, MCP ở 25.000 token — vẫn quá lớn cho việc đọc |
| 6 | **File chỉ dẫn ngắn, chỉ ghi điều agent không tự suy ra**: lệnh build/test/lint, quy ước không chuẩn, ranh giới cấm. Không viết tổng quan repo | File context không cải thiện tỉ lệ giải mà tăng chi phí > 20% (Gloaguen et al. 2026); phần tổng quan không giúp, quy ước không chuẩn thì giúp. Một nghiên cứu khác: có AGENTS.md đi kèm token output thấp hơn 16,6%, thời gian chạy trung vị thấp hơn 28,6% (tương quan, Lulla et al. 2026) |
| 7 | **Giữ tiền tố ổn định để ăn cache**: không đổi model giữa phiên; luật/tool cố định đứng đầu, chỉ nối thêm | Đọc cache thường = 0,05–0,1× giá input ở model hiện hành (Anthropic, OpenAI); model cũ có thể cao hơn. Đổi model luôn mất cache; đổi effort mất cache ở OpenAI và nhiều model Claude cũ. **Đo trước khi tin**: `cache_read_input_tokens` > 0 trong `usage` của API hoặc JSON headless (`claude -p --output-format json`); bằng 0 qua nhiều lượt là tiền tố đang đổi |
| 8 | **Nạp theo nhu cầu**: skill/rule có điều kiện thay vì nhồi vào file chỉ dẫn; MCP để defer, tắt server không dùng, ưu tiên CLI (`gh`) | Định nghĩa MCP: 5 server ≈ 55k token; tool search giảm ~85% (tuyên bố NCC). Skill chỉ nạp `description` cho tới khi gọi — viết `description` ngắn, đúng lúc dùng; mỗi `SKILL.md` < 500 dòng, chi tiết tách sang file phụ đọc khi cần (Agent Skills spec) |
| 9 | **Model theo độ khó**: nhẹ cho tra cứu chỉ đọc, vừa cho code theo spec, mạnh cho kiến trúc/rà code | Docs Claude Code và Codex đều khuyên vậy. Không giao model nhẹ viết logic/rà bảo mật — sai thì sửa còn đắt hơn |
| 10 | **Subagent chỉ khi việc đọc lớn**, không cho việc nhỏ | Subagent có context riêng, chỉ trả tóm tắt; nhưng mỗi subagent nạp lại file chỉ dẫn và tool, nên tổng token *tăng* (docs Codex; agent team ≈ 7× — tuyên bố NCC) |

**Không** cắt những thứ giữ chất lượng: test, review độc lập cho thay đổi rủi ro cao, đọc đúng file trước khi sửa. Tiết kiệm
bằng cách bỏ chúng là đổi lỗi sau này lấy vài nghìn token bây giờ.

## 2. Một nguồn chỉ dẫn cho nhiều công cụ
`AGENTS.md` là nguồn duy nhất; công cụ khác trỏ về nó, không chép lại (chép = nạp hai lần + lệch nhau).
| Công cụ | Đọc chỉ dẫn từ | Nạp có điều kiện | File loại trừ | Xem / nén context |
|---|---|---|---|---|
| Claude Code | `CLAUDE.md` (`@AGENTS.md`); đọc thẳng `AGENTS.md` từ v2.1.277 | Skill (mô tả trước, thân khi gọi); `.claude/rules/*.md` có `paths:`; CLAUDE.md thư mục con | `permissions.deny` (Read) | `/context`, `/usage`, `/compact <chỉ dẫn>`, `/clear` |
| Codex | `AGENTS.md` gốc → thư mục hiện tại, gộp; mặc định dừng ở 32 KiB (`project_doc_max_bytes`, nâng được) | `AGENTS.md` lồng theo thư mục; skill ở `.agents/skills`, subagent ở `.codex/agents/*.toml` — **sinh** từ `.claude/` bằng `scripts/sync_codex.py`, không chép tay | (chưa xác minh) | `/status`, `/compact`, `/new`, `/fork` |
| Copilot | `AGENTS.md` (gần nhất thắng), `.github/copilot-instructions.md` | `.github/instructions/*.instructions.md` với `applyTo` | Content exclusion (cấp admin, Business/Enterprise) | (chưa xác minh) |
| Cursor | `AGENTS.md` (lồng được), `.cursor/rules/*.mdc` | Rule `globs` / theo `description` / thủ công; mỗi rule < 500 dòng | `.cursorignore` | Vòng context cạnh ô prompt, `/summarize` |
| Gemini CLI | `GEMINI.md`; đặt `context.fileName: ["AGENTS.md"]` để dùng chung | Nạp JIT theo thư mục | `.geminiignore` | `/stats model`, `/compress`, `/memory show` |
| Aider | Không tự đọc: `read: AGENTS.md` trong `.aider.conf.yml` | — | `.aiderignore` | `/tokens`, `/drop`, `/clear`, `--map-tokens` |
| Windsurf / Devin Desktop | `AGENTS.md` (gốc + thư mục con) | Rule `trigger: glob / model_decision / manual` | `.devinignore` | (chưa xác minh) |

File loại trừ nên chứa: lockfile, thư mục build/generated/vendored, dữ liệu mẫu lớn, ảnh chụp, bản ghi log. **Không** coi chúng
là ranh giới bảo mật (terminal/tool của agent vẫn đọc được) — bí mật chặn bằng quyền (`permissions.deny`) và không để trong repo.

## 3. Cài đặt theo công cụ
**Claude Code** (repo đã đặt hai dòng đầu):
| Cài đặt | Tác dụng |
|---|---|
| `autoCompactWindow` (≥ 100000) | Cửa sổ nén tự động; repo đặt 400000 |
| `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` | Không lồng subagent (mặc định là 3) |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` (1–100) | % cửa sổ kích nén; chỉ hạ được |
| `model`/`effort`/`maxTurns` ở frontmatter agent | Mức cố định theo vai, không đổi giữa phiên chính |
| `ENABLE_TOOL_SEARCH` (mặc định bật) | Defer định nghĩa tool MCP; đừng đặt `false` |
| `BASH_MAX_OUTPUT_LENGTH` (30000 ký tự), `MAX_MCP_OUTPUT_TOKENS` (25000) | Trần output tool; hạ xuống nếu agent hay đổ log |
| `--max-turns`, `--max-budget-usd` (headless) | Trần lượt/tiền cho CI |

**Codex** (`.codex/config.toml` hoặc `~/.codex/config.toml`): `model_reasoning_effort` (mức theo model), `model_verbosity = "low"`,
`model_reasoning_summary = "concise"`, `tool_output_token_limit`, `model_auto_compact_token_limit`,
`agents.default_subagent_model` + `agents.default_subagent_reasoning_effort` cho subagent rẻ hơn. Mặc định của các khoá này chưa
được công bố — đặt có chủ đích và đo bằng `/status`.

## 4. Ngân sách trong phiên
Hai thứ khác nhau, xử lý khác nhau (theo X-Templates `LOOP-CTX-017`):
- **Trần máy** (số lượt, giờ, tiền — `maxTurns`, `--max-turns`, `--max-budget-usd`, hạn người đặt) quyết định khi nào **bàn giao**.
- **Context đầy không phải lý do bàn giao**: ghi checkpoint (`docs/context-lifecycle.md`) → để nén → đọc lại checkpoint +
  `PROGRESS.md` → làm tiếp. Không nén giữa chừng (tool call dở, conflict, approval chờ).

| Đã dùng trần máy | Chế độ |
|---|---|
| < 50% | Bình thường |
| 50–80% | Tiết kiệm: không mở file > 300 dòng nguyên văn, giao đọc dài cho `explore` |
| ≥ 80% | Bàn giao: xong hoặc ghi rõ chỗ dở → `/handover` → commit + push, không mở task mới |
Ước lượng token từng task khi lập kế hoạch (nhân 1,5 dự phòng); vượt thì thu hẹp phạm vi, không "cố thêm một task".

## 5. Bẫy
- `cat` lockfile/log 5000 dòng "để xem" → lọc bằng script.
- Nhét tổng quan kiến trúc, lịch sử, giải thích dài vào `AGENTS.md`/`CLAUDE.md` → tốn mỗi lượt, không tăng tỉ lệ giải.
- Chép cùng một bộ luật vào `CLAUDE.md`, `.cursor/rules`, `copilot-instructions.md` → nạp trùng, lệch nhau. Trỏ về `AGENTS.md`.
- Đặt effort cao nhất cho mọi việc "cho chắc" → đắt hơn, có khi còn hỏng việc dễ.
- Mở subagent cho việc 5 phút → tốn hơn tự làm.
- Bật hàng chục MCP server "phòng khi cần" → hàng chục nghìn token định nghĩa.
- Chat một mạch qua nhiều task → context thối, đọc lại sai. Task mới = phiên mới/`/clear`.
- Sửa cùng lỗi lần thứ 4, 5 → dừng ở lần 3.
- Bàn giao chỉ vì context đầy → mất nhịp, phiên sau đọc lại từ đầu. Context đầy thì checkpoint + nén; bàn giao theo trần máy.
- Tin prompt cache "chắc có" mà không xem `cache_read_input_tokens` → tiền tố đổi mỗi lượt (thời gian, ID ngẫu nhiên đặt đầu prompt) là trả giá input đầy đủ.

## 6. Bằng chứng (đọc 2026-11-28)
| Nguồn | Loại | Kết quả chính |
|---|---|---|
| Hong, Troynikov, Huber — "Context Rot", trychroma.com/research/context-rot (2025) | Báo cáo NCC | 18 model kém đi khi input dài; bản tập trung thắng bản đầy đủ |
| Liu et al. — "Lost in the Middle", arXiv:2307.03172 | Peer-review (TACL) | Thông tin ở giữa context bị dùng kém hơn đầu/cuối |
| Gloaguen et al. — "Evaluating AGENTS.md", arXiv:2602.11988 | Preprint 2026 | Không tăng tỉ lệ giải nhìn chung; chi phí tăng > 20%; quy ước không chuẩn thì có ích |
| Lulla et al. — "Impact of AGENTS.md on Efficiency", arXiv:2601.20404 | Preprint 2026 | 124 PR, tương quan: thời gian chạy trung vị −28,6%, token output −16,6%, hoàn thành tương đương |
| Sun et al. — "What Effort Level Should I Choose?", arXiv:2610.34491 | Preprint 2026 | Effort cao nhất tới 42× trên task dễ; bắt đầu thấp nhất rồi leo thang sau thất bại kiểm chứng: chất lượng ngang/hơn, rẻ hơn với đa số model thương mại |
| Fan et al. — "SWE-Effi", arXiv:2509.09853 | Preprint 2025 | "Token snowball", thất bại đắt; hiệu quả phụ thuộc khớp scaffold–model |
| Weinberger, Hozez — "Prompt-Induced Waste in Coding Agents", arXiv:2608.01347 | Preprint 2026 | Đo hiệu quả bằng chi phí trên task thành công; giá trị của can thiệp tiết kiệm thay đổi theo harness |
| Han et al. — "TDFlow", arXiv:2510.23761 | arXiv 2025 | Có test viết tay: 88,8% SWE-bench Lite, 94,3% Verified |
| Anthropic — "Introducing advanced tool use"; "Code execution with MCP" (2025) | Blog NCC | MCP 5 server ≈ 55k token; tool search −85%; code execution 150k → 2k (tuyên bố NCC) |
| code.claude.com/docs/en/costs, /prompt-caching, /memory, /sub-agents; platform.claude.com pricing | Tài liệu NCC | `/clear` miễn phí; CLAUDE.md < 200 dòng; cache đọc 0,05–0,1×; subagent context riêng |
| learn.chatgpt.com docs Codex (agents-md, config-reference, subagents, best-practices); developers.openai.com prompt-caching | Tài liệu NCC | AGENTS.md mặc định 32 KiB; "AGENTS.md ngắn, chính xác"; subagent tốn hơn single-agent; cache cần khớp toàn tiền tố |
| docs.github.com Copilot; cursor.com/docs; geminicli.com/docs; aider.chat/docs; docs.devin.ai | Tài liệu NCC | Bảng mục 2 |

**Chưa xác minh / giới hạn:** chỉ đọc abstract các bài báo (chưa có số chi tiết); các preprint đã sửa nhiều lần; số của nhà cung cấp
chưa tự đo; tên cài đặt đổi theo phiên bản công cụ — đối chiếu `--version` trước khi dựa vào. Gemini CLI đã được thay bằng
Antigravity CLI cho gói miễn phí từ 2026-06-18; Windsurf đổi tên thành Devin Desktop.
