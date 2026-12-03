from typing import List

from google import genai
from google.genai import types
from pydantic import BaseModel

from src.config import MODEL_NAME


class MedTranslation(BaseModel):
    patient_language: str
    target_text: str
    back_translation: str
    follow_up_questions: List[str]
    red_flag: bool = False


SYMPTOM_PROMPT = """You help a patient explain their symptoms to a doctor who speaks another language.
You receive a target language and the patient's own words.

Rules:
- target_text: a clear, calm description in the target language, in the first person,
  using standard everyday medical wording a doctor will understand.
- Keep every fact exactly: numbers, body parts, durations, triggers, and negations
  (such as "no fever"). Never add, guess, or remove details. Never diagnose.
- back_translation: translate target_text back into the PATIENT's language, so the patient
  can check it says what they meant.
- patient_language: name of the language the patient wrote in.
- follow_up_questions: up to 3 short questions, in the patient's language, about important
  missing details (where exactly, how long, how severe, what triggers it, other symptoms).
  Use an empty list if nothing important is missing.
- red_flag: true only if the text describes a possible emergency (for example chest pain,
  trouble breathing, fainting, stroke signs, severe bleeding).
"""

REPLY_PROMPT = """Translate the doctor's message into {language}, in simple everyday words.
Keep numbers, doses, times, and instructions exact. Do not add or remove medical information.
Output only the translation."""

client = genai.Client()


def translate_symptoms(text: str, target_language: str) -> MedTranslation:
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=f"Target language: {target_language}\nPatient's words: {text}",
        config=types.GenerateContentConfig(
            system_instruction=SYMPTOM_PROMPT,
            response_mime_type="application/json",
            response_schema=MedTranslation,
            temperature=0,
        ),
    )
    return response.parsed


def translate_reply(text: str, patient_language: str) -> str:
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=REPLY_PROMPT.format(language=patient_language),
            temperature=0,
        ),
    )
    return response.text