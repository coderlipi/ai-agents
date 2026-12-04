"""Chapter 33: show what the 'tidy' prompt lost.

Prints the lines that are in the clear prompt (v2_clear) but are gone
from the short prompt (v2b_short), and the other way round.
No model, no key. Run:
    python prompt_diff.py
"""
import difflib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROMPTS = os.path.join(HERE, "..", "part2", "prompts")


def lines_of(name):
    path = os.path.join(PROMPTS, name)
    with open(path, encoding="utf-8") as f:
        return f.read().splitlines()


old = lines_of("v2_clear.txt")
new = lines_of("v2b_short.txt")
print(f"v2_clear: {len(old)} lines.  v2b_short: {len(new)} lines.")
print()
for line in difflib.unified_diff(old, new, "v2_clear", "v2b_short", lineterm="", n=0):
    print(line)
