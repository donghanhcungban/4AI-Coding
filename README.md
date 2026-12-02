# Base-AI-Coding

Bộ nền tối thiểu dùng chung cho Claude Code và Codex, do **Đồng Hành Cùng Bạn** (donghanhcungban) phát triển. Gồm luật agent, guard lệnh và bí mật, Git hooks, cổng chất lượng dùng chung cho máy cục bộ và CI, và checkpoint để nối phiên.

A minimal baseline for Claude Code and Codex with shared instructions, guard hooks, a Git and CI quality gate, and session checkpoints.

## Cài vào dự án / Install

Yêu cầu Bash, Git và Python 3.10 trở lên.

```bash
git clone https://github.com/donghanhcungban/Base-AI-Coding.git /tmp/base-ai-coding
bash /tmp/base-ai-coding/scripts/install.sh /đường/dẫn/dự-án --plan
```

Bỏ `--plan` để cài. Installer giữ các tệp có sẵn. Sau khi cài, điền lệnh dự án vào `project_checks` trong `scripts/gate.sh` và chạy `bash scripts/gate.sh`. Xem [hướng dẫn cài, tích hợp hook và bật ruleset](docs/cai-dat.md).

## Phát triển / Develop

Chạy `bash scripts/gate.sh`. Repo nguồn yêu cầu coverage 100% dòng và nhánh Python và 100% dòng thực thi Bash/Git hooks. Cài phụ thuộc Python từ `.github/lint/requirements.txt` và `.github/coverage/requirements.txt`, sau đó chạy `bash scripts/gate.sh coverage`. Trên Linux có Kcov 43, chạy `python3 .github/coverage/bash_report.py`.

- [Luật agent](AGENTS.md) · [Git và merge](docs/git-merge.md) · [Vòng đời context](docs/context-lifecycle.md) · [Sàn kỹ thuật](docs/san-co-ban.md)
- [Đóng góp](CONTRIBUTING.md) · [Quy tắc ứng xử](CODE_OF_CONDUCT.md) · [Báo lỗi bảo mật](SECURITY.md) · [Giấy phép MIT](LICENSE)
