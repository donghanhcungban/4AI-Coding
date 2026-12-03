# Git và merge

## Mô hình
- **Trunk-based**: `main` luôn phát hành được; nhánh sống ngắn (giờ–vài ngày) qua PR. Việc dở giấu sau feature flag, không dùng nhánh dài.
- **Squash merge** (một PR = một commit): lịch sử tuyến tính. Tắt merge commit và rebase-merge ở Settings/ruleset.
- **Conventional Commits** cho cả tiêu đề PR lẫn commit: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`, `ci:`; subject ≤ 100 ký tự. Squash lấy **tiêu đề PR**.
- **PR nhỏ**: ≤ ~400 dòng (cảnh báo), > 1000 dòng thì chia. Refactor tách khỏi feature/fix.
- **Approval**: 0 nếu repo một người (GitHub không cho tự duyệt → 1 approval khoá vĩnh viễn); ≥ 1 khi có người thứ hai.

## Luật cứng (hook chặn)
Không: force-push (kể cả `--force-with-lease`), đẩy thẳng `main`, xoá nhánh từ xa qua push, `--no-verify`, bật auto-merge, `gh pr merge --admin`. Hook local là tiện ích, **CI/ruleset là cổng thật** (`--no-verify` vẫn tồn tại với người).

## Quy trình một lát
1. Nhánh ngắn `feat/<mảng>` → commit nhỏ → chạy cổng cục bộ (test/lint).
2. Mở PR **nháp** (`gh pr create --draft`) ngay khi cổng xanh; chờ CI thì làm lát độc lập kế tiếp ở nhánh/worktree khác — không ngồi chờ.
3. PR đáy (nhánh đích của PR khác) còn chờ → không mở PR lát kế; chỉ PR số nhỏ nhất cùng nhánh đích mới `gh pr ready`. Merge FIFO.
4. Khi đủ điều kiện, agent **tự merge ngay** (người dùng đặt 2026-11-28; không hỏi lại), **ghim head**:
```bash
gh pr merge <N> --squash --match-head-commit <SHA-head-đã-kiểm>
```
Ghim head đảm bảo không merge nhầm commit mới đẩy sau khi đã kiểm/review.

## Điều kiện merge (một bảng duy nhất)
| Điều kiện | Mức thấp | Mức trung bình | Mức cao |
|---|---|---|---|
| CI xanh ở head | ✔ | ✔ | ✔ |
| Tự rà diff | ✔ | ✔ | ✔ |
| Review 1 lần ở đúng head | — | nên có (bỏ qua thì ghi 🟢 "chưa review" vào `DEBT.md`) | **bắt buộc**, người rà mạnh hơn người viết |
| Người merge | agent tự merge khi đạt | agent tự merge khi đạt | agent tự merge khi đạt (người muốn chặn: review REQUEST CHANGES hoặc ruleset bắt duyệt) |

- **Thấp**: không đường nhạy cảm, ≤ 150 dòng, một gói, có test.
- **Trung bình**: đổi cổng/CI, phụ thuộc, container, > 150 dòng, nhiều gói, đổi code không đổi test.
- **Cao**: xác thực, phân quyền, thanh toán, mật mã, bí mật, PII, schema/migration, hook/workflow/ruleset.
- Review **một lần**: 🔴 phải sửa trước merge; 🟡/🟢 chưa sửa thì ghi nợ vào `DEBT.md`; đạt ngưỡng 10 🟡 hoặc 30 🟢 thì sửa toàn bộ nợ mở mọi mức trước việc mới (`AGENTS.md` §2b). Push thêm commit → head đổi → review lại phần delta.
- **Không làm cổng xanh bằng cách nới cấu hình** (skip test, hạ ngưỡng). Chạm CI/hook thì nêu lý do trong PR.
- Kiểm REQUEST CHANGES bằng review **mới nhất của từng người**, không dựa vào `reviewDecision` (rỗng khi ruleset không bắt duyệt): `gh api repos/<owner>/<repo>/pulls/<N>/reviews --jq 'map(select(.state != "COMMENTED")) | group_by(.user.login) | map(last.state)'` không được chứa `CHANGES_REQUESTED`.
- CI đỏ ≠ merge. Nhánh tụt: cập nhật rồi chạy lại CI, không merge mù.

## Bẫy
- Đổi tên job CI mà quên ruleset → required check không bao giờ xuất hiện, `main` khoá vĩnh viễn.
- PR một commit không conventional + squash lấy message commit → CHANGELOG sai: lint cả tiêu đề PR lẫn commit.
- Hook pre-commit nặng (> 10 giây) → thành thói quen `--no-verify`; việc nặng để CI.
- "Allow merge commits" còn bật → một lần bấm nhầm là lịch sử phi tuyến.
- `strict` (nhánh phải up-to-date) với nhiều PR mở → mỗi merge bắt PR khác chạy lại CI; dùng merge FIFO.
