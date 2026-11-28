#!/usr/bin/env python3
# baseline-file: base-ai-coding
"""In số worker song song nên dùng cho tác vụ nặng (test/build) mà KHÔNG chiếm hết máy.

Công thức (rút gọn từ X-Templates ADR-0112/0113, không dùng khay/lease):
  n       = số nhân hiệu dụng (affinity, cắt theo quota cgroup v2 nếu có)
  reserve = ceil(n/8)         # chừa cho hook, phiên tương tác, hệ điều hành
  usable  = n - reserve
  cap     = ceil(2*usable/3)  # một việc không giữ quá 2/3 ngân sách
  busy    = loadavg 1 phút (nhân đang bận bởi tiến trình khác)
  jobs    = clamp(min(cap, usable - round(busy)), 1, cap)
Ghi đè: BASELINE_JOBS=<số> (cố định) · BASELINE_CPU_RESERVE=<số nhân chừa> · BASELINE_RAM_PER_WORKER=<MiB> (giảm jobs theo RAM trống).
Dùng:  xargs -P "$(python3 scripts/jobs.py)" ...   |   pytest -n "$(python3 scripts/jobs.py)"
"""
import math
import os
import sys


def effective_cpus() -> int:
    try:
        n = len(os.sched_getaffinity(0))
    except AttributeError:
        n = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            quota, period = f.read().split()[:2]
        if quota != "max":
            n = min(n, max(1, int(int(quota) / int(period))))
    except (OSError, ValueError):
        pass
    return max(1, n)


def mem_available_mib() -> int | None:
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) // 1024
    except (OSError, ValueError):
        pass
    return None


def compute() -> int:
    if os.environ.get("BASELINE_JOBS", "").isdigit():
        return max(1, int(os.environ["BASELINE_JOBS"]))
    n = effective_cpus()
    res = os.environ.get("BASELINE_CPU_RESERVE", "")
    reserve = int(res) if res.isdigit() else (0 if n == 1 else math.ceil(n / 8))
    usable = max(1, n - min(reserve, n - 1))
    cap = max(1, math.ceil(2 * usable / 3))
    try:
        busy = round(os.getloadavg()[0])
    except (AttributeError, OSError):
        busy = 0
    jobs = max(1, min(cap, usable - busy))
    ram = os.environ.get("BASELINE_RAM_PER_WORKER", "")
    avail = mem_available_mib()
    if ram.isdigit() and int(ram) > 0 and avail is not None:
        jobs = max(1, min(jobs, (avail - 512) // int(ram)))  # chừa 512 MiB
    return jobs


if __name__ == "__main__":
    print(compute())
    sys.exit(0)
