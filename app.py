from datetime import datetime

import pandas as pd
import streamlit as st

from src.extract import extract_record
from src.summary import summarize

st.set_page_config(page_title="PulseLink", page_icon="🩺", layout="wide")
st.title("PulseLink")
st.caption("Trust your data, not your memory.")
st.info(
    "PulseLink does not diagnose or recommend treatment. "
    "The final decision always belongs to the doctor."
)

if "entries" not in st.session_state:
    st.session_state.entries = []

patient_tab, doctor_tab = st.tabs(["Patient", "Doctor"])

with patient_tab:
    st.subheader("How are you feeling right now?")
    who = st.selectbox("Who is logging this?", ["Patient", "Family member", "Nurse"])
    text = st.text_area("Describe it in your own words (Turkish or English)")
    if st.button("Save entry"):
        if text.strip():
            with st.spinner("Saving..."):
                record = extract_record(text)
            st.session_state.entries.append(
                {
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "text": text.strip(),
                    "logged_by": who,
                    **record.model_dump(),
                }
            )
            st.session_state.pop("summary", None)
            if record.red_flag:
                st.error(
                    "This may be an emergency. Please contact emergency services "
                    "(112 in Turkey) or go to the nearest emergency department now."
                )
            else:
                st.success("Saved with timestamp.")
        else:
            st.warning("Please write something first.")

with doctor_tab:
    entries = st.session_state.entries
    if not entries:
        st.write("No entries yet. Add some in the Patient tab.")
    else:
        df = pd.DataFrame(entries)

        if df["red_flag"].any():
            st.error(
                f"Red flag: {int(df['red_flag'].sum())} entry(ies) may describe "
                "an emergency. Review the original entries."
            )

        if st.button("Generate AI summary"):
            with st.spinner("Summarizing..."):
                st.session_state.summary = summarize(entries)
        if "summary" in st.session_state:
            st.subheader("AI summary")
            st.write(st.session_state.summary)
            st.caption("Generated from the entries below. Always check the original entries.")

        st.subheader("Timeline")
        st.dataframe(
            df[["time", "logged_by", "symptom", "body_location",
                "severity", "duration", "trigger", "red_flag"]]
        )

        sev = df.dropna(subset=["severity"])
        if not sev.empty:
            st.subheader("Severity over time")
            st.line_chart(sev["severity"].reset_index(drop=True))

        with st.expander("Original entries (the patient's own words)"):
            for e in entries:
                st.write(f"**{e['time']}** ({e['logged_by']}): {e['text']}")