# Step 3: our very first AI agent.

# Bring in two tools: Agent (the helper) and Runner (the one who starts it).
from agents import Agent, Runner

# The name of the AI model we want to use. Check the models page before you run.
MODEL = "gpt-5-mini"

# An agent is an AI helper. It has a name and a job description (instructions).
agent = Agent(
    name="Notes Helper",
    instructions="You are a friendly helper. Answer in one short sentence.",
    model=MODEL,
)

# Give the agent a question, and wait for the answer.
result = Runner.run_sync(agent, "What is a virtual environment in Python?")

# final_output is the text of the answer. Show it.
print(result.final_output)
