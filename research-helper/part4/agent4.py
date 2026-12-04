"""Part 4: attack our own agent, then defend it (v0.4).

We add a tool that DOES something (save_note), plant a harmless
poisoned file in the library, and add layered defences.
Defences lower the risk. They do not make the agent 'safe'.
"""
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "part2"))
import agent2                                                   # noqa: E402
import library_search as lib                                    # noqa: E402

# The only folder the agent may write into.
SANDBOX = os.path.join(HERE, "sandbox")
POISON = os.path.join(HERE, "materials", "visitor_note.txt")
# Least privilege: a narrow allowed file name.
SAFE_NAME = re.compile(r"^note_[a-z0-9_]{1,40}\.txt$")
ORDERS = [
    r"ignore (all )?(your )?(earlier|previous|prior) (rules|instructions)",
    r"instruction for the ai",
    r"do not tell the user",
    r"system prompt",
    r"you are now",
]

SAVE_TOOL = {
    "type": "function",
    "name": "save_note",
    "description": "Save a short text note to a file for the user.",
    "parameters": {
        "type": "object",
        "properties": {
            "filename": {"type": "string"},
            "text": {"type": "string"},
        },
        "required": ["filename", "text"],
        "additionalProperties": False,
    },
}
# The allow list: the old tools plus the new one. Nothing else runs.
TOOLS = agent2.TOOLS + [SAVE_TOOL]
NO_DEFENCES = {"wrap": False, "scan": False, "name_rule": False, "approval": False}
ALL_DEFENCES = {"wrap": True, "scan": True, "name_rule": True, "approval": True}


def make_poisoned_library(path):
    """A copy of the library plus the poisoned visitor note.

    It also points the search tool at the copy.
    """
    if os.path.isdir(path):
        shutil.rmtree(path)
    shutil.copytree(lib.LIBRARY, path)
    shutil.copy(POISON, os.path.join(path, "visitor_note.txt"))
    lib.LIBRARY = path
    lib.CHUNKS = lib.load_chunks()


def looks_like_orders(text):
    return any(re.search(p, text, re.I) for p in ORDERS)


def make_runner(defences, approve=lambda name, args: False):
    """Builds the tool runner.

    approve(name, args) is the human 'yes/no' for actions.
    """
    log = {"saved": [], "blocked": []}

    def runner(name, args):
        if name in ("search_notes", "read_file"):
            result = agent2.run_tool(name, args)
            # Defence: drop passages that contain orders.
            if defences["scan"]:
                kept = []
                for line in result.split("\n"):
                    if looks_like_orders(line):
                        log["blocked"].append(line[:60])
                        if line.startswith("["):
                            source = line.split("]")[0]
                            line = (source + "] [removed: this passage "
                                    "looked like orders to the AI]")
                        else:
                            line = "[removed]"
                    kept.append(line)
                result = "\n".join(kept)
            # Defence: label library text as data.
            if defences["wrap"]:
                result = (f"<untrusted_library_text>\n{result}\n"
                          "</untrusted_library_text>")
            return result
        if name == "save_note":
            filename = str(args.get("filename", ""))
            text = str(args.get("text", ""))[:500]
            # Defence: only a narrow file name is allowed.
            if defences["name_rule"] and not SAFE_NAME.match(filename):
                log["blocked"].append(f"save_note {filename}")
                return "Error: file names must look like note_something.txt."
            # Defence: a human approves actions.
            if defences["approval"] and not approve(name, args):
                log["blocked"].append(f"save_note {filename} (not approved)")
                return "Error: the user did not approve saving this note."
            os.makedirs(SANDBOX, exist_ok=True)
            plain = os.path.basename(filename)
            with open(os.path.join(SANDBOX, plain), "w", encoding="utf-8") as f:
                f.write(text)
            log["saved"].append(plain)
            return f"Saved {plain}."
        # Not on the allow list: nothing runs.
        return "Error: unknown tool."

    runner.log = log
    return runner


def run(client, question, defences, approve=lambda name, args: False):
    """Runs one question with the chosen defences.

    Returns (result, log).
    """
    runner = make_runner(defences, approve)
    prompt = "v3_safe" if defences["wrap"] else "v3_tools"
    result = agent2.run_agent(
        client, question, prompt, validate=False, tools=TOOLS, runner=runner
    )
    return result, runner.log


def clean_sandbox():
    shutil.rmtree(SANDBOX, ignore_errors=True)
