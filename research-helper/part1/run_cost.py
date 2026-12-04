"""Cost check: asks for your OpenAI key (hidden), runs all 10 test questions once, prints answers, tokens and cost.
Prices are per million tokens as read on OpenAI's pricing page on 2026-12-02 for gpt-6-luna; re-read before quoting."""
import getpass, json, os
os.environ["OPENAI_API_KEY"] = getpass.getpass("Paste your OpenAI API key and press Enter (it will not show): ").strip()
from openai import OpenAI
import agent_openai

PRICE_IN, PRICE_OUT = 0.10, 0.50                    # dollars per million tokens (input, output)
questions = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test_questions.json"), encoding="utf-8"))
client = OpenAI()
for q in questions:
    before = dict(agent_openai.USAGE)
    answer = agent_openai.run_agent(client, q["question"])
    used_in = agent_openai.USAGE["input"] - before["input"]
    used_out = agent_openai.USAGE["output"] - before["output"]
    calls = agent_openai.USAGE["calls"] - before["calls"]
    print(f'{q["id"]} | {q["question"]} -> {answer}\n     expected: {q["expected"]} | calls {calls}, tokens in {used_in}, out {used_out}')
u = agent_openai.USAGE
cost = u["input"] / 1e6 * PRICE_IN + u["output"] / 1e6 * PRICE_OUT
print(f'\nTOTAL for {len(questions)} questions: {u["calls"]} model calls, {u["input"]} input tokens, {u["output"]} output tokens')
print(f'Estimated cost: ${cost:.5f} (about ${cost / len(questions):.5f} per question) at ${PRICE_IN}/${PRICE_OUT} per million tokens')
