"""Live check for Parts 3 and 6: memory, follow-up question, checker, guarded client with a tiny budget cap."""
import getpass, os, sys, tempfile
if not os.environ.get("COURSE_KEY_READY"):
    os.environ["OPENAI_API_KEY"] = getpass.getpass("Paste your OpenAI API key and press Enter (it will not show): ").strip()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "part6"))
from openai import OpenAI
import agent3, agent2, ship

g = ship.GuardedClient(OpenAI(), max_dollars=0.05, log_file=os.path.join(tempfile.mkdtemp(), "log.jsonl"))
h = agent3.Helper(g, os.path.join(tempfile.mkdtemp(), "memory.json"))
print("=== Part 3: memory, follow-up, checker ===")
for q in ["remember: I am a beginner, keep answers short", "How far apart should tomato plants be?",
          "And in which month do I plant them?", "What is the club's Wi-Fi password?", "Who is the club leader?"]:
    r = h.ask(q)
    print(f'> {q}\n  {r["answer"]} | sources {r.get("sources")} | checked {r.get("checked")}')
print(f"\nSpent so far about ${g.spent:.5f} in {g.calls} calls (cap $0.05)")
print("\n=== Part 6: budget cap stops a runaway agent ===")
tiny = ship.GuardedClient(OpenAI(), max_dollars=0.00002, log_file=os.path.join(tempfile.mkdtemp(), "log.jsonl"))
try:
    for i in range(5):
        agent3.Helper(tiny, os.path.join(tempfile.mkdtemp(), "m.json")).ask("Who is the club leader?")
    print("NOT STOPPED (unexpected)")
except ship.BudgetExceeded as e:
    print("Stopped as designed:", e)
