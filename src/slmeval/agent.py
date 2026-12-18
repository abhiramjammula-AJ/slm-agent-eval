"""Two ways to solve a task: one direct attempt (the baseline), or an agent loop.

The agent loop: write code -> call the `run_visible_tests` tool -> read the error -> retry.
The agent only ever sees the VISIBLE tests. Scoring uses HIDDEN tests it never saw,
so the loop can't pass by overfitting to the checks it was shown.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .models import Message, Model, timed
from .sandbox import run_tests

SYSTEM = (
    "You are a careful Python programmer. Reply with one Python code block "
    "that defines the requested function. No explanations."
)

CODE_BLOCK = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL)


def extract_code(text: str) -> str:
    """Take the last fenced code block, or the whole reply if there is none."""
    blocks = CODE_BLOCK.findall(text)
    return blocks[-1].strip() if blocks else text.strip()


def task_prompt(task: dict) -> str:
    return (
        f"Translate this {task['source_lang']} function to Python. "
        f"Keep the name `{task['entry_point']}`.\n\n```{task['source_lang']}\n{task['source']}\n```"
    )


@dataclass
class Attempt:
    code: str
    visible_passed: bool
    error: str
    seconds: float


@dataclass
class Outcome:
    task_id: str
    mode: str
    hidden_passed: bool
    attempts: list[Attempt] = field(default_factory=list)

    @property
    def n_attempts(self) -> int:
        return len(self.attempts)

    @property
    def seconds(self) -> float:
        return sum(a.seconds for a in self.attempts)


def solve(model: Model, task: dict, mode: str = "direct", max_attempts: int = 3) -> Outcome:
    if mode not in {"direct", "agent"}:
        raise ValueError(f"unknown mode {mode!r}")
    limit = 1 if mode == "direct" else max_attempts
    messages: list[Message] = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": task_prompt(task)},
    ]
    outcome = Outcome(task["id"], mode, hidden_passed=False)
    code = ""
    for _ in range(limit):
        reply, secs = timed(model, messages)
        code = extract_code(reply)
        visible = run_tests(code, task["visible_tests"])
        outcome.attempts.append(Attempt(code, visible.passed, visible.error, secs))
        if visible.passed:
            break
        # Tool result goes back to the model as the next user turn.
        messages += [
            {"role": "assistant", "content": reply},
            {"role": "user", "content": (
                "Tool `run_visible_tests` failed:\n" + visible.error +
                "\nFix the function and reply with the full corrected code block."
            )},
        ]
    outcome.hidden_passed = run_tests(code, task["hidden_tests"]).passed
    return outcome
