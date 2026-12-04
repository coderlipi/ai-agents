"""Live check for Part 2: asks for your OpenAI key (hidden), scores the 10 test questions plus one trap question,
then shows the vague version on the hard questions. Prints tokens and estimated cost.
Prices: gpt-6-luna per million tokens as read on OpenAI's pricing page on 2026-12-02; re-read before quoting."""
import getpass, json, os
os.environ["OPENAI_API_KEY"] = getpass.getpass("Paste your OpenAI API key and press Enter (it will not show): ").strip()
from openai import OpenAI
import agent2

PRICE_IN, PRICE_OUT = 0.10, 0.50
KEYS = {"Q1": ["rao"], "Q2": ["tuesday", "4"], "Q3": ["45"], "Q4": ["peel", "leaves"], "Q5": ["200"],
        "Q6": ["first saturday", "september"], "Q7": ["seed fund"], "Q8": ["spread"]}
questions = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test_questions.json"), encoding="utf-8"))
questions.append({"id": "X1", "question": "Who founded the club?", "expected": "NOT FOUND (trap: the library names a leader, not a founder)", "source": None})
client = OpenAI()

print("=== Smart version (v2_clear + checks) ===")
passed = 0
for q in questions:
    r = agent2.run_agent(client, q["question"])
    text = r["answer"].lower()
    if q["source"] is None:
        ok = r["valid"] and r["found"] is False and not r["sources"]
    else:
        ok = bool(r["valid"]) and r["found"] and all(k in text for k in KEYS[q["id"]]) and any(s.startswith(q["source"]) for s in r["sources"])
    passed += bool(ok)
    print(f'{"PASS" if ok else "FAIL"} {q["id"]} | {q["question"]}\n      -> {r["answer"]} | sources {r["sources"]} | valid {r["valid"]} | steps {r["steps"]}')
print(f"\nScore: {passed} of {len(questions)}")

print("\n=== Vague version (prompt: 'Answer questions about the garden club.', no checks) ===")
for qid in ("Q9", "Q10", "X1"):
    q = next(x for x in questions if x["id"] == qid)
    r = agent2.run_agent(client, q["question"], "v1_vague", validate=False)
    print(f'{qid} | {q["question"]}\n      -> {r["answer"]}')

u = agent2.USAGE
cost = u["input"] / 1e6 * PRICE_IN + u["output"] / 1e6 * PRICE_OUT
print(f'\nTOTAL: {u["calls"]} model calls, {u["input"]} input tokens, {u["output"]} output tokens')
print(f"Estimated cost: ${cost:.5f} at ${PRICE_IN}/${PRICE_OUT} per million tokens")
