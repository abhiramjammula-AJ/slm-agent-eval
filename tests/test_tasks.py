from pathlib import Path

from reference_solutions import SOLUTIONS
from slmeval.report import load
from slmeval.sandbox import run_tests

TASKS = load(Path(__file__).resolve().parents[1] / "tasks" / "js_to_python.jsonl")


def test_every_task_has_reference_and_unique_id():
    ids = [t["id"] for t in TASKS]
    assert len(ids) == len(set(ids))
    assert set(ids) == set(SOLUTIONS)


def test_reference_solutions_pass_all_tests():
    for t in TASKS:
        res = run_tests(SOLUTIONS[t["id"]], t["visible_tests"] + t["hidden_tests"])
        assert res.passed, (t["id"], res.error)


def test_hidden_tests_differ_from_visible():
    for t in TASKS:
        assert t["hidden_tests"] and not set(t["hidden_tests"]) & set(t["visible_tests"]), t["id"]
