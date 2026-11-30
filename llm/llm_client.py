
import os

from dotenv import load_dotenv
from google import genai


# Load environment variables from project root.
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Check your .env file."
    )

if not MODEL_NAME:
    raise ValueError(
        "GEMINI_MODEL is missing. Check your .env file."
    )


client = genai.Client(api_key=API_KEY)


def generate_response(prompt):
    """Send a prompt to Gemini and return its text response."""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return response.text.strip()

    except Exception as error:
        raise RuntimeError(
            f"Gemini API request failed: {error}"
        ) from error
