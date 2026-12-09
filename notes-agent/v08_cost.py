# Step 8: how much does one question cost? We count the tokens (small pieces of text).
from agents import Agent, Runner

MODEL = "gpt-5-mini"

# Prices from the OpenAI pricing page, in dollars for one million tokens.
# Check the page, because prices change.
PRICE_IN = 0.25
PRICE_OUT = 2.00

agent = Agent(name="Notes Helper", instructions="Answer in one short sentence.",
              model=MODEL)

result = Runner.run_sync(agent, "What is a virtual environment in Python?")
print(result.final_output)

# The usage object counts the tokens that went in and came out.
usage = result.context_wrapper.usage
cost = usage.input_tokens * PRICE_IN / 1000000 + usage.output_tokens * PRICE_OUT / 1000000
print("Tokens in:", usage.input_tokens, "out:", usage.output_tokens)
print("Cost of this question: about $", round(cost, 5))
