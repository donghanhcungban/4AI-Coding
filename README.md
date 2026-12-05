# Base-AI-Coding

Bộ nền cho Claude Code và Codex của **Đồng Hành Cùng Bạn**. Hai công cụ dùng chung hướng dẫn, guard cho thao tác nhạy cảm và cổng kiểm chạy trên máy cục bộ lẫn GitHub Actions.

Codex, Claude Code và Gemini CLI dùng chung [luật chọn model cho kế hoạch, thực thi và tư vấn](docs/dieu-phoi.md). Hook công cụ AI được cấu hình cho Codex và Claude Code.

## Cài vào dự án

Yêu cầu Bash, Git và Python 3.10 trở lên.

```bash
git clone https://github.com/donghanhcungban/Base-AI-Coding.git
bash Base-AI-Coding/scripts/install.sh /đường/dẫn/dự-án --plan
```

Bỏ `--plan` để cài hoặc bổ sung luật điều phối vào dự án đã có chỉ dẫn riêng. Điền lệnh test và lint của dự án vào `project_checks` trong `scripts/gate.sh`. Xem [cách tích hợp hook, chạy cổng kiểm và bật ruleset](docs/cai-dat.md).

Để chạy một tác vụ qua nhiều lượt trong cùng phiên, xem [mẫu `/goal`, cách giữ prompt cache và đo token](docs/phien-dai.md).

## Kiểm tra repo nguồn

```bash
python3 -m pip install -r .github/lint/requirements.txt
bash scripts/gate.sh
```

[Đóng góp](CONTRIBUTING.md) · [Báo lỗi bảo mật](SECURITY.md) · [Giấy phép MIT](LICENSE)
