# Resume PDF -> AI Agent + Website (v2) - 100% free

Drop a resume PDF. Get a website with an AI agent that answers recruiter questions as you, books interviews, and scores fit against any job description.

## Step 0 - What you need
- Windows, Mac or Linux with **Python 3.10 or newer** (check: `python --version`)
- A free **Groq** account (steps below). No credit card.

## Step 1 - Get your free Groq API key
1. Open https://console.groq.com and sign up (Google, GitHub or email).
2. Open **API Keys** (https://console.groq.com/keys) and click **Create API Key**.
3. Give it a name like `resume-agent`. Leave **Expiration** on the default (**No expiration**; you may also pick a date, and then create a new key when it ends), then click **Submit**.
4. **Copy the key now.** It starts with `gsk_` and is shown only once. If you lose it, delete it and make a new one.
5. Never share it, post it, or commit it to GitHub. Treat it like a password.
6. Curious about limits? See the limits page in your Groq console. Free limits are plenty for a personal resume site.

## Step 2 - Set up the project
```powershell
cd app
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env              # Mac/Linux: cp .env.example .env
```
Open `.env` in any editor and paste your key after `OPENAI_API_KEY=` (no quotes, no spaces).
The other two lines (Groq URL and model) are already correct.

## Step 3 - Check everything works
```powershell
python check_setup.py
```
You want to see `[OK]` on every line and "your key works!". If you see `[FIX]`, it tells you exactly what to do.

## Step 4 - Run it
```powershell
uvicorn main:app --reload
```
Open http://127.0.0.1:8000, upload `sample/sample_resume.pdf` (a fake resume) or your own, and click **Open my AI site**.

## Troubleshooting
| Problem | Fix |
|---|---|
| `Activate.ps1 cannot be loaded` (Windows) | Run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again |
| `python` not found | Reinstall Python from python.org and tick **Add python.exe to PATH** |
| `[FIX] NotFoundError: Model name wrong` | Providers retire models. `check_setup.py` lists the models your key can use; copy one into `LLM_MODEL` in `.env` |
| `[FIX] Key rejected` | Make a new key, paste again, no spaces or quotes |
| `429` / "Too many requests" | Free limit reached. Wait a minute |
| "Could not read text from this PDF" | Your PDF is a scan. Export a text PDF from Word or Google Docs |
| Port 8000 busy | `uvicorn main:app --port 8001` |

## Full step-by-step guide
See [`GUIDE.md`](GUIDE.md) for how every file works, the API, how to customise it and more troubleshooting.

## What is inside
| File | Job |
|---|---|
| `check_setup.py` | Checks Python, packages, `.env` and your key |
| `resume.py` | PDF -> clean text -> structured JSON profile |
| `agent.py` | Agent: resume in prompt, tools (`book_interview`, `log_unanswered_question`), guardrails, streaming, job-fit scoring |
| `sitegen.py` + `templates/site.html.j2` | Profile -> one HTML page with the chat widget and 6 color themes |
| `main.py` | FastAPI: upload, site, download, chat stream, fit; rate limit and size limits |
| `test_offline.py` | Tests with a fake LLM (no key needed) |

## Other free or paid models
Gemini (free) or OpenAI (paid): swap the three lines in `.env` as shown in `.env.example`.

## Safety built in
Rate limit per IP, 500-char questions, prompt-injection filter, no invented facts, CORS limited, errors never leak keys, `.env` is git-ignored.
