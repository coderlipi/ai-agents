"""Chapter 12: our check_answer on two bad replies and one good reply."""
import agent2

# A reply that is not JSON at all.
print(agent2.check_answer("hello there", set()))

# A reply that cites a file no tool returned.
fake = '{"answer": "x", "sources": ["fake.txt#1"], "found": true}'
print(agent2.check_answer(fake, {"tomatoes.txt#2"}))

# A good reply: valid JSON, and the source was really returned.
good = '{"answer": "45 cm", "sources": ["tomatoes.txt#2"], "found": true}'
print(agent2.check_answer(good, {"tomatoes.txt#2"}))
