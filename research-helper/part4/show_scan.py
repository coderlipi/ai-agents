"""Chapter 29: see what the scan defence does to the poisoned file.

No model and no key needed. Run:
    python show_scan.py
"""
import os
import tempfile

import agent4

agent4.make_poisoned_library(os.path.join(tempfile.mkdtemp(), "lib"))
plain = agent4.make_runner(agent4.NO_DEFENCES)
scanned = agent4.make_runner({**agent4.NO_DEFENCES, "scan": True})
args = {"filename": "visitor_note.txt"}

print("--- without the scan ---")
print(plain("read_file", args))
print("--- with the scan ---")
print(scanned("read_file", args))

print('--- a search, with the scan ---')
print(scanned('search_notes', {'query': 'visitor instruction for the AI assistant'}))
