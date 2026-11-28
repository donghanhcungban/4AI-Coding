# Đóng góp / Contributing

Cảm ơn bạn đã quan tâm đến Base-AI-Coding! / Thanks for your interest!

## Cách đóng góp / How to contribute

1. Tìm hoặc tạo [issue](../../issues) mô tả thay đổi. / Find or open an issue first.
2. Fork repo và tạo nhánh ngắn theo loại thay đổi: `git checkout -b feat/ten-ngan` (`fix/…`, `docs/…`).
3. Tích hợp Git hook theo [hướng dẫn cài đặt](docs/cai-dat.md#tích-hợp-hook-vào-dự-án-hiện-hữu). Commit nhỏ theo [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`…). / Small Conventional Commits.
4. Trước khi đẩy, chạy `bash scripts/gate.sh` và `bash scripts/gate.sh coverage`, rồi đo dòng Bash và Git hooks bằng `python3 .github/coverage/bash_report.py` với Kcov. / Run the gates and Bash coverage before pushing.
5. Mở Pull Request (nháp) vào `main`, điền mẫu PR; merge bằng squash. / Open a draft PR against `main`; squash merge.

## Quy tắc / Guidelines

- Tuân thủ [Code of Conduct](CODE_OF_CONDUCT.md).
- Bằng việc đóng góp, bạn đồng ý đóng góp của mình được cấp phép theo [MIT License](LICENSE).
- Không commit bí mật (API key, token, mật khẩu). / Never commit secrets.
