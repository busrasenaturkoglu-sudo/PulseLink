from google import genai
from google.genai import types

from src.config import MODEL_NAME

SUMMARY_PROMPT = """You summarize a patient's self-logged symptom entries for a doctor.
Rules:
- Use ONLY the entries provided. Do not add facts, causes, or diagnoses.
- Do NOT diagnose, suggest treatment, or name medications.
- Write 4-6 short lines. Mention counts, timing patterns, and changes in severity
  only when they are clearly visible in the entries.
- Write in English.
"""

client = genai.Client()


def summarize(entries: list) -> str:
    lines = [f"{i + 1}. [{e['time']}] {e['text']}" for i, e in enumerate(entries)]
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents="\n".join(lines),
        config=types.GenerateContentConfig(
            system_instruction=SUMMARY_PROMPT,
            temperature=0,
        ),
    )
    return response.text