# baseline-file: base-ai-coding
"""Kiểm git-hooks/commit-msg. Chạy: python3 -m unittest discover -s tests"""
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, "git-hooks", "commit-msg")
BASH = shutil.which("bash")
VN = "docs: cập nhật mô tả lớp hỏi của hook chặn ghi, sửa đếm ký tự tiếng Việt có dấu"  # 82 ký tự, > 100 byte


class CommitMsg(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def run_hook(self, subject, path=None):
        msg = os.path.join(self.tmp.name, "MSG")
        with open(msg, "w", encoding="utf-8") as f:
            f.write(subject + "\n\nthân\n")
        env = dict(os.environ, PATH=path) if path else None
        return subprocess.run([BASH, HOOK, msg], capture_output=True, text=True, env=env, check=False).returncode

    def bin_dir(self, python3=None):
        """PATH chỉ có các lệnh hook cần; python3 tuỳ chọn (None = không có)."""
        d = os.path.join(self.tmp.name, "bin")
        os.makedirs(d, exist_ok=True)
        for tool in ("head", "grep", "wc"):
            os.symlink(shutil.which(tool), os.path.join(d, tool))
        if python3:
            p = os.path.join(d, "python3")
            with open(p, "w", encoding="utf-8") as f:
                f.write(python3)
            os.chmod(p, 0o755)
        return d

    def test_format(self):
        self.assertEqual(self.run_hook("feat(api): thêm x"), 0)
        self.assertEqual(self.run_hook("Merge branch 'a'"), 0)
        self.assertEqual(self.run_hook("thêm x"), 1)
        self.assertEqual(self.run_hook("feature: x"), 1)

    def test_length_counts_characters(self):
        self.assertGreater(len(VN.encode()), 100)
        self.assertEqual(self.run_hook(VN), 0)
        self.assertEqual(self.run_hook("fix: " + "a" * 95), 0)
        self.assertEqual(self.run_hook("fix: " + "a" * 96), 1)

    def test_no_python3_still_checks(self):
        d = self.bin_dir()
        self.assertEqual(self.run_hook("fix: " + "a" * 96, path=d), 1)
        self.assertEqual(self.run_hook("fix: " + "a" * 95, path=d), 0)

    def test_garbage_count_fails_closed(self):
        d = self.bin_dir(python3="#!/bin/sh\necho oops\n")
        self.assertEqual(self.run_hook("fix: ngắn", path=d), 1)


if __name__ == "__main__":
    unittest.main()
