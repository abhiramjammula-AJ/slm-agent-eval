from slmeval.report import regressions, summarise, to_markdown


def row(task, passed, model="m", mode="agent"):
    return {"model": model, "mode": mode, "task_id": task, "hidden_passed": passed,
            "attempts": 1, "seconds": 1.0}


def test_summary_and_markdown():
    s = summarise([row("a", True), row("b", False)])
    assert s[("m", "agent")]["pass_rate"] == 0.5
    assert "50%" in to_markdown(s)


def test_regressions_flags_only_newly_failing():
    base = [row("a", True), row("b", False)]
    now = [row("a", False), row("b", True)]
    assert regressions(base, now) == ["m/agent/a"]
