# Vòng đời context (UACM-lite) — dùng chung cho mọi AI coding

> Bản rút gọn, triển khai được ngay trong repo, của đề xuất *Universal Adaptive Context Manager* (X-Templates, 28/11/2026).
> Nguyên tắc: **checkpoint thường xuyên, nén có chọn lọc, giữ auto-compaction nguyên bản, phục hồi theo nguồn sự thật (Git)**.
> Luật tối thiểu bắt buộc nằm ở `AGENTS.md` §6b. File này giải thích cách làm và giới hạn.

## 1. Thành phần trong Baseline
| Thành phần | Vai trò |
|---|---|
| `scripts/context.py decide` | Quyết định thuần (không thực thi): `KEEP` · `COMPACT_NATIVE` · `PROVIDER_MANAGED` · `ROTATE_SESSION` · `HANDOFF_REQUIRED` · `DEFER` · `WAIT` · `ARCHIVE` |
| `scripts/context.py checkpoint` | Checkpoint nghiệp vụ (schema §7.1 của đề xuất): gộp lên bản trước, CAS theo `state_revision`, ghi nguyên tử, che bí mật, quyền 0600 |
| `scripts/context.py record` | Nhật ký sự kiện append-only; dedupe merge theo `repo#PR@SHA`; payload hook chỉ giữ trường trong danh sách trắng (không lưu summary/transcript) |
| `.claude/context-policy.json` | Ngưỡng + cờ: `observe_only: true`, `authorized_rotation: false`, `ci.trigger_on_compaction: false` |
| Hook Claude Code | `PreCompact` flush checkpoint + ghi sự kiện · `PostCompact` ghi sự kiện · `SessionStart` in `checkpoint brief`. Tất cả exit 0, fail-open |

Trạng thái nằm ở `.baseline-state/` (đổi bằng `BASELINE_STATE_DIR`), tự có `.gitignore` = `*` nên không bao giờ vào Git.
JSON thay cho YAML để chỉ dùng thư viện chuẩn (không thêm phụ thuộc).

## 2. Áp dụng theo công cụ
| Công cụ | Đọc luật từ | Mức tự động |
|---|---|---|
| Claude Code (CLI/IDE/Desktop/cloud) | `CLAUDE.md` → `@AGENTS.md` | Hook ghi checkpoint/sự kiện khi nén; `decide`/`checkpoint` sau merge vẫn do agent gọi. Nén chủ động: `/compact <chỉ dẫn giữ trạng thái>` chỉ khi runtime hỗ trợ |
| Codex (CLI/IDE/App/cloud) | `AGENTS.md` | Không giả định có hook: agent tự chạy lệnh theo §6b. Ngưỡng nén cuối lượt `model_post_turn_compact_threshold_percent` là tuỳ chọn của Codex, **chưa kiểm** trong repo này, không cài sẵn |
| Agent khác đọc `AGENTS.md` | `AGENTS.md` | Như Codex |
| Agent không đọc `AGENTS.md` | Tạo file trỏ của công cụ đó (như `CLAUDE.md` có `@AGENTS.md`) | Như Codex |

Không có lệnh nén được xác nhận (đa số phiên cloud managed) → `PROVIDER_MANAGED`: checkpoint + để runtime tự nén, **không báo đã nén**.

## 3. Ngưỡng (tham số pilot, không phải mặc định của nhà cung cấp)
`U = active_context / usable_context` (không dùng tổng token cả phiên); `U_next` = U sau việc kế tiếp (`next_task_tokens`).
| U | Hành động |
|---|---|
| < 0.30 | Giữ; checkpoint tại mốc |
| 0.30–0.50 | Nén chỉ khi tại mốc (merge, cuối nhóm PR, milestone, task xong) và việc kế tiếp độc lập |
| 0.50–0.65 | Nén tại mốc nếu việc kế tiếp độc lập; cuối nhóm PR/milestone thì nén cả khi việc kế tiếp phụ thuộc nhưng hết headroom |
| 0.65–0.80 | Nén tại điểm an toàn này (trừ khi phụ thuộc chặt mà vẫn đủ headroom) |
| ≥ 0.80 (U hoặc U_next) | Áp lực cao: bỏ qua cooldown, vẫn giữ điều kiện an toàn |
| không đo được | `unknown`; chỉ nén ở cuối nhóm/milestone khi việc kế tiếp độc lập |

Thứ tự ưu tiên: merge chưa xác minh → không làm gì · phiên xong → `ARCHIVE` · đang nén → `WAIT` · runtime vừa tự nén → `KEEP` ·
chưa ở điểm an toàn → `DEFER` · đổi repo/quyền → `ROTATE_SESSION` (nếu được cấp) / `HANDOFF_REQUIRED` · áp lực cao · cooldown (600 s) /
tăng < 10% kể từ lần nén trước → `KEEP` · phụ thuộc chặt còn headroom → `KEEP` · mô hình chi phí (nếu có `cost`) · bảng trên.

Mô hình chi phí (`cost`: `ctx`, `post`, `turns`, `cached_fraction`, `cache_ratio`, `compaction`, `rework`) so token-giá-thường của N lượt tới;
ví dụ đề xuất: 100k token đã cache, nén còn 20k → lượt đầu giữ = 10k, nén = 20k; qua 10 lượt thì nén rẻ hơn.

## 4. Cách dùng
```bash
python3 scripts/context.py decide <<'JSON'
{"event":"pr_merged","merge_confirmed":true,"at_safe_point":true,"active_tokens":120000,"usable_tokens":200000,
 "next_task_dependent":false,"capabilities":{"native_compact":"unknown"}}
JSON
```

```bash
echo '{"work":{"current_task_id":"PR-3","next_action":"mở PR 4"},"git":{"last_merge_sha":"abc1234"}}' | python3 scripts/context.py checkpoint write --input - --trigger pr_merged
```

```bash
python3 scripts/context.py record merge --repo owner/repo --pr 12 --sha abc1234
```

```bash
python3 scripts/context.py checkpoint brief
```

Mã thoát: 0 ok · 2 đầu vào sai · 3 xung đột revision (`--expect-revision`). Lệnh không đọc stdin trừ `decide` hoặc khi có `--input -`/`--stdin`;
stdin có hạn giờ (`BASELINE_STDIN_TIMEOUT`, mặc định 5 s), khoá kho trạng thái chờ tối đa 10 s.

Đầu vào được kiểm chặt (fail-closed): cờ (`merge_confirmed`, `at_safe_point`, `next_task_dependent`…) phải là `true`/`false` thật — chuỗi
`"false"` bị từ chối (exit 2); số không hữu hạn (NaN/Infinity) coi như không đo được. Checkpoint chỉ giữ khoá trong schema (khoá lạ bị bỏ),
khoá mang tên bí mật (`*_key`, `token`, `password`…) bị che cả giá trị, cùng mẫu token phổ biến (GitHub, GitLab, AWS, Google, Stripe, npm,
Slack, JWT, `user:pass@` trong URL). Trong văn bản (kể cả tiền tố `DB_PASSWORD`, `access_token`), `khoá=giá trị` viết liền bị che từ
4 ký tự (trừ cờ `true`/`false`/`null`/`none`), giá trị trong nháy bị che tới nháy kế tiếp (câu văn có nháy lẻ như `password: "x, see "docs` bị che lố — chấp nhận); dạng có khoảng trắng (`token: …`, dễ là câu văn)
chỉ che khi giá trị giống bí mật: có số ≥ 6, ≥ 16 ký tự, chữ hoa không ở đầu + chữ thường ≥ 8, hoặc có ký hiệu `@#$%^&*+\|~` ≥ 6. Giữ
nguyên: từ viết hoa chữ đầu (`Required`), URL `scheme://` + tên miền có dấu chấm hoặc `localhost` (`x://hunter2abc` vẫn bị che), đường dẫn ngắn không số. Vẫn bị che (chấp nhận, nghiêng về an toàn):
đường dẫn có số ≥ 6 ký tự, camelCase ≥ 8 (`token: getAccessToken`). Vẫn lọt: `password: supersecret` (khoảng trắng, chữ thường < 16). Che bí mật là lưới an toàn, không phải giấy phép đưa bí mật vào checkpoint.
Gộp: object gộp theo khoá; **list bị thay nguyên** (gửi `merged_prs` thì gửi đủ danh sách). Phần tử list chỉ được là chuỗi/số/bool/null — object lồng bị từ chối (exit 2); checkpoint cũ (hoặc sửa tay) lỡ chứa object lồng trong list, trường sai kiểu hay giá trị không hợp lệ (trigger/confidence lạ, `confidence` khác `unknown` mà thiếu số đo, số âm, `schema_version` cũ hơn, `state_revision` không phải số nguyên ≥ 0) thì phần tử đó bị bỏ / trường về giá trị mẫu; `schema_version` **mới hơn** bản đang chạy thì dừng (exit 2), không hạ phiên bản — khi ghi lần sau (ghi sự kiện `checkpoint_scrubbed`), không chặn ghi.

## 5. Triển khai theo pha
1. **Observe-only (hiện tại)**: `decide` chỉ khuyến nghị, `enforce` luôn `false`; agent vẫn checkpoint theo §6b.
2. Canary: đặt `observe_only: false` ở một dự án, so sánh với native mặc định (chất lượng hoàn thành, token, cache, số lần đọc lại).
3. Bật `authorized_rotation` chỉ khi runtime có cách tạo phiên mới được xác nhận và có người duyệt.

## 6. Giới hạn đã biết (chưa làm, cần runtime ngoài repo)
- Chưa có adapter Codex App Server (`thread/compact/start`), Agent SDK hay Responses API — thuộc Agent Desktop/X-Working, không phải repo mẫu.
- Không đọc được số token context thật từ hook; người/agent phải đưa vào `decide` hoặc chấp nhận `unknown`.
- Kho trạng thái là file cục bộ + `flock` (một máy). Nhiều worker cần kho chung (PostgreSQL…) — ngoài phạm vi.
- Phiên cloud bị thu hồi thì `.baseline-state/` mất theo; trạng thái lâu dài vẫn phải nằm ở `PROGRESS.md` (`/handover`).
- Ngưỡng chưa có benchmark; điều chỉnh bằng dữ liệu, không đoán.
