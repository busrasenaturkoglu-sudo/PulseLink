import os

from dotenv import load_dotenv

load_dotenv()  # local: reads your .env file

try:
    import streamlit as st

    if "GEMINI_API_KEY" in st.secrets:  # online: reads Streamlit's Secrets
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

MODEL_NAME = "gemini-3.5-flash-lite"