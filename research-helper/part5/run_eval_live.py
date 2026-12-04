"""Live evaluation: baseline prompt v2_clear vs a 'tidied-up' shorter
prompt v2b_short, 16 cases x 3 runs each.

Asks for your OpenAI key (hidden).
Reports what REALLY happened, including 'no difference'.
"""
import getpass
import json
import os

if not os.environ.get("COURSE_KEY_READY"):
    key = getpass.getpass(
        "Paste your OpenAI API key and press Enter (it will not show): "
    )
    os.environ["OPENAI_API_KEY"] = key.strip()

from openai import OpenAI
import evals

REPEATS = 3
client = OpenAI()
base = evals.run_eval(client, "v2_clear", REPEATS)
evals.print_report(base)
new = evals.run_eval(client, "v2b_short", REPEATS)
evals.print_report(new)
diff = evals.compare(base, new)
print("\nGot worse :", diff["worse"])
print("Got better:", diff["better"])
if evals.gate(base, new):
    gate_result = "PASS"
else:
    gate_result = "BLOCKED"
print("Gate (allowed drop 5 points):", gate_result)

here = os.path.dirname(os.path.abspath(__file__))
out_path = os.path.join(here, "eval_results.json")
results = {"baseline": base, "candidate": new, "compare": diff}
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=1)

tin = base["tokens_in"] + new["tokens_in"]
tout = base["tokens_out"] + new["tokens_out"]
print(f"Saved eval_results.json. Tokens in {tin}, out {tout}")
