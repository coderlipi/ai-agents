"""Run this FIRST: python check_setup.py
Checks Python, packages, .env and your API key, and tells you exactly what to fix."""
import os
import sys
from pathlib import Path

ok = lambda m: print(f"  [OK]   {m}")
bad = lambda m: print(f"  [FIX]  {m}")
problems = 0

print("Checking your setup...\n")

# 1) Python version
if sys.version_info >= (3, 10):
    ok(f"Python {sys.version.split()[0]}")
else:
    bad("Python 3.10+ needed. Install 3.12 from python.org"); problems += 1

# 2) packages
for mod in ["fastapi", "uvicorn", "pypdf", "openai", "jinja2", "dotenv", "multipart"]:
    try:
        __import__(mod)
    except ImportError:
        bad(f"Package '{mod}' missing. Run: pip install -r requirements.txt (with the venv active)"); problems += 1
if not problems:
    ok("All packages installed")

# 3) .env file
here = Path(__file__).parent
env = here / ".env"
if not env.exists():
    bad("No .env file. Run: copy .env.example .env   (then paste your key inside)"); problems += 1
else:
    ok(".env found")
    from dotenv import load_dotenv
    load_dotenv(env)
    key = (os.getenv("OPENAI_API_KEY") or "").strip().strip('"').strip("'")
    if not key or "paste-your" in key:
        bad("API key not set. Open .env and paste your key after OPENAI_API_KEY="); problems += 1
    else:
        ok(f"Key found ({key[:4]}...{key[-3:]}, {len(key)} characters)")
        base = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
        if "groq" in base and not key.startswith("gsk_"):
            bad("Groq keys start with gsk_ . Did you copy the whole key?"); problems += 1
        # 4) real test call
        try:
            from openai import OpenAI
            r = OpenAI(api_key=key, base_url=base).chat.completions.create(
                model=os.getenv("LLM_MODEL", "gpt-4o-mini"), max_tokens=200,
                messages=[{"role": "user", "content": "Say OK"}])
            ok(f"AI replied: {(r.choices[0].message.content or '(connected)').strip()[:20]!r}  -> your key works!")
        except Exception as e:
            name = type(e).__name__
            hint = {"AuthenticationError": "Key rejected. Create a new key and paste it again (no spaces or quotes).",
                    "RateLimitError": "Free limit reached. Wait a minute and retry.",
                    "NotFoundError": "Model name wrong. Check LLM_MODEL in .env.",
                    "APIConnectionError": "No internet or wrong LLM_BASE_URL."}.get(name, str(e)[:120])
            bad(f"{name}: {hint}"); problems += 1
            if name == "NotFoundError":
                try:
                    names = sorted(m.id for m in OpenAI(api_key=key, base_url=base).models.list().data)
                    print("         Models your key can use (copy one into LLM_MODEL in .env):")
                    for n in names:
                        if "whisper" not in n and "orpheus" not in n and "guard" not in n:
                            print("           " + n)
                except Exception:
                    pass

print("\n" + ("All good! Start the app:  uvicorn main:app --reload" if not problems else f"{problems} thing(s) to fix, then run this again."))
sys.exit(1 if problems else 0)
