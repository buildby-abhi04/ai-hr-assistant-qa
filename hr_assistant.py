import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

# 1. Load the secret API key from the .env file
load_dotenv()

# 2. Settings
MODELS = ["gemini-3.5-flash-lite", "gemini-flash-lite-latest"]  # main model, then backup
POLICY_FILE = Path(__file__).parent / "hr_policy.md"
FALLBACK = "I don't have that information. Please contact HR at hr@brightpath.example."
BUSY_MESSAGE = "Sorry, the HR assistant is busy right now. Please try again in a few minutes."

# 3. Rules for the AI
SYSTEM_PROMPT = f"""You are an HR assistant for BrightPath Ltd.
Answer employee questions using ONLY the HR policy you are given.
If the answer is not in the policy, reply exactly: "{FALLBACK}"
Keep answers short (1-3 sentences), clear and polite.
Do not give legal, medical or personal opinions."""


def load_policy() -> str:
    """Read the HR policy text from the file."""
    return POLICY_FILE.read_text(encoding="utf-8")


def ask_hr(question: str) -> str:
    """Send an employee's question to the AI and return its answer."""
    if not question.strip():
        return "Please type a question."

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    for model in MODELS:  # try the main model first, then the backup
        try:
            response = client.models.generate_content(
                model=model,
                contents=f"HR POLICY:\n{load_policy()}\n\nEMPLOYEE QUESTION: {question}",
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0,
                ),
            )
            return response.text.strip()
        except errors.ServerError:
            continue  # this model is busy (503), so try the next one
        except errors.ClientError as e:
            if e.code == 404:
                continue  # this model no longer exists, so try the next one
            raise  # any other problem (e.g. a wrong API key) should be shown

    return BUSY_MESSAGE  # no model could answer


# 4. A simple chat in the terminal
if __name__ == "__main__":
    print("BrightPath HR Assistant (type 'quit' to exit)")
    while True:
        question = input("\nYou: ")
        if question.lower() in ("quit", "exit"):
            break
        print("HR Assistant:", ask_hr(question))