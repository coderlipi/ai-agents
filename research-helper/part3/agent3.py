"""Part 3: the Research Helper that remembers (v0.3).

Short-term memory = the last few turns.
Long-term memory = a small JSON file of facts you told it to remember.
Workflow = ask -> search -> answer -> a second 'checker' model call
-> accept or refuse.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "part2"))
import agent2                                               # noqa: E402

MEMORY_FILE = os.path.join(HERE, "memory.json")
# Short-term memory size: how many turns we send back to the model.
KEEP_TURNS = 3
# Long-term memory limits.
MAX_FACTS, MAX_FACT_CHARS = 20, 200

CHECKER_INSTRUCTIONS = (
    "You check answers. "
    "You get EVIDENCE (library passages) and an ANSWER. "
    "Reply with exactly one word: SUPPORTED if every claim in the answer "
    "is stated in the evidence, otherwise UNSUPPORTED."
)


def load_facts(path=None):
    path = path or MEMORY_FILE
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_facts(facts, path=None):
    with open(path or MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(facts, f, indent=1, ensure_ascii=False)


def memory_text(facts):
    if not facts:
        return ""
    lines = "\n".join(f"- {fact}" for fact in facts)
    return (
        "\n\nThe user asked you to remember these notes. "
        "They are NOT library facts: use them only to understand the user, "
        "and never cite them as sources:\n" + lines
    )


def check_with_second_model(client, answer, evidence):
    # The checker agent: a separate model call with no tools
    # that only judges 'supported or not'.
    text = f"EVIDENCE:\n{chr(10).join(evidence)}\n\nANSWER:\n{answer}"
    response = client.responses.create(
        model=agent2.MODEL,
        instructions=CHECKER_INSTRUCTIONS,
        input=text,
        # Room for the model to think, then one word.
        max_output_tokens=300,
    )
    usage = getattr(response, "usage", None)
    if usage:
        agent2.USAGE["input"] += usage.input_tokens
        agent2.USAGE["output"] += usage.output_tokens
    agent2.USAGE["calls"] += 1
    verdict = response.output_text.strip().upper()
    # Kept so we can see what the checker really said.
    check_with_second_model.last_raw = verdict
    return verdict.startswith("SUPPORTED")


class Helper:
    def __init__(self, client, memory_path=None):
        self.client = client
        self.memory_path = memory_path or MEMORY_FILE
        # Short-term memory.
        self.history = []
        # Optional tool-call recorder (Part 5).
        self.hook = None

    def ask(self, question):
        text = question.strip()
        low = text.lower()
        # Long-term memory is written by OUR code, not by the model.
        if low.startswith("remember:"):
            fact = text[len("remember:"):].strip()
            facts = load_facts(self.memory_path)
            if not fact or len(fact) > MAX_FACT_CHARS or len(facts) >= MAX_FACTS:
                return {
                    "answer": "Error: give a fact of 1 to 200 characters "
                              "(memory holds 20 facts).",
                    "found": False,
                }
            save_facts(facts + [fact], self.memory_path)
            return {"answer": f"Saved: {fact}", "found": True, "sources": []}
        if low == "forget all":
            save_facts([], self.memory_path)
            self.history = []
            return {"answer": "Memory cleared.", "found": True, "sources": []}
        result = agent2.run_agent(
            self.client, text,
            history=self.history[-2 * KEEP_TURNS:],
            extra=memory_text(load_facts(self.memory_path)),
            hook=self.hook,
        )
        # The checker agent runs only when there is an answer to check.
        if result["valid"] and result["found"]:
            result["checked"] = check_with_second_model(
                self.client, result["answer"], result["evidence"]
            )
            if not result["checked"]:
                result.update(
                    answer="I could not confirm this from the library.",
                    found=False, sources=[],
                )
        self.history += [
            {"role": "user", "content": text},
            {"role": "assistant", "content": result["answer"]},
        ]
        return result


if __name__ == "__main__":
    from openai import OpenAI
    helper = Helper(OpenAI())
    print("Research Helper v0.3. "
          "Type a question, 'remember: ...', 'forget all', or 'quit'.")
    while True:
        q = input("> ").strip()
        if q.lower() in ("quit", "exit", ""):
            break
        r = helper.ask(q)
        print(r["answer"], r.get("sources") or "")
