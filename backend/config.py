import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

TOP_K = 4          # how many passages to retrieve
MIN_SCORE = 0.25   # below this relevance, refuse to answer (tune in Step 7)