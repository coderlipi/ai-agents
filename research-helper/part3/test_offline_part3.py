"""Offline tests for Part 3: fake model, temporary memory file, no key, no cost."""
import json, os, sys, tempfile, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "part2"))
import agent3, agent2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "part2"))
from test_offline_part2 import Fake, call, resp, GOOD


def helper(fake):
    d = tempfile.mkdtemp()
    return agent3.Helper(fake, os.path.join(d, "memory.json"))


def test_remember_and_forget_do_not_call_the_model():
    fake = Fake([]); h = helper(fake)
    assert h.ask("remember: my name is Asha")["answer"].startswith("Saved")
    assert agent3.load_facts(h.memory_path) == ["my name is Asha"]
    assert h.ask("forget all")["answer"] == "Memory cleared." and agent3.load_facts(h.memory_path) == []
    assert fake.calls == []


def test_memory_limits():
    h = helper(Fake([]))
    assert h.ask("remember: ")["answer"].startswith("Error")
    assert h.ask("remember: " + "x" * 201)["answer"].startswith("Error")
    for i in range(20):
        h.ask(f"remember: fact {i}")
    assert h.ask("remember: one too many")["answer"].startswith("Error")


def test_memory_notes_reach_the_model_but_are_marked_not_library():
    fake = Fake([resp(call("c1", "search_notes", query="tomato plants apart")), resp(text=GOOD), resp(text="SUPPORTED")])
    h = helper(fake); h.ask("remember: I am a beginner")
    h.ask("How far apart are tomatoes?")
    ins = fake.calls[0]["instructions"]
    assert "I am a beginner" in ins and "never cite" in ins


def test_short_term_memory_is_sent_on_the_next_question():
    fake = Fake([resp(call("c1", "search_notes", query="tomato plants apart")), resp(text=GOOD), resp(text="SUPPORTED"),
                 resp(text='{"answer":"not found","sources":[],"found":false}')])
    h = helper(fake)
    h.ask("How far apart are tomatoes?"); h.ask("And basil?")
    sent = fake.calls[-1]["input"]
    assert sent[0] == {"role": "user", "content": "How far apart are tomatoes?"} and sent[-1]["content"] == "And basil?"


def test_checker_blocks_unsupported_answer():
    fake = Fake([resp(call("c1", "search_notes", query="tomato plants apart")), resp(text=GOOD), resp(text="UNSUPPORTED")])
    r = helper(fake).ask("How far apart are tomatoes?")
    assert r["found"] is False and r["checked"] is False and "could not confirm" in r["answer"]


def test_checker_passes_supported_answer_and_sees_evidence():
    fake = Fake([resp(call("c1", "search_notes", query="tomato plants apart")), resp(text=GOOD), resp(text="SUPPORTED")])
    r = helper(fake).ask("How far apart are tomatoes?")
    assert r["checked"] is True and "45 cm" in fake.calls[-1]["input"]


def test_not_found_skips_checker():
    fake = Fake([resp(text='{"answer":"not found","sources":[],"found":false}')])
    r = helper(fake).ask("Wi-Fi password?")
    assert r["found"] is False and len(fake.calls) == 1


def test_history_is_trimmed():
    h = helper(Fake([], last=resp(text='{"answer":"not found","sources":[],"found":false}')))
    for i in range(6):
        h.ask(f"q{i}")
    assert len(h.history[-2 * agent3.KEEP_TURNS:]) == 2 * agent3.KEEP_TURNS


if __name__ == "__main__":
    n = 0
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn(); n += 1; print("pass", k)
    print(n, "tests passed")
