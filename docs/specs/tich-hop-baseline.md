# Đặc tả tích hợp Baseline vào dự án có sẵn

**Trạng thái:** Đề xuất để duyệt thiết kế. Các tiêu chí S-01 đến S-12 là điều kiện nghiệm thu của các PR triển khai sau này.

Người dùng chính là người bảo trì cài Baseline vào repo đã có cấu hình Claude Code, Git hooks hoặc nhánh mặc định riêng. Sau khi cài, họ cần biết hook nào đã được đăng ký, hook riêng nào Git đang dùng và PR nào sẽ nhận đủ ba check bắt buộc.

## 1. Xác minh đăng ký hook Claude Code

**Hiện trạng.** Installer giữ file `.claude/settings.json` của dự án. Gate hiện kiểm cú pháp JSON. Một file chỉ có trường `env` thỏa phép kiểm này dù các script vừa chép chưa được đăng ký. [Installer](../../scripts/install.sh) · [Gate](../../scripts/gate.sh) · [Cấu hình chuẩn](../../.claude/settings.json)

**Hợp đồng.** Đọc `hooks` trong settings của repo dưới dạng dữ liệu. Bảng sau ghi các đăng ký chuẩn tại phiên bản làm gốc cho đặc tả. Mỗi script nằm trong `.claude/hooks/`.

| Sự kiện | Công cụ hoặc phạm vi | Script |
|---|---|---|
| SessionStart | Mọi lần bắt đầu phiên | session-start.sh |
| PreToolUse | Bash | pre-bash-guard.py |
| PreToolUse | Edit, Write, MultiEdit, NotebookEdit | pre-edit-guard.py |
| PreToolUse | Tool MCP có `merge` trong tên (`mcp__.*[Mm]erge.*`) | pre-mcp-guard.py |
| PreCompact | Mọi lần trước nén | pre-compact.sh |
| PostCompact | Mọi lần sau nén | post-compact.sh |
| SubagentStop | Mọi subagent dừng (chỉ xét `executor*`) | subagent-stop.py |

Codex (ngoài phạm vi bộ kiểm trên): `.codex/hooks.json` do `scripts/sync_codex.py` sinh, PreToolUse `^(Bash|apply_patch|mcp__.*[Mm]erge.*)$` → `codex-adapter.py`; `sync_codex.py --check` trong `gate.sh config` khoá nội dung.

- Một đăng ký đạt khi đúng sự kiện, đúng phạm vi matcher, có hook kiểu `command` gọi trực tiếp script chuẩn và script tồn tại. Dùng danh sách token lệnh chuẩn của Baseline, gồm cả trình thông dịch, cờ và đường dẫn theo `CLAUDE_PROJECT_DIR`. Chấp nhận khác biệt khoảng trắng, cách đặt nháy tương đương và thứ tự các tên công cụ trong matcher. Phân tích tĩnh, không chạy lệnh trong settings.
- Chấp nhận các đăng ký bổ sung và thứ tự khác trong mảng. Một wrapper hoặc matcher tùy biến mà bộ kiểm không nhận diện được phải được ghi là *cần đối chiếu thủ công*. Kết quả xác nhận cấu hình cấp repo; việc xác minh hook thực thi trong phiên Claude thực tế là bước kiểm tra vận hành riêng.
- Trong repo nguồn, `bash scripts/gate.sh config` trả 1 nếu thiếu hoặc sai bất kỳ đăng ký chuẩn nào. Trong dự án đã cài, settings hợp lệ nhưng thiếu đăng ký hoặc script thì cảnh báo riêng từng mục. Trường hợp này trả 0 nếu mọi phép kiểm bắt buộc khác đạt. JSON hỏng vẫn là lỗi cấu hình.
- Cả installer và gate dùng chung phép đối chiếu. Khi giữ settings riêng, kết quả cài in sự kiện, matcher, script cần kiểm tra và vị trí hướng dẫn tích hợp. Giữ nguyên nội dung và quyền của file. `--plan` được đọc settings hiện có để dự báo kết quả, phân biệt file sẽ được chép với file thiếu sau cài. Nếu thêm helper, cập nhật danh sách kiểm và danh sách file phân phối của Baseline.

## 2. Bảo toàn Git hooks và hướng dẫn sau cài

**Hiện trạng.** Installer phát hiện `core.hooksPath` và giữ thư mục hook riêng. Hướng dẫn sau cài lại yêu cầu chuyển sang `git-hooks` ở mọi clone. Khi thư mục mới chỉ có `commit-msg` và `pre-push`, Git ngừng tìm `pre-commit` tại thư mục hook cũ. [Hướng dẫn cài](../cai-dat.md) · [Quy ước agent](../../AGENTS.md) · [Hướng dẫn đóng góp](../../CONTRIBUTING.md)

| Trạng thái ở đích | Thông báo và thao tác đề xuất |
|---|---|
| Clone sạch, dùng thư mục hook mặc định | Báo đúng hook Baseline nào đã được cài. Người dùng có thể chủ động chọn quản lý toàn bộ hook bằng thư mục phiên bản hóa của repo. |
| Có `core.hooksPath` cục bộ hoặc toàn cục, kể cả giá trị rỗng | Giữ nguyên cấu hình. Chỉ vị trí cần kiểm tra bằng `git config --show-origin --get core.hooksPath` và `git rev-parse --git-path hooks`. Hướng dẫn tích hợp hai hook Baseline qua cơ chế đang dùng. |
| Dùng thư mục mặc định và đã có hook riêng | Giữ từng hook hiện có, chỉ bổ sung hook Baseline còn thiếu theo hành vi cài hiện hành. Nêu đích danh hook trùng tên cần tích hợp thủ công. |

Cập nhật đồng bộ thông báo của installer, mục lệnh trong AGENTS, hướng dẫn cài và hướng dẫn đóng góp. Lệnh đổi `core.hooksPath` chỉ xuất hiện trong lựa chọn chuyển toàn bộ sang bộ hook phiên bản hóa, sau khi người dùng đã đối chiếu thư mục đang hoạt động. Với hướng dẫn kết hợp hook, ghi rõ `commit-msg` nhận đường dẫn file thông điệp và `pre-push` nhận danh sách ref qua stdin. Giữ mã lỗi chặn của từng hook và bảo đảm mỗi hook cần đọc stdin đều nhận đủ dữ liệu.

## 3. Chạy các check bắt buộc trên PR vào mọi nhánh đích

**Hiện trạng.** Ruleset mẫu áp dụng cho `~DEFAULT_BRANCH`. Các workflow lọc PR theo `main`. Ở repo dùng `trunk` hoặc `master`, khi ruleset này có hiệu lực, PR vào nhánh mặc định có thể bị chặn vì thiếu check. [Ruleset](../../.github/rulesets/main.json) · [CI](../../.github/workflows/ci.yml) · [Tiêu đề PR](../../.github/workflows/pr-title.yml) · [Gitleaks](../../.github/workflows/secret-scan.yml)

Bỏ bộ lọc nhánh đích trong trigger `pull_request` của cả ba workflow. Phạm vi thay đổi là PR vào mọi nhánh, gồm cả nhánh bảo trì. Giữ tên check `quality`, `pr-title`, `gitleaks`, quyền token, SHA action, bước quét và quan hệ phụ thuộc của `quality`. Giữ các loại sự kiện hiện có, bao gồm chạy lại `pr-title` khi sửa tiêu đề. Trigger push vào `main` và lịch quét định kỳ có vòng đời riêng. Các bản cài cũ đã tùy chỉnh workflow cần hướng dẫn sửa ba trigger trong bản của dự án, vì chạy lại installer sẽ giữ file hiện có.

## 4. Tiêu chí nghiệm thu

Các fixture bên dưới là repo tạm, cô lập Git config toàn cục của máy phát triển. Với mỗi ca cài đặt, kiểm mã thoát, nội dung chẩn đoán và trạng thái thực trên đĩa. Bổ sung các ca tự động vào bộ unittest hiện có. Lệnh kiểm chung cho các PR triển khai là `bash scripts/gate.sh`.

| Mã | Thiết lập và thao tác | Kết quả cần chứng minh |
|---|---|---|
| S-01 | Cài vào clone trống, chạy gate config | Exit 0, xác nhận đủ bảy đăng ký và các script tương ứng, không có cảnh báo thiếu hook. |
| S-02 | Ở bản sao nguồn, lần lượt bỏ một đăng ký, đổi sự kiện, thu hẹp matcher, đổi script hoặc làm thiếu script | Mỗi biến thể trả 1 và chỉ ra đăng ký bị ảnh hưởng. Bao gồm ca chỉ hỏng một trong hai matcher PreToolUse. |
| S-03 | Cài vào đích có settings chỉ chứa `env`; chạy lại installer và gate config | Settings giống từng byte qua cả hai lần cài. Chẩn đoán liệt kê đủ bảy đăng ký cần tích hợp. Gate trả 0 khi các kiểm tra khác đạt. |
| S-04 | Ở đích có đăng ký chuẩn cùng hook riêng, đổi thứ tự matcher; sau đó thử wrapper tùy biến | Trường hợp tương đương được công nhận. Wrapper chỉ nhận chẩn đoán cần đối chiếu. Hook riêng vẫn còn trong settings. |
| S-05 | Chạy `--plan` trên đích có settings riêng; sau đó chạy gate config với JSON hỏng | Plan nêu phần cần tích hợp, cây file và Git config giữ nguyên. Gate với JSON hỏng trả 1. |
| S-06 | Đặt `core.hooksPath` ở local, ở global của fixture, rồi thử giá trị rỗng | Installer giữ giá trị và nguồn cấu hình ở từng ca. Thông báo hướng người dùng tích hợp vào cơ chế hiện có. |
| S-07 | Tạo `pre-commit` riêng ghi dấu khi chạy, cài Baseline và thực hiện commit thử | Git vẫn gọi hook cũ, file dấu xuất hiện; tài liệu áp dụng cho ca này hướng tới thư mục hook đang hoạt động. |
| S-08 | Có `commit-msg` riêng ở thư mục mặc định, còn thiếu `pre-push`; chạy installer hai lần | Nội dung và quyền của hook riêng giữ nguyên, `pre-push` được cài một lần, thông báo phân biệt hai kết quả. |
| S-09 | Trên clone sạch, xem thông báo sau cài và chạy Git hook qua commit thử | Người dùng xác định được hook đã cài, lệnh chuyển toàn bộ sang `git-hooks` được trình bày như lựa chọn chủ động. |
| S-10 | Kiểm cấu hình cả ba workflow và ruleset trong cùng bộ test | Từng workflow chấp nhận PR vào `main`, `trunk`, `master` và nhánh bảo trì. Tên ba check khớp ruleset. Cấu hình push và lịch quét vẫn khớp phiên bản trước thay đổi. |
| S-11 | Trong repo GitHub thử nghiệm có workflow đã cập nhật, mở PR hợp lệ vào `main` rồi vào `trunk`; kiểm bằng `gh pr checks <số-PR>` sau khi CI hoàn tất | Cả hai PR có kết quả thật của `quality`, `pr-title`, `gitleaks` trên đúng head. Đính kèm hai URL và SHA vào PR triển khai trước khi hướng dẫn import ruleset. |
| S-12 | Trong PR thử nghiệm, sửa tiêu đề hợp lệ thành sai định dạng, rồi sửa lại | `pr-title` chuyển đỏ rồi xanh. Đẩy tiếp một commit tạo thất bại có kiểm soát trong unittest Baseline của repo thử nghiệm. Job `test` và `quality` đều đỏ trên head mới. |

## 5. Thứ tự giao và xác minh

1. **Đăng ký hook Claude:** sửa phép kiểm cấu hình, gọi lại từ installer và bổ sung S-01 đến S-05. Chạy gate tại repo nguồn và trên fixture dự án đích.
2. **Git hooks:** thống nhất thông báo và tài liệu, bổ sung S-06 đến S-09. Dùng commit thử để xác nhận Git thực sự gọi hook đang hoạt động.
3. **Workflow PR:** chỉnh ba trigger, bổ sung S-10 và ghi bằng chứng S-11, S-12. Trước khi áp dụng ruleset ở dự án đích, xác nhận ba check đã xuất hiện trên PR vào nhánh mặc định của dự án đó.

Mỗi bước có thể review độc lập. Với PR triển khai chạm hook hoặc workflow, áp dụng quy trình review ở đúng head theo [quy tắc Git của repo](../git-merge.md). Nếu phát hiện hồi quy sau khi phát hành, hoàn tác commit của hạng mục bị ảnh hưởng rồi chạy lại các ca tương ứng ở cả nguồn và đích. Bản cài đã tùy chỉnh đối chiếu diff và áp dụng phần liên quan bằng tay.
