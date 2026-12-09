# step3_profile.py - Ask the AI to fill a form (empty boxes) from the resume text.

import json
from step1_llm import ask
from step2_read_pdf import pdf_to_text

# 1. The instruction: which boxes to fill. Use ONLY facts from the resume.
PROMPT = """Read this resume. Answer in JSON with exactly these boxes:
name, headline (one line), summary (two sentences),
skills (a list of short words), experience (a list of short sentences).
Use only facts that are in the resume. Return JSON only.

RESUME:
"""

# 2. Text goes in. A Python dictionary (the filled form) comes out.
def text_to_profile(text):
    answer = ask([{"role": "user", "content": PROMPT + text}], as_json=True)
    return json.loads(answer)

# 3. A test: print two boxes.
if __name__ == "__main__":
    profile = text_to_profile(pdf_to_text("sample_resume.pdf"))
    print(profile["name"], "-", profile["headline"])
    print("Skills:", profile["skills"])
