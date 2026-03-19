import os
from dotenv import load_dotenv
from google import genai

load_dotenv()  # ✅ MUST be before os.getenv

api_key = os.getenv("GOOGLE_GENAI_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_GENAI_API_KEY is not set")

client = genai.Client(api_key=api_key)

def get_gemini_client():
    return client