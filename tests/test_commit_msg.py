# baseline-file: base-ai-coding
"""Kiểm commit-msg và pre-push. Chạy: python3 -m unittest discover -s tests"""
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, "git-hooks", "commit-msg")
PRE_PUSH = os.path.join(ROOT, "git-hooks", "pre-push")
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
        self.assertEqual(self.run_hook("thêm x"), 1)
        self.assertEqual(self.run_hook("feature: x"), 1)

    def test_git_generated_subjects(self):
        for subject in ("Merge branch 'a'", "Revert \"đổi trước đó\"", "fixup! feat: x", "squash! feat: x"):
            with self.subTest(subject=subject):
                self.assertEqual(self.run_hook(subject), 0)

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


class PrePush(unittest.TestCase):
    def setUp(self):
        repo = tempfile.TemporaryDirectory()
        self.addCleanup(repo.cleanup)
        self.repo = repo.name
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        for name in ("BASELINE_MAIN_BRANCH", "BASE_MAIN_BRANCH"):
            self.env.pop(name, None)
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.test",
                        GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.test")
        self.git("init", "--quiet", "--object-format=sha1", "-b", "main")
        self.git("commit", "--quiet", "--allow-empty", "-m", "test: commit gốc")
        self.base = self.git("rev-parse", "HEAD")
        self.git("commit", "--quiet", "--allow-empty", "-m", "test: commit tiếp nối")
        self.head = self.git("rev-parse", "HEAD")
        self.zero = "0" * len(self.head)

    def git(self, *args):
        completed = subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True,
                                   capture_output=True, text=True)
        return completed.stdout.strip()

    def record(self, branch, local_sha, remote_sha):
        local_ref = "(delete)" if local_sha == self.zero else "refs/heads/main"
        return f"{local_ref} {local_sha} refs/heads/{branch} {remote_sha}\n"

    def run_hook(self, *records, **settings):
        return subprocess.run([BASH, PRE_PUSH, "origin", "unused"], cwd=self.repo,
                              env=dict(self.env, **settings), input="".join(records),
                              capture_output=True, text=True, check=False)

    def test_default_branches_are_protected(self):
        for branch in ("main", "master"):
            with self.subTest(branch=branch):
                result = self.run_hook(self.record(branch, self.head, self.zero))
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(f"không đẩy thẳng {branch}", result.stderr)

    def test_configured_default_and_legacy_setting(self):
        for settings in ({"BASELINE_MAIN_BRANCH": "trunk", "BASE_MAIN_BRANCH": "main"},
                         {"BASE_MAIN_BRANCH": "trunk"}):
            with self.subTest(settings=settings):
                result = self.run_hook(self.record("trunk", self.head, self.zero), **settings)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("không đẩy thẳng trunk", result.stderr)
                result = self.run_hook(self.record("main", self.head, self.zero), **settings)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_accepts_new_and_fast_forward_refs(self):
        result = self.run_hook(self.record("topic", self.head, self.zero), self.record("other", self.head, self.base))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")

    def test_push_to_sha256_remote(self):
        with tempfile.TemporaryDirectory() as fixture:
            local = os.path.join(fixture, "local")
            remote = os.path.join(fixture, "remote")
            git = ("git", "-c", f"core.hooksPath={os.path.dirname(PRE_PUSH)}")
            for options, path in ((("-b", "main"), local), (("--bare",), remote)):
                subprocess.run([*git, "init", "-q", "--object-format=sha256", *options, path],
                               env=self.env, check=True, capture_output=True)
            subprocess.run([*git, "commit", "-qm", "test: tạo lịch sử", "--allow-empty"],
                           cwd=local, env=self.env, check=True, capture_output=True)

            def push(*args):
                return subprocess.run([*git, "push", remote, *args], cwd=local, env=self.env,
                                      capture_output=True, text=True, check=False)

            created = push("HEAD:refs/heads/topic")
            self.assertEqual(created.returncode, 0, created.stderr)
            blocked_main = push("HEAD:refs/heads/main")
            self.assertEqual(blocked_main.returncode, 1, blocked_main.stderr)
            self.assertIn("không đẩy thẳng main", blocked_main.stderr)
            deleted = push(":refs/heads/topic")
            self.assertEqual(deleted.returncode, 1, deleted.stderr)
            self.assertIn("không xoá nhánh từ xa topic", deleted.stderr)
            result = subprocess.run(["git", "-C", remote, "show-ref", "--verify", "refs/heads/topic"],
                                    env=self.env, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(result.stdout.split()[0]), 64)

    def test_rejects_deletion_missing_commit_and_non_fast_forward(self):
        missing = "1" * len(self.head)
        result = self.run_hook(self.record("deleted", self.zero, self.base),
                               self.record("missing", self.head, missing),
                               self.record("rewound", self.base, self.head),
                               self.record("allowed", self.head, self.base))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("không xoá nhánh từ xa deleted", result.stderr)
        self.assertIn(f"chưa có commit đích {missing} của missing", result.stderr)
        self.assertIn("đẩy đè rewound (không fast-forward)", result.stderr)
        self.assertNotIn("allowed", result.stderr)


if __name__ == "__main__":
    unittest.main()
