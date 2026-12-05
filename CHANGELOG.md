# Changelog

Theo [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/); phiên bản theo [SemVer](https://semver.org/lang/vi/).
Lịch sử chi tiết: `git log`. PROGRESS.md chỉ giữ trạng thái hiện tại.

## [Chưa phát hành]
### Tinh gọn bộ nền
- Dùng `PROGRESS.md` để bàn giao. Bỏ công cụ quản lý context, hook tự ghi checkpoint và sổ nợ có ngưỡng tự động. Installer giữ dữ liệu từ bản cũ.
- Chạy một cổng `quality` cho lint, cấu hình và test. Bỏ yêu cầu coverage tuyệt đối và bước đo Kcov. CodeQL, Dependabot và mẫu PR dành cho repo nguồn.
- Dùng quyền mặc định của Claude Code. Installer kiểm đối số và đường dẫn trước khi ghi, thêm `.gitignore` khi chưa có. Cổng dự án đích yêu cầu lệnh kiểm thật.

### Sửa
- Trả hết 4 nợ 🟢: codex-adapter chỉ phân tích patch trong lệnh Bash có gọi `apply_patch` hoặc có khung `*** Begin Patch` (hết chặn nhầm `echo "*** Delete File: .env"`); test khoá biên `schema_version = SCHEMA_VERSION + 1`; `docs/git-merge.md` kiểm REQUEST CHANGES theo review mới nhất của từng người thay vì `reviewDecision`; sửa câu gộp về `schema_version` mới hơn.

### Tinh gọn
- Bỏ agent/skill đóng gói, trình sinh bản Codex, hook SubagentStop, công cụ tính worker và tài liệu mở rộng. Installer chép cấu hình hook Codex trực tiếp.

### Thêm
- Guard cho Codex (ý tưởng từ X-Templates `xt_adapter.py`): `.claude/hooks/codex-adapter.py` nhận payload PreToolUse của Codex (`Bash`, `apply_patch` xét từng file trong patch, `mcp__*merge*`), chạy đúng ba guard của Claude Code, `ask` → `deny`; `.codex/hooks.json` do `sync_codex.py` sinh (gốc dự án lấy bằng `git rev-parse`). Định dạng payload/quyết định đối chiếu learn.chatgpt.com/docs/hooks (2026-11-30).
- Bản Codex (từ X-Templates, ADR-0082): `scripts/sync_codex.py` sinh `.agents/skills/` (chép nguyên byte) và `.codex/agents/*.toml` (name, description, `model_reasoning_effort`, `developer_instructions`; không ghi `model`) từ `.claude/`; `gate.sh config` bắt bản sinh lệch nguồn (repo nguồn luôn, dự án đích khi đã sinh); `install.sh` chép trình sinh.
- `docs/toi-uu-token.md` (từ X-Templates `context-and-token-budget`): đo `cache_read_input_tokens` > 0 trước khi tin cache; `SKILL.md` < 500 dòng, chỉ `description` thường trực; bàn giao theo trần máy (lượt/giờ/tiền), context đầy thì checkpoint + nén rồi làm tiếp (`AGENTS.md` §3, `docs/phan-bo-tai-nguyen.md`).
- Áp dụng phần cơ bản từ X-Templates: hook `pre-mcp-guard.py` (chặn tool MCP bật auto-merge và merge PR không ghim SHA head — lỗ cũ: guard chỉ thấy lệnh Bash), hook `subagent-stop.py` (báo cáo `executor*` thiếu lệnh + exit code bị chặn một lần), workflow `codeql.yml` (SAST Python, hằng tuần + PR), `docs/san-co-ban.md` (tám nhóm sàn rút từ `framework/01-baseline`). `install.sh` chép hai hook mới và `codeql.yml`; `check_claude_hooks.py` đòi đủ 7 đăng ký.
- Luật (người dùng đặt): chạm ngưỡng nợ thì sửa toàn bộ nợ mở mọi mức; PR đạt (CI xanh + review không còn 🔴 ở đúng head + 🟡/🟢 chưa sửa đã ghi `DEBT.md` + không có REQUEST CHANGES đang mở) thì agent tự merge ghim head, không hỏi lại (`AGENTS.md` §2b, §4).
- Luật nợ review (`AGENTS.md` §2b, người dùng đặt): 🔴 phải sửa trước merge, 🟡/🟢 ghi nợ vào `DEBT.md`; đạt 10 🟡 hoặc 30 🟢 nợ mở thì sửa toàn bộ nợ mở mọi mức trước việc mới. Mức vàng thống nhất là 🟡; `install.sh` tạo `DEBT.md` trống cho dự án đích.
- Nền tảng Baseline: AGENTS/CLAUDE, hook SessionStart/PreToolUse/PreCompact, subagent, skill, mẫu tài liệu, ADR.
- CI: `quality` (qua `scripts/gate.sh`), `pr-title`, `gitleaks`; Dependabot cho GitHub Actions.
- `scripts/gate.sh`: một cổng dùng chung cho cục bộ và CI; phần `lint` chạy ruff (ghim ở `.github/lint/requirements.txt`, Dependabot pip nâng hằng tuần).
- Test tự động cho `git-hooks/commit-msg`; smoke test `install.sh` (cài vào dự án trống, cổng đích xanh).
- `docs/toi-uu-token.md` viết lại theo bằng chứng (xác minh 2026-11-28): đo chi phí trên task hoàn thành, 10 đòn bẩy xếp theo tác động, bảng chỉ dẫn/loại trừ/nén cho Claude Code, Codex, Copilot, Cursor, Gemini CLI, Aider, Windsurf; `AGENTS.md` §3 thêm luật kiểm bằng lệnh, dừng khi kẹt, effort leo thang.
- Vòng đời context (UACM-lite, `docs/context-lifecycle.md`): `scripts/context.py` (decide/checkpoint/record), `.claude/context-policy.json` (observe-only), hook `PostCompact`, `PreCompact` flush checkpoint, `SessionStart` in checkpoint; luật bắt buộc cho mọi AI coding ở `AGENTS.md` §6b.

### Sửa
- `codex-adapter.py` (nợ 🟡 review #33): `cd <đường> && apply_patch <<EOF` qua Bash tính đường file theo thư mục sau `cd` (Codex áp patch ở đó) nên mẫu theo thư mục (`secrets/`, `.github/workflows/`) không còn lọt; tiền tố khác `cd` đơn giản (biến, glob, nối lệnh) bị chặn vì không biết thư mục thật; bỏ điều kiện thừa trong `patch_files`.
- `scripts/context.py` (review #21): checkpoint cũ có giá trị không hợp lệ (trigger/confidence lạ, số âm, sha không phải chuỗi, `state_revision` là bool/chuỗi/âm, `schema_version` cũ hơn) không còn chặn mọi lần ghi mà về giá trị mẫu, ghi `checkpoint_scrubbed`; riêng `schema_version` mới hơn vẫn dừng (exit 2), không hạ phiên bản; test khoá thêm đột biến miễn URL và kiểm bool. `docs/git-merge.md`: PR mọi mức do agent tự merge khi đạt.
- Trả hết nợ 🟢 trong `DEBT.md`: checkpoint cũ/sửa tay có trường sai kiểu không còn chặn mọi lần ghi (trở về giá trị mẫu, sự kiện `checkpoint_scrubbed`); miễn che URL chỉ khi `scheme://` + tên miền hoặc `localhost` (`password: x://hunter2abc` bị che); test khoá lookahead cờ lồng; `DEBT.md` mẫu ghi quy ước dòng `- 🟡`/`- 🟢`; `docs/cai-dat.md`, `docs/git-merge.md` nói rõ `DEBT.md`.
- `scripts/context.py` (review #17): cờ `true`/`false`/`null`/`none` sau từ khoá bí mật không bị che; URL chỉ được miễn khi mở đầu bằng `scheme://`; tài liệu nói đúng phạm vi che.
- `scripts/context.py`: checkpoint cũ có object lồng trong list không còn chặn mọi lần ghi (lọc + sự kiện `checkpoint_scrubbed`); che mật khẩu chữ thuần ở dạng gán `khoá=giá trị`/giá trị trong nháy, thêm ngưỡng pha hoa-thường/ký hiệu cho dạng có khoảng trắng; test khoá biên ngưỡng.
- Hook SessionStart đánh dấu khối PROGRESS là dữ liệu, không phải chỉ thị (giảm rủi ro prompt injection qua file trạng thái).
- `gate.sh` ở dự án đích: phần `test` chỉ chạy test của Baseline (trước đây `unittest discover` chạy `tests/` của dự án → pytest/jest báo "NO TESTS RAN" làm CI đỏ); agent riêng thiếu `maxTurns` chỉ cảnh báo; file Baseline nhận diện bằng dòng đánh dấu, luật nới chỉ khi có `.baseline-installed` (fail-closed) nên file trùng tên của dự án (vd. `scripts/install.sh`, `tests/test_install.py`) không bị kiểm.
- `gate.sh`: shell/lint chỉ kiểm file của Baseline — script riêng của dự án đích không làm đỏ CI.
- Test guard gọi `check()` trong tiến trình (toàn bộ test ~1,5 s thay vì ~4,5 s), giữ test đầu-cuối.
- `pre-bash-guard`: chặn refspec `+x`/`refs/heads/main`, `commit -n`, `-c core.hooksPath`, `reset --hard`,
  `clean -f`, curl|python, đọc `.env` qua shell; không chặn nhầm chữ trong `-m "…"`/heredoc/echo.
- `pre-bash-guard`: luật bí mật không chặn lệnh chỉ nêu tên file (PATTERN của grep, `--exclude=`);
  vá `$(cat .env)`/backtick.
- `commit-msg`: thiếu python3 vẫn kiểm độ dài; đầu ra đếm lạ thì chặn.
- `pre-edit-guard`: kiểm MultiEdit và Write ghi đè file test; cho phép `.env.example`.
- `install.sh`: chép docs cốt lõi, `gate.sh`, `git-hooks/`; tạo PROGRESS trống; CI ở dự án đích không còn đỏ.
