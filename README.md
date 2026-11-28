# 4AI-Coding

Dự án mã nguồn mở của **Đồng Hành Cùng Bạn** (donghanhcungban). / An open-source project by donghanhcungban.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Giới thiệu / About

_Mô tả ngắn về dự án tại đây. / Add a short project description here._

## Bắt đầu / Getting started

```bash
git clone https://github.com/donghanhcungban/4AI-Coding.git
cd 4AI-Coding
```

## Nền tảng cho Claude Code / Claude Code foundation

**Baseline** — bộ nền tảng cơ bản cho dự án dùng AI coding, rút gọn từ X-Templates (MIT): cài đặt, tối ưu token, git/merge, điều phối, phân bổ tài nguyên.

| Chủ đề | Tài liệu |
|---|---|
| Luật vận hành agent | [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md) |
| Cài đặt | [docs/cai-dat.md](docs/cai-dat.md) · `bash scripts/install.sh <dự-án>` |
| Tối ưu token/context | [docs/toi-uu-token.md](docs/toi-uu-token.md) |
| Git, merge | [docs/git-merge.md](docs/git-merge.md) |
| Điều phối subagent | [docs/dieu-phoi.md](docs/dieu-phoi.md) |
| Phân bổ tài nguyên | [docs/phan-bo-tai-nguyen.md](docs/phan-bo-tai-nguyen.md) |
| 12 nguyên tắc bất biến | [docs/nguyen-tac.md](docs/nguyen-tac.md) |
| Mẫu PLAN/SPEC/POST-MORTEM/RUNBOOK/ADR | [docs/templates/](docs/templates/) |

Gồm 8 agent (`explore`, `researcher`, `executor-mech`, `executor`, `executor-deep`, `reviewer`, `reviewer-alt`, `acceptance-author`), 10 skill (`/handover` `/review` `/gate` `/debug` `/tdd` `/research` `/adr` `/incident` `/upgrade` `/migrate-db`), hook chặn lệnh nguy hiểm + chặn ghi/đọc bí mật (lớp hỏi khi nới cấu hình: tắt mặc định, bật bằng `BASELINE_EDIT_GUARD_ASK=1`), CI (`quality`, `pr-title`, `gitleaks`).

## Đóng góp / Contributing

Mọi đóng góp đều được hoan nghênh! Xem [CONTRIBUTING.md](CONTRIBUTING.md) và [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
Contributions are welcome — see the files above.

## Bảo mật / Security

Xem [SECURITY.md](SECURITY.md).

## Giấy phép / License

Phát hành theo [MIT License](LICENSE).

## Liên hệ / Contact

Email: liendv@live.com
