# Phân bổ tài nguyên

Nhiều phiên/agent cùng chạy test, build, cổng commit trên một máy mà mỗi tiến trình tự lấy `nproc` → tải vọt, hook và phiên tương tác chậm. Nguyên tắc: **tham số suy ra từ số nhân thật, không dùng số cố định; không chiếm hết máy.**

## Hai tầng
**1. Số agent (điều phối)** — xem `dieu-phoi.md`
- Song song ≤ 4 (trần cứng 5), độ sâu lồng = 1, mỗi subagent có `maxTurns`.
- Chỉ tăng số agent khi **số đo** chứng minh có lợi; mặc định một agent.

**2. Số worker (CPU/RAM) cho tác vụ nặng** — `python3 scripts/jobs.py`
```
n       = số nhân hiệu dụng (affinity, cắt theo quota cgroup v2)
reserve = ceil(n/8)            # chừa cho hook, phiên tương tác, OS
usable  = n − reserve
cap     = ceil(2·usable/3)     # một việc không giữ quá 2/3 ngân sách
jobs    = clamp(min(cap, usable − loadavg1), 1, cap)
```
| n | reserve | usable | cap (máy rảnh) |
|---|---|---|---|
| 2 | 1 | 1 | 1 |
| 4 | 1 | 3 | 2 |
| 8 | 1 | 7 | 5 |
| 14 | 2 | 12 | 8 |
| 64 | 8 | 56 | 38 |

Dùng: `xargs -P "$(python3 scripts/jobs.py)"`, `pytest -n "$(python3 scripts/jobs.py)"`, `make -j"$(python3 scripts/jobs.py)"`.

## Ghi đè
| Biến | Ý nghĩa |
|---|---|
| `BASELINE_JOBS=N` | Cố định số worker |
| `BASELINE_CPU_RESERVE=N` | Số nhân chừa |
| `BASELINE_RAM_PER_WORKER=MiB` | Giảm worker theo RAM trống (chừa 512 MiB); thiếu RAM → ít worker hơn |

CI thì dùng `BASELINE_JOBS=$(nproc)` (runner riêng, không cần chừa).

## Luật vận hành
- Việc đang chạy **không co lại** khi việc khác vào; việc mới nhận phần còn lại.
- Hết ngân sách → **chờ lùi dần** (1 s, nhân đôi, trần 30 s), không bỏ qua giới hạn.
- Một việc nặng cùng lúc mỗi máy cho tác vụ ngốn RAM; đo RAM thật trước khi tin ước lượng.
- Lệnh chờ/chạy dài chia lượt ≤ 4 phút (TTL cache subagent 5 phút).
- Ngân sách token/tiền/giờ: xem `toi-uu-token.md` (≥ 80% trần máy → bàn giao; context đầy → checkpoint + nén, làm tiếp).

## Giới hạn của bản rút gọn
`jobs.py` không có khay/lease chung giữa các tiến trình: hai gate khởi động cùng lúc vẫn có thể thấy cùng một `loadavg`. Nếu máy thường có ≥ 3 phiên nặng đồng thời, cần cơ chế lease (khoá file + ghim affinity) như X-Templates ADR-0112/0113. Đo trên workload thật trước khi áp rộng.
