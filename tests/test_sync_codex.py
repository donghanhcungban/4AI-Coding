# baseline-file: base-ai-coding
"""Kiểm scripts/sync_codex.py. Chạy: python3 -m unittest tests/test_sync_codex.py"""
import json
import os
import runpy
import sys
import tempfile
import tomllib
import unittest
import unittest.mock
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "sync_codex.py"
sync = runpy.run_path(str(SCRIPT))
AGENT = '---\nname: a\ndescription: "mô tả \\"x\\""\neffort: high\nmaxTurns: 5\n---\n\nThân "có nháy" \\ và \x01\n\tthụt\n'


def call(*argv):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = sync["main"](list(argv))
    return code, out.getvalue(), err.getvalue()


class SyncCodex(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write(".claude/agents/a.md", AGENT)
        self.write(".claude/agents/b.md", "---\nname: b\ndescription: 'đơn'\neffort: max\n---\nthân\n")
        self.write(".claude/skills/s/SKILL.md", "---\nname: s\ndescription: d\n---\nx\n")

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def test_generate_then_check(self):
        self.assertEqual(call(str(self.root), "--check")[0], 1)  # chưa sinh
        code, out, _ = call(str(self.root))
        self.assertEqual((code, "ghi 4/4" in out), (0, True))
        self.assertEqual((self.root / ".agents/skills/s/SKILL.md").read_bytes(),
                         (self.root / ".claude/skills/s/SKILL.md").read_bytes())
        a = tomllib.loads((self.root / ".codex/agents/a.toml").read_text(encoding="utf-8"))
        self.assertEqual(a["name"], "a")
        self.assertEqual(a["description"], 'mô tả \\"x\\"')
        self.assertEqual(a["model_reasoning_effort"], "high")
        self.assertEqual(a["developer_instructions"], 'Thân "có nháy" \\ và \x01\n\tthụt\n')
        self.assertNotIn("model", a)
        b = tomllib.loads((self.root / ".codex/agents/b.toml").read_text(encoding="utf-8"))
        self.assertEqual(b["description"], "đơn")
        self.assertNotIn("model_reasoning_effort", b)  # `max` không ánh xạ sang Codex
        hooks = json.loads((self.root / ".codex/hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"][0]
        self.assertIn("codex-adapter.py", hooks["hooks"][0]["command"])
        self.assertEqual(call(str(self.root), "--check")[:2], (0, "✓ bản Codex khớp nguồn (4 tệp)\n"))
        self.assertIn("ghi 0/4", call(str(self.root))[1])  # chạy lại: lũy đẳng

    def test_check_reports_drift(self):
        call(str(self.root))
        self.write(".codex/agents/a.toml", "sửa tay\n")
        code, _, err = call(str(self.root), "--check")
        self.assertEqual(code, 1)
        self.assertIn(".codex/agents/a.toml", err)

    def test_bad_frontmatter_fails_closed(self):
        for text in ["không có frontmatter\n", "---\nname: x\n  lồng: y\n---\n", "---\nname: x\n---\n",
                     "---\nname: x\ndescription:\n---\n"]:
            self.write(".claude/agents/c.md", text)
            code, _, err = call(str(self.root))
            self.assertEqual(code, 2, text)
            self.assertIn("c.md", err)
        (self.root / ".claude/agents/c.md").write_bytes(b"\xff\xfe")
        self.assertEqual(call(str(self.root))[0], 2)

    def test_toml_escapes_control_and_del(self):
        self.assertEqual(sync["toml_string"]('a"\\\n\x7f'), '"a\\"\\\\\\n\\u007F"')

    def test_repo_copies_in_sync(self):
        self.assertEqual(call(str(ROOT), "--check")[0], 0)

    def test_main_entrypoint(self):
        with unittest.mock.patch.object(sys, "argv", ["sync_codex.py", str(self.root)]), \
                redirect_stdout(StringIO()), self.assertRaises(SystemExit) as cm:
            runpy.run_path(str(SCRIPT), run_name="__main__")
        self.assertEqual(cm.exception.code, 0)
        self.assertTrue(os.path.isfile(self.root / ".codex/agents/a.toml"))


if __name__ == "__main__":
    unittest.main()
