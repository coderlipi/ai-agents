# Step 6: a second tool. Now the agent has to CHOOSE which tool to use.

from datetime import datetime
from pathlib import Path
from agents import Agent, Runner, function_tool

MODEL = "gpt-5-mini"

# This is the folder where our notes live.
NOTES_FOLDER = Path("notes")


@function_tool
def get_time() -> str:
    """Return today's date and the current time."""
    now = datetime.now()
    return now.strftime("%A, %d %B %Y, %H:%M")


@function_tool
def list_notes() -> str:
    """List the names of all the note files."""
    # Make an empty list, then add the name of every file in the folder.
    names = []
    for file in sorted(NOTES_FOLDER.iterdir()):
        names.append(file.name)
    # Join the names into one line of text, separated by commas.
    return ", ".join(names)


agent = Agent(
    name="Notes Helper",
    instructions="You are a friendly helper. Use your tools when they help.",
    model=MODEL,
    tools=[get_time, list_notes],
)

result = Runner.run_sync(agent, "What notes do I have?")
print(result.final_output)

for item in result.new_items:
    if item.type == "tool_call_item":
        print("Tool used:", item.raw_item.name)
