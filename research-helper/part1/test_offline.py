"""Offline tests: no API key, no cost. A fake client plays the part of Claude so we can test OUR code."""
import types
import agent


def text_block(t):
    return types.SimpleNamespace(type="text", text=t)


def tool_block(i, filename):
    return types.SimpleNamespace(type="tool_use", id=i, name="read_file", input={"filename": filename})


def reply(stop, *blocks):
    return types.SimpleNamespace(stop_reason=stop, content=list(blocks))


class FakeClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []
        self.messages = types.SimpleNamespace(create=self.create)

    def create(self, **kwargs):
        snapshot = dict(kwargs)
        snapshot["messages"] = list(kwargs["messages"])     # copy now: the agent keeps adding to the list
        self.calls.append(snapshot)
        return self.replies.pop(0) if self.replies else self.replies_last

    replies_last = None


def test_read_file_ok():
    assert "Ms. Rao" in agent.read_file("club_overview.txt")


def test_read_file_missing():
    assert agent.read_file("nope.txt").startswith("Error")


def test_read_file_blocks_folders():
    # an attempt to leave the library folder must not work
    assert agent.read_file("..\\..\\plan\\make_materials.py").startswith("Error")
    assert agent.read_file("../library/../part1/agent.py").startswith("Error")


def test_loop_reads_file_then_answers():
    fake = FakeClient([reply("tool_use", tool_block("t1", "club_overview.txt")),
                       reply("end_turn", text_block("Ms. Rao (club_overview.txt)."))])
    out = agent.run_agent(fake, "Who is the club leader?")
    assert out == "Ms. Rao (club_overview.txt)."
    assert len(fake.calls) == 2
    # the second call must contain the tool result with the real file text
    last_user = fake.calls[1]["messages"][-1]
    assert last_user["role"] == "user"
    assert last_user["content"][0]["type"] == "tool_result"
    assert last_user["content"][0]["tool_use_id"] == "t1"
    assert "Ms. Rao" in last_user["content"][0]["content"]


def test_stop_rule_ends_endless_loop():
    endless = reply("tool_use", tool_block("t", "club_overview.txt"))
    fake = FakeClient([])
    fake.replies_last = endless
    out = agent.run_agent(fake, "loop forever")
    assert out == "Stopped: too many steps."
    assert len(fake.calls) == agent.MAX_STEPS


def test_model_sends_bad_input_does_not_crash():
    bad = types.SimpleNamespace(type="tool_use", id="x", name="read_file", input={})
    fake = FakeClient([reply("tool_use", bad), reply("end_turn", text_block("not found"))])
    assert agent.run_agent(fake, "q") == "not found"


def test_system_message_lists_all_files():
    s = agent.system_message()
    assert "tomatoes.txt" in s and "visitor_note.txt" not in s


if __name__ == "__main__":
    n = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); n += 1; print("pass", name)
    print(n, "tests passed")
