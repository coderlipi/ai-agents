"""Step 1: PDF -> clean text -> structured profile (JSON)."""
# STEP 1: turn a resume PDF into clean text, then into a tidy JSON profile.
# This file has two jobs:
#   A. read the PDF and get plain text out of it
#   B. ask the AI to organise that text into named boxes (name, skills, ...)
import json   # the AI answers in JSON text; json turns it into a Python dict
import re     # "regular expressions": find-and-replace for text patterns

from pypdf import PdfReader   # a small library that can read PDF files

# llm.py gives us the ready-made connection to the AI.
from llm import client, MODEL


# ---- A. PDF -> plain text ----------------------------------------------
def pdf_to_text(path: str) -> str:
    # 1. Open the PDF file.
    reader = PdfReader(path)
    # 2. Read every page and join them into one long text.
    #    extract_text() gives None for an empty page, so "or" uses "" instead.
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    # 3. Clean up: turn runs of spaces and tabs into a single space.
    text = re.sub(r"[ \t]+", " ", text)
    # 4. Turn three or more blank lines into just one blank line.
    text = re.sub(r"\n{3,}", "\n\n", text)
    # 5. Remove spaces at the very start and end, then hand the text back.
    return text.strip()


# ---- B. plain text -> structured profile -------------------------------
# This is the instruction we give the AI. It says exactly which boxes to fill
# and, very important, to use ONLY facts that are in the resume.
PROFILE_PROMPT = """Extract this resume into JSON with exactly these keys:
name, headline (one line), summary (2-3 sentences, third person),
email, phone, location, links (list of {label,url}),
skills (list of {group, items:[...]}),
experience (list of {role, company, period, bullets:[...]}),
projects (list of {name, description, tech:[...]}),
education (list of {degree, school, period}).
Use only facts present in the resume. Use "" or [] when missing. Return JSON only.

RESUME:
"""


def text_to_profile(text: str) -> dict:
    # 1. Send the instruction plus the resume text to the AI.
    #    temperature=0      -> no creativity, same input gives the same output.
    #    response_format    -> force the answer to be valid JSON.
    #    text[:15000]       -> cut very long text so the call stays small.
    resp = client().chat.completions.create(
        model=MODEL,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": PROFILE_PROMPT + text[:15000]}],
    )
    # 2. The answer is JSON text. Turn it into a Python dictionary.
    profile = json.loads(resp.choices[0].message.content)
    # 3. If the AI could not find a name, use a safe default so the site works.
    profile.setdefault("name", "Your Name")
    return profile
