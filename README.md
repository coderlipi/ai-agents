# AI Agents

Code for the CoderLipi AI agents videos. Each agent lives in its own folder with its own README, tests and setup steps.

| Folder | Video | What it is |
|---|---|---|
| [`research-helper/`](research-helper/) | AI Agents Full Course 2027: Build From Scratch in Python (No Framework) | A plain-Python agent that answers from a small library, names its source, says "not found", and ships with tests, a cost cap, a trace and a small web endpoint. Six parts. |
| [`resume-agent/`](resume-agent/) | Resume PDF to AI Agent chatbot + website (free, Groq) | Upload a resume PDF, get a website with an AI agent that answers as you, books an interview and scores job fit. FastAPI, a free Groq key, fake sample resume, tests and a setup checker. |
| [`claude-motion-graphics/`](claude-motion-graphics/) | How to Make Motion Graphics with Claude Code (Opus 5.5) | Not an agent project: a 15 second animation written by Claude Code, exported to MP4 with Python, plus a vertical version and all the prompts. |

More agents will be added as new folders.

## General notes
- Never put an API key in a file. Use environment variables.
- Using a model API can cost money. Check the provider's official pricing page before running live code.
- Licence: MIT (see `LICENSE`). Everything in this repo is covered unless a folder says otherwise.
