import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent

load_dotenv(ROOT / ".env")

api_key = os.getenv("OPENAI_API_KEY")
model = os.getenv("OPENAI_MODEL")

print("API key loaded:", bool(api_key))
print("Model configured:", model)

if not api_key:
    print("ERROR: API key is missing.")
    raise SystemExit(1)

if not model:
    print("ERROR: Model name is missing.")
    raise SystemExit(1)

try:
    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model=model,
        input="Say hello in one sentence."
    )

    print("\nSUCCESS!")
    print("AI response:", response.output_text)

except Exception as error:
    print("\nERROR TYPE:", type(error).__name__)
    print("ERROR DETAILS:", str(error))
