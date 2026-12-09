# step4_chat.py - Chat with the resume. The AI reads the WHOLE resume first.

from step1_llm import ask
from step2_read_pdf import pdf_to_text

# 1. Read the resume one time.
RESUME = pdf_to_text("sample_resume.pdf")

# 2. The rules for the AI, like a job description for a receptionist.
RULES = f"""You are the AI agent of the person in this resume.
Answer visitors in two or three friendly sentences.
Use ONLY facts from the resume. If it is not there, say you do not know.
Never talk about salary. Say it is discussed in the interview.

RESUME:
{RESUME}
"""

# 3. One question in, one answer out.
def answer(question):
    messages = [
        {"role": "system", "content": RULES},
        {"role": "user", "content": question},
    ]
    return ask(messages)

# 4. Chat in the terminal. Type quit to stop.
if __name__ == "__main__":
    while True:
        question = input("You: ")
        if question == "quit":
            break
        print("AI:", answer(question))
