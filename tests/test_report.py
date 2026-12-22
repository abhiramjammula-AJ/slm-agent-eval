from slmeval.report import regressions, summarise, to_markdown


def row(task, passed, model="m", mode="agent", kept=True):
    return {"model": model, "mode": mode, "task_id": task, "hidden_passed": passed, "kept_name": kept,
            "attempts": 1, "seconds": 1.0}


def test_summary_and_markdown():
    s = summarise([row("a", True), row("b", False)])
    assert s[("m", "agent")]["pass_rate"] == 0.5
    assert "50%" in to_markdown(s)


def test_regressions_flags_only_newly_failing():
    base = [row("a", True), row("b", False)]
    now = [row("a", False), row("b", True)]
    assert regressions(base, now) == ["m/agent/a"]


def test_strict_rate_needs_both():
    s = summarise([row("a", True, kept=False), row("b", True)])
    assert s[("m", "agent")]["pass_rate"] == 1.0
    assert s[("m", "agent")]["strict_pass_rate"] == 0.5


def test_visible_rate_shows_gap():
    r = row("a", False)
    r["visible_passed"] = True
    s = summarise([r])[("m", "agent")]
    assert s["visible_pass_rate"] == 1.0 and s["pass_rate"] == 0.0


def test_prompt_variants_are_separate_rows():
    r = row("a", True)
    r["prompt"] = "js-aware"
    keys = set(summarise([row("a", True), r]))
    assert keys == {("m", "agent"), ("m (js-aware)", "agent")}
