# Base-AI-Coding

Dự án mã nguồn mở của **Đồng Hành Cùng Bạn** (donghanhcungban). / An open-source project by donghanhcungban.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Giới thiệu / About

Bộ nền tảng tối thiểu (**Baseline**) để một dự án làm việc an toàn và tiết kiệm với AI coding agent (Claude Code):
luật vận hành ngắn cho agent, hook chặn hành động không đảo ngược và đọc/ghi bí mật, một cổng chất lượng dùng chung
cho máy cục bộ và CI, ruleset bảo vệ `main`, subagent/skill phân việc theo mức model.

A minimal baseline for working safely with AI coding agents: short agent rules, guard hooks, one shared quality gate
for local and CI, a protected `main`, and model-tiered subagents and skills.

## Bắt đầu / Getting started

Cài vào một dự án có sẵn (chỉ chép file chưa có, không ghi đè):

```bash
git clone https://github.com/donghanhcungban/Base-AI-Coding.git /tmp/base-ai-coding
```

```bash
bash /tmp/base-ai-coding/scripts/install.sh /đường/dẫn/dự-án --plan
```

Bỏ `--plan` để chép thật, rồi làm theo [docs/cai-dat.md](docs/cai-dat.md). Phát triển chính repo này: `bash scripts/gate.sh`.

CI ở repo nguồn yêu cầu coverage 100% dòng và nhánh cho mã Python trong `.claude/hooks/` và `scripts/`. Để đo cục bộ, cài `python3 -m pip install -r .github/coverage/requirements.txt`, rồi chạy `bash scripts/gate.sh coverage`. CI cũng yêu cầu 100% dòng thực thi của Bash và Git hooks. Để đo cục bộ trên Linux, cài Kcov 43 và chạy `python3 .github/coverage/bash_report.py`.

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
| Sàn cơ bản mọi phần mềm (8 nhóm) | [docs/san-co-ban.md](docs/san-co-ban.md) |
| Mẫu PLAN/SPEC/POST-MORTEM/RUNBOOK/ADR | [docs/templates/](docs/templates/) |

Gồm 8 agent (`explore`, `researcher`, `executor-mech`, `executor`, `executor-deep`, `reviewer`, `reviewer-alt`, `acceptance-author`), 10 skill, kèm bản Codex sinh tự động ở `.agents/skills` + `.codex/agents` (`/handover` `/review` `/gate` `/debug` `/tdd` `/research` `/adr` `/incident` `/upgrade` `/migrate-db`), hook chặn lệnh nguy hiểm + chặn ghi/đọc bí mật + chặn bật auto-merge/merge không ghim head qua MCP + đòi exit code trong báo cáo executor (lớp hỏi khi nới cấu hình: tắt mặc định, bật bằng `BASELINE_EDIT_GUARD_ASK=1`), CI (`quality`, `pr-title`, `gitleaks`, `codeql`).

## Đóng góp / Contributing

Mọi đóng góp đều được hoan nghênh! Xem [CONTRIBUTING.md](CONTRIBUTING.md) và [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
Contributions are welcome — see the files above.

## Bảo mật / Security

Xem [SECURITY.md](SECURITY.md).

## Giấy phép / License

Phát hành theo [MIT License](LICENSE).

## Liên hệ / Contact

Email: liendv@live.com
