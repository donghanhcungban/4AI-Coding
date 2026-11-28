# Cài đặt

## Cài vào dự án của bạn
```bash
git clone https://github.com/donghanhcungban/base4Claude.git /tmp/base4claude
bash /tmp/base4claude/scripts/install.sh /đường/dẫn/dự-án
```
Script **chép nếu chưa có** (không ghi đè file sẵn có): `AGENTS.md`, `CLAUDE.md`, `PROGRESS.md`, `.claude/` (settings, hooks, agents, skills), `scripts/jobs.py`, `.github/` (PR template, ruleset), và cài git hook (`commit-msg`, `pre-push`) nếu dự án chưa có hook riêng. `--plan` để xem trước, không ghi gì.

## Sau khi cài
1. Điền mục **Lệnh** trong `AGENTS.md` (test, lint, cổng trước khi đẩy).
2. Sửa `PROGRESS.md` cho dự án thật.
3. GitHub: import `.github/rulesets/main.json` (Settings → Rules), tạo workflow CI có job tên `quality`, **tắt** "Allow auto-merge", chỉ bật squash merge.
4. Chế độ quyền: phiên Claude Code chạy tự hành chọn **Auto** (`claude --permission-mode auto`); việc lớn bắt đầu ở Plan Mode.
5. Thử: mở phiên mới, hook SessionStart phải in 4 mục PROGRESS.

## Yêu cầu
bash, git, python3 ≥ 3.10 (chỉ thư viện chuẩn), `gh` cho thao tác PR.

## Gỡ/chỉnh
Mọi thứ là file thường trong repo — sửa hoặc xoá được. Hook lỗi payload thì fail-open (không chặn nhầm).
