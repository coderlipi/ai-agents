"""Offline tests for Part 2: no key, no cost. A fake model plays OpenAI so we test OUR code."""
import json
import types

import agent2
import library_search as lib


def call(call_id, name, **args):
    return types.SimpleNamespace(type="function_call", call_id=call_id, name=name, arguments=json.dumps(args))


def resp(*items, text=""):
    return types.SimpleNamespace(output=list(items), output_text=text)


class Fake:
    def __init__(self, responses, last=None):
        self.queue, self.last, self.calls = list(responses), last, []
        self.responses = types.SimpleNamespace(create=self.create)

    def create(self, **kw):
        snap = dict(kw); snap["input"] = kw["input"] if isinstance(kw["input"], str) else list(kw["input"]); self.calls.append(snap)
        return self.queue.pop(0) if self.queue else self.last


GOOD = json.dumps({"answer": "45 cm apart.", "sources": ["tomatoes.txt#2"], "found": True})


# ---- library and search ----
def test_chunks_have_unique_ids_and_cover_ten_files():
    ids = [c["id"] for c in lib.CHUNKS]
    assert len(ids) == len(set(ids))
    assert len({c["file"] for c in lib.CHUNKS}) == 10


def test_search_finds_tomato_spacing():
    out = lib.search_notes("How far apart should tomato plants be?")
    assert out.splitlines()[0].startswith("[tomatoes.txt#") and "45 cm" in out


def test_keyword_search_limit_is_real():
    # Keyword search only matches the same words. 'spacing' is not in the library, so the 45 cm passage is missed.
    # This is the honest reason people use embeddings (search by meaning): shown in the Retrieval chapter.
    assert "45 cm" not in lib.search_notes("tomato spacing")
    assert "45 cm" in lib.search_notes("tomato spacing", 5) or "45 cm" in lib.search_notes("tomato plants apart")


def test_search_finds_mint_in_pots():
    assert "herbs.txt" in lib.search_notes("Why is mint grown in pots?")


def test_search_no_match():
    assert lib.search_notes("xylophone") == "No matches."


def test_search_input_checks():
    assert lib.search_notes("").startswith("Error")
    assert lib.search_notes("x" * 300).startswith("Error")
    assert lib.search_notes("club", 9).startswith("Error")
    assert lib.search_notes("club", True).startswith("Error")
    assert lib.search_notes(None).startswith("Error")


def test_search_respects_token_budget():
    assert len(lib.search_notes("club garden member", 5)) <= lib.MAX_CONTEXT_CHARS


def test_read_file_safe():
    assert "Ms. Rao" in lib.read_file("club_overview.txt")
    assert lib.read_file("../part2/agent2.py").startswith("Error")
    assert lib.read_file("").startswith("Error")


# ---- answer checking ----
def test_check_answer_accepts_real_source():
    data, problem = agent2.check_answer(GOOD, {"tomatoes.txt#2"})
    assert problem is None and data["found"] is True


def test_check_answer_accepts_fenced_json_and_file_level_source():
    fenced = "```json\n" + json.dumps({"answer": "a", "sources": ["tomatoes.txt"], "found": True}) + "\n```"
    assert agent2.check_answer(fenced, {"tomatoes.txt#2"})[1] is None


def test_check_answer_rejects_fake_source():
    assert "not returned" in agent2.check_answer(GOOD, {"herbs.txt#1"})[1]


def test_check_answer_rejects_bad_shapes():
    assert agent2.check_answer("hello", set())[1] == "The reply was not valid JSON."
    assert "must have" in agent2.check_answer('{"answer": "x"}', set())[1]
    assert "no sources" in agent2.check_answer('{"answer":"x","sources":[],"found":true}', set())[1]
    assert agent2.check_answer('{"answer":"not found","sources":[],"found":false}', set())[1] is None


# ---- the agent loop ----
def test_agent_searches_then_returns_checked_answer():
    fake = Fake([resp(call("c1", "search_notes", query="tomato plants apart")), resp(text=GOOD)])
    out = agent2.run_agent(fake, "How far apart are tomatoes?")
    assert out["valid"] is True and out["sources"] == ["tomatoes.txt#2"] and out["steps"] == 2
    tool_result = fake.calls[1]["input"][-1]
    assert tool_result["type"] == "function_call_output" and "[tomatoes.txt#2]" in tool_result["output"]


def test_agent_rejects_made_up_source_then_accepts_fix():
    lie = json.dumps({"answer": "x", "sources": ["secret.txt#1"], "found": True})
    fake = Fake([resp(call("c1", "search_notes", query="tomato plants apart")), resp(text=lie), resp(text=GOOD)])
    out = agent2.run_agent(fake, "q")
    assert out["valid"] is True and out["sources"] == ["tomatoes.txt#2"]
    correction = fake.calls[2]["input"][-1]
    assert correction["role"] == "user" and "rejected" in correction["content"] and "secret.txt#1" in correction["content"]


def test_agent_gives_up_if_model_keeps_lying():
    lie = json.dumps({"answer": "x", "sources": ["secret.txt#1"], "found": True})
    fake = Fake([resp(call("c1", "search_notes", query="tomato"))], last=resp(text=lie))
    out = agent2.run_agent(fake, "q")
    assert out["valid"] is False and out["answer"] == "could not verify an answer"
    assert len(fake.calls) == 1 + 1 + agent2.MAX_FIXES


def test_agent_stop_rule():
    fake = Fake([], last=resp(call("c", "search_notes", query="club")))
    out = agent2.run_agent(fake, "loop")
    assert out["answer"] == "Stopped: too many steps." and len(fake.calls) == agent2.MAX_STEPS


def test_vague_mode_has_no_checks():
    fake = Fake([resp(text="The club was founded by Mr. Smith.")])
    out = agent2.run_agent(fake, "Who founded the club?", "v1_vague", validate=False)
    assert out["valid"] is None and "Smith" in out["answer"]
    assert fake.calls[0]["instructions"].startswith("Answer questions")


def test_unknown_tool_and_bad_arguments_do_not_crash():
    bad = types.SimpleNamespace(type="function_call", call_id="x", name="delete_everything", arguments="")
    fake = Fake([resp(bad), resp(text='{"answer":"not found","sources":[],"found":false}')])
    assert agent2.run_agent(fake, "q")["found"] is False
    assert "Error: unknown tool" in fake.calls[1]["input"][-1]["output"]


def test_prompt_versions_exist_and_differ():
    v1, v2 = agent2.load_prompt("v1_vague"), agent2.load_prompt("v2_clear")
    assert v1 != v2 and "JSON" in v2 and "never guess" in v2.lower()


if __name__ == "__main__":
    n = 0
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn(); n += 1; print("pass", k)
    print(n, "tests passed")
