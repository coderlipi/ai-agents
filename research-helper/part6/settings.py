"""Part 5: settings come from the environment (never from the code).
Each one has a safe default and a clear error if it is wrong."""
import os


def _number(name, default, cast):
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    try:
        value = cast(raw)
    except ValueError:
        raise ValueError(f"{name} must be a number, got {raw!r}")
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero, got {raw!r}")
    return value


def load_settings(env=None):
    """Reads AGENT_* variables.
    The API key stays in OPENAI_API_KEY and is read by the OpenAI client,
    never stored here."""
    saved = os.environ
    if env is not None:
        # test hook: use a fake environment
        os.environ = {**env}
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        return {
            # per run of the program
            "max_dollars": _number("AGENT_MAX_DOLLARS", 0.05, float),
            "max_calls": _number("AGENT_MAX_CALLS", 100, int),
            # per calendar day, remembered in a file
            "daily_cap": _number("AGENT_DAILY_CAP", 0.25, float),
            # local only by default
            "host": os.environ.get("AGENT_HOST", "127.0.0.1"),
            "port": _number("AGENT_PORT", 8000, int),
            "log_file": os.environ.get(
                "AGENT_LOG_FILE", os.path.join(here, "agent_log.jsonl")
            ),
            "trace_file": os.environ.get(
                "AGENT_TRACE_FILE", os.path.join(here, "agent_trace.jsonl")
            ),
            "ledger_file": os.environ.get(
                "AGENT_LEDGER_FILE", os.path.join(here, "spend_ledger.json")
            ),
            "stop_file": os.environ.get(
                "AGENT_STOP_FILE", os.path.join(here, "STOP")
            ),
            "cache_file": os.environ.get(
                "AGENT_CACHE_FILE", os.path.join(here, "answer_cache.json")
            ),
        }
    finally:
        os.environ = saved
