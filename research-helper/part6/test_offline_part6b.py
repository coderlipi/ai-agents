"""Offline tests for the Part 5/6 production pieces.
Redaction, settings, trace, daily cap + alert, stop switch, cache,
web endpoint."""
import http.client
import json
import os
import sys
import tempfile
import threading
import types
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "part2"))
sys.path.insert(0, os.path.join(HERE, "..", "part3"))
import cache
import redact
import run_trace
import server
import settings
import ship
from test_offline_part6 import Flaky
from test_offline_part6 import ok


def tmp(name):
    return os.path.join(tempfile.mkdtemp(), name)


# ---- redaction ----
def test_redacts_secrets_and_personal_details():
    assert redact.redact("mail asha@example.com now") == "mail [email] now"
    assert redact.redact("key sk-proj-abcdef123456") == "key [api-key]"
    text = "Authorization: Bearer abc123def456"
    assert redact.redact(text) == "Authorization: [token]"
    assert redact.redact("call +91 98765 43210 today") == "call [phone] today"
    assert redact.redact("card 4111 1111 1111 1111") == "card [card-number]"


def test_redaction_leaves_normal_library_text_alone():
    normal_texts = [
        "45 cm apart",
        "Tuesday at 4 pm",
        "24 members, aged 9 to 12",
        "The club started in 2019.",
        "200 litres",
    ]
    for t in normal_texts:
        assert redact.redact(t) == t


def test_redact_deep_walks_dicts_and_lists():
    before = {"a": ["x@y.com", 3], "b": {"c": "sk-abcdefgh12"}}
    after = {"a": ["[email]", 3], "b": {"c": "[api-key]"}}
    assert redact.redact_deep(before) == after


# ---- settings ----
def test_settings_defaults_overrides_and_errors():
    d = settings.load_settings({})
    assert d["max_dollars"] == 0.05
    assert d["daily_cap"] == 0.25
    assert d["host"] == "127.0.0.1"
    assert d["port"] == 8000
    changed = settings.load_settings(
        {"AGENT_PORT": "9001", "AGENT_DAILY_CAP": "1.5"}
    )
    assert changed["port"] == 9001
    bad_settings = (
        {"AGENT_PORT": "abc"},
        {"AGENT_MAX_DOLLARS": "-1"},
        {"AGENT_MAX_CALLS": "0"},
    )
    for bad in bad_settings:
        try:
            settings.load_settings(bad)
            assert False
        except ValueError:
            pass
    assert "OPENAI_API_KEY" not in str(d)


# ---- trace ----
class FakeHelper:
    def __init__(self, result=None, error=None):
        default = {
            "answer": "Ms. Rao",
            "found": True,
            "sources": ["a#1"],
            "valid": True,
        }
        self.result = result or default
        self.error = error
        self.hook = None
        self.history = []

    def ask(self, q):
        if self.error:
            raise self.error
        if self.hook:
            self.hook(
                "search_notes",
                {"query": "leader sk-abcdefgh12"},
                "[club_overview.txt#4] The club leader is Ms. Rao.",
            )
        return dict(self.result)


def test_trace_records_run_with_ids_steps_and_redaction():
    path = tmp("t.jsonl")
    t = run_trace.Tracer(path)
    question = "mail me at asha@example.com"
    r, run_id = run_trace.traced_ask(FakeHelper(), question, t)
    rows = run_trace.read_run(path, run_id)
    assert [x["kind"] for x in rows] == ["question", "tool_call", "final"]
    assert [x["step"] for x in rows] == [1, 2, 3]
    text = open(path, encoding="utf-8").read()
    assert "asha@" not in text and "sk-abc" not in text
    assert "[email]" in text and "[api-key]" in text
    assert rows[1]["tool"] == "search_notes" and rows[1]["result_chars"] > 0


def test_trace_time_is_not_mistaken_for_a_phone_number():
    path = tmp("t.jsonl")
    t = run_trace.Tracer(path)
    t.new_run("hello")
    row = run_trace.read_run(path, t.run_id)[0]
    assert "[phone]" not in row["time"]
    assert len(row["time"]) == 19


def test_each_question_gets_its_own_run_id_and_errors_are_traced():
    path = tmp("t.jsonl")
    t = run_trace.Tracer(path)
    _, a = run_trace.traced_ask(FakeHelper(), "q1", t)
    _, b = run_trace.traced_ask(FakeHelper(), "q2", t)
    assert a != b and len(run_trace.read_run(path, a)) == 3
    try:
        broken = FakeHelper(error=RuntimeError("boom"))
        run_trace.traced_ask(broken, "q3", t)
        assert False
    except RuntimeError:
        assert run_trace.read_run(path, t.run_id)[-1]["kind"] == "error"


def test_guarded_client_adds_model_calls_to_the_trace():
    path = tmp("t.jsonl")
    t = run_trace.Tracer(path)
    t.new_run("q")
    g = ship.GuardedClient(Flaky([ok()]), log_file=tmp("l.jsonl"), tracer=t)
    g.responses.create(model="m")
    rows = run_trace.read_run(path, t.run_id)
    assert [x["kind"] for x in rows] == ["question", "model_call"]


# ---- daily cap, alert, stop switch ----
def make(responses, ledger, day, **kw):
    alerts = []
    g = ship.GuardedClient(
        Flaky(responses),
        log_file=tmp("l.jsonl"),
        ledger_file=ledger,
        today=lambda: day,
        alert=alerts.append,
        **kw,
    )
    return g, alerts


def test_daily_cap_survives_restart_and_stops():
    ledger = tmp("ledger.json")
    g1, _ = make(
        [ok(1_000_000, 0)] * 2, ledger, "2026-12-03",
        daily_cap=0.25, max_dollars=5,
    )
    # $0.20 spent today
    g1.responses.create(model="m")
    g1.responses.create(model="m")
    # a new program run, same day
    g2, _ = make(
        [ok(1_000_000, 0)] * 3, ledger, "2026-12-03",
        daily_cap=0.25, max_dollars=5,
    )
    assert abs(g2.spent_today - 0.2) < 1e-9
    # $0.30: now over the cap
    g2.responses.create(model="m")
    try:
        g2.responses.create(model="m")
        assert False
    except ship.BudgetExceeded as e:
        assert "today's cap" in str(e)


def test_new_day_resets_the_daily_total():
    ledger = tmp("ledger.json")
    g1, _ = make([ok(1_000_000, 0)], ledger, "2026-12-03", daily_cap=1)
    g1.responses.create(model="m")
    g2, _ = make([ok()], ledger, "2026-12-04", daily_cap=1)
    assert g2.spent_today == 0.0


def test_alert_fires_once_at_eighty_percent():
    g, alerts = make(
        [ok(1_000_000, 0)] * 4, tmp("l.json"), "2026-12-03",
        daily_cap=0.5, max_dollars=5,
    )
    for _ in range(4):
        # 0.1, 0.2, 0.3, 0.4
        g.responses.create(model="m")
    assert len(alerts) == 1 and "80%" in alerts[0]


def test_stop_switch_blocks_the_next_call_and_can_be_removed():
    stop = tmp("STOP")
    g = ship.GuardedClient(
        Flaky([ok(), ok()]), log_file=tmp("l.jsonl"), stop_file=stop
    )
    g.responses.create(model="m")
    open(stop, "w").close()
    try:
        g.responses.create(model="m")
        assert False
    except ship.StopRequested:
        pass
    os.remove(stop)
    g.responses.create(model="m")


# ---- answer cache ----
GOOD = {
    "answer": "45 cm",
    "sources": ["tomatoes.txt#2"],
    "found": True,
    "valid": True,
    "checked": True,
}


class CountingHelper(FakeHelper):
    def __init__(self, result=GOOD):
        super().__init__(result)
        self.asked = 0

    def ask(self, q):
        self.asked += 1
        return dict(self.result)


def test_cache_hit_skips_the_model_and_normalises_the_question():
    c = cache.AnswerCache(tmp("c.json"), "fp1")
    h = CountingHelper()
    ch = cache.CachedHelper(h, c)
    assert not ch.ask("How far apart are tomatoes?").get("cached")
    r = ch.ask("  how far apart   are tomatoes ")
    assert r["cached"] is True and r["answer"] == "45 cm" and h.asked == 1


def test_cache_never_stores_unchecked_or_invalid_answers():
    c = cache.AnswerCache(tmp("c.json"), "fp1")
    c.put("q", {**GOOD, "checked": False})
    c.put("q2", {**GOOD, "valid": False})
    assert c.get("q") is None and c.get("q2") is None


def test_cache_is_dropped_when_the_library_changes_and_survives_restart():
    path = tmp("c.json")
    cache.AnswerCache(path, "fp1").put("q", GOOD)
    assert cache.AnswerCache(path, "fp1").get("q")["answer"] == "45 cm"
    assert cache.AnswerCache(path, "fp2").get("q") is None


def test_cache_skips_follow_ups_and_memory_commands():
    c = cache.AnswerCache(tmp("c.json"), "fp")
    h = CountingHelper()
    h.history = [{"role": "user", "content": "x"}]
    ch = cache.CachedHelper(h, c)
    ch.ask("And basil?")
    ch.ask("And basil?")
    assert h.asked == 2 and c.get("And basil?") is None
    h.history = []
    ch.ask("remember: hi")
    assert c.get("remember: hi") is None


def test_library_fingerprint_changes_when_a_file_changes():
    d = tempfile.mkdtemp()
    open(os.path.join(d, "a.txt"), "w").write("one")
    f1 = cache.library_fingerprint(d)
    open(os.path.join(d, "a.txt"), "w").write("two words")
    assert f1 != cache.library_fingerprint(d)


# ---- web endpoint ----
def call_server(factory, method, path, body=None, raw=None):
    t = run_trace.Tracer(tmp("tr.jsonl"))
    srv = server.make_server(factory, t, "127.0.0.1", 0)
    th = threading.Thread(target=srv.handle_request)
    th.start()
    port = srv.server_address[1]
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    if raw is not None:
        data = raw
    elif body is not None:
        data = json.dumps(body).encode()
    else:
        data = None
    conn.request(method, path, data, {"Content-Type": "application/json"})
    resp = conn.getresponse()
    out = json.loads(resp.read() or b"{}")
    th.join()
    srv.server_close()
    return resp.status, out


def test_server_health_and_ask():
    assert call_server(FakeHelper, "GET", "/health") == (200, {"ok": True})
    question = {"question": "Who is the club leader?"}
    code, out = call_server(FakeHelper, "POST", "/ask", question)
    assert code == 200 and out["answer"] == "Ms. Rao"
    assert len(out["run_id"]) == 8 and out["cached"] is False


def test_server_rejects_bad_requests():
    bad = call_server(FakeHelper, "POST", "/ask", raw=b"not json")
    assert bad[0] == 400
    empty = call_server(FakeHelper, "POST", "/ask", {"question": ""})
    assert empty[0] == 400
    too_long = call_server(FakeHelper, "POST", "/ask", {"question": "x" * 301})
    assert too_long[0] == 400
    memory = call_server(
        FakeHelper, "POST", "/ask", {"question": "remember: my key"}
    )
    assert memory[0] == 400
    big = call_server(FakeHelper, "POST", "/ask", raw=b"{" + b" " * 2500)
    assert big[0] == 413
    assert call_server(FakeHelper, "GET", "/nothing")[0] == 404


def test_server_returns_503_on_budget_and_500_without_details():
    def over_budget():
        return FakeHelper(error=ship.BudgetExceeded("Stopped: cap"))

    def broken():
        return FakeHelper(error=RuntimeError("secret internal detail"))

    code, out = call_server(over_budget, "POST", "/ask", {"question": "q"})
    assert code == 503 and "cap" in out["error"]
    code, out = call_server(broken, "POST", "/ask", {"question": "q"})
    assert code == 500 and "secret" not in json.dumps(out)


if __name__ == "__main__":
    n = 0
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn()
            n += 1
            print("pass", k)
    print(n, "tests passed")
