"""Part 6: ship it (v1.0).

A guarded client that wraps the OpenAI client: budget cap, daily cap
with alert, stop switch, retries with waiting, and a log.
Drop-in: Helper(GuardedClient(OpenAI())) works because it has the
same responses.create(...) call.
"""
import datetime
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from redact import redact_deep                                  # noqa: E402

LOG_FILE = os.path.join(HERE, "agent_log.jsonl")
# Temporary problems only: these are worth another try.
RETRY_ERRORS = {
    "RateLimitError", "APIConnectionError",
    "APITimeoutError", "InternalServerError",
}
# gpt-6-luna, dollars per million tokens, read 2026-12-03.
# Re-read the pricing page before quoting.
PRICE_IN, PRICE_OUT = 0.10, 0.50


class BudgetExceeded(Exception):
    pass


class StopRequested(Exception):
    """The human stop switch.

    Create the STOP file and the agent refuses another model call.
    """


class GuardedClient:
    def __init__(self, client, max_dollars=0.05, max_calls=100, retries=3,
                 log_file=LOG_FILE, sleep=time.sleep, daily_cap=None,
                 ledger_file=None, alert_at=0.8, alert=print,
                 stop_file=None, tracer=None,
                 today=lambda: datetime.date.today().isoformat()):
        self.client = client
        self.max_dollars, self.max_calls = max_dollars, max_calls
        self.retries, self.log_file, self.sleep = retries, log_file, sleep
        self.daily_cap, self.ledger_file = daily_cap, ledger_file
        self.alert_at, self.alert = alert_at, alert
        self.stop_file, self.tracer, self.today = stop_file, tracer, today
        self.spent, self.calls, self.alerted = 0.0, 0, False
        self.responses = type("R", (), {"create": self.create})()
        self.spent_today = self._load_ledger()

    # ----- daily ledger: spending that survives restarts -----
    def _load_ledger(self):
        if not self.ledger_file or not os.path.isfile(self.ledger_file):
            return 0.0
        with open(self.ledger_file, encoding="utf-8") as f:
            data = json.load(f)
        # A new day starts at zero.
        if data.get("date") == self.today():
            return float(data.get("spent", 0.0))
        return 0.0

    def _save_ledger(self):
        if self.ledger_file:
            data = {"date": self.today(), "spent": round(self.spent_today, 8)}
            with open(self.ledger_file, "w", encoding="utf-8") as f:
                json.dump(data, f)

    def log(self, **fields):
        # Never log keys or full prompts.
        row = {"time": time.strftime("%Y-%m-%d %H:%M:%S"),
               **redact_deep(fields)}
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def _before_call(self):
        # The human stop switch.
        if self.stop_file and os.path.exists(self.stop_file):
            self.log(event="stop_switch")
            raise StopRequested(
                "Stopped by the STOP file. Delete it to run again.")
        # Cost cap: stop BEFORE spending more.
        if self.calls >= self.max_calls or self.spent >= self.max_dollars:
            self.log(event="budget_stop",
                     spent=round(self.spent, 6), calls=self.calls)
            raise BudgetExceeded(
                f"Stopped: ${self.spent:.6f} spent in {self.calls} calls "
                f"(limit ${self.max_dollars}, {self.max_calls} calls).")
        if self.daily_cap and self.spent_today >= self.daily_cap:
            self.log(event="daily_cap_stop",
                     spent_today=round(self.spent_today, 6))
            raise BudgetExceeded(
                f"Stopped: today's cap of ${self.daily_cap} is used up "
                f"(${self.spent_today:.6f}).")

    def _after_call(self, cost):
        self.spent += cost
        self.spent_today += cost
        self._save_ledger()
        used = self.spent_today
        if (self.daily_cap and not self.alerted
                and used >= self.alert_at * self.daily_cap):
            # One alert per run, not one per call.
            self.alerted = True
            msg = (f"ALERT: {used / self.daily_cap:.0%} of today's cap used "
                   f"(${used:.6f} of ${self.daily_cap}).")
            self.log(event="cap_alert", spent_today=round(used, 6))
            self.alert(msg)

    def create(self, **kwargs):
        self._before_call()
        for attempt in range(self.retries + 1):
            started = time.time()
            try:
                response = self.client.responses.create(**kwargs)
            except Exception as e:
                name = type(e).__name__
                if name in RETRY_ERRORS and attempt < self.retries:
                    # Backoff: wait 1, 2, 4 seconds.
                    wait = 2 ** attempt
                    self.log(event="retry", error=name,
                             attempt=attempt + 1, wait=wait)
                    self.sleep(wait)
                    continue
                self.log(event="error", error=name)
                raise
            usage = getattr(response, "usage", None)
            if usage:
                tin, tout = usage.input_tokens, usage.output_tokens
            else:
                tin, tout = 0, 0
            self.calls += 1
            self._after_call(tin / 1e6 * PRICE_IN + tout / 1e6 * PRICE_OUT)
            asked = sum(1 for item in response.output
                        if getattr(item, "type", "") == "function_call")
            fields = dict(model=kwargs.get("model"), tokens_in=tin,
                          tokens_out=tout,
                          seconds=round(time.time() - started, 2),
                          tool_calls=asked)
            self.log(event="call", **fields)
            if self.tracer:
                self.tracer.event("model_call", **fields)
            return response


if __name__ == "__main__":
    from openai import OpenAI
    sys.path.insert(0, os.path.join(HERE, "..", "part3"))
    import agent3
    from settings import load_settings
    cfg = load_settings()
    guarded = GuardedClient(
        OpenAI(), cfg["max_dollars"], cfg["max_calls"],
        log_file=cfg["log_file"], daily_cap=cfg["daily_cap"],
        ledger_file=cfg["ledger_file"], stop_file=cfg["stop_file"])
    helper = agent3.Helper(guarded)
    print(f"Research Helper v1.0 (run cap ${cfg['max_dollars']}, "
          f"daily cap ${cfg['daily_cap']}). "
          "Ask a question, or press Enter to quit.")
    while True:
        q = input("> ").strip()
        if not q:
            break
        try:
            r = helper.ask(q)
            print(r["answer"], r.get("sources") or "")
        except (BudgetExceeded, StopRequested) as e:
            print(e)
            break
    print(f"Spent about ${guarded.spent:.5f} in {guarded.calls} calls. "
          f"Log: {cfg['log_file']}")
