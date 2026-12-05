# baseline-file: base-ai-coding
import io
import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.token_usage import compare, read_usage


def codex_event(total, cached):
    return json.dumps(
        {
            "type": "turn.completed",
            "usage": {"input_tokens": total, "cached_input_tokens": cached, "output_tokens": 7},
        }
    )


class TokenUsage(unittest.TestCase):
    def test_codex_uses_last_cumulative_total(self):
        stream = io.StringIO(codex_event(100, 0) + "\n" + codex_event(240, 90))
        sample = read_usage(stream, "codex")
        self.assertEqual(
            sample,
            {
                "input_tokens": 240,
                "cached_input_tokens": 90,
                "cache_write_input_tokens": None,
                "output_tokens": 7,
            },
        )

    def test_claude_includes_reads_and_writes_in_total(self):
        result = {
            "type": "result",
            "subtype": "success",
            "usage": {
                "input_tokens": 10,
                "cache_read_input_tokens": 80,
                "cache_creation_input_tokens": 20,
                "output_tokens": 7,
            },
        }
        sample = read_usage(io.StringIO(json.dumps(result)), "claude")
        self.assertEqual(sample["input_tokens"], 110)
        self.assertEqual(sample["cache_write_input_tokens"], 20)
        result["is_error"] = True
        with self.assertRaises(ValueError):
            read_usage(io.StringIO(json.dumps(result)), "claude")

    def test_missing_invalid_or_failed_usage_is_rejected(self):
        for event in (
            '{"type":"thread.started"}',
            codex_event(0, 0),
            codex_event(9, 10),
            codex_event(100, False),
            codex_event(20, 10) + '\n{"type":"turn.failed"}',
        ):
            with self.subTest(event=event), self.assertRaises(ValueError):
                read_usage(io.StringIO(event), "codex")

    def test_compare_distinguishes_total_input_and_uncached(self):
        before = {
            "client": "codex",
            "model": "m",
            "input_tokens": 100,
            "cached_input_tokens": 20,
            "output_tokens": 7,
        }
        after = dict(before, input_tokens=105, cached_input_tokens=80)
        summary = compare(before, after)
        self.assertEqual(summary["input_tokens_saved"], -5)
        self.assertEqual(summary["uncached_input_tokens_saved"], 55)
        self.assertEqual(summary["after"]["cache_read_percent"], 76.19)
        with self.assertRaises(ValueError):
            compare(before, dict(after, model="other"))

    def test_native_exit_and_atomic_counter_only_sample(self):
        script = Path(__file__).resolve().parents[1] / "scripts/token_usage.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tool = root / "codex"
            log = root / "samples/first.json"
            reply = json.dumps(
                {
                    "type": "item.completed",
                    "item": {"type": "agent_message", "text": "private reply"},
                }
            )
            tool.write_text(
                "#!/bin/sh\n"
                '[ "$*" = "exec --json --model m -" ] || exit 5\n'
                'read -r task && [ "$task" = "private task" ] || exit 6\n'
                f"echo {shlex.quote(reply)}\necho {shlex.quote(codex_event(100, 60))}\n"
                'exit "$FAKE_EXIT"\n'
            )
            tool.chmod(0o755)
            cmd = [sys.executable, script, "record", "codex", "m", log]

            def run(status):
                env = dict(
                    os.environ, PATH=tmp + os.pathsep + os.environ["PATH"], FAKE_EXIT=str(status)
                )
                return subprocess.run(
                    cmd,
                    check=False,
                    env=env,
                    input="private task\n",
                    capture_output=True,
                    text=True,
                )

            log.parent.write_text("occupied")
            invalid = run(0)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertEqual(invalid.stdout, "")
            log.parent.unlink()
            self.assertNotEqual(run(2).returncode, 0)
            self.assertFalse(log.exists())
            success = run(0)
            self.assertEqual(success.returncode, 0, success.stderr)
            self.assertIn("private reply", success.stdout)
            saved = log.read_text()
            self.assertNotIn("private", saved)
            self.assertEqual(json.loads(saved)["cached_input_tokens"], 60)
            self.assertNotEqual(run(0).returncode, 0)
            self.assertEqual(log.read_text(), saved)
