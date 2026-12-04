"""Part 1, ONE standalone file (OpenAI, Responses API): the Research Helper.

Everything you need is here: the library path, the tool, the rules,
the loop and the stop rule.

Run:
    python agent_standalone.py "Who is the club leader?"

Break-it demo (we remove the stop check, with a small cap that protects
your wallet):
    python agent_standalone.py --no-stop "Who is the club leader?"
"""
import json
import os
import sys

# The cheapest text model on OpenAI's official pricing page
# (read on 2026-12-03). Check the page again before you rely on it.
MODEL = "gpt-6-luna"
# Stop rule 2: never loop more than this many steps.
MAX_STEPS = 6
# Only for the --no-stop demo: a small cap so the demo cannot run up a bill.
DEMO_CAP = 8
LIBRARY = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "library"
)

TOOLS = [{
    "type": "function",
    "name": "read_file",
    "description": (
        "Read one text file from the library. "
        "Give the file name, for example tomatoes.txt."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "filename": {
                "type": "string",
                "description": "Name of the file to read",
            },
        },
        "required": ["filename"],
        "additionalProperties": False,
    },
}]


def read_file(filename):
    # The tool. Our code runs it, not the model.
    # Only plain file names are allowed, no folders.
    path = os.path.join(LIBRARY, os.path.basename(str(filename)))
    if not os.path.isfile(path):
        return "Error: no file with that name."
    with open(path, encoding="utf-8") as f:
        return f.read()


def system_message():
    names = ", ".join(sorted(os.listdir(LIBRARY)))
    return (
        "You are a careful research helper. "
        "Answer only from the library files, using the read_file tool. "
        f"The library has these files: {names}. "
        "Answer in one or two short sentences and say which file you used. "
        "If the files do not say, answer exactly: not found."
    )


def ask_model(client, items):
    return client.responses.create(
        model=MODEL,
        instructions=system_message(),
        tools=TOOLS,
        input=items,
        max_output_tokens=800,
    )


def run_agent(client, question):
    items = [{"role": "user", "content": question}]
    # Stop rule 2: a step limit.
    for step in range(MAX_STEPS):
        response = ask_model(client, items)
        # Keep what the model said.
        items += response.output
        calls = [
            item for item in response.output
            if item.type == "function_call"
        ]
        # Stop rule 1: no tool wanted, so the model is done.
        if not calls:
            return response.output_text
        for call in calls:
            # The arguments arrive as a JSON string.
            args = json.loads(call.arguments or "{}")
            result = read_file(args.get("filename", ""))
            items.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": result,
            })
    return "Stopped: too many steps."


def demo_no_stop(client, question, cap=DEMO_CAP):
    # BREAK-IT: the same loop with stop rule 1 and the step limit removed.
    # Only the small demo cap protects the wallet.
    # We return one row per step, so we can show what happened.
    items = [{"role": "user", "content": question}]
    log = []
    for step in range(cap):
        response = ask_model(client, items)
        items += response.output
        calls = [
            item for item in response.output
            if item.type == "function_call"
        ]
        log.append({
            "step": step + 1,
            "tool_calls": [c.name for c in calls],
            "text": (response.output_text or "")[:80],
        })
        for call in calls:
            args = json.loads(call.arguments or "{}")
            result = read_file(args.get("filename", ""))
            items.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": result,
            })
        # There is no "if not calls: return" here,
        # so the loop keeps asking the model again.
    return log


if __name__ == "__main__":
    # The package reads OPENAI_API_KEY from the environment.
    from openai import OpenAI
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    question = " ".join(args) or "Who is the club leader?"
    if "--no-stop" in sys.argv:
        for row in demo_no_stop(OpenAI(), question):
            print(row)
        print(f"Stopped only by our demo cap of {DEMO_CAP} calls.")
    else:
        print(run_agent(OpenAI(), question))
