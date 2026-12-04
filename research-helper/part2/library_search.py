"""Part 2: read the library, cut it into small chunks, and search it by keyword.

Plain code, no extra packages.
"""
import os
import re

LIBRARY = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "library"
)
# Token budget for one search result (a rough cap in characters).
MAX_CONTEXT_CHARS = 1500
# Small words we ignore when we compare the question with the notes.
STOP = {
    "the", "a", "an", "is", "are", "of", "to", "in", "on", "at", "do",
    "does", "how", "what", "when", "where", "who", "why", "which", "can",
    "go", "for", "and", "or", "it", "be", "this", "that", "by", "with",
    "from",
}


def stem(word):
    # Very simple word shortening so 'tomatoes' and 'tomato' match.
    for end in ("es", "s"):
        if word.endswith(end) and len(word) > len(end) + 2:
            return word[: -len(end)]
    return word


def words(text):
    found = re.findall(r"[a-z0-9]+", text.lower())
    return [stem(w) for w in found if w not in STOP]


def load_chunks():
    # Document ingestion + chunking:
    # every file becomes small overlapping chunks of two sentences.
    chunks = []
    for name in sorted(os.listdir(LIBRARY)):
        path = os.path.join(LIBRARY, name)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        sentences = [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+|\n+", text)
            if s.strip()
        ]
        for i in range(max(1, len(sentences) - 1)):
            chunks.append({
                "id": f"{name}#{i + 1}",
                "file": name,
                "text": " ".join(sentences[i:i + 2]),
            })
    return chunks


CHUNKS = load_chunks()


def search_notes(query, max_results=3):
    # The search tool. Returns the best chunks,
    # each tagged with its source id in square brackets.
    if not isinstance(query, str) or not query.strip():
        return ("Error: query is required. "
                "Give a short phrase, for example 'tomato spacing'.")
    if len(query) > 200:
        return "Error: query is too long. Use at most 200 characters."
    if (isinstance(max_results, bool) or not isinstance(max_results, int)
            or not 1 <= max_results <= 5):
        return "Error: max_results must be a whole number from 1 to 5."
    wanted = set(words(query))
    scored = []
    for chunk in CHUNKS:
        score = len(wanted & set(words(chunk["text"])))
        if score > 0:
            scored.append((score, chunk))
    # Best first; ties keep library order.
    scored.sort(key=lambda pair: -pair[0])
    if not scored:
        return "No matches."
    lines = [f"[{c['id']}] {c['text']}" for _, c in scored[:max_results]]
    return "\n".join(lines)[:MAX_CONTEXT_CHARS]


def read_file(filename):
    if not isinstance(filename, str) or not filename.strip():
        return "Error: filename is required. Use a name like tomatoes.txt."
    # Plain file names only.
    path = os.path.join(LIBRARY, os.path.basename(filename))
    if not os.path.isfile(path):
        return ("Error: no file with that name. "
                "Use search_notes to find the right file.")
    with open(path, encoding="utf-8") as f:
        return f.read()[:MAX_CONTEXT_CHARS]
