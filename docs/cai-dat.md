# Cài đặt

Yêu cầu Bash, Git và Python 3.10 trở lên. Từ checkout Base-AI-Coding, chạy `bash scripts/install.sh <dự-án> --plan` để xem trước. Bỏ `--plan` để cài. Installer giữ các tệp đích đã có và báo khi gặp thư mục đích là liên kết tượng trưng.

1. Thay phần mẫu trong `project_checks` ở `scripts/gate.sh` bằng lệnh kiểm thật của dự án. Cài Ruff bằng `python3 -m pip install -r .github/lint/requirements.txt`, rồi chạy `bash scripts/gate.sh`.
2. Tích hợp hook theo hướng dẫn dưới đây. Nếu đã có `.gitignore`, thêm các mẫu cần cho bí mật và trạng thái cục bộ. Chỉ commit `.env.example` với giá trị mẫu.
3. Kiểm tra `quality`, `pr-title` và `gitleaks` trên một PR trước khi nhập `.github/rulesets/main.json` trong Settings → Rules → Rulesets. Nếu dự án đã có CI, gộp bước chạy gate vào luồng hiện tại và đối chiếu tên check bắt buộc.

## Tích hợp hook có sẵn

- **Claude Code.** Gộp các mục `PreToolUse` và `permissions.deny` từ `.claude/settings.json` vào cấu hình hiện tại. Quyền Bash và sửa tệp dùng cơ chế mặc định của Claude Code. Dùng `BASELINE_EDIT_GUARD_ASK=1` nếu muốn guard hỏi khi sửa tệp nhạy cảm như workflow hoặc migration.
- **Codex.** Gộp mục `PreToolUse` từ `.codex/hooks.json`. Chạy trong repo Git và dùng `/hooks` để tin cậy hook, kể cả sau khi nội dung hook thay đổi. Adapter dùng lại guard Claude Code. Guard kiểm theo mẫu và chỉ chạy với sự kiện mà công cụ phát ra. Dùng quyền và sandbox của công cụ để giới hạn truy cập.
- **Git.** Installer thêm `commit-msg` và `pre-push` tại gốc repo khi Git dùng thư mục hook mặc định. Khi đã có hook, dùng `git config --show-origin --get core.hooksPath` và `git rev-parse --git-path hooks` để tìm nơi tích hợp. Chuyển đường dẫn thông điệp cho `commit-msg`. Chuyển đối số và toàn bộ stdin cho `pre-push`. Nếu nhánh chính tên khác `main` hoặc `master`, đặt `BASELINE_MAIN_BRANCH` cho hook.

Sau khi gộp, chạy `bash scripts/gate.sh config` và xem các cảnh báo đăng ký hook.

## Nâng cấp từ bản cũ

Installer giữ cấu hình và dữ liệu hiện có. Gộp hướng dẫn và gate mới, giữ lệnh dự án trong `project_checks`. Đối chiếu quyền Claude Code nếu cấu hình cũ có `permissions.allow` cho Bash hoặc sửa tệp. Gỡ đăng ký `SessionStart`, `PreCompact`, `PostCompact` và `SubagentStop` do Baseline cũ thêm trước khi dọn script tương ứng. Chuyển ghi chú cần giữ từ checkpoint hoặc sổ nợ cũ vào `PROGRESS.md` hoặc issue và giữ `.baseline-state/` ngoài Git.
