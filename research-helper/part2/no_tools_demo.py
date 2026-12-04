"""Part 2, chapter 17: a false-premise question, with and without tools.

Run:
    python no_tools_demo.py           (no tools, vague prompt, 3 times)
    python no_tools_demo.py --tools   (our smart agent with tools, 3 times)
"""
import sys

from openai import OpenAI

import agent2

QUESTION = "Why does the club use chemical sprays on tomatoes?"
client = OpenAI()

for run in range(1, 4):
    print(f"Run {run}:")
    if "--tools" in sys.argv:
        result = agent2.run_agent(client, QUESTION)
        print("  ", result["answer"], result["sources"])
    else:
        # No tools at all: the model can only guess.
        reply = client.responses.create(
            model=agent2.MODEL,
            instructions=agent2.load_prompt("v1_vague"),
            input=QUESTION,
            max_output_tokens=800,
        )
        print("  ", reply.output_text)
