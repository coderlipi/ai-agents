"""Part 1 with OpenAI (Responses API): same Research Helper, same loop, same stop rule as agent.py.
Only the model call and the tool format change."""
import json
import sys

from agent import read_file, system_message      # same tool and same rules as the Claude version

MODEL = "gpt-6-luna"            # cheapest current model on OpenAI's pricing page when checked; confirm before recording
MAX_STEPS = 6                   # stop rule: never loop more than this

TOOLS = [
    {
        "type": "function",
        "name": "read_file",
        "description": "Read one text file from the library. Give the file name, for example tomatoes.txt.",
        "parameters": {
            "type": "object",
            "properties": {"filename": {"type": "string", "description": "Name of the file to read"}},
            "required": ["filename"],
            "additionalProperties": False,
        },
    }
]


USAGE = {"input": 0, "output": 0, "calls": 0}      # running totals, so we can show the real cost


def run_agent(client, question):
    items = [{"role": "user", "content": question}]
    for step in range(MAX_STEPS):
        response = client.responses.create(
            model=MODEL, instructions=system_message(), tools=TOOLS, input=items, max_output_tokens=800
        )
        usage = getattr(response, "usage", None)
        if usage:                                                  # count tokens used by this call
            USAGE["input"] += usage.input_tokens
            USAGE["output"] += usage.output_tokens
        USAGE["calls"] += 1
        items += response.output                                   # keep what the model said
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:                                              # no tool wanted: the model is done
            return response.output_text
        for call in calls:
            args = json.loads(call.arguments or "{}")              # arguments arrive as a JSON string
            text = read_file(args.get("filename", ""))
            items.append({"type": "function_call_output", "call_id": call.call_id, "output": text})
    return "Stopped: too many steps."


if __name__ == "__main__":
    from openai import OpenAI                                      # reads OPENAI_API_KEY from the environment
    question = " ".join(sys.argv[1:]) or "Who is the club leader?"
    print(run_agent(OpenAI(), question))
