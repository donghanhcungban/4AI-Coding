# Cài đặt

Từ checkout Base-AI-Coding, chạy `bash scripts/install.sh <dự-án> --plan` để xem danh sách thay đổi. Bỏ `--plan` để cài. Yêu cầu Bash, Git và Python 3.10 trở lên. Cần `gh` khi thao tác PR, ruff khi chạy lint.

Installer chép luật agent, cấu hình và guard Claude/Codex, công cụ checkpoint, cổng kiểm, Git hooks và CI. Script tạo `PROGRESS.md`, `DEBT.md` và `.baseline-installed` cho dự án đích, giữ tệp có sẵn. Dấu `.baseline-installed` giúp cổng nhận biết dự án đích và bỏ qua tệp riêng trùng tên.

1. Thêm lệnh test/lint của dự án vào `project_checks` trong `scripts/gate.sh`. Cập nhật mục **Lệnh** trong `AGENTS.md`. Chạy `bash scripts/gate.sh` từ dự án đích.
2. Tích hợp và kiểm Git hooks cùng hook của agent bạn dùng theo hướng dẫn dưới đây.
3. Trên GitHub, mở PR để xác minh `quality`, `pr-title`, `gitleaks` rồi import `.github/rulesets/main.json`. Chỉ bật squash merge, tắt auto-merge, bật secret scanning và push protection. Điều chỉnh ngôn ngữ của CodeQL theo stack. Repo riêng cần quyền dùng code scanning để chạy workflow này.

## Tích hợp hook vào dự án hiện hữu

- **Claude Code.** Nếu đã có `.claude/settings.json`, gộp các đăng ký hook từ bản nguồn theo đúng sự kiện và matcher. Chạy `bash scripts/gate.sh config` để đối chiếu, sau đó mở phiên mới để kiểm SessionStart. Cấu hình mặc định cho phép Bash và thao tác tệp, với `permissions.deny` và guard theo mẫu. Bỏ `"Bash"` khỏi `permissions.allow` để bật hỏi quyền Bash. Đặt `BASELINE_EDIT_GUARD_ASK=1` nếu muốn hỏi khi sửa phần nhạy cảm như CI hoặc migration.
- **Codex.** Installer chép trực tiếp `.codex/hooks.json`. Nếu đã có tệp này, gộp mục `PreToolUse` của Baseline vào cấu hình hiện tại. Tin cậy hook qua `/hooks` để bật guard. Tệp đổi hash cần được tin cậy lại. Adapter dùng chung guard Bash/Edit/MCP với Claude Code và chuyển quyết định hỏi sang từ chối. Guard nhận dữ liệu qua hook PreToolUse và hoạt động theo mẫu chuỗi. Các đường chạy không phát sự kiện này dựa vào sandbox và quyền của Codex.
- **Git.** Installer chỉ cài `commit-msg` và `pre-push` khi chạy ở gốc repo, không có `core.hooksPath` và hook đích chưa tồn tại. Với cơ chế hook sẵn có, dùng `git config --show-origin --get core.hooksPath` và `git rev-parse --git-path hooks` để xác định nơi tích hợp. Truyền đường dẫn thông điệp qua đối số đầu của `commit-msg`. Truyền đối số Git và toàn bộ stdin cho từng hook `pre-push`, dừng khi có lỗi. Nếu nhánh mặc định tên `trunk`, đặt `BASELINE_MAIN_BRANCH=trunk` cho Git hook.
- **CI.** Với workflow có sẵn, giữ check bắt buộc và áp dụng trigger `pull_request` cho mọi nhánh đích. Xác minh tên check thật trước khi nhập ruleset.

Khi nâng cấp, installer giữ tệp cũ. Gộp các thay đổi trong `AGENTS.md`, `CLAUDE.md`, `scripts/gate.sh` và trình kiểm hook. Gỡ đăng ký `SubagentStop` của Baseline khỏi `.claude/settings.json` trước khi dọn agent, skill và script cũ. Chạy lại cổng cấu hình sau khi tích hợp.
