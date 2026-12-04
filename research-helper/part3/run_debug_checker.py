"""Debug: why did the checker reject 'How far apart should tomato plants be?' in the live run? Prints every step. Asks for the key (hidden)."""
import getpass, os, sys, tempfile
os.environ["OPENAI_API_KEY"] = getpass.getpass("Paste your OpenAI API key and press Enter (it will not show): ").strip()
from openai import OpenAI
import agent3, agent2
client = OpenAI()
for mode in ("with the 'keep answers short' memory", "with no memory"):
    for i in range(1, 4):
        h = agent3.Helper(client, os.path.join(tempfile.mkdtemp(), "m.json"))
        if mode.startswith("with the"):
            h.ask("remember: I am a beginner, keep answers short")
        r = agent2.run_agent(client, "How far apart should tomato plants be?", extra=agent3.memory_text(agent3.load_facts(h.memory_path)))
        ev = " | ".join(e.replace("\n", " / ")[:160] for e in r["evidence"])
        verdict = agent3.check_with_second_model(client, r["answer"], r["evidence"]) if r["valid"] and r["found"] else "skipped"
        print(f'[{mode}] run{i}: answer={r["answer"]!r} sources={r["sources"]} checker_supported={verdict}\n    evidence: {ev}')
