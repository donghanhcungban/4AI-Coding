# Cài đặt

## Cài vào dự án của bạn
```bash
git clone https://github.com/donghanhcungban/Base-AI-Coding.git /tmp/base-ai-coding
bash /tmp/base-ai-coding/scripts/install.sh /đường/dẫn/dự-án
```
Script **chép nếu chưa có** (không ghi đè file sẵn có): `AGENTS.md`, `CLAUDE.md`, `.gitattributes`, `.claude/` (settings, hooks, agents, skills), `scripts/` (`gate.sh`, `jobs.py`), `git-hooks/`, `.github/` (PR template, ruleset, workflow CI, `lint/requirements.txt`, `dependabot.yml`), `docs/` (5 tài liệu cốt lõi + mẫu); **tạo** `PROGRESS.md`, sổ nợ review `DEBT.md` trống và `.baseline-installed` (dấu hiệu dự án đích) cho dự án; và cài git hook (`commit-msg`, `pre-push`) vào `.git/hooks` nếu dự án chưa có hook riêng và chưa đặt `core.hooksPath` (kể cả toàn cục — khi đó không đụng tới). `--plan` để xem trước, không ghi gì.

## Sau khi cài
1. Thêm lệnh test/lint của dự án vào hàm `project_checks` trong `scripts/gate.sh` (CI gọi đúng script này) và cập nhật mục **Lệnh** trong `AGENTS.md`. Các phần `shell`/`lint`/`test` sẵn có chỉ kiểm file của Baseline (nhận diện bằng dòng `# baseline-file: base-ai-coding`; luật nới chỉ áp dụng khi có `.baseline-installed` do `install.sh` ghi — đừng xoá file này) — `tests/`, script và agent riêng của dự án không bị đụng, kể cả file trùng tên như `scripts/install.sh` (agent thiếu `maxTurns` chỉ bị cảnh báo).
2. Kiểm tra hook Git theo hướng dẫn bên dưới và chạy `bash scripts/gate.sh config` để xác nhận đăng ký Claude Code cấp repo.
3. GitHub: mở một PR để CI chạy; khi `quality`, `pr-title`, `gitleaks` đều xanh thì import `.github/rulesets/main.json` (Settings → Rules) — import trước khi có check sẽ chặn mọi PR. **Tắt** "Allow auto-merge", chỉ bật squash merge; bật secret scanning + push protection. `codeql.yml` (SAST, không phải check bắt buộc) cần code scanning: repo công khai có sẵn; repo riêng tư cần GitHub Code Security, không có thì xoá workflow này hoặc sửa `languages` theo stack.
4. Chế độ quyền: `.claude/settings.json` **cho phép mọi lệnh Bash và thao tác file không hỏi**; hàng rào còn lại là `permissions.deny`, hook `pre-bash-guard` (lệnh không đảo ngược, đọc/chép bí mật), `pre-edit-guard` (ghi file bí mật) và `pre-mcp-guard` (tool MCP bật auto-merge hoặc merge PR/MR thiếu `expectedHeadSha`, chỉ với tên tool đã biết) — guard là lớp chặn theo mẫu chuỗi, không phải sandbox. Muốn được hỏi trước: bỏ `"Bash"` khỏi `permissions.allow` và/hoặc bật `BASELINE_EDIT_GUARD_ASK=1`. Phiên tự hành chọn **Auto** (`claude --permission-mode auto`); việc lớn bắt đầu ở Plan Mode.
5. Thử: mở phiên mới, hook SessionStart phải in 4 mục PROGRESS.
6. Dùng Codex: `python3 scripts/sync_codex.py` sinh `.agents/skills/` và `.codex/agents/*.toml` từ `.claude/` (không ghi `model`, Codex dùng model của phiên); commit cả bản sinh. Từ đó `gate.sh config` đỏ khi bản sinh lệch nguồn — sửa `.claude/` rồi chạy lại. Bản sinh gồm `.codex/hooks.json`: PreToolUse (`Bash`, `apply_patch`, MCP có `merge`) gọi `.claude/hooks/codex-adapter.py`, chạy đúng `pre-bash-guard`/`pre-edit-guard`/`pre-mcp-guard` (`ask` đổi thành `deny` vì Codex chưa hỗ trợ `ask`). Codex chỉ chạy hook dự án sau khi bạn **tin cậy** bằng `/hooks` (theo hash — đổi file phải tin cậy lại); chưa tin cậy thì không có guard, chỉ còn sandbox/approval của Codex, CI và ruleset. Guard phía Codex là lớp mẫu chuỗi như phía Claude, fail-open khi payload lạ hoặc thiếu git/python3/adapter (lệnh hook luôn exit 0). Giới hạn đã biết: `write_stdin` vào phiên TTY (`exec_command` với `tty`) không phát PreToolUse nên guard không thấy lệnh gõ vào đó; lệnh `apply_patch <<EOF` chạy qua Bash được xét cả lệnh lẫn từng file trong patch.

## Tích hợp hook vào dự án hiện hữu

- **Claude Code.** Nếu installer giữ `.claude/settings.json`, đối chiếu các mục được báo với file cùng tên trong repo nguồn. Thêm từng đăng ký vào sự kiện và matcher tương ứng, giữ các mục hiện có. Với wrapper tùy biến, kiểm tra thủ công script được gọi và hành vi trong một phiên Claude. Chạy lại `bash scripts/gate.sh config` để xem phần còn thiếu. `--plan` dự báo các file sẽ chép và giữ nguyên đích.
- **Git.** Chạy `git config --show-origin --get core.hooksPath` và `git rev-parse --git-path hooks` để xác định cơ chế đang dùng. Nếu đã có hook riêng, tích hợp các bước Baseline vào thư mục hoặc trình quản lý hiện tại. Hook `commit-msg` nhận đường dẫn file thông điệp qua đối số đầu tiên. Hook `pre-push` nhận đối số của Git và danh sách ref qua stdin. Khi gọi nhiều hook `pre-push`, lưu stdin một lần và cung cấp lại toàn bộ dữ liệu cho từng hook. Dừng khi bất kỳ hook nào trả lỗi. Sau khi đối chiếu các hook đang hoạt động, có thể chủ động chuyển toàn bộ sang thư mục quản lý trong repo bằng `git config --local core.hooksPath git-hooks`.
- **CI.** Đối với bản cài có workflow riêng, áp dụng thay đổi trigger `pull_request` trong `ci.yml`, `pr-title.yml` và `secret-scan.yml` để nhận PR vào mọi nhánh đích. Trên PR vào nhánh mặc định, dùng `gh pr checks <số-PR>` xác minh cả `quality`, `pr-title` và `gitleaks` trước khi nhập ruleset. Với Git hook ở repo dùng tên như `trunk`, đặt `BASELINE_MAIN_BRANCH=trunk` trong môi trường chạy hook.

## Yêu cầu
bash, git, python3 ≥ 3.10 (chỉ thư viện chuẩn), `gh` cho thao tác PR; ruff (tuỳ chọn ở máy, bắt buộc ở CI — phiên bản ghim ở `.github/lint/requirements.txt`, Dependabot nâng).

## Gỡ/chỉnh
Mọi thứ là file thường trong repo — sửa hoặc xoá được. Hook lỗi payload thì fail-open (không chặn nhầm).
