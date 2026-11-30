# PROGRESS.md — Base-AI-Coding

> Cập nhật: 2026-11-28 · Nhánh: main

## Đang làm
- 2026-11-30 Áp dụng phần cơ bản từ X-Templates (HEAD `9267107`): `pre-mcp-guard.py`, `subagent-stop.py`, `codeql.yml`, `docs/san-co-ban.md`. Bỏ có chủ đích: engine `xt.py`, skill autopilot/factory/blueprint/complete/optimize/ui-verify, hook phụ thuộc `xt.py` (stop-guard, task-completed, post-tool-failure, permission-request), `.codex/agents` + `.agents/skills` (bản sao cho Codex — đề xuất làm sau nếu cần).
- Sửa pre-push để nhận OID rỗng của Git SHA-1 và SHA-256. Kiểm bằng push tới bare repo tạm.
- Đo coverage dòng cho toàn bộ Bash và Git hooks bằng Kcov. CI yêu cầu đủ 100%.
- Khôi phục ngưỡng CI 100% coverage dòng và nhánh Python trên main, gồm trình kiểm hook Claude từ #25 và công cụ context.
- PR #25 triển khai [đặc tả tích hợp Baseline](docs/specs/tich-hop-baseline.md) cho đăng ký hook Claude, Git hooks riêng và các check PR đa nhánh.
- Lịch sử gần đây. Đã merge hôm nay: #16 (tối ưu token), #17/#19/#21/#22 (che bí mật, checkpoint cũ sai kiểu/giá trị không tắc ghi, schema mới hơn thì dừng), #18 (bàn giao), #20 (luật nợ review §2b), #21 (luật tự merge §4). Sổ nợ `DEBT.md`: 3 🟢 (ngưỡng 30). Repo đổi tên 4AI-Coding → **Base-AI-Coding** (#6). Đã merge: #2–#23; #1 đóng; nhánh cũ đã xoá. Ruleset `main` đang hiệu lực; người dùng báo 2026-11-28 đã tắt auto-merge, chỉ squash, bật secret scanning + push protection.

## Tiếp theo
1. Khi có PR Dependabot nâng ruff (đã xong #11): luật mặc định đổi theo phiên bản — CI `lint` đỏ thì sửa lỗi mới trong cùng PR, không tắt luật.
2. Sửa `pre-bash-guard`: thêm ca vào `tests/test_guard.py` cả hai chiều (chặn/cho qua) và cho reviewer tìm đường lách so với bản ở main. Giới hạn đã biết: guard chỉ thấy dòng lệnh — biến `RIPGREP_CONFIG_PATH`/`GREP_OPTIONS` đặt sẵn trong profile shell thì không thấy; `permissions.deny` mới là hàng rào chính.
3. Pilot UACM-lite: dùng `decide` ở chế độ observe-only vài phiên, ghi khuyến nghị so với thực tế trước khi đặt `observe_only: false`.
4. Thêm script/test Baseline mới: thêm dòng `# baseline-file: base-ai-coding`, khai báo trong `BASELINE_SH`/`BASELINE_PY`/`BASELINE_TESTS` (`scripts/gate.sh`) và danh sách `files` của `install.sh` — `tests/test_install.py` khoá cả hai.

## Quyết định
- 2026-11-28 Chỉ lấy phần cơ bản, bỏ engine `xt.py`/guard lớn; guard viết lại gọn, chỉ dùng thư viện chuẩn.
- 2026-11-28 Tên bộ nền tảng: Baseline, tiền tố biến `BASELINE_` (đọc dự phòng `BASE_MAIN_BRANCH`).
- 2026-11-28 Một cổng `scripts/gate.sh` cho cả cục bộ và CI; dự án đích thêm lệnh vào `project_checks`.
- 2026-11-28 (người dùng yêu cầu) Cho phép mọi Bash + thao tác file trong repo không hỏi; hàng rào còn lại: `permissions.deny`, `pre-bash-guard` (lệnh cấm, đọc/chép bí mật), `pre-edit-guard` deny ghi bí mật. Lớp HỎI của `pre-edit-guard` (CI/hook/quyền, migration, làm yếu test) TẮT theo yêu cầu; bật lại: `BASELINE_EDIT_GUARD_ASK=1`. Hệ quả: lỗ của guard không còn người duyệt chặn — CI + review là lớp cuối. `install.sh` chép quyền này sang dự án đích.
- 2026-11-28 Guard chặn `git reset --hard` và `git clean -f` (mất việc chưa commit) — nới nếu quá phiền, ghi lý do.
- 2026-11-28 Đã xác minh trên code.claude.com/docs: `autoCompactWindow`, `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`, frontmatter `maxTurns`/`effort`, stdout PreCompact đều hợp lệ.
- 2026-11-28 Ruff luật mặc định, chỉ lint Python của Baseline (`BASELINE_PY` + file test của Baseline); CI ghim ở `.github/lint/requirements.txt` và đỏ nếu thiếu ruff; cục bộ thiếu ruff thì cảnh báo. Lỗi có sẵn sửa thật, chỉ `noqa: BLE001` ở 2 chỗ fail-open có chủ đích của hook.
- 2026-11-28 `gate.sh` test chỉ chạy `BASELINE_TESTS`; maxTurns bắt buộc ở repo nguồn, dự án đích (có `.baseline-installed`) chỉ cảnh báo. File Baseline nhận diện bằng đúng dòng `# baseline-file: base-ai-coding`; file trùng tên của dự án đích bị bỏ qua (có in ⚠). Fail-closed (review #12): mặc định luật chặt (file Baseline thiếu dòng đánh dấu = đỏ); chỉ dự án đích có `.baseline-installed` (do `install.sh` ghi) mới được nới. Xoá dòng đánh dấu ở repo nguồn không tắt được kiểm. Giới hạn còn lại: thêm `.baseline-installed` ở nguồn + xoá dấu ở cả bốn `tests/test_*.py` thì cổng xanh (chỉ còn ⚠) — phải thêm file ở gốc repo nên reviewer chú ý mọi PR thêm file này hoặc xoá dòng đánh dấu.
- 2026-11-28 `gate.sh` shell/lint chỉ kiểm file của Baseline (script của dự án đích kiểm ở `project_checks`); `install.sh` không cài hook khi đã có `core.hooksPath` (kể cả rỗng: git 2.43 vẫn coi là đặt, trỏ `./`).
- 2026-11-28 Luật bí mật của guard bỏ qua token chỉ nêu tên: PATTERN đầu của grep/rg và giá trị LOẠI TRỪ (`--exclude`, `--exclude-dir`, glob `!x` của rg), chỉ với grep/rg/tar/rsync. `--include`/`--glob` dương chọn file để đọc nên vẫn chặn. Có `\`, `$`, `{}`, `()`, `<>`, backtick, dấu tách trong nháy, hoặc `RIPGREP_CONFIG_PATH`/`GREP_OPTIONS` → so nguyên văn. Heredoc đưa vào trình thông dịch vẫn không kiểm được nội dung — `permissions.deny` mới là hàng rào chính.
- 2026-11-28 (người dùng yêu cầu) UACM-lite thay vì UACM đầy đủ: repo mẫu không có Agent Desktop/X-Working nên chỉ làm phần kiểm chứng được — `scripts/context.py` (stdlib, JSON không YAML), checkpoint ngoài Git (`.baseline-state/` tự ignore), observe-only, không adapter App Server/SDK. Luật tối thiểu bắt buộc cho mọi AI coding ở `AGENTS.md` §6b (không phụ thuộc hook). `PostCompact` đã xác minh trên code.claude.com/docs/en/hooks (không chặn được, matcher manual/auto).
- 2026-11-28 (người dùng đặt) Luật nợ review `AGENTS.md` §2b: 🔴 không ghi nợ, sửa trước merge; 🟡/🟢 ghi vào `DEBT.md`, đạt 10 🟡 hoặc 30 🟢 thì sửa toàn bộ nợ mở mọi mức trước việc mới.
- 2026-11-28 (người dùng đặt) **Đạt thì tự merge**: CI xanh ở head + review không còn 🔴 ở đúng head → agent merge squash ghim head ngay, không hỏi lại (`AGENTS.md` §4). Không bật `--auto`.
- 2026-11-28 (người dùng cho phép) Phiên cloud được đẩy 2 nhánh song song (`seeker/optimistic-cray-vg4qfx` + `seeker/progress-handover`) để làm việc độc lập trong lúc chờ review/CI; mỗi nhánh một worktree.
- 2026-11-28 (người dùng đặt) Không mở PR chỉ để cập nhật PROGRESS: merge xong chỉ ghi checkpoint; việc mới thì kiểm PR trước rồi cập nhật PROGRESS trong PR của việc đó (`AGENTS.md` §6).
- 2026-11-28 (người dùng xác nhận) Mặc định cho phép mọi lệnh Bash, chỉ chặn lệnh cấm (`permissions.deny` + guard); cài sang dự án đích giữ nguyên mặc định này (đã nêu ở `docs/cai-dat.md`).

## Bàn giao phiên
- 2026-11-28 · Commit cuối trên main: `37fb346` (#23) · Nhánh: main · CI #22: xanh 7/7 tại head `0f81f47`, review độc lập APPROVE 2 vòng (0 🔴 0 🟡) · Sổ nợ: 0 🟡 / 3 🟢 · Thread bảo mật #15 (prompt injection qua checkpoint brief) đã sửa, để mở chờ chủ repo đóng · Đang chặn: không · Câu hỏi cần người: không
- Dọn tay (permission từ chối khi agent xoá): worktree `/tmp/pr12wt2` và bản chép tạm trong scratchpad — không ảnh hưởng repo.
