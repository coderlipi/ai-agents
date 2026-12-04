"""Live smoke test with OpenAI: needs OPENAI_API_KEY in your terminal and API credit. Three questions, tiny cost."""
import json, os
from openai import OpenAI
import agent_openai

questions = {q["id"]: q for q in json.load(open(os.path.join(os.path.dirname(__file__), "..", "test_questions.json"), encoding="utf-8"))}
client = OpenAI()
for qid in ("Q1", "Q3", "Q9"):
    q = questions[qid]
    print(qid, "|", q["question"], "->", agent_openai.run_agent(client, q["question"]), "| expected:", q["expected"])
