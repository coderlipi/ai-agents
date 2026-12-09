# step1_llm.py - The phone line to the AI.
# Every other file calls this file when it wants to talk to the AI.

import os                          # lets Python read settings
from dotenv import load_dotenv     # reads the secret key from the .env file
from openai import OpenAI          # the helper that talks to the AI

# 1. Read the secret key from the .env file.
load_dotenv()

# 2. Make the connection. Groq is free, and it speaks the same language as OpenAI.
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)
MODEL = "openai/gpt-oss-120b"      # the AI brain we ask

# 3. A tiny helper: send messages, get the answer back as text.
#    as_json=True asks for a JSON answer (we need that in step 3).
def ask(messages, as_json=False):
    options = {"response_format": {"type": "json_object"}} if as_json else {}
    reply = client.chat.completions.create(model=MODEL, messages=messages, **options)
    return reply.choices[0].message.content

# 4. A test. This part only runs when we start THIS file.
if __name__ == "__main__":
    print(ask([{"role": "user", "content": "Say hello in five words."}]))
