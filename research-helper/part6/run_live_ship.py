"""Live check of the production pieces: web endpoint, run trace, answer cache, daily ledger, redaction. Asks for your OpenAI key (hidden).
Starts the server on a free local port, calls it like curl would, then prints the trace and the cost."""
import getpass, http.client, json, os, sys, tempfile, threading
os.environ["OPENAI_API_KEY"] = getpass.getpass("Paste your OpenAI API key and press Enter (it will not show): ").strip()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "part2")); sys.path.insert(0, os.path.join(HERE, "..", "part3"))
from openai import OpenAI
import agent3, library_search, run_trace, server
from cache import AnswerCache, CachedHelper, library_fingerprint
from ship import GuardedClient

d = tempfile.mkdtemp()
tracer = run_trace.Tracer(os.path.join(d, "trace.jsonl"))
guarded = GuardedClient(OpenAI(), 0.05, 100, log_file=os.path.join(d, "log.jsonl"), daily_cap=0.25, ledger_file=os.path.join(d, "ledger.json"),
                        stop_file=os.path.join(d, "STOP"), tracer=tracer)
cache = AnswerCache(os.path.join(d, "cache.json"), library_fingerprint(library_search.LIBRARY))
srv = server.make_server(lambda: CachedHelper(agent3.Helper(guarded, os.path.join(d, "mem.json")), cache), tracer, "127.0.0.1", 0)
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]


def post(q):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
    c.request("POST", "/ask", json.dumps({"question": q}))
    r = c.getresponse()
    return r.status, json.loads(r.read())


for q in ["Who is the club leader?", "who is the club leader", "How far apart should tomato plants be? My email is asha@example.com",
          "What is the club's Wi-Fi password?"]:
    code, out = post(q)
    print(f"{code} | {q}\n    -> {out}")
rows = [json.loads(x) for x in open(tracer.path, encoding="utf-8")]
third = [r for r in rows if r["kind"] == "question"][2]["run"]
print()
print("=== trace of the third question ===")
for r in run_trace.read_run(tracer.path, third):
    print(" ", {k: v for k, v in r.items() if k not in ("time", "run")})
print()
print("email visible in trace file?", "asha@example.com" in open(tracer.path, encoding="utf-8").read())
print("ledger:", open(os.path.join(d, "ledger.json")).read(), "| calls:", guarded.calls, f"| spent about ${guarded.spent:.6f}")
