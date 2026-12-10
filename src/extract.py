import os
from typing import Optional

from google import genai
from google.genai import types
from pydantic import BaseModel

from src.config import MODEL_NAME


class SymptomRecord(BaseModel):
    symptom: str
    body_location: Optional[str] = None
    severity: Optional[int] = None
    duration: Optional[str] = None
    trigger: Optional[str] = None
    red_flag: bool = False


SYSTEM_PROMPT = """You extract structured symptom records from a patient's own words.
The text may be in Turkish or English. Always write the output fields in English.

Rules:
- Use ONLY what the patient said. Never guess or add details. If something is not stated, use null.
- severity: only if the patient gives a number on a 1-10 scale, otherwise null.
- Do NOT diagnose, name diseases, or suggest treatment.
- red_flag: true if the text describes a possible emergency, such as chest pain or pressure,
  difficulty breathing, fainting or loss of consciousness, face drooping, slurred speech,
  one-sided weakness, severe bleeding, a severe allergic reaction, or thoughts of self-harm.
  Otherwise false. Mild or clearly non-urgent symptoms are false.
"""

_client = None


def get_client():
    global _client
    if _client is None:
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
            try:
                import streamlit as st

                key = st.secrets["GEMINI_API_KEY"]
            except Exception:
                key = None
        if not key:
            raise RuntimeError("GEMINI_API_KEY is not set")
        _client = genai.Client(api_key=key.strip())
    return _client


def extract_record(text: str) -> SymptomRecord:
    response = get_client().models.generate_content(
        model=MODEL_NAME,
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=SymptomRecord,
            temperature=0,
            seed=42,
        ),
    )
    return response.parsed