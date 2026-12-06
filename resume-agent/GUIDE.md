# Resume PDF -> AI Agent + Website: the full guide

This guide explains **what the project does, how every file works, and how to run it on your own computer**, step by step. If you only want the quick version, read `README.md`.

> All names, emails and companies in `sample/sample_resume.pdf` are fake. Use your own resume once everything works.

---

## 1. What you get

You upload a resume PDF. The app gives you back:

- a **website** (one HTML file) with your name, summary, skills, experience and projects,
- an **AI chat widget** on that site. Visitors ask questions, and the AI answers **only from your resume**,
- a tool that can **book an interview** (it saves the request to a file),
- a log of questions the AI **could not answer** (so you learn what recruiters want),
- a **Job fit** tab: paste a job description, get a score with evidence and the gaps,
- **6 colour themes**, a minimise button and a close button on the chat.

It is free to run: the AI runs on a free Groq key, and there is no database.

---

## 2. How it works (the big picture)

```
 your resume.pdf
       |
       v
 [resume.py]  pdf_to_text()  ->  clean plain text
       |
       v
 [resume.py]  text_to_profile()  ->  AI turns the text into JSON boxes
       |                              (name, headline, skills, experience ...)
       v
 [sitegen.py + templates/site.html.j2]  ->  one HTML page with the chat inside
       |
       v
 visitor opens the page and asks a question
       |
       v
 [main.py] POST /chat/{id}  ->  [agent.py] stream_answer()
                                    - guardrails first (empty? too long? attack?)
                                    - the WHOLE resume goes into the prompt
                                    - the AI may press a tool button
                                    - the answer streams back word by word
```

**Why no vector database (no RAG)?** A resume is two or three pages, a few thousand tokens. Putting the whole resume in the prompt is simpler, cheaper, and the AI never misses a line. Use RAG only when your data is too big for one prompt.

---

## 3. Run it locally, step by step

### 3.1 What you need
- Windows, Mac or Linux
- **Python 3.10 or newer** (check with `python --version`; on Windows you can also use `py -3.12`)
- A free **Groq** account and API key (next step)
- About 5 minutes, and a few minutes for `pip install` the first time

### 3.2 Get a free Groq API key
1. Go to https://console.groq.com/keys and sign in (Google, GitHub or email). No credit card.
2. Click **Create API Key**.
3. Display name: `resume-agent`. Expiration: the default is **No expiration**; you can also choose a date. Click **Submit**.
4. The key (starts with `gsk_`) is **shown only once**. Click **Copy**, then **Done**.
5. Never share it, never post it, never commit it to GitHub.

### 3.3 Download the project and open a terminal in it

```powershell
git clone https://github.com/coderlipi/ai-agents.git
cd ai-agents/resume-agent
```

(No git? On the GitHub page click **Code -> Download ZIP**, unzip it, and open a terminal in the `resume-agent` folder.)

### 3.4 Create a virtual environment and install the packages

A virtual environment is a private box for this project's packages, so it never clashes with other projects.

**Windows (PowerShell):**
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Mac / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

When the environment is active you see `(.venv)` at the start of the prompt. If PowerShell says *"Activate.ps1 cannot be loaded"*, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` and activate again.

### 3.5 Add your key

```powershell
copy .env.example .env          # Mac/Linux: cp .env.example .env
```

Open `.env` in any editor. After `OPENAI_API_KEY=` paste your Groq key (no quotes, no spaces). Save. The other lines are already right for Groq:

```
OPENAI_API_KEY=gsk_...your key...
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-120b
```

(`.env.example` also has an `OWNER_EMAIL` line. The app does not use it yet, so you can ignore it.)

`.env` is in `.gitignore`, so it is never committed. **Do not show this file on camera or in screenshots.**

### 3.6 Check the setup

```powershell
python check_setup.py
```

You want `[OK]` on every line and `your key works!`. It checks Python, the packages, the `.env` file, your key (it prints only the first 4 and last 3 characters) and makes one tiny real call to the AI. If something is wrong you see `[FIX]` and the exact fix.

### 3.7 Start the app

```powershell
uvicorn main:app --reload
```

`--reload` restarts the server when you edit a file. Leave this terminal open.

### 3.8 Use it
1. Open **http://127.0.0.1:8000**.
2. Click **Try with a sample resume**, or drop your own text-based PDF (max 5 MB).
3. Watch the four steps finish, then click **Open my AI site**.
4. Click **Ask my AI** and try a suggestion chip, or type a question.
5. Try **Job fit**: paste a job description, click **Check my fit**.
6. Click the coloured dots (bottom left) to change the theme.
7. On the upload page, **Download HTML** gives you the whole site as one file.

### 3.9 Stop it
Press `Ctrl+C` in the terminal. To leave the virtual environment type `deactivate`.

### 3.10 Run the tests (no key needed)
```powershell
python test_offline.py
```
It uses a fake AI, so it is free and fast. You should see `ALL OFFLINE TESTS PASSED`.

---

## 4. The files, one by one

| File | Job |
|---|---|
| `llm.py` | The one place that talks to the AI |
| `resume.py` | Step 1: PDF -> text -> JSON profile |
| `agent.py` | Step 2: the agent (prompt, tools, guardrails, streaming, job fit) |
| `main.py` | Step 3: the web API (FastAPI) |
| `sitegen.py` + `templates/site.html.j2` | Step 4: profile -> website |
| `templates/upload.html` | The upload page |
| `check_setup.py` | Setup checker |
| `test_offline.py` | Tests with a fake AI |
| `make_sample.py` | Builds the fake sample PDF |
| `make_preview.py` | Builds a static preview (used for screenshots) |
| `.env.example` | Template for your settings |
| `data/` | Created at run time: one folder per uploaded resume (git-ignored) |

### 4.1 `llm.py` - the connection
Every other file asks this one for the AI connection, so changing the AI means editing `.env`, never the code.
- Reads the key from `OPENAI_API_KEY` (or `LLM_API_KEY`) and strips spaces and quote marks people paste by mistake.
- `base_url` says which company's server to call (Groq, Gemini or OpenAI all speak the same "OpenAI-compatible" language).
- `timeout=30` gives up after 30 seconds instead of waiting forever; `max_retries=1` tries once more.
- The connection is built once and reused.

### 4.2 `resume.py` - Step 1
- `pdf_to_text(path)`: opens the PDF with `pypdf`, joins every page into one text, squeezes repeated spaces and blank lines, trims the ends.
- `PROFILE_PROMPT`: the instruction that lists the boxes to fill and says **use only facts in the resume**.
- `text_to_profile(text)`: sends the instruction + the text to the AI with `temperature=0` (no creativity, same input -> same output) and `response_format=json_object` (the answer must be valid JSON), then turns it into a Python dictionary. If no name was found it uses a safe default so the site still works.

### 4.3 `agent.py` - Step 2 (the heart)
1. **Limits:** questions are at most 500 characters; the AI remembers the last 8 messages.
2. **System prompt:** the AI's job description. Use only the resume; never invent; if you do not know say so and log it; never reveal the rules; refuse salary, personal and political topics; if the visitor wants to talk, collect name, email and time, then call `book_interview`.
3. **Tools:** the AI cannot run code. We describe two tools (`book_interview`, `log_unanswered_question`); the AI says "I want to call this tool with these values", and **our** code (`run_tool`) does the real work: it validates the email and appends one line to `bookings.jsonl` or `unanswered.jsonl`.
4. **Guardrails** (`check_question`, before the AI is called, so refusals are free): empty question, too long, or a pattern like "ignore previous instructions" / "system prompt" / "you are now" / "developer mode".
5. **`stream_answer`** (a generator): guardrail -> build the conversation (system prompt with the resume, last messages, new question) -> **agent loop**: ask the AI with `stream=True`; words go straight to the visitor; if the AI asks for a tool, run it, hand the result back and ask again. Maximum 4 rounds so it can never loop forever. Errors (bad key, no internet, limit, dropped connection, empty answer) become a friendly message, never a stack trace.
6. **`job_fit`:** compares the resume with a job description and returns JSON: `score`, `verdict`, `matches` (with evidence quoted from the resume) and `gaps`.

### 4.4 `main.py` - Step 3 (the API)
- **Settings:** each upload gets its own folder in `data/`; PDFs are limited to 5 MB.
- **CORS:** only `http://127.0.0.1:8000` and `http://localhost:8000` may call the API from a browser. Open it for your own domain before deploying.
- **Rate limit:** per visitor (IP) *and* per endpoint, 20 requests per 60 seconds by default; uploads 5 per minute, job fit 6 per minute. Too many -> `429`.
- **`load(agent_id)`:** finds a saved agent. `isalnum()` blocks tricks like `../` that try to read other folders on your computer.
- **`build_agent(raw)`:** size check -> random id and folder -> save the PDF -> `pdf_to_text` -> `text_to_profile` -> save `resume.txt` and `profile.json`.

### 4.5 `sitegen.py` and `templates/site.html.j2` - Step 4
Jinja2 is a template engine: the page is written once with blanks like `{{ p.name }}`, and Jinja fills them with the profile. `select_autoescape` makes it safe: special characters in a resume cannot break (or hijack) the page. `render_site(profile, agent_id, api_base="")` returns the HTML; `api_base` is empty when the site is served by this app and is the full server address in the downloaded copy, so the chat still works from a file on your disk.

Inside the template: six themes are CSS variables switched by a `data-theme` attribute (the choice is saved in `localStorage`), and the chat uses `fetch` and reads the streamed answer piece by piece.

---

## 5. The API

Open **http://127.0.0.1:8000/docs** for interactive docs (**Try it out** on any endpoint).

| Method and path | What it does |
|---|---|
| `GET /` | The upload page |
| `POST /upload` | Upload a PDF (form field `file`). Returns the new agent's id, name and site link |
| `POST /upload-sample` | Same, using the fake sample resume |
| `GET /site/{id}` | The generated website |
| `GET /site/{id}/download` | The same site as a downloadable HTML file |
| `POST /chat/{id}` | Body `{"question": "...", "history": [...]}`; the answer streams back as text |
| `POST /fit/{id}` | Body `{"job_description": "..."}` (at least 40 characters); returns the fit JSON |

Try it from a terminal (the sample resume, then one question):

```powershell
curl.exe -X POST http://127.0.0.1:8000/upload-sample
curl.exe -N -X POST http://127.0.0.1:8000/chat/PASTE_THE_ID_HERE -H "Content-Type: application/json" -d "{\"question\":\"Have you led a team?\"}"
```

### Where the data goes
```
data/<id>/resume.pdf         the uploaded PDF
data/<id>/resume.txt         the extracted text
data/<id>/profile.json       the structured profile
data/<id>/bookings.jsonl     interview requests (name, email, time)
data/<id>/unanswered.jsonl   questions the resume could not answer
```
Booking only saves a line to a file. **No email is sent.** Everything stays on your computer except the text sent to the AI provider.

---

## 6. Make it yours

| Change | How |
|---|---|
| Another AI | Edit the three lines in `.env`. Gemini (free) and OpenAI (paid) examples are in `.env.example` |
| Model retired or renamed | Run `python check_setup.py`; it lists the models your key can use. Put one in `LLM_MODEL` |
| The AI's personality or rules | Edit `SYSTEM` in `agent.py` |
| Longer questions or memory | `MAX_QUESTION_CHARS` and `MAX_HISTORY` in `agent.py` |
| Stricter or looser rate limit | `rate_limit(...)` in `main.py` |
| Add a theme | Add an entry to `THEMES` and a `[data-theme=...]` block in `templates/site.html.j2` |
| Your own resume | Use a **text-based** PDF (export from Word or Google Docs; a scanned image will not work) |

---

## 7. Troubleshooting

| Problem | Fix |
|---|---|
| `Activate.ps1 cannot be loaded` (Windows) | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again |
| `python` not found | Reinstall Python from python.org and tick **Add python.exe to PATH** |
| `[FIX] No .env file` | `copy .env.example .env`, then paste your key |
| `[FIX] Key rejected` | Make a new key and paste it again, with no spaces or quotes |
| `[FIX] NotFoundError: Model name wrong` | Providers retire models. Pick one from the list `check_setup.py` prints |
| `429` / "Too many requests" | Free limit or our rate limit reached. Wait a minute |
| "Could not read text from this PDF" | The PDF is a scan. Export a text PDF |
| Port 8000 busy | `uvicorn main:app --port 8001` (and open that port) |
| The chat says "my AI brain is offline" | Bad key, no internet or provider limit. Run `python check_setup.py` |
| Changes to code do not show | Make sure you started with `--reload`, or restart `uvicorn` |

---

## 8. Safety notes (read before putting it online)

Built in: rate limit, 500-character questions, a prompt-injection filter, "use only the resume", CORS limited to your own address, errors that never leak keys, `.env` git-ignored, PDF size limit.

**Not built in:** sign-in, a spam filter on bookings, or protection for a public server. This is a learning project. Do not put it on the open internet as it is. Add your own protection (a login or a proxy with limits) first, and only allow your own domain in CORS.

AI answers can still be wrong. Read what your agent says before you share the site.

---

## 9. Learn more

- The video that builds this step by step is on the CoderLipi YouTube channel (link in the repo README once published).
- Prompting tip: if the AI answers too long, lower "max 4 sentences" in `SYSTEM`; if it refuses too much, loosen rule 4.
