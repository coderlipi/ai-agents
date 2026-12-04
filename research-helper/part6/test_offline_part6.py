"""Offline tests for Part 6: fake clients that fail on purpose.
No key, no cost, no real waiting."""
import json
import os
import sys
import tempfile
import types
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ship


class RateLimitError(Exception):
    pass


class BadRequestError(Exception):
    pass


def ok(tin=1000, tout=100):
    return types.SimpleNamespace(
        output=[types.SimpleNamespace(type="function_call")],
        output_text="hi",
        usage=types.SimpleNamespace(input_tokens=tin, output_tokens=tout),
    )


class Flaky:
    def __init__(self, steps):
        self.steps, self.calls = list(steps), 0
        self.responses = types.SimpleNamespace(create=self.create)

    def create(self, **kw):
        self.calls += 1
        step = self.steps.pop(0)
        if isinstance(step, Exception):
            raise step
        return step


def guarded(client, **kw):
    waits = []
    log_file = os.path.join(tempfile.mkdtemp(), "log.jsonl")
    g = ship.GuardedClient(client, log_file=log_file, sleep=waits.append, **kw)
    return g, waits


def lines(g):
    return [json.loads(x) for x in open(g.log_file, encoding="utf-8")]


def test_retries_temporary_errors_with_growing_waits():
    g, waits = guarded(Flaky([RateLimitError(), RateLimitError(), ok()]))
    assert g.responses.create(model="m").output_text == "hi" and waits == [1, 2]
    assert [l["event"] for l in lines(g)] == ["retry", "retry", "call"]


def test_gives_up_after_retries():
    g, waits = guarded(Flaky([RateLimitError()] * 4), retries=3)
    try:
        g.responses.create(model="m")
        assert False
    except RateLimitError:
        assert waits == [1, 2, 4]


def test_does_not_retry_real_bugs():
    g, waits = guarded(Flaky([BadRequestError("bad"), ok()]))
    try:
        g.responses.create(model="m")
        assert False
    except BadRequestError:
        assert waits == [] and lines(g)[-1]["event"] == "error"


def test_budget_cap_stops_before_spending_more():
    # each call costs $0.10
    g, _ = guarded(Flaky([ok(1_000_000, 0)] * 3), max_dollars=0.15)
    g.responses.create(model="m")
    g.responses.create(model="m")
    try:
        g.responses.create(model="m")
        assert False
    except ship.BudgetExceeded as e:
        assert "Stopped" in str(e)
        assert g.calls == 2
        assert lines(g)[-1]["event"] == "budget_stop"


def test_call_cap():
    g, _ = guarded(Flaky([ok()] * 5), max_calls=2)
    g.responses.create(model="m")
    g.responses.create(model="m")
    try:
        g.responses.create(model="m")
        assert False
    except ship.BudgetExceeded:
        pass


def test_log_has_tokens_and_no_prompt_text():
    g, _ = guarded(Flaky([ok(200, 50)]))
    g.responses.create(
        model="m", input="secret question sk-proj-123", instructions="x"
    )
    text = open(g.log_file, encoding="utf-8").read()
    assert "secret" not in text and "sk-" not in text
    entry = lines(g)[0]
    assert entry["tokens_in"] == 200 and entry["tokens_out"] == 50
    assert entry["tool_calls"] == 1


def test_works_as_dropin_for_helper():
    sys.path.insert(0, os.path.join(HERE, "..", "part3"))
    sys.path.insert(0, os.path.join(HERE, "..", "part2"))
    import agent3
    from test_offline_part2 import call
    from test_offline_part2 import resp
    from test_offline_part2 import GOOD
    from test_offline_part2 import Fake
    steps = [
        resp(call("c1", "search_notes", query="tomato plants apart")),
        resp(text=GOOD),
        resp(text="SUPPORTED"),
    ]
    g, _ = guarded(Fake(steps))
    memory_file = os.path.join(tempfile.mkdtemp(), "m.json")
    h = agent3.Helper(g, memory_file)
    assert h.ask("How far apart are tomatoes?")["checked"] is True
    assert g.calls == 3


if __name__ == "__main__":
    n = 0
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn()
            n += 1
            print("pass", k)
    print(n, "tests passed")
