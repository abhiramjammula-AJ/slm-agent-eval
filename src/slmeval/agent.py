"""Two ways to solve a task: one direct attempt (the baseline), or an agent loop.

The agent loop: write code -> call the `run_visible_tests` tool -> read the error -> retry.
Small models often rename `countVowels` to Python-style `count_vowels`. That is an
instruction-following failure, not a logic bug, so we score the two separately:
tests run with an alias from the snake_case name, and `kept_name` records whether the
model kept the exact name it was asked for.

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

# Day 4 experiment: does telling the model about JavaScript-vs-Python traps help more than retries?
SYSTEM_JS_AWARE = SYSTEM + (
    " Keep the exact function name, even if it is camelCase."
    " The Python must behave exactly like the JavaScript on every input, including edge cases."
    " Watch for differences: % with negative numbers, Math.floor vs int(), Math.round(2.5) is 3,"
    " default sort() compares as strings, [] and {} are truthy in JavaScript,"
    " split(sep, limit) drops the rest, replace() with a string changes only the first match,"
    " x | 0 wraps to 32 bits, and Python str methods do not accept regexes."
)
PROMPTS = {"base": SYSTEM, "js-aware": SYSTEM_JS_AWARE}

CODE_BLOCK = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL)


def extract_code(text: str) -> str:
    """Take the last fenced code block, or the whole reply if there is none."""
    blocks = CODE_BLOCK.findall(text)
    return blocks[-1].strip() if blocks else text.strip()


def camel_to_snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def with_name_alias(code: str, entry: str) -> str:
    """If the model renamed the function to snake_case, make the requested name work too."""
    snake = camel_to_snake(entry)
    if snake == entry:
        return code
    return (code + f"\n\nif {entry!r} not in globals() and {snake!r} in globals():\n"
            f"    {entry} = {snake}\n")


def kept_name(code: str, entry: str) -> bool:
    return re.search(rf"\bdef\s+{re.escape(entry)}\s*\(", code) is not None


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
    kept_name: bool = False
    attempts: list[Attempt] = field(default_factory=list)

    @property
    def n_attempts(self) -> int:
        return len(self.attempts)

    @property
    def seconds(self) -> float:
        return sum(a.seconds for a in self.attempts)


def solve(model: Model, task: dict, mode: str = "direct", max_attempts: int = 3,
          prompt: str = "base") -> Outcome:
    if mode not in {"direct", "agent"}:
        raise ValueError(f"unknown mode {mode!r}")
    limit = 1 if mode == "direct" else max_attempts
    messages: list[Message] = [
        {"role": "system", "content": PROMPTS[prompt]},
        {"role": "user", "content": task_prompt(task)},
    ]
    outcome = Outcome(task["id"], mode, hidden_passed=False)
    code = ""
    for _ in range(limit):
        reply, secs = timed(model, messages)
        code = extract_code(reply)
        visible = run_tests(with_name_alias(code, task["entry_point"]), task["visible_tests"])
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
    outcome.hidden_passed = run_tests(with_name_alias(code, task["entry_point"]),
                                      task["hidden_tests"]).passed
    outcome.kept_name = kept_name(code, task["entry_point"])
    return outcome
