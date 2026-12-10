import os

import src.config  # loads .env and Streamlit secrets
from google import genai
from google.genai import errors

_client = None

HINTS = {
    400: "The request or the API key was rejected. Check that the key in Secrets is complete and valid.",
    403: "This key is not allowed to use this model. Create a new key in Google AI Studio.",
    404: "This model is not available to this key. Change MODEL_NAME in src/config.py.",
    429: "Too many requests, or the free quota is used up. Wait a minute and try again.",
}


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


def _in_streamlit():
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx

        return get_script_run_ctx() is not None
    except Exception:
        return False


def generate(**kwargs):
    """Call Gemini. In the web app, show a clear message instead of a traceback."""
    try:
        return get_client().models.generate_content(**kwargs)
    except errors.APIError as e:
        if _in_streamlit():
            import streamlit as st

            hint = HINTS.get(e.code, "The AI service returned an error. Please try again in a minute.")
            st.error(f"AI service error {e.code} ({e.status}). {hint}")
            st.stop()
        raise
    except RuntimeError as e:
        if _in_streamlit():
            import streamlit as st

            st.error(str(e))
            st.stop()
        raise