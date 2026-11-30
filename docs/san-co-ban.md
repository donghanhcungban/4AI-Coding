# Sàn cơ bản — mọi phần mềm đều cần

> Rút gọn từ `framework/01-baseline` của X-Templates (MIT, xem `NOTICE`): tám nhóm sàn, trung lập stack — web, mobile,
> CLI, thư viện, data/ML, agent đều phải đạt. Dự án có sẵn: rà danh sách này **trước** mọi thứ khác, vì đa số lỗ hổng vận
> hành thật nằm ở sàn (bí mật trong repo, CI xanh rỗng, runtime hết hỗ trợ, log có token). Mỗi mục chỉ tick khi có bằng
> chứng máy (`→ Kiểm`), không tick theo lời khai (AGENTS.md §2).

## 1. Repo và phiên bản
- Mọi mã, cấu hình, migration, script CI nằm trong Git có remote. `.gitignore` theo stack (không artefact build, `.env*` thật). → Kiểm: `git ls-files | grep -E '(^|/)(node_modules|\.venv|dist)/|\.env$'` rỗng.
- `.gitattributes` có `* text=auto`, script shell `eol=lf`; `LICENSE` ở gốc (repo riêng ghi "Proprietary").
- Commit theo Conventional Commits; một nguồn phiên bản duy nhất (SemVer/CalVer) + tag; `CHANGELOG.md` theo Keep a Changelog. → Kiểm: `git-hooks/commit-msg`, job `pr-title`.

## 2. Cổng chất lượng
- Năm lệnh chuẩn `format · lint · typecheck · test · build` khai báo ở **một** nơi máy đọc được (ở đây: `project_checks` trong `scripts/gate.sh`), không chỉ trong văn xuôi README.
- Lint 0 cảnh báo; type-checker chế độ nghiêm nếu ngôn ngữ có; test tất định (không giờ thật, mạng thật, thứ tự).
- CI chạy lại mọi cổng của hook cục bộ (hook bị `--no-verify` được); nhánh mặc định bắt required check. Dùng **job tổng hợp luôn chạy** (`quality`) để job bị skip không thành "xanh rỗng". → Kiểm: `.github/rulesets/main.json` khớp tên job thật.
- Nới cấu hình để xanh là gian lận: sửa lint/coverage/workflow đi PR riêng, có lý do.

## 3. Bảo mật tối thiểu
- Validate đầu vào ngoài ranh giới tin cậy theo **allowlist** bằng schema runtime.
- Không bí mật trong mã, lịch sử Git, image, log, artefact. → Kiểm: job `gitleaks` (`secret-scan.yml`) + push protection.
- TLS mọi kênh mạng, không tắt xác minh chứng chỉ; không tài khoản mặc định; quyền tối thiểu (không root trong container, token CI `contents: read`).
- Lệnh hệ thống/truy vấn **tham số hoá** (subprocess dạng mảng, không `shell=True`; truy vấn có tham số).
- SAST + SCA trên mỗi PR và theo lịch. → Kiểm: `codeql.yml` (repo này: Python), Dependabot.
- Có kênh báo lỗ hổng (`SECURITY.md`) kèm cam kết phản hồi; dịch vụ bind `127.0.0.1` mặc định.

## 4. Lỗi và log
- Không nuốt lỗi (`except: pass`, `catch {}` rỗng); có handler lỗi toàn cục.
- Phản hồi lỗi cho người dùng không lộ stack trace, SQL, đường dẫn nội bộ; có mã lỗi ổn định.
- Mọi lời gọi ra ngoài (HTTP, CSDL, tiến trình con) có **timeout tường minh**; retry chỉ với thao tác idempotent.
- Dịch vụ chạy dài: log có cấu trúc (JSON/dòng) ra stdout, `timestamp` UTC; **không** ghi mật khẩu, token, chuỗi kết nối, PII.

## 5. Cấu hình và bí mật
- Giá trị đổi theo môi trường đọc từ biến môi trường; validate schema **lúc khởi động**, thiếu/sai → thoát mã ≠ 0.
- Commit `.env.example` liệt kê mọi biến với giá trị giả; dump cấu hình phải che trường bí mật.
- Bí mật không qua tham số dòng lệnh (lộ trong `ps`); mặc định an toàn (`DEBUG` tắt). Bundle client: tách biến công khai/bí mật.

## 6. Tài liệu tối thiểu
- `README.md`: mô tả, yêu cầu môi trường, cài–chạy–test, cấu hình; lệnh trong README được CI chạy thật.
- Quyết định lớn có ADR (`docs/adr/`, skill `/adr`); phần mềm triển khai có runbook (`docs/templates/RUNBOOK.md`).
- Liên kết nội bộ trỏ tới file có thật. → Kiểm: `bash scripts/gate.sh config` (tham chiếu).
- File trạng thái `PROGRESS.md` ≤ 8 KB để phiên sau tiếp tục (AGENTS.md §6).

## 7. Dữ liệu đúng
- Văn bản UTF-8 không BOM; chuỗi người nhập chuẩn hoá **NFC** ở biên trước khi lưu.
- Phân biệt thiếu (`null`) · rỗng (`""`) · `0/false`; không dùng `or`/`||` làm mặc định cho số.
- Tiền **không bao giờ float** (số nguyên đơn vị nhỏ nhất + mã ISO 4217); thời gian lưu UTC, RFC 3339.
- Ghi có thể bị gửi lại (đơn hàng, webhook, job, tool của agent) phải idempotent; thao tác nhiều bước là tất cả hoặc không.

## 8. Phụ thuộc
- Manifest + **lockfile commit**; CI cài đóng băng (`npm ci`, `--frozen-lockfile`, `uv sync --locked`).
- Runtime trong cửa sổ hỗ trợ bảo mật, ghim phiên bản; quét lỗ hổng mỗi PR + hằng tuần, high/critical chặn merge.
- License mọi phụ thuộc nằm trong allowlist; trước khi thêm gói mới kiểm bảo trì, license, telemetry (skill `/research`).
- Cập nhật tự động có nhịp (Dependabot/Renovate, gồm `github-actions`); action/image/binary ghim theo SHA/checksum.
