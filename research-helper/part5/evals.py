"""Part 5: prove it works.

A fixed eval set, a scorer, repeats (models vary), a comparison
and a regression gate.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "part2"))
import agent2  # noqa: E402

EVAL_SET = os.path.join(HERE, "eval_set.json")
# gpt-6-luna dollars per million tokens, read 2026-12-03:
# re-read before quoting
PRICE_IN, PRICE_OUT = 0.10, 0.50


def load_cases():
    with open(EVAL_SET, encoding="utf-8") as f:
        return json.load(f)


def score_case(result, case):
    """Returns (passed, reason).

    Checks: valid JSON answer, found flag, key words,
    and a real source file.
    """
    if not result.get("valid"):
        return False, "invalid answer"
    if result["found"] != case["found"]:
        return False, f'found={result["found"]}, expected {case["found"]}'
    if not case["found"]:
        if result["sources"]:
            return False, "cited a source for a not-found answer"
        return True, "ok"
    text = result["answer"].lower()
    missing = [k for k in case["keys"] if k not in text]
    if missing:
        return False, f"missing words {missing}"
    if not any(s.startswith(case["source"]) for s in result["sources"]):
        return False, f'source {result["sources"]} is not {case["source"]}'
    return True, "ok"


def run_eval(client, prompt_version="v2_clear", repeats=1, cases=None,
             runner=None):
    """Runs every case `repeats` times.

    Returns a report with per-case pass counts and the overall rate.
    """
    cases = cases or load_cases()
    run = runner or (lambda q: agent2.run_agent(client, q, prompt_version))
    before = dict(agent2.USAGE)
    rows = []
    for case in cases:
        passes, reasons = 0, []
        t0 = time.time()
        u0 = (agent2.USAGE["input"], agent2.USAGE["output"])
        for _ in range(repeats):
            ok, why = score_case(run(case["question"]), case)
            passes += ok
            if not ok:
                reasons.append(why)
        used_in = agent2.USAGE["input"] - u0[0]
        used_out = agent2.USAGE["output"] - u0[1]
        cost = used_in / 1e6 * PRICE_IN + used_out / 1e6 * PRICE_OUT
        rows.append({
            "id": case["id"],
            "passes": passes,
            "runs": repeats,
            "reasons": reasons,
            "known_gap": case.get("known_gap"),
            "seconds_per_run": round((time.time() - t0) / repeats, 2),
            "dollars_per_run": cost / repeats,
        })
    total = sum(r["passes"] for r in rows)
    runs = sum(r["runs"] for r in rows)
    if runs:
        seconds = sum(r["seconds_per_run"] * r["runs"] for r in rows) / runs
        seconds = round(seconds, 2)
        dollars = sum(r["dollars_per_run"] * r["runs"] for r in rows) / runs
    else:
        seconds = 0.0
        dollars = 0.0
    return {
        "prompt": prompt_version,
        "rows": rows,
        "passed": total,
        "runs": runs,
        "rate": total / runs if runs else 0.0,
        "tokens_in": agent2.USAGE["input"] - before["input"],
        "tokens_out": agent2.USAGE["output"] - before["output"],
        "seconds_per_run": seconds,
        "dollars_per_run": dollars,
    }


def compare(baseline, candidate):
    """Cases that got worse or better between two reports."""
    old = {r["id"]: r["passes"] / r["runs"] for r in baseline["rows"]}
    worse = []
    better = []
    for r in candidate["rows"]:
        new_rate = r["passes"] / r["runs"]
        if new_rate < old[r["id"]]:
            worse.append((r["id"], old[r["id"]], new_rate))
        if new_rate > old[r["id"]]:
            better.append((r["id"], old[r["id"]], new_rate))
    return {"worse": worse, "better": better}


def gate(baseline, candidate, allowed_drop=0.05):
    """Regression gate: block a change if the overall score
    falls by more than allowed_drop.
    """
    return candidate["rate"] >= baseline["rate"] - allowed_drop


def print_report(report):
    print(
        f'Prompt {report["prompt"]}: {report["passed"]} of '
        f'{report["runs"]} runs passed ({report["rate"]:.0%}), '
        f'tokens in {report["tokens_in"]}, out {report["tokens_out"]}; '
        f'about {report["seconds_per_run"]} s and '
        f'${report["dollars_per_run"]:.6f} per question (list price)'
    )
    for r in report["rows"]:
        if r["passes"] < r["runs"]:
            if r["known_gap"]:
                gap = f' (known gap: {r["known_gap"]})'
            else:
                gap = ""
            print(
                f'  {r["id"]}: {r["passes"]}/{r["runs"]} '
                f'{sorted(set(r["reasons"]))}{gap}'
            )
