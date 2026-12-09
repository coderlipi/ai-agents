# Build your first AI agent in Python (OpenAI Agents SDK)

Code for the video (the step files are in the `code/` folder; copy them into your project folder). Pinned versions (checked 2026-12-09): `openai-agents` 0.26.2, Python 3.10 or newer.
This uses a paid API. Set a spend limit first (the video shows how). Not affiliated with OpenAI.

## Setup (Windows, PowerShell)
```powershell
python --version                 # must say 3.10 or higher
mkdir notes-agent ; cd notes-agent
python -m venv .venv
.venv\Scripts\Activate.ps1       # you should see (.venv) at the start of the line
pip install openai-agents
```
Set the key for THIS terminal only (typing is hidden, the key is forgotten when you close the terminal):
```powershell
$secure = Read-Host "Paste your key" -AsSecureString
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new("", $secure).Password
python v02_key_check.py          # prints the key LENGTH only, never the key
```
Never type the key inside a .py file. Never share it. If it leaks, delete it in the OpenAI dashboard and make a new one.

## The steps (each file = the one before + a few lines)
| File | What it adds |
|---|---|
| `v01_hello.py` | proves Python works |
| `v02_key_check.py` | proves the key is set (never prints it) |
| `v03_first_agent.py` | first agent: Agent + Runner |
| `v04_instructions.py` | same brain, different instructions |
| `v05_time_tool.py` | first tool `get_time` |
| `v06_list_notes.py` | second tool `list_notes`, the agent chooses |
| `v07_read_note.py` | third tool `read_note`, answers with the source file |
| `broken_b_wrong_file.py`, `broken_c_no_description.py` | break it on purpose |

Run any step with `python v03_first_agent.py`. Step 7 asks you a question: try `Which note mentions soup?`

## Before you run
`MODEL = "gpt-5-mini"` is a placeholder name. Open the OpenAI models and pricing pages, pick a current low-cost model, and put its exact name in each file. Model names change.

## Offline check (no key, no cost)
`python test_offline.py` fakes the AI and tests the three tools, the missing-file answer and the folder-escape guard.
