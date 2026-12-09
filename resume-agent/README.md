# Resume AI Agent: build it from an empty folder (free, Groq)

A tiny AI agent that has read your resume. It answers recruiter questions, says "I do not know" when the resume does not say, books interviews, blocks tricky questions, and runs as a website on your own computer.

Built in 7 small steps, one new file at a time, so a beginner (or a 10-year-old) can follow. Video: **AI Agent Project for Resume: Build It in Python From Scratch (Free)**.

## Before you start
1. Install Python 3.12 and VS Code.
2. Get a free Groq key at https://console.groq.com/keys (no credit card). Never share it or upload it.

## Set up (see `SETUP.md`)
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Create a file called `.env` with one line (use your own key):
```
GROQ_API_KEY=paste-your-key-here
```
`.env` is in `.gitignore`, so it never gets uploaded.

## The steps, in order
| Step | File | What you see when you run it |
|---|---|---|
| 1 | `step1_llm.py` | The AI says hello (the phone line to the AI) |
| 2 | `step2_read_pdf.py` | The text of `sample_resume.pdf` (a made-up person) |
| 3 | `step3_profile.py` | The AI fills a form: name, headline, skills |
| 4 | `step4_chat.py` | Chat in the terminal; answers come only from the resume |
| 5 | `step5_tools.py` | The AI presses a "book interview" button; a line is saved in `bookings.txt` |
| 6 | `step6_guard.py` | Tricky questions are refused before they reach the AI |
| 7 | `step7_server.py` + `site.html` | A website with a chat box |

Run any step with `python stepN_name.py`. Start the website with:
```powershell
uvicorn step7_server:app
```
then open http://127.0.0.1:8000

## Notes
- Each step imports the one before it, so build them in order.
- Using the free Groq tier has rate limits; if a call fails, wait a minute and try again.
- Want more? `full-version/` is the bigger app (streaming answers, PDF upload, job-fit score, 6 themes, rate limits, tests). It is harder to read, so start here first.
