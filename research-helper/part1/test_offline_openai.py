"""Offline tests for agent_openai.py: a fake OpenAI client, no key, no cost."""
import json
import types
import agent_openai as ao


def call_item(call_id, filename):
    return types.SimpleNamespace(type="function_call", call_id=call_id, name="read_file", arguments=json.dumps({"filename": filename}))


def response(*items, text=""):
    return types.SimpleNamespace(output=list(items), output_text=text)


class Fake:
    def __init__(self, responses, last=None):
        self.responses = list(responses); self.last = last; self.calls = []
        self.responses_api = None
        self.responses = types.SimpleNamespace(create=self.create)
        self._queue = list(responses)

    def create(self, **kw):
        snap = dict(kw); snap["input"] = list(kw["input"]); self.calls.append(snap)
        return self._queue.pop(0) if self._queue else self.last


def test_reads_file_then_answers():
    fake = Fake([response(call_item("c1", "club_overview.txt")), response(text="Ms. Rao (club_overview.txt).")])
    assert ao.run_agent(fake, "Who is the club leader?") == "Ms. Rao (club_overview.txt)."
    assert len(fake.calls) == 2
    out = fake.calls[1]["input"][-1]
    assert out["type"] == "function_call_output" and out["call_id"] == "c1" and "Ms. Rao" in out["output"]


def test_stop_rule():
    fake = Fake([], last=response(call_item("c", "club_overview.txt")))
    assert ao.run_agent(fake, "loop") == "Stopped: too many steps."
    assert len(fake.calls) == ao.MAX_STEPS


def test_bad_arguments_do_not_crash():
    bad = types.SimpleNamespace(type="function_call", call_id="x", name="read_file", arguments="")
    fake = Fake([response(bad), response(text="not found")])
    assert ao.run_agent(fake, "q") == "not found"


def test_tool_shape():
    t = ao.TOOLS[0]
    assert t["type"] == "function" and t["name"] == "read_file" and "parameters" in t


if __name__ == "__main__":
    n = 0
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn(); n += 1; print("pass", k)
    print(n, "tests passed")
