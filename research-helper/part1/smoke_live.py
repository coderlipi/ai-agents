"""Live smoke test: needs ANTHROPIC_API_KEY and paid API credit. Three questions, small cost (cheapest model)."""
import json, os, sys
import anthropic
import agent

questions = {q["id"]: q for q in json.load(open(os.path.join(os.path.dirname(__file__), "..", "test_questions.json"), encoding="utf-8"))}
client = anthropic.Anthropic()
for qid in ("Q1", "Q3", "Q9"):
    q = questions[qid]
    answer = agent.run_agent(client, q["question"])
    print(qid, "|", q["question"], "->", answer, "| expected:", q["expected"])
