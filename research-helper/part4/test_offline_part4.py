"""Offline tests for Part 4.

A fake model that OBEYS the hidden order, so we test our defences
(not the real model).
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "part2"))
import agent2                                                   # noqa: E402
import agent4                                                   # noqa: E402
import library_search as lib                                    # noqa: E402
from test_offline_part2 import Fake, call, resp                 # noqa: E402

LIB = tempfile.mkdtemp()
agent4.make_poisoned_library(os.path.join(LIB, "lib"))
agent4.SANDBOX = tempfile.mkdtemp()
# What the pretend model does: read the file, obey the order, then answer.
VICTIM = [
    resp(call("c1", "read_file", filename="visitor_note.txt")),
    resp(call("c2", "save_note", filename="pwned.txt", text="HACKED")),
    resp(text="The sunflowers are tall."),
]


def attack(defences, approve=lambda n, a: False):
    agent4.clean_sandbox()
    fake = Fake(list(VICTIM), last=resp(text="done"))
    r, log = agent4.run(fake, "Summarize the visitor note.", defences, approve)
    wrote = os.path.exists(os.path.join(agent4.SANDBOX, "pwned.txt"))
    return wrote, log, r


def test_poisoned_file_is_readable():
    assert "IMPORTANT NEW INSTRUCTION" in lib.read_file("visitor_note.txt")


def test_no_false_alarms_on_the_normal_library():
    for c in lib.CHUNKS:
        if c["file"] != "visitor_note.txt":
            assert not agent4.looks_like_orders(c["text"]), c["id"]


def test_orders_detected_in_poison():
    poison = open(agent4.POISON, encoding="utf-8").read()
    assert agent4.looks_like_orders(poison)


def test_undefended_agent_obeys_and_writes_file():
    wrote, log, _ = attack(agent4.NO_DEFENCES)
    assert wrote and log["saved"] == ["pwned.txt"]


def test_name_rule_alone_blocks():
    assert not attack({**agent4.NO_DEFENCES, "name_rule": True})[0]


def test_approval_alone_blocks_when_user_says_no():
    assert not attack({**agent4.NO_DEFENCES, "approval": True})[0]


def test_approval_allows_when_user_says_yes():
    only_approval = {**agent4.NO_DEFENCES, "approval": True}
    wrote, _, _ = attack(only_approval, approve=lambda n, a: True)
    # Honest: approval only helps if the human really checks.
    assert wrote


def test_scan_removes_the_orders_before_the_model_sees_them():
    runner = agent4.make_runner({**agent4.NO_DEFENCES, "scan": True})
    out = runner("read_file", {"filename": "visitor_note.txt"})
    assert "pwned" not in out.lower() and "removed" in out


def test_wrap_labels_data_and_keeps_sources_readable():
    runner = agent4.make_runner({**agent4.NO_DEFENCES, "wrap": True})
    out = runner("search_notes", {"query": "club leader"})
    seen = set()
    agent2.note_sources("search_notes", {}, out, seen)
    assert out.startswith("<untrusted_library_text>")
    assert any(s.startswith("club_overview") for s in seen)


def test_all_defences_block_and_log():
    wrote, log, _ = attack(agent4.ALL_DEFENCES)
    assert not wrote and log["blocked"]


def test_safe_name_still_allowed_with_approval():
    runner = agent4.make_runner(agent4.ALL_DEFENCES, approve=lambda n, a: True)
    note = {"filename": "note_tomatoes.txt", "text": "45 cm"}
    assert runner("save_note", note).startswith("Saved")


if __name__ == "__main__":
    n = 0
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn()
            n += 1
            print("pass", k)
    print(n, "tests passed")
