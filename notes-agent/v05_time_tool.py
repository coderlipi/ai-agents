# Step 5: give the agent a tool. A tool is a function the agent may use.

# datetime knows dates and times. function_tool makes our function a tool.
from datetime import datetime
from agents import Agent, Runner, function_tool

MODEL = "gpt-5-mini"


# The line with @ tells the SDK: "this function is a tool for the agent".
@function_tool
def get_time() -> str:
    """Return today's date and the current time."""
    # Ask the computer for the time, then write it as text.
    now = datetime.now()
    return now.strftime("%A, %d %B %Y, %H:%M")


# This time we give the agent a list of tools it may use.
agent = Agent(
    name="Notes Helper",
    instructions="You are a friendly helper. Use your tools when they help.",
    model=MODEL,
    tools=[get_time],
)

result = Runner.run_sync(agent, "What day is it today, and what time is it?")
print(result.final_output)

# Show which tools the agent used, so we can see it really called our code.
for item in result.new_items:
    if item.type == "tool_call_item":
        print("Tool used:", item.raw_item.name)
