# Research Helper: AI Agents From Scratch (plain Python, no framework)

Code for the YouTube course **AI Agents Full Course 2027: Build From Scratch in Python (No Framework)**.
You build one small agent, the *Research Helper*, in six parts. It answers questions from a ten-file library (the Green Hill School Garden Club), names the file it read, and says "not found" when the library does not know.

## Folders
| Folder | Video part | What is inside |
|---|---|---|
| `part1/` | Part 1, first agent (v0.1) | model call, one tool (read a file), the loop, stop rules |
| `part2/` | Part 2, smart agent (v0.2) | clear prompts (`prompts/`), library search, answers with sources |
| `part3/` | Part 3, remembers (v0.3) | notes file, saved state, a second checking agent |
| `part4/` | Part 4, safer (v0.4) | (`materials/visitor_note.txt` is the deliberately poisoned test file) allow list, confirmation before saving, retries, hidden-order defence |
| `part5/` | Part 5, proven (v0.5) | 16-question eval set, scorer, regression gate |
| `part6/` | Part 5 and 6, shipped | guarded client (cost cap), trace, redaction, cache, small web endpoint |
| `library/` | all | the ten text files the agent reads |

Checklist of all 294 roadmap subtopics: [AI-Agents-Course-Checklist.pdf](AI-Agents-Course-Checklist.pdf)

## Setup
1. Python 3.11 or newer.
2. `python -m venv .venv`, activate it, then `pip install openai pytest`.
3. Offline tests (no key, no cost): from each part folder run `python -m pytest`.
4. Live runs need an OpenAI API key in the `OPENAI_API_KEY` environment variable. **Never paste a key into a file.** Using the key costs money: our demo calls are small, but read the official OpenAI pricing page before you run anything live. Consider a separate key with a spending limit.

## Honest notes
- The test set has 16 questions and results vary between runs. Keyword search is crude; embeddings are the usual next step and are only named in the video.
- `part6/server.py` has no sign-in. Run it on your own computer only; do not put it on the internet as it is.
- Model used in the video: `gpt-6-luna`. Check that the model name still exists before running.
- `part5/eval_results.json` is an old sample result from a lab run; running `run_eval_live.py` overwrites it.
- Topic map: [roadmap.sh](https://roadmap.sh) (Agentic AI). This project is not affiliated with roadmap.sh or OpenAI.

## Licence
MIT, see the `LICENSE` file at the root of the repository.
