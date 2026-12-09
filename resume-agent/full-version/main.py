"""Resume PDF -> AI agent + website. Run: uvicorn main:app --reload"""
# STEP 3: the web API. It connects the pieces we built:
#   upload a PDF -> resume.py -> profile -> sitegen.py -> website
#   a question   -> agent.py  -> streamed answer
import json
import time
import uuid
from collections import defaultdict, deque
from pathlib import Path

# FastAPI is the library that turns Python functions into web addresses.
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse

import agent                                  # step 2: the AI agent
from resume import pdf_to_text, text_to_profile   # step 1: PDF -> profile
from sitegen import render_site               # step 4: profile -> website

# ---- 3.1 Settings --------------------------------------------------------
# Every uploaded resume gets its own folder inside data/.
DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)
MAX_PDF_MB = 5

app = FastAPI(title="Resume -> AI Agent")

# CORS decides which websites may call our API from a browser.
# We only allow our own address; open it up later for your real domain only.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- 3.2 Rate limit: protect your free AI quota --------------------------
# For every visitor (IP address) and every endpoint we remember the times of
# their recent requests.
_hits: dict[tuple, deque] = defaultdict(deque)


def rate_limit(request: Request, limit: int = 20, window: int = 60):
    # 1. Find this visitor's list of recent request times for this endpoint.
    ip = request.client.host if request.client else "?"
    q = _hits[(ip, request.url.path.split("/")[1])]
    now = time.time()
    # 2. Forget requests older than the time window (60 seconds).
    while q and now - q[0] > window:
        q.popleft()
    # 3. Too many recent requests? Say "429 Too Many Requests".
    if len(q) >= limit:
        raise HTTPException(429, "Too many requests. Slow down a little.")
    # 4. Otherwise remember this request and let it through.
    q.append(now)


def load(agent_id: str):
    # Find a saved agent by its id. The isalnum() check blocks tricks such as
    # "../" that try to read other folders on your computer.
    folder = DATA / agent_id
    if not agent_id.isalnum() or not (folder / "profile.json").exists():
        raise HTTPException(404, "Agent not found")
    profile = json.loads((folder / "profile.json").read_text(encoding="utf-8"))
    text = (folder / "resume.txt").read_text(encoding="utf-8")
    return folder, profile, text


# ---- 3.3 The upload page -------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home():
    page = Path(__file__).parent / "templates" / "upload.html"
    return page.read_text(encoding="utf-8")


# ---- 3.4 Make an agent from a PDF ----------------------------------------
def build_agent(raw: bytes) -> dict:
    # 1. Size check, so nobody uploads a giant file.
    if len(raw) > MAX_PDF_MB * 1024 * 1024:
        raise HTTPException(400, f"PDF must be under {MAX_PDF_MB} MB")
    # 2. Give this agent a random id and its own folder; keep the PDF.
    agent_id = uuid.uuid4().hex[:10]
    folder = DATA / agent_id
    folder.mkdir()
    (folder / "resume.pdf").write_bytes(raw)
    # 3. Step 1 of our pipeline: PDF -> text.
    try:
        text = pdf_to_text(str(folder / "resume.pdf"))
    except Exception:
        raise HTTPException(400, "This file is not a readable PDF.")
    if len(text) < 200:
        raise HTTPException(400, "Could not read text from this PDF "
                                 "(scanned image?). Try a text-based PDF.")
    # 4. Text -> structured profile, using the AI.
    try:
        profile = text_to_profile(text)
    except Exception:
        raise HTTPException(502, "The AI service rejected the request. "
                                 "Check your API key in .env.")
    # 5. Save the text and the profile, and tell the page where the site is.
    (folder / "resume.txt").write_text(text, encoding="utf-8")
    (folder / "profile.json").write_text(json.dumps(profile, indent=2),
                                         encoding="utf-8")
    return {"id": agent_id, "name": profile.get("name"),
            "site": f"/site/{agent_id}"}


@app.post("/upload")
async def upload(request: Request, file: UploadFile = File(...)):
    rate_limit(request, limit=5)   # uploads are costly: only 5 per minute
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF")
    return build_agent(await file.read())


@app.post("/upload-sample")
def upload_sample(request: Request):
    # One-click demo using the fake sample resume that ships with the project.
    rate_limit(request, limit=5)
    sample = Path(__file__).parent / "sample" / "sample_resume.pdf"
    return build_agent(sample.read_bytes())


# ---- 3.5 The website and its download ------------------------------------
@app.get("/site/{agent_id}", response_class=HTMLResponse)
def site(agent_id: str):
    _, profile, _ = load(agent_id)
    return render_site(profile, agent_id)


@app.get("/site/{agent_id}/download", response_class=HTMLResponse)
def download(agent_id: str, request: Request):
    # The same page as a downloadable file. api_base points back to this
    # server, so the chat still works when you open the file elsewhere.
    _, profile, _ = load(agent_id)
    base = str(request.base_url).rstrip("/")
    html = render_site(profile, agent_id, api_base=base)
    return HTMLResponse(
        html,
        headers={"Content-Disposition": f'attachment; filename="{agent_id}.html"'},
    )


# ---- 3.6 Chat: the answer streams to the page word by word ---------------
@app.post("/chat/{agent_id}")
async def chat(agent_id: str, request: Request):
    rate_limit(request)
    folder, profile, text = load(agent_id)
    body = await request.json()
    question = str(body.get("question", ""))
    history = body.get("history", [])
    if not isinstance(history, list):
        history = []
    # StreamingResponse sends each piece the moment the agent produces it.
    return StreamingResponse(
        agent.stream_answer(profile, text, history, question, folder),
        media_type="text/plain; charset=utf-8",
    )


# ---- 3.7 Job fit: score the resume against a job description -------------
@app.post("/fit/{agent_id}")
async def fit(agent_id: str, request: Request):
    rate_limit(request, limit=6)
    _, _, text = load(agent_id)
    body = await request.json()
    jd = str(body.get("job_description", "")).strip()
    if len(jd) < 40:
        raise HTTPException(400, "Paste the full job description")
    try:
        return agent.job_fit(text, jd)
    except Exception:
        raise HTTPException(502, "The AI service failed. Check your API key in .env.")
