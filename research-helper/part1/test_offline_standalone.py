"""Offline tests for the standalone Part 1 file (fake model, no key)."""
import json, types
import agent_standalone as a


def call(cid, **kw):
    return types.SimpleNamespace(type="function_call", call_id=cid, name="read_file", arguments=json.dumps(kw))


def resp(*items, text=""):
    return types.SimpleNamespace(output=list(items), output_text=text)


class Fake:
    def __init__(self, responses, last=None):
        self.q, self.last, self.n = list(responses), last, 0
        self.responses = types.SimpleNamespace(create=self.create)

    def create(self, **kw):
        self.n += 1
        return self.q.pop(0) if self.q else self.last


def test_reads_file_then_answers():
    f = Fake([resp(call("c1", filename="club_overview.txt")), resp(text="Ms. Rao (club_overview.txt)")])
    assert "Rao" in a.run_agent(f, "Who is the club leader?") and f.n == 2


def test_stop_rule_one_no_tool_means_done():
    f = Fake([resp(text="not found")])
    assert a.run_agent(f, "q") == "not found" and f.n == 1


def test_stop_rule_two_step_limit():
    f = Fake([], last=resp(call("c", filename="tomatoes.txt")))
    assert a.run_agent(f, "q") == "Stopped: too many steps." and f.n == a.MAX_STEPS


def test_read_file_is_safe():
    assert "Ms. Rao" in a.read_file("club_overview.txt")
    assert a.read_file("../part1/agent.py").startswith("Error") and a.read_file("nope.txt").startswith("Error")


def test_no_stop_demo_keeps_asking_until_the_demo_cap():
    f = Fake([], last=resp(text="Ms. Rao."))
    log = a.demo_no_stop(f, "q")
    assert f.n == a.DEMO_CAP and len(log) == a.DEMO_CAP and log[-1]["text"] == "Ms. Rao."


def test_file_does_not_import_the_claude_version():
    assert "from agent import" not in open(a.__file__, encoding="utf-8").read()


if __name__ == "__main__":
    n = 0
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn(); n += 1
    print(n, "tests passed")
