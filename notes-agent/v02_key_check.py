# Step 2: check that our secret key is set. We will NOT print the key itself.

# "import" means: bring in a tool someone else already wrote.
import os

# Ask the computer for the secret named OPENAI_API_KEY.
key = os.environ.get("OPENAI_API_KEY")

# If the key is there, say so. If not, tell the person what to do.
if key:
    print("Key found. Length:", len(key), "characters.")
else:
    print("No key found. Set OPENAI_API_KEY and open a new terminal.")
