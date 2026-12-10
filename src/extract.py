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
    estimated_severity: Optional[int] = None
    severity_reason: Optional[str] = None
    duration: Optional[str] = None
    trigger: Optional[str] = None
    red_flag: bool = False


SYSTEM_PROMPT = """You extract structured symptom records from a patient's own words.
The text may be in Turkish or English. Always write the output fields in English.

Rules:
- Use ONLY what the patient said. Never guess or add details. If something is not stated, use null.
  The one exception is estimated_severity (see below).
- severity: ONLY a number the patient gave on a 1-10 scale (for example "7/10"). Otherwise null.
- estimated_severity: ALWAYS give an integer from 1 to 10 estimating how intense the symptom is,
  judged only from the patient's wording. Use this guide:
    1-2  barely noticeable ("a little", "slight", "hafif", "biraz")
    3-4  mild or casual, noticeable but does not limit daily activity
    5-6  moderate, uncomfortable, interferes with activity or lasts for hours
    7-8  severe: "a lot", "very bad", "çok", constant or non-stop, long-lasting, hard to function or sleep
    9-10 unbearable or "worst ever" ("dayanılmaz"), cannot do anything
  Words like non-stop, all day, "sürekli", "hiç geçmiyor", or getting worse can raise the estimate by 1 point.
  Words like brief, passing, or comes and goes can lower it by 1 point.
  If the text gives no intensity clues at all, use 3.
- severity_reason: a short phrase (under 12 words) naming the wording clues behind estimated_severity.
- estimated_severity is an estimate of intensity from wording, not a medical judgment.
- Do NOT diagnose, name diseases, or suggest treatment.
- red_flag: true if the text describes a possible emergency, such as chest pain or pressure,
  difficulty breathing, fainting or loss of consciousness, face drooping, slurred speech,
  one-sided weakness, severe bleeding, a severe allergic reaction, or thoughts of self-harm.
  Otherwise false. red_flag does not depend on the severity estimate.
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