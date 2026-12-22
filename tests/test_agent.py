from slmeval.agent import extract_code, solve
from slmeval.models import FakeModel

TASK = {
    "id": "js_modulo", "source_lang": "javascript", "entry_point": "jsMod",
    "source": "function jsMod(a, b) { return a % b; }",
    "visible_tests": ["assert jsMod(7, 3) == 1", "assert jsMod(-7, 3) == -1"],
    "hidden_tests": ["assert jsMod(7, -3) == 1"],
}
WRONG = "```python\ndef jsMod(a, b):\n    return a % b\n```"  # Python % keeps sign of b
RIGHT = "```python\nimport math\ndef jsMod(a, b):\n    return int(math.fmod(a, b))\n```"


def test_extract_code_takes_last_block():
    assert extract_code("x\n```python\na=1\n```\n```py\nb=2\n```") == "b=2"
    assert extract_code("def f(): pass") == "def f(): pass"


def test_direct_mode_tries_once():
    m = FakeModel([WRONG, RIGHT])
    o = solve(m, TASK, "direct")
    assert o.n_attempts == 1 and not o.hidden_passed


def test_agent_fixes_after_tool_error():
    m = FakeModel([WRONG, RIGHT])
    o = solve(m, TASK, "agent", max_attempts=3)
    assert o.n_attempts == 2 and o.hidden_passed
    # The second call must include the tool error, but never the hidden tests.
    second = m.calls[1]
    assert "run_visible_tests" in second[-1]["content"]
    assert all("7, -3" not in msg["content"] for msg in second)


def test_agent_stops_at_max_attempts():
    o = solve(FakeModel([WRONG]), TASK, "agent", max_attempts=3)
    assert o.n_attempts == 3 and not o.hidden_passed


SNAKE = "```python\nimport math\ndef js_mod(a, b):\n    return int(math.fmod(a, b))\n```"


def test_renamed_function_is_correct_but_not_kept_name():
    o = solve(FakeModel([SNAKE]), TASK, "direct")
    assert o.hidden_passed and not o.kept_name


def test_exact_name_is_kept():
    o = solve(FakeModel([RIGHT]), TASK, "direct")
    assert o.hidden_passed and o.kept_name


def test_js_aware_prompt_is_used():
    m = FakeModel([RIGHT])
    solve(m, TASK, "direct", prompt="js-aware")
    assert "Math.round(2.5)" in m.calls[0][0]["content"]
