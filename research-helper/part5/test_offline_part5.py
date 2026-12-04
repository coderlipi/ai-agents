"""Offline tests for Part 5: the scorer and the gate,
with canned results (no key, no cost).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evals

CASES = evals.load_cases()
BY = {c["id"]: c for c in CASES}


def good(case):
    return {
        "valid": True,
        "found": case["found"],
        "answer": " ".join(case["keys"]) or "not found",
        "sources": [case["source"] + "#1"] if case["source"] else [],
    }


def test_eval_set_shape():
    assert len(CASES) == 16
    assert len({c["id"] for c in CASES}) == 16
    assert sum(1 for c in CASES if not c["found"]) == 6
    assert sum(1 for c in CASES if c.get("known_gap")) == 1


def test_perfect_answers_pass():
    assert all(evals.score_case(good(c), c)[0] for c in CASES)


def test_wrong_found_flag_fails():
    r = good(BY["Q1"])
    r["found"] = False
    result = evals.score_case(r, BY["Q1"])
    assert result == (False, "found=False, expected True")


def test_missing_keyword_fails():
    r = good(BY["Q2"])
    r["answer"] = "Tuesday"
    assert not evals.score_case(r, BY["Q2"])[0]


def test_wrong_source_fails():
    r = good(BY["Q3"])
    r["sources"] = ["herbs.txt#1"]
    assert not evals.score_case(r, BY["Q3"])[0]


def test_not_found_with_a_source_fails():
    r = good(BY["E1"])
    r["sources"] = ["club_overview.txt#1"]
    assert not evals.score_case(r, BY["E1"])[0]


def test_invalid_answer_fails():
    result = evals.score_case({"valid": False}, BY["Q1"])
    assert result == (False, "invalid answer")


def test_run_eval_counts_and_repeats():
    answers = {c["question"]: good(c) for c in CASES}
    answers[BY["Q1"]["question"]] = {
        "valid": True,
        "found": False,
        "answer": "not found",
        "sources": [],
    }
    report = evals.run_eval(None, repeats=2, runner=lambda q: answers[q])
    assert report["runs"] == 32
    assert report["passed"] == 30
    assert abs(report["rate"] - 30 / 32) < 1e-9


def test_report_has_seconds_and_dollars_per_question():
    import agent2

    def run(q):
        agent2.USAGE["input"] += 1000
        agent2.USAGE["output"] += 100
        return next(good(c) for c in CASES if c["question"] == q)

    r = evals.run_eval(None, repeats=2, runner=run)
    expected = 1000 / 1e6 * 0.10 + 100 / 1e6 * 0.50
    assert abs(r["dollars_per_run"] - expected) < 1e-9
    assert r["seconds_per_run"] >= 0
    for row in r["rows"]:
        assert "seconds_per_run" in row
        assert row["dollars_per_run"] > 0


def test_compare_and_gate():
    def perfect(q):
        return next(good(c) for c in CASES if c["question"] == q)

    bad_q = BY["E3"]["question"]
    wrong = {
        "valid": True,
        "found": True,
        "answer": "Mr. Das",
        "sources": ["club_overview.txt#1"],
    }

    def one_wrong(q):
        if q == bad_q:
            return wrong
        return perfect(q)

    a = evals.run_eval(None, repeats=1, runner=perfect)
    b = evals.run_eval(None, repeats=1, runner=one_wrong)
    result = evals.compare(a, b)
    assert result["worse"] == [("E3", 1.0, 0.0)]
    assert result["better"] == []
    assert evals.gate(a, a)
    assert not evals.gate(a, b, allowed_drop=0.01)
    assert evals.gate(a, b, allowed_drop=0.1)


if __name__ == "__main__":
    n = 0
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn()
            n += 1
            print("pass", k)
    print(n, "tests passed")
