# step5_tools.py - Give the AI a BUTTON. To book an interview, the AI presses "book".

import json
from step1_llm import client, MODEL
from step4_chat import RULES

# 1. Describe the button to the AI: its name, and what it needs.
TOOLS = [{
    "type": "function",
    "function": {
        "name": "book_interview",
        "description": "Book an interview when the visitor gives a name, an email and a time.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "email": {"type": "string"},
                "time": {"type": "string"},
            },
            "required": ["name", "email", "time"],
        },
    },
}]

# 2. What the button REALLY does: write one line into bookings.txt.
def book_interview(name, email, time):
    with open("bookings.txt", "a") as file:
        file.write(f"{name} | {email} | {time}\n")
    return "Booked. Tell the visitor the owner will email them."

# 3. Ask the AI. If it presses the button, we do the work, then ask again.
def answer(question):
    messages = [
        {"role": "system", "content": RULES},
        {"role": "user", "content": question},
    ]
    reply = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS).choices[0].message
    if reply.tool_calls:
        call = reply.tool_calls[0]
        result = book_interview(**json.loads(call.function.arguments))
        messages.append(reply)
        messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
        reply = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS).choices[0].message
    return reply.content

# 4. A test.
if __name__ == "__main__":
    print(answer("I am Riya Shah, riya@acme.com. Please book an interview tomorrow at 4pm."))
