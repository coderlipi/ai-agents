# AI Agents

Code for the CoderLipi AI agents videos. Each agent lives in its own folder with its own README, tests and setup steps.

| Folder | Video | What it is |
|---|---|---|
| [`research-helper/`](research-helper/) | AI Agents Full Course 2027: Build From Scratch in Python (No Framework) | A plain-Python agent that answers from a small library, names its source, says "not found", and ships with tests, a cost cap, a trace and a small web endpoint. Six parts. |
| [`notes-agent/`](notes-agent/) | OpenAI Agents SDK Tutorial: Build Your First AI Agent in Python | A first AI agent in 8 small steps: setup, key check, first agent, instructions, tools, a notes reader that names its source file, two break-it examples and a cost counter. Needs a paid OpenAI key (tiny cost). |
| [`resume-agent/`](resume-agent/) | AI Agent Project for Resume: Build It in Python From Scratch (Free) | A resume AI agent built from an empty folder in 7 small files: read the PDF, fill a form, chat, a booking button, a guard, and a website. Free Groq key. The bigger version (streaming, upload, job fit, themes) is in `resume-agent/full-version/`. |
| [`claude-motion-graphics/`](claude-motion-graphics/) | How to Make Motion Graphics with Claude Code (Opus 5.5) | Not an agent project: a 15 second animation written by Claude Code, exported to MP4 with Python, plus a vertical version and all the prompts. |

More agents will be added as new folders.

## General notes
- Never put an API key in a file. Use environment variables.
- Using a model API can cost money. Check the provider's official pricing page before running live code.
- Licence: MIT (see `LICENSE`). Everything in this repo is covered unless a folder says otherwise.
