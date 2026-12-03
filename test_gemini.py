from dotenv import load_dotenv
from google import genai

load_dotenv()               # reads your .env file
client = genai.Client()     # finds GEMINI_API_KEY automatically

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Say hello in Turkish and English, one short line.",
)
print(response.text)