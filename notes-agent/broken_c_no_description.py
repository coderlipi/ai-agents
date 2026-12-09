# Break it on purpose 2: tools with NO description line (no docstring) and bad names.
# The agent can not tell what a() and b() do, so it never opens the notes.
from pathlib import Path
from agents import Agent, Runner, function_tool

MODEL = "gpt-5-mini"


@function_tool
def a() -> str:
    return ", ".join(sorted(f.name for f in Path("notes").iterdir()))


@function_tool
def b(n: str) -> str:
    return Path("notes/" + n).read_text(encoding="utf-8")


agent = Agent(name="Notes Helper", instructions="Use your tools.", model=MODEL,
              tools=[a, b])
result = Runner.run_sync(agent, "How long do I cook the soup?")
print(result.final_output)
for item in result.new_items:
    if item.type == "tool_call_item":
        print("Tool used:", item.raw_item.name)
print("Tools used:", len([i for i in result.new_items if i.type == "tool_call_item"]))
