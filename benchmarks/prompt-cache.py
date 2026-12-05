"""Replay a public, fixed conversation with llama-server. Run from the repo root."""

import argparse
import json
import socket
import subprocess
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

REV = "58967ce4ad49d36916d2156228f9e921d69a6a9b"
CHECKS = (
    "git status",
    "inspect installer",
    "check manifest",
    "plan install",
    "install in empty project",
    "verify instructions",
    "verify hooks",
    "configure project checks",
    "run gate",
    "repeat install",
    "compare protected files",
    "verify final git status",
)


def run_session(server, model, position, rules):
    # Each arm has its own process and starts with an empty KV cache.
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    cmd = [
        server,
        "-m",
        model,
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
        "-t",
        "3",
        "-tb",
        "3",
        "-ngl",
        "0",
        "-c",
        "4096",
        "-np",
        "1",
        "--no-warmup",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as proc:
        try:
            for _ in range(300):
                if proc.poll() is not None:
                    raise RuntimeError(f"llama-server exited with {proc.returncode}")
                try:
                    with urlopen(url + "/health", timeout=1):
                        break
                except URLError:
                    time.sleep(0.1)
            else:
                raise TimeoutError("llama-server startup")

            prefix = rules + "\nAcknowledge each check with OK.\n"
            history = prefix
            turns = []
            checks = [
                f"{phase}: {check}"
                for phase in ("clean install", "repeat install")
                for check in CHECKS
            ]
            for number, check in enumerate(checks, 1):
                if number == len(CHECKS) + 1:
                    history = prefix + "Summary: all 12 clean install checks were acknowledged.\n"
                observation = f"User: {check} completed.\n"
                marker = f"Current step: {number:02d}\n"
                body = history + observation
                text = (marker + body if position == "front" else body + marker) + "Assistant:"
                payload = {
                    "prompt": text,
                    "cache_prompt": True,
                    "id_slot": 0,
                    "temperature": 0,
                    "n_predict": 8,
                    "grammar": 'root ::= "OK"',
                }
                req = Request(
                    url + "/completion",
                    json.dumps(payload).encode(),
                    {"Content-Type": "application/json"},
                )
                with urlopen(req, timeout=60) as response:
                    result = json.load(response)
                times = result["timings"]
                fresh, cached = times["prompt_n"], times["cache_n"]
                if (
                    result["content"] != "OK"
                    or result["truncated"]
                    or fresh + cached != result["tokens_evaluated"]
                ):
                    raise ValueError("response or counters did not meet the benchmark criteria")
                turns.append([result["tokens_evaluated"], cached, fresh, times["predicted_n"]])
                history += observation + "Assistant: " + result["content"] + "\n"
            return {
                "marker_position": position,
                "turns": turns,
                "totals": [sum(column) for column in zip(*turns)],
            }
        finally:
            proc.terminate()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("llama_server", type=Path)
    parser.add_argument("model_gguf", type=Path)
    args = parser.parse_args()
    rules = subprocess.check_output(["git", "show", REV + ":AGENTS.md"]).decode()
    sessions = [
        run_session(args.llama_server.resolve(), args.model_gguf.resolve(), pos, rules)
        for pos in ("front", "end", "end", "front")
    ]
    print(
        json.dumps(
            {
                "instructions_revision": REV,
                "columns": ["input", "cached_input", "evaluated_input", "output"],
                "sessions": sessions,
            },
            indent=2,
        )
    )
