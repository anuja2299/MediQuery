import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

print("Models your key can use:")
for m in client.models.list():
    if "generateContent" in (m.supported_actions or []):
        print("  ", m.name)

print("\nTesting:", model)
try:
    r = client.models.generate_content(model=model, contents="Say hello in one short sentence.")
    print("OK:", r.text)
except Exception as e:
    print("FAILED:", type(e).__name__, e)