"""Part 5: execution tracing.

Every question gets a run id. Every step (model call, tool call,
final answer) is one line in a trace file.
All text is redacted first. Read one run back with read_run(path, run_id).
"""
import json
import os
import time
import uuid

from redact import redact_deep


class Tracer:
    def __init__(self, path):
        self.path, self.run_id, self.step = path, None, 0

    def new_run(self, question):
        self.run_id, self.step = uuid.uuid4().hex[:8], 0
        self.event("question", text=question[:300])
        return self.run_id

    def event(self, kind, **fields):
        self.step += 1
        # Clean only the content. The time and the ids are ours, and
        # the phone number pattern would wrongly eat a time like 20:33:51.
        row = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "run": self.run_id,
            "step": self.step,
            "kind": kind,
            **redact_deep(fields),
        }
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    # Used as the agent's hook: one row per tool call.
    def tool(self, name, args, result):
        self.event(
            "tool_call", tool=name, input=args,
            result_chars=len(result), result_start=result[:80],
        )

    def final(self, result):
        self.event(
            "final",
            answer=str(result.get("answer", ""))[:300],
            found=result.get("found"),
            sources=result.get("sources"),
            valid=result.get("valid"),
            checked=result.get("checked"),
        )


def traced_ask(helper, question, tracer):
    """Runs helper.ask(question) and records the run.

    Returns (result, run_id).
    """
    run_id = tracer.new_run(question)
    helper.hook = tracer.tool
    try:
        result = helper.ask(question)
    except Exception as e:
        tracer.event("error", error=type(e).__name__)
        raise
    finally:
        helper.hook = None
    tracer.final(result)
    return result, run_id


def read_run(path, run_id):
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [row for row in map(json.loads, f) if row["run"] == run_id]
