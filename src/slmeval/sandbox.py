"""Run model-written Python against test asserts in a separate process."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass
class RunResult:
    passed: bool
    error: str  # empty when passed


def run_tests(code: str, tests: list[str], timeout: float = 5.0) -> RunResult:
    """Execute `code`, then each assert in `tests`. Any exception or timeout is a fail.

    This isolates crashes and infinite loops, but it is NOT a security sandbox:
    only run it on your own machine, on models you chose.
    """
    program = code + "\n\n" + "\n".join(tests) + "\n"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "candidate.py"
        path.write_text(program, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(path)],
                capture_output=True, text=True, timeout=timeout, cwd=tmp,
            )
        except subprocess.TimeoutExpired:
            return RunResult(False, f"Timeout after {timeout}s")
    if proc.returncode == 0:
        return RunResult(True, "")
    # Keep only the last lines of the traceback: that's what the agent needs to see.
    lines = proc.stderr.strip().splitlines()
    return RunResult(False, "\n".join(lines[-6:]))
