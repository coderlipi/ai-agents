"""Part 5: application deployment.
The agent as a small web endpoint, standard library only, local by default.

  POST /ask   body: {"question": "Who is the club leader?"}
              ->  {"answer", "sources", "found", "run_id", "cached"}
  GET  /health -> {"ok": true}

Start:  python server.py
Call:   curl -s -X POST http://127.0.0.1:8000/ask
             -d "{\"question\":\"Who is the club leader?\"}"

The API key is read from the OPENAI_API_KEY environment variable
by the OpenAI client; it is never in this file."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler
from http.server import HTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ship import BudgetExceeded  # noqa: E402
from ship import StopRequested  # noqa: E402
from run_trace import Tracer  # noqa: E402
from run_trace import traced_ask  # noqa: E402

MAX_BODY, MAX_QUESTION = 2000, 300


def make_server(helper_factory, tracer, host="127.0.0.1", port=8000):
    """helper_factory() returns a fresh helper per request,
    so one visitor's chat is never mixed with another's."""
    class Handler(BaseHTTPRequestHandler):
        def send(self, code, payload):
            body = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/health":
                self.send(200, {"ok": True})
            else:
                self.send(404, {"error": "not found"})

        def do_POST(self):
            if self.path != "/ask":
                return self.send(404, {"error": "not found"})
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY:
                # drain a little so the client sees our answer, not a reset
                self.rfile.read(min(length, 10_000))
                return self.send(413, {"error": "request too large"})
            try:
                data = json.loads(self.rfile.read(length) or b"{}")
                question = data.get("question")
            except (ValueError, AttributeError):
                return self.send(
                    400,
                    {"error": "send JSON like {\"question\": \"...\"}"},
                )
            if not isinstance(question, str):
                return self.send(
                    400,
                    {"error": f"question must be 1 to {MAX_QUESTION} characters"},
                )
            if not question.strip() or len(question) > MAX_QUESTION:
                return self.send(
                    400,
                    {"error": f"question must be 1 to {MAX_QUESTION} characters"},
                )
            if question.lower().startswith(("remember:", "forget")):
                return self.send(
                    400,
                    {"error": "memory commands are not available over the web"},
                )
            try:
                helper = helper_factory()
                result, run_id = traced_ask(helper, question, tracer)
            except (BudgetExceeded, StopRequested) as e:
                return self.send(503, {"error": str(e)})
            except Exception:
                # never leak internal details to the caller
                return self.send(
                    500,
                    {"error": "something went wrong; see the trace file"},
                )
            self.send(200, {
                "answer": result["answer"],
                "sources": result.get("sources", []),
                "found": result.get("found"),
                "run_id": run_id,
                "cached": bool(result.get("cached")),
            })

        def log_message(self, *args):
            # keep the console quiet
            pass

    return HTTPServer((host, port), Handler)


if __name__ == "__main__":
    from openai import OpenAI
    sys.path.insert(0, os.path.join(HERE, "..", "part3"))
    import agent3
    from cache import AnswerCache
    from cache import CachedHelper
    from cache import library_fingerprint
    from settings import load_settings
    from ship import GuardedClient
    import library_search
    cfg = load_settings()
    tracer = Tracer(cfg["trace_file"])
    guarded = GuardedClient(
        OpenAI(),
        cfg["max_dollars"],
        cfg["max_calls"],
        log_file=cfg["log_file"],
        daily_cap=cfg["daily_cap"],
        ledger_file=cfg["ledger_file"],
        stop_file=cfg["stop_file"],
        tracer=tracer,
    )
    fingerprint = library_fingerprint(library_search.LIBRARY)
    cache = AnswerCache(cfg["cache_file"], fingerprint)
    memory_file = os.path.join(HERE, "no_memory.json")

    def new_helper():
        return CachedHelper(agent3.Helper(guarded, memory_file), cache)

    server = make_server(new_helper, tracer, cfg["host"], cfg["port"])
    print(f"Listening on http://{cfg['host']}:{cfg['port']}  (Ctrl-C to stop)")
    server.serve_forever()
