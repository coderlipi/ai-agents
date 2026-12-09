# Break it on purpose 1: ask for a note that does not exist.
# Copy of step 7, with a question about a file name we do not have.
exec(open("v07_read_note.py", encoding="utf-8").read().replace(
    'question = input("Ask your notes: ")',
    'question = "Read the note called homework.txt"'))
