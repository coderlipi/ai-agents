# Step 4: the instructions change how the agent behaves.

from agents import Agent, Runner

MODEL = "gpt-5-mini"

# Agent one: short and serious.
short_agent = Agent(
    name="Short Helper",
    instructions="Answer in one short sentence.",
    model=MODEL,
)

# Agent two: the same brain, but a different job description.
teacher_agent = Agent(
    name="Kind Teacher",
    instructions="You are a kind teacher. Explain like I am 10 years old, "
    "with a small example.",
    model=MODEL,
)

# We ask both agents the very same question.
question = "What is a virtual environment in Python?"

print("--- Short Helper ---")
print(Runner.run_sync(short_agent, question).final_output)

print("--- Kind Teacher ---")
print(Runner.run_sync(teacher_agent, question).final_output)
