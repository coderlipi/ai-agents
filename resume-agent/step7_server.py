# step7_server.py - Put the agent on a website (on your own computer).
# Run it with:  uvicorn step7_server:app --reload

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from step2_read_pdf import pdf_to_text
from step3_profile import text_to_profile
from step6_guard import safe_answer

app = FastAPI()

# 1. When the server starts: PDF -> text -> profile (the filled form).
PROFILE = text_to_profile(pdf_to_text("sample_resume.pdf"))

# 2. The home page: the web page with the blanks filled by the profile.
@app.get("/", response_class=HTMLResponse)
def home():
    page = open("site.html", encoding="utf-8").read()
    skills = "".join(f"<span>{s}</span>" for s in PROFILE["skills"])
    jobs = "".join(f"<li>{e}</li>" for e in PROFILE["experience"])
    page = page.replace("{{name}}", PROFILE["name"]).replace("{{headline}}", PROFILE["headline"])
    page = page.replace("{{summary}}", PROFILE["summary"])
    return page.replace("{{skills}}", skills).replace("{{jobs}}", jobs)

# 3. The chat address: a question comes in, the guarded answer goes out.
class Question(BaseModel):
    question: str

@app.post("/chat")
def chat(body: Question):
    return {"answer": safe_answer(body.question)}
