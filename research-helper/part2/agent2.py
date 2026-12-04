"""Part 2: the Research Helper, smart version (v0.2).

Clear instructions from a versioned prompt file, two checked tools,
library search, and answers that must cite real sources.
"""
import json
import os
import re
import sys

import library_search as lib

# Cheapest current model on OpenAI's pricing page when checked.
# Confirm the page again before you rely on it.
MODEL = "gpt-6-luna"
# Stop rule: never loop more than this many steps.
MAX_STEPS = 8
# How many times we send a bad answer back for correction.
MAX_FIXES = 2
PROMPT_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "prompts"
)
USAGE = {"input": 0, "output": 0, "calls": 0}

TOOLS = [
    {
        "type": "function",
        "name": "search_notes",
        "description": (
            "Search the library and return the best matching passages. "
            "Each passage starts with its source in square brackets."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "A short phrase, for example 'tomato spacing'",
                },
                "max_results": {
                    "type": "integer",
                    "description": "How many passages to return, 1 to 5. Default 3.",
                },
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "read_file",
        "description": (
            "Read one whole library file, for example tomatoes.txt. "
            "Use only when search_notes is not enough."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "Name of the file",
                },
            },
            "required": ["filename"],
            "additionalProperties": False,
        },
    },
]


def load_prompt(version):
    path = os.path.join(PROMPT_DIR, version + ".txt")
    with open(path, encoding="utf-8") as f:
        return f.read()


def run_tool(name, args):
    if name == "search_notes":
        return lib.search_notes(args.get("query"), args.get("max_results", 3))
    if name == "read_file":
        return lib.read_file(args.get("filename"))
    return "Error: unknown tool."


def note_sources(name, args, result, seen):
    # Evidence tracking: remember which sources the tools really returned.
    if name == "search_notes":
        seen.update(re.findall(r"^\[([^\]]+)\]", result, re.M))
    elif name == "read_file" and not result.startswith("Error"):
        seen.add(os.path.basename(str(args.get("filename", ""))))


def source_ok(source, seen):
    if source in seen or source.split("#")[0] in seen:
        return True
    return any(s.startswith(source + "#") for s in seen)


def check_answer(text, seen):
    # Output validation.
    # Returns (data, None) if good, or (None, problem) if bad.
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        data = json.loads(cleaned)
    except ValueError:
        return None, "The reply was not valid JSON."
    if not isinstance(data, dict) or {"answer", "sources", "found"} - set(data):
        return None, "The JSON must have answer, sources and found."
    if not (isinstance(data["answer"], str)
            and isinstance(data["sources"], list)
            and isinstance(data["found"], bool)):
        return None, "answer must be text, sources a list, found true or false."
    if data["found"] and not data["sources"]:
        return None, "found is true but no sources were given."
    for source in data["sources"]:
        if not isinstance(source, str) or not source_ok(source, seen):
            return None, f"The source {source!r} was not returned by any tool."
    return data, None


def ask_model(client, instructions, items, tools=None):
    response = client.responses.create(
        model=MODEL,
        instructions=instructions,
        tools=tools or TOOLS,
        input=items,
        max_output_tokens=800,
    )
    usage = getattr(response, "usage", None)
    if usage:
        USAGE["input"] += usage.input_tokens
        USAGE["output"] += usage.output_tokens
    USAGE["calls"] += 1
    return response


def run_agent(client, question, prompt_version="v2_clear", validate=True,
              history=None, extra="", max_steps=MAX_STEPS, tools=None,
              runner=None, hook=None):
    # history = earlier turns (Part 3),
    # extra = text added to the instructions (memory notes).
    instructions = load_prompt(prompt_version) + extra
    items = list(history or []) + [{"role": "user", "content": question}]
    seen, fixes, evidence = set(), 0, []
    # Part 4 plugs in its own tools and guarded runner.
    tools, runner = tools or TOOLS, runner or run_tool
    for step in range(max_steps):
        response = ask_model(client, instructions, items, tools)
        items += response.output
        calls = [
            item for item in response.output
            if item.type == "function_call"
        ]
        if calls:
            for call in calls:
                args = json.loads(call.arguments or "{}")
                result = runner(call.name, args)
                note_sources(call.name, args, result, seen)
                evidence.append(result)
                # Part 5: lets the tracer record every tool call.
                if hook:
                    hook(call.name, args, result)
                items.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": result,
                })
            continue
        # The vague version: no checks at all.
        if not validate:
            return {
                "answer": response.output_text, "sources": [],
                "found": None, "valid": None, "steps": step + 1,
                "evidence": evidence,
            }
        data, problem = check_answer(response.output_text, seen)
        if data:
            return {**data, "valid": True, "steps": step + 1,
                    "evidence": evidence}
        if fixes >= MAX_FIXES:
            return {
                "answer": "could not verify an answer", "sources": [],
                "found": False, "valid": False, "steps": step + 1,
                "evidence": evidence,
            }
        # Send the problem back once more.
        fixes += 1
        items.append({
            "role": "user",
            "content": (
                f"Your reply was rejected: {problem} "
                "Reply again with JSON only, "
                "citing only sources the tools returned."
            ),
        })
    return {
        "answer": "Stopped: too many steps.", "sources": [], "found": False,
        "valid": False, "steps": max_steps, "evidence": evidence,
    }


if __name__ == "__main__":
    # The package reads OPENAI_API_KEY from the environment.
    from openai import OpenAI
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    vague = "--vague" in sys.argv
    # --prompt NAME picks another prompt file, for example v2b_short.
    version = "v1_vague" if vague else "v2_clear"
    if "--prompt" in sys.argv:
        version = sys.argv[sys.argv.index("--prompt") + 1]
        args = [a for a in args if a != version]
    question = " ".join(args) or "Who is the club leader?"
    result = run_agent(OpenAI(), question, version, validate=not vague)
    # One labelled box per line, so the answer is easy to read.
    for key in ("answer", "sources", "found", "valid", "steps"):
        print(f"{key}: {json.dumps(result[key], ensure_ascii=False)}")
    if "--usage" in sys.argv:
        print("tokens:", USAGE["input"], "in,", USAGE["output"], "out")
