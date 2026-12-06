"""One tiny place to talk to the AI. Works with Groq (free), Gemini or OpenAI."""
# STEP 0: how the app connects to the AI.
# Every other file asks THIS file for the connection, so changing the AI
# provider means editing one place (.env), never the code.
import os

# python-dotenv reads the secret key from the .env file into the program.
from dotenv import load_dotenv

# The "openai" package works with many providers, not only OpenAI.
from openai import OpenAI

# Read .env now, so os.getenv() below can find our settings.
load_dotenv()

# Which AI model to use. Change it in .env, for example openai/gpt-oss-120b.
MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

# We build the connection once and keep it here, so we do not rebuild it
# for every question.
_client = None


def client() -> OpenAI:
    global _client
    if _client is None:
        # 1. Read the secret key and clean it: remove spaces and quote marks
        #    that people sometimes paste by mistake.
        key = os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY") or ""
        key = key.strip().strip('"').strip("'")
        # 2. Make the connection.
        #    base_url = which company's server to call (Groq, Gemini, OpenAI).
        #    timeout  = give up after 30 seconds instead of waiting forever.
        #    max_retries = try one more time if the first call fails.
        _client = OpenAI(
            api_key=key,
            base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"),
            timeout=30,
            max_retries=1,
        )
    return _client
