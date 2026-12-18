from slmeval.sandbox import run_tests


def test_pass_and_fail():
    assert run_tests("def f(x): return x + 1", ["assert f(1) == 2"]).passed
    res = run_tests("def f(x): return x", ["assert f(1) == 2"])
    assert not res.passed and "AssertionError" in res.error


def test_syntax_error_and_timeout():
    assert "SyntaxError" in run_tests("def f(:", []).error
    res = run_tests("while True: pass", [], timeout=1)
    assert not res.passed and "Timeout" in res.error
