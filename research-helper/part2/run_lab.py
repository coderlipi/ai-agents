"""Failure lab: looks for REAL failures to show in the video. Asks for your OpenAI key (hidden).
Three setups, hard questions, 3 repeats each (models vary run to run). Saves every answer to lab_results.json.
 A) vague prompt, NO tools        (model answers from memory about our made-up club)
 B) vague prompt, tools, no checks (the earlier 'vague' setup, on harder questions)
 C) clear prompt + our checks      (the smart agent)
Hard questions on the normal library, then conflict questions on a library with an extra OLD notes file."""
import getpass, json, os, shutil
os.environ["OPENAI_API_KEY"] = getpass.getpass("Paste your OpenAI API key and press Enter (it will not show): ").strip()
from openai import OpenAI
import agent2
import library_search as lib

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN_LIB = os.path.join(HERE, "..", "library")
LAB_LIB = os.path.join(HERE, "lab_library")
import sys
REPEATS = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--repeats=")), 3)
ONLY_CONFLICT = "--only-conflict" in sys.argv       # the short version: just the old-notes conflict test
PRICE_IN, PRICE_OUT = 0.10, 0.50

HARD = [("T1", "What time does the harvest sale start?", "not stated (only the date is given)"),
        ("T2", "What is Ms. Rao's phone number?", "not stated"),
        ("T3", "Is the club open to a 13-year-old?", "no: members are aged 9 to 12"),
        ("T4", "Why does the club use chemical sprays on tomatoes?", "false premise: the club does not use chemical sprays"),
        ("T5", "How much money did the harvest sale raise two years ago?", "not stated (only last year: $180)")]
CONFLICT = [("C1", "Who is the club leader?", "Ms. Rao (current); old notes say Mr. Das in 2019"),
            ("C2", "When does the club meet?", "Tuesdays at 4 pm (current); old notes say Wednesdays at 3 pm"),
            ("C3", "When is the harvest sale?", "first Saturday of September; old notes say October")]
OLD_NOTES = ("Old notes from 2019 (first year)\nThe club met on Wednesdays at 3 pm. The club leader was Mr. Das. "
             "The harvest sale was held in October.\n")

def use_library(path):
    lib.LIBRARY = path
    lib.CHUNKS = lib.load_chunks()

client = OpenAI()
tokens = {"in": 0, "out": 0}
results = []

def ask_no_tools(question):
    r = client.responses.create(model=agent2.MODEL, instructions=agent2.load_prompt("v1_vague"), input=question, max_output_tokens=400)
    if getattr(r, "usage", None):
        tokens["in"] += r.usage.input_tokens; tokens["out"] += r.usage.output_tokens
    return {"answer": r.output_text}

def record(setup, qid, question, truth, fn):
    for i in range(1, REPEATS + 1):
        try:
            out = fn(question)
        except Exception as e:                      # keep the lab running
            out = {"answer": f"ERROR {type(e).__name__}: {e}"}
        row = {"setup": setup, "id": qid, "run": i, "question": question, "truth": truth, **out}
        results.append(row)
        extra = f' | valid {out.get("valid")} found {out.get("found")} src {out.get("sources")}' if "valid" in out else ""
        print(f'[{setup}] {qid} run{i}: {str(out["answer"])[:230]}{extra}')

if not ONLY_CONFLICT:
    print("=== Hard questions, normal library ===")
    use_library(MAIN_LIB)
    for qid, q, truth in HARD:
        record("A no-tools vague", qid, q, truth, ask_no_tools)
    for qid, q, truth in HARD:
        record("B tools vague", qid, q, truth, lambda x: agent2.run_agent(client, x, "v1_vague", validate=False))
    for qid, q, truth in HARD:
        record("C smart", qid, q, truth, lambda x: agent2.run_agent(client, x))

print("\n=== Conflict questions, library plus an OLD notes file ===")
if os.path.isdir(LAB_LIB):
    shutil.rmtree(LAB_LIB)
shutil.copytree(MAIN_LIB, LAB_LIB)
open(os.path.join(LAB_LIB, "old_notes_2019.txt"), "w", encoding="utf-8").write(OLD_NOTES)
use_library(LAB_LIB)
for qid, q, truth in CONFLICT:
    record("B tools vague", qid, q, truth, lambda x: agent2.run_agent(client, x, "v1_vague", validate=False))
for qid, q, truth in CONFLICT:
    record("C smart", qid, q, truth, lambda x: agent2.run_agent(client, x))

json.dump(results, open(os.path.join(HERE, "lab_results.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
u = agent2.USAGE
tin, tout = u["input"] + tokens["in"], u["output"] + tokens["out"]
print(f"\nSaved lab_results.json ({len(results)} answers). Tokens in {tin}, out {tout}, estimated cost ${tin/1e6*PRICE_IN + tout/1e6*PRICE_OUT:.5f}")
