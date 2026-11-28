# Cài đặt

## Cài vào dự án của bạn
```bash
git clone https://github.com/donghanhcungban/Base-AI-Coding.git /tmp/base-ai-coding
bash /tmp/base-ai-coding/scripts/install.sh /đường/dẫn/dự-án
```
Script **chép nếu chưa có** (không ghi đè file sẵn có): `AGENTS.md`, `CLAUDE.md`, `.gitattributes`, `.claude/` (settings, hooks, agents, skills), `scripts/` (`gate.sh`, `jobs.py`), `git-hooks/`, `.github/` (PR template, ruleset, workflow CI, `lint/requirements.txt`, `dependabot.yml`), `docs/` (5 tài liệu cốt lõi + mẫu); **tạo** `PROGRESS.md`, sổ nợ review `DEBT.md` trống và `.baseline-installed` (dấu hiệu dự án đích) cho dự án; và cài git hook (`commit-msg`, `pre-push`) vào `.git/hooks` nếu dự án chưa có hook riêng và chưa đặt `core.hooksPath` (kể cả toàn cục — khi đó không đụng tới). `--plan` để xem trước, không ghi gì.

## Sau khi cài
1. Thêm lệnh test/lint của dự án vào hàm `project_checks` trong `scripts/gate.sh` (CI gọi đúng script này) và cập nhật mục **Lệnh** trong `AGENTS.md`. Các phần `shell`/`lint`/`test` sẵn có chỉ kiểm file của Baseline (nhận diện bằng dòng `# baseline-file: base-ai-coding`; luật nới chỉ áp dụng khi có `.baseline-installed` do `install.sh` ghi — đừng xoá file này) — `tests/`, script và agent riêng của dự án không bị đụng, kể cả file trùng tên như `scripts/install.sh` (agent thiếu `maxTurns` chỉ bị cảnh báo).
2. Mỗi bản clone: `git config core.hooksPath git-hooks` (hook dùng chung, có phiên bản).
3. GitHub: mở một PR để CI chạy; khi `quality`, `pr-title`, `gitleaks` đều xanh thì import `.github/rulesets/main.json` (Settings → Rules) — import trước khi có check sẽ chặn mọi PR. **Tắt** "Allow auto-merge", chỉ bật squash merge; bật secret scanning + push protection.
4. Chế độ quyền: `.claude/settings.json` **cho phép mọi lệnh Bash và thao tác file không hỏi**; hàng rào còn lại là `permissions.deny`, hook `pre-bash-guard` (lệnh không đảo ngược, đọc/chép bí mật) và `pre-edit-guard` (ghi file bí mật) — guard là lớp chặn theo mẫu chuỗi, không phải sandbox. Muốn được hỏi trước: bỏ `"Bash"` khỏi `permissions.allow` và/hoặc bật `BASELINE_EDIT_GUARD_ASK=1`. Phiên tự hành chọn **Auto** (`claude --permission-mode auto`); việc lớn bắt đầu ở Plan Mode.
5. Thử: mở phiên mới, hook SessionStart phải in 4 mục PROGRESS.

## Yêu cầu
bash, git, python3 ≥ 3.10 (chỉ thư viện chuẩn), `gh` cho thao tác PR; ruff (tuỳ chọn ở máy, bắt buộc ở CI — phiên bản ghim ở `.github/lint/requirements.txt`, Dependabot nâng).

## Gỡ/chỉnh
Mọi thứ là file thường trong repo — sửa hoặc xoá được. Hook lỗi payload thì fail-open (không chặn nhầm).
