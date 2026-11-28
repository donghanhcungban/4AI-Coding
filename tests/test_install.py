"""Smoke test scripts/install.sh: cài vào dự án trống, cổng của dự án đích phải xanh. Chạy: python3 -m unittest discover -s tests"""
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(ROOT, "scripts", "install.sh")
BASH = shutil.which("bash")


def sh(*args, cwd=None, env=None):
    return subprocess.run(list(args), cwd=cwd, env=env, capture_output=True, text=True, check=False)


class Install(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dst = os.path.join(self.tmp.name, "du-an")
        os.makedirs(self.dst)
        sh("git", "init", "-q", "-b", "main", self.dst)

    def test_plan_writes_nothing(self):
        p = sh(BASH, INSTALL, self.dst, "--plan")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("chép       : AGENTS.md", p.stdout)
        self.assertEqual(sorted(os.listdir(self.dst)), [".git"])

    def test_install_then_gate_green_and_idempotent(self):
        p = sh(BASH, INSTALL, self.dst)
        self.assertEqual(p.returncode, 0, p.stderr)
        for rel in ["AGENTS.md", "PROGRESS.md", ".claude/settings.json", "scripts/gate.sh", ".github/workflows/ci.yml"]:
            self.assertTrue(os.path.exists(os.path.join(self.dst, rel)), rel)
        self.assertTrue(os.access(os.path.join(self.dst, ".git", "hooks", "commit-msg"), os.X_OK))
        with open(os.path.join(self.dst, "PROGRESS.md"), encoding="utf-8") as f:
            progress = f.read()
        self.assertIn("Nhánh: main", progress)
        # Python riêng của dự án đích trong scripts/ không được làm đỏ lint của Baseline.
        with open(os.path.join(self.dst, "scripts", "app.py"), "w", encoding="utf-8") as f:
            f.write("import os\n")
        env = dict(os.environ)
        env.pop("CI", None)
        g = sh(BASH, "scripts/gate.sh", cwd=self.dst, env=env)
        self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
        again = sh(BASH, INSTALL, self.dst)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertNotIn("chép       :", again.stdout)
        with open(os.path.join(self.dst, "PROGRESS.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), progress)

    def test_missing_target(self):
        self.assertEqual(sh(BASH, INSTALL, os.path.join(self.tmp.name, "khong-co")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
