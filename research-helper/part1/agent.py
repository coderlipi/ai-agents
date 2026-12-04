"""Part 1: the Research Helper, first working agent (v0.1).
It asks Claude a question, lets Claude read files from the library, and stops by a rule."""
import os
import sys

MODEL = "claude-haiku-5-5"      # cheapest current model; check the official models page before recording
MAX_STEPS = 6                   # stop rule: never loop more than this
LIBRARY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library")

TOOLS = [
    {
        "name": "read_file",
        "description": "Read one text file from the library. Give the file name, for example tomatoes.txt.",
        "input_schema": {
            "type": "object",
            "properties": {"filename": {"type": "string", "description": "Name of the file to read"}},
            "required": ["filename"],
        },
    }
]


def read_file(filename):
    """The tool. Our code runs it, not the model."""
    name = os.path.basename(filename)            # only plain file names, no folders
    path = os.path.join(LIBRARY, name)
    if not os.path.isfile(path):
        return "Error: no file with that name."
    with open(path, encoding="utf-8") as f:
        return f.read()


def system_message():
    names = ", ".join(sorted(os.listdir(LIBRARY)))
    return (
        "You are a careful research helper. Answer only from the library files, using the read_file tool. "
        f"The library has these files: {names}. "
        "Answer in one or two short sentences and say which file you used. "
        "If the files do not say, answer exactly: not found."
    )


def get_text(reply):
    return "".join(block.text for block in reply.content if block.type == "text")


def run_agent(client, question):
    messages = [{"role": "user", "content": question}]
    for step in range(MAX_STEPS):
        reply = client.messages.create(
            model=MODEL, max_tokens=500, system=system_message(), tools=TOOLS, messages=messages
        )
        messages.append({"role": "assistant", "content": reply.content})
        if reply.stop_reason != "tool_use":        # the model is done
            return get_text(reply)
        results = []
        for block in reply.content:
            if block.type == "tool_use":
                text = read_file(block.input.get("filename", ""))
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": text})
        messages.append({"role": "user", "content": results})
    return "Stopped: too many steps."


if __name__ == "__main__":
    import anthropic                                # reads ANTHROPIC_API_KEY from the environment
    question = " ".join(sys.argv[1:]) or "Who is the club leader?"
    print(run_agent(anthropic.Anthropic(), question))
