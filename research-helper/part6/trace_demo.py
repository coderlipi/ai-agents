"""Chapter 34 and 36: ask one question, then read the run back.

The question holds a fake email on purpose. Watch it turn into [email]
in the trace file, because every line is cleaned before it is written.
Run:
    python trace_demo.py
It asks for your OpenAI key (hidden) and writes only into a temp folder.
"""
import getpass
import os
import sys
import tempfile

if not os.environ.get("COURSE_KEY_READY"):
    os.environ["OPENAI_API_KEY"] = getpass.getpass(
        "Paste your OpenAI API key and press Enter (it will not show): "
    ).strip()

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "part2"))
sys.path.insert(0, os.path.join(HERE, "..", "part3"))
from openai import OpenAI                                       # noqa: E402
import agent3                                                   # noqa: E402
import run_trace                                                # noqa: E402
from ship import GuardedClient                                  # noqa: E402

QUESTION = "How far apart should tomato plants be? My email is asha@example.com"

folder = tempfile.mkdtemp()
trace_file = os.path.join(folder, "agent_trace.jsonl")
tracer = run_trace.Tracer(trace_file)
guarded = GuardedClient(
    OpenAI(),
    log_file=os.path.join(folder, "agent_log.jsonl"),
    tracer=tracer,
)
helper = agent3.Helper(guarded, os.path.join(folder, "memory.json"))

result, run_id = run_trace.traced_ask(helper, QUESTION, tracer)
print("Answer:", result["answer"])
print("Run id:", run_id)
print()
print("--- every step of this run, read back from the trace file ---")
for row in run_trace.read_run(trace_file, run_id):
    shown = {k: v for k, v in row.items() if k not in ("time", "run")}
    print(shown)
print()
with open(trace_file, encoding="utf-8") as f:
    leaked = "asha@example.com" in f.read()
print("Is the email visible in the trace file?", leaked)
