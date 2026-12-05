# baseline-file: base-ai-coding
"""Kiểm pre-edit-guard.py. Chạy: python3 -m unittest discover -s tests"""
import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUARD = os.path.join(ROOT, ".claude", "hooks", "pre-edit-guard.py")


def run(root, path, ask_on=True, **ti):
    # Lớp hỏi tắt mặc định; các test logic "ask" bật nó lên để vẫn kiểm được luật.
    env = dict(os.environ, CLAUDE_PROJECT_DIR=root, BASELINE_EDIT_GUARD_ASK="1" if ask_on else "0")
    p = subprocess.run([sys.executable, "-I", "-B", GUARD], input=json.dumps({"tool_input": {"file_path": path, **ti}}),
                       capture_output=True, text=True, check=False, env=env)
    out = p.stdout.strip()
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out else None


class EditGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text="x\n"):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def test_deny_secrets(self):
        for rel in [".env", ".env.local", "a/b/server.pem", "secrets/x.txt", "id_rsa", ".npmrc"]:
            with self.subTest(rel=rel):
                self.assertEqual(run(self.root, os.path.join(self.root, rel), content="K=1"), "deny")

    def test_ask_gate_config(self):
        for rel in [".github/workflows/ci.yml", ".claude/settings.json", "ruff.toml", ".github/rulesets/main.json",
                    ".codex/hooks.json", "scripts/gate.sh", "scripts/check_claude_hooks.py", ".github/lint/requirements.txt"]:
            with self.subTest(rel=rel):
                self.assertEqual(run(self.root, os.path.join(self.root, rel), content="x"), "ask")

    def test_ask_existing_migration_only(self):
        mig = self.write("db/migrations/001.sql")
        self.assertEqual(run(self.root, mig, content="y"), "ask")
        self.assertIsNone(run(self.root, os.path.join(self.root, "db/migrations/002.sql"), content="y"))

    def test_ask_weakened_test(self):
        t = self.write("tests/test_a.py", "def test_a():\n    assert 1 == 1\n")
        self.assertEqual(run(self.root, t, old_string="def test_a():", new_string="@pytest.mark.skip\ndef test_a():"), "ask")
        self.assertEqual(run(self.root, t, old_string="    assert 1 == 1", new_string="    pass"), "ask")

    def test_ask_weakened_test_multiedit_and_write(self):
        """MultiEdit (edits[]) và Write ghi đè cả file không được lọt kiểm làm yếu test."""
        t = self.write("tests/test_a.py", "import unittest\n\nclass A(unittest.TestCase):\n    def test_a(self):\n"
                                          "        self.assertEqual(1, 1)\n")
        skip = [{"old_string": "    def test_a", "new_string": "    @unittest.skip('x')\n    def test_a"}]
        self.assertEqual(run(self.root, t, edits=skip), "ask")
        drop = [{"old_string": "        self.assertEqual(1, 1)", "new_string": "        pass"}]
        self.assertEqual(run(self.root, t, edits=drop), "ask")
        self.assertEqual(run(self.root, t, content="import unittest\n"), "ask")
        self.assertEqual(run(self.root, t, old_string="(self):\n", new_string="(self):\n        self.skipTest('x')\n"), "ask")

    def test_allow_strengthening_test_and_env_sample(self):
        t = self.write("tests/test_b.py", "def test_b():\n    assert 1\n")
        self.assertIsNone(run(self.root, t, content="def test_b():\n    assert 1\n    assert 2\n"))
        for rel in [".env.example", "app/.env.sample", ".env.template"]:
            with self.subTest(rel=rel):
                self.assertIsNone(run(self.root, os.path.join(self.root, rel), content="K="))

    def test_ask_layer_off_by_default_deny_stays(self):
        t = self.write("tests/test_c.py", "def test_c():\n    assert 1\n")
        self.assertIsNone(run(self.root, os.path.join(self.root, ".github/workflows/ci.yml"), ask_on=False, content="x"))
        self.assertIsNone(run(self.root, t, ask_on=False, old_string="    assert 1", new_string="    pass"))
        self.assertEqual(run(self.root, os.path.join(self.root, ".env"), ask_on=False, content="K=1"), "deny")

    def test_allow_normal_and_bad_payload(self):
        self.assertIsNone(run(self.root, os.path.join(self.root, "src/app.py"), content="print(1)"))
        self.assertIsNone(run(self.root, self.write("src/app.py"), new_string="x = 1"))
        p = subprocess.run([sys.executable, "-I", "-B", GUARD], input="xx", capture_output=True, text=True, check=False)
        self.assertEqual((p.returncode, p.stdout), (0, ""))

    def test_missing_or_invalid_path_is_ignored(self):
        for tool_input in ({}, {"file_path": 123}):
            with self.subTest(tool_input=tool_input):
                p = subprocess.run([sys.executable, "-I", "-B", GUARD], input=json.dumps({"tool_input": tool_input}),
                                   capture_output=True, text=True, check=False)
                self.assertEqual((p.returncode, p.stdout, p.stderr), (0, "", ""))

    def test_notebook_payload_without_text_diff_is_ignored(self):
        notebook = self.write("tests/example.ipynb", "{}")
        decision = run(self.root, None, notebook_path=notebook, new_source="assert True")
        self.assertIsNone(decision)

    def test_module_can_be_loaded_without_reading_stdin(self):
        self.assertTrue(callable(runpy.run_path(GUARD)["main"]))


if __name__ == "__main__":
    unittest.main()
