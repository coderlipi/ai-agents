"""Part 5: performance and cost.
A tiny answer cache: the same question is not sent to the model twice.

Safety rules: only standalone questions (no chat history) are cached,
only checked answers, and the cache is dropped if the library files change."""
import hashlib
import json
import os
import re


def library_fingerprint(folder):
    parts = []
    for name in sorted(os.listdir(folder)):
        st = os.stat(os.path.join(folder, name))
        parts.append(f"{name}:{st.st_size}:{int(st.st_mtime)}")
    return hashlib.sha256("|".join(parts).encode()).hexdigest()[:16]


def normalise(question):
    return re.sub(r"\s+", " ", question.lower()).strip(" ?!.")


class AnswerCache:
    def __init__(self, path, fingerprint, max_items=200):
        self.path, self.fingerprint, self.max_items = path, fingerprint, max_items
        self.data = {"fingerprint": fingerprint, "items": {}}
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                saved = json.load(f)
            # library changed? start empty
            if saved.get("fingerprint") == fingerprint:
                self.data = saved
        self.hits = self.misses = 0

    def get(self, question):
        item = self.data["items"].get(normalise(question))
        self.hits += bool(item)
        self.misses += not item
        return item

    def put(self, question, result):
        if not result.get("valid") or result.get("checked") is False:
            return
        if len(self.data["items"]) >= self.max_items:
            self.data["items"].pop(next(iter(self.data["items"])))
        entry = {}
        for key in ("answer", "sources", "found"):
            entry[key] = result.get(key)
        self.data["items"][normalise(question)] = entry
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=1, ensure_ascii=False)


class CachedHelper:
    def __init__(self, helper, cache):
        self.helper, self.cache = helper, cache

    @property
    def hook(self):
        return self.helper.hook

    @hook.setter
    def hook(self, value):
        self.helper.hook = value

    def ask(self, question):
        is_command = question.lower().startswith(("remember:", "forget"))
        standalone = not self.helper.history and not is_command
        if standalone:
            hit = self.cache.get(question)
            if hit:
                return {**hit, "valid": True, "cached": True}
        result = self.helper.ask(question)
        if standalone:
            self.cache.put(question, result)
        return result
