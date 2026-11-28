"""Đo coverage dòng Bash và Git hook trong repo bằng Kcov."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]


def run_tests():
    # Giữ file descriptor của Kcov khi Popen chạy tiến trình Bash con.
    trace_fd = int(os.environ["BASH_XTRACEFD"])
    popen = subprocess.Popen

    def traced_popen(*args, **kwargs):
        kwargs["pass_fds"] = (*kwargs.get("pass_fds", ()), trace_fd)
        return popen(*args, **kwargs)

    with patch.object(subprocess, "Popen", traced_popen):
        unittest.main(module=None, argv=["unittest", "discover", "-s", "tests"])


def verify_reports(report_dir):
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "*.sh", "git-hooks/*"],
        cwd=ROOT, text=True,
    ).split("\0")[:-1]
    report = next(report_dir.glob("*/coverage.json"), None)
    if report is None:
        print("Kcov không tạo báo cáo coverage.json", file=sys.stderr)
        return False
    records = {Path(row["file"]).resolve(): row for row in json.loads(report.read_text())["files"]}
    details = {
        row.attrib["filename"]: row.findall("./lines/line")
        for row in ET.parse(report.with_name("cobertura.xml")).findall(".//class")
    }
    success = bool(tracked)
    total = hit = 0
    for relative in tracked:
        row = records.get(ROOT / relative)
        valid = int(row["total_lines"]) if row else 0
        covered = int(row["covered_lines"]) if row else 0
        total += valid
        hit += covered
        print(f"{relative}: {covered}/{valid}")
        if not valid or covered != valid:
            success = False
            lines = details.get(relative, details.get(str(ROOT / relative), []))
            missing = [line.attrib["number"] for line in lines if int(line.attrib["hits"]) == 0]
            if missing:
                print(f"  Chưa chạy dòng {', '.join(missing)}")
    print(f"Tổng Bash và Git hooks: {hit}/{total} dòng")
    return success


def main():
    with tempfile.TemporaryDirectory(prefix="baseline-kcov-") as temp:
        base = Path(temp).resolve()
        driver = base / "run.sh"
        driver.write_text('#!/bin/bash\n"$@"\n', encoding="utf-8")
        driver.chmod(0o755)
        report = base / "report"
        result = subprocess.run(
            ["kcov", f"--include-path={ROOT}", "--bash-dont-parse-binary-dir", str(report),
             str(driver), sys.executable, __file__, "--run-tests"],
            cwd=ROOT, check=False,
        )
        if result.returncode:
            return result.returncode
        return 0 if verify_reports(report) else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--run-tests"]:
        sys.path.insert(0, str(ROOT))
        run_tests()
    sys.exit(main())
