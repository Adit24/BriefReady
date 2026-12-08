
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load the backend .env file
load_dotenv(Path(__file__).with_name(".env"))

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from backend/.env")

client = genai.Client(api_key=api_key)

try:
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents="Reply with exactly: BriefReady AI connection successful!"
    )

    print("\nGemini response:")
    print(response.text)

except Exception as error:
    print("\nGemini connection failed:")
    print(type(error).__name__, str(error))
