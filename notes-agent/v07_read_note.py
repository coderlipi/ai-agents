# Step 7 (final): the agent reads our notes and tells us the source file.

from datetime import datetime
from pathlib import Path
from agents import Agent, Runner, function_tool

MODEL = "gpt-5-mini"
NOTES_FOLDER = Path("notes")


@function_tool
def get_time() -> str:
    """Return today's date and the current time."""
    now = datetime.now()
    return now.strftime("%A, %d %B %Y, %H:%M")


@function_tool
def list_notes() -> str:
    """List the names of all the note files."""
    names = []
    for file in sorted(NOTES_FOLDER.iterdir()):
        names.append(file.name)
    return ", ".join(names)


@function_tool
def read_note(name: str) -> str:
    """Read one note file. The name is the file name, like recipe.txt."""
    # Keep only the file name, so nobody can ask for files outside the notes folder.
    name = Path(name).name
    file = NOTES_FOLDER / name
    # If there is no such file, say so instead of crashing.
    if not file.exists():
        return "There is no note with that name."
    # Open the file and give back everything written inside.
    return file.read_text(encoding="utf-8")


agent = Agent(
    name="Notes Helper",
    instructions=(
        "You answer questions about the user's notes. "
        "First use list_notes to see the files. Then use read_note to read the "
        "right file. Answer only from the notes. If the answer is not in the "
        "notes, say so. End your answer with: Source: <file name>."
    ),
    model=MODEL,
    tools=[get_time, list_notes, read_note],
)

# Let the person type a question.
question = input("Ask your notes: ")
result = Runner.run_sync(agent, question)
print(result.final_output)

# Show the tools the agent used, in order.
for item in result.new_items:
    if item.type == "tool_call_item":
        print("Tool used:", item.raw_item.name)
