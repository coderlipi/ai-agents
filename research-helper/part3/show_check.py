"""Chapter 22: ask three questions and show what the checker decided.

Run:
    python show_check.py
"""
import os
import tempfile

from openai import OpenAI

import agent3

QUESTIONS = [
    "How far apart should tomato plants be?",
    "Who is the club leader?",
    "What is the club's Wi-Fi password?",
]
# A fresh helper with an empty temporary memory file.
helper = agent3.Helper(OpenAI(), os.path.join(tempfile.mkdtemp(), "m.json"))

for question in QUESTIONS:
    r = helper.ask(question)
    print(question)
    print("  answer:", r["answer"])
    print("  found:", r.get("found"), " valid:", r.get("valid"),
          " checked:", r.get("checked"))
