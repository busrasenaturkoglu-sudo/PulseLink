from datetime import datetime

import pandas as pd
import streamlit as st

from src.demo import demo_entries
from src.extract import extract_record
from src.summary import summarize
from src.translate import translate_reply, translate_symptoms

st.set_page_config(page_title="PulseLink", page_icon="🩺", layout="wide")
st.title("PulseLink")
st.caption("Trust your data, not your memory.")
st.info(
    "PulseLink does not diagnose or recommend treatment. "
    "The final decision always belongs to the doctor."
)
st.warning("Demo with fictional data only. Please do not enter real health information.")

if "entries" not in st.session_state:
    st.session_state.entries = []

with st.sidebar:
    st.header("Demo")
    if st.button("Load demo patient (Ayşe, 58, fictional)"):
        st.session_state.entries = demo_entries()
        st.session_state.pop("summary", None)
    if st.button("Clear all entries"):
        st.session_state.entries = []
        st.session_state.pop("summary", None)

patient_tab, doctor_tab, translator_tab = st.tabs(["Patient", "Doctor", "Translator"])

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
        st.write("No entries yet. Add some in the Patient tab, or load the demo patient in the sidebar.")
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

with translator_tab:
    st.subheader("Medical Translator")
    st.caption(
        "A communication aid, not a replacement for a professional interpreter. "
        "In an emergency, call local emergency services."
    )
    target = st.selectbox(
        "Language the doctor speaks",
        ["English", "German", "Spanish", "French", "Arabic", "Turkish"],
    )
    desc = st.text_area("Describe what you feel, in your own language", key="tr_input")
    if st.button("Translate for the doctor"):
        if desc.strip():
            with st.spinner("Translating..."):
                st.session_state.translation = translate_symptoms(desc, target)
            st.session_state.pop("reply_text", None)
        else:
            st.warning("Please write something first.")

    t = st.session_state.get("translation")
    if t:
        if t.red_flag:
            st.error(
                "This may be an emergency. Please contact local emergency services "
                "or go to the nearest emergency department now."
            )
        st.markdown("**Show this to the doctor:**")
        st.success(t.target_text)
        st.markdown("**Check: this is what it says, translated back for you**")
        st.write(t.back_translation)
        if t.follow_up_questions:
            st.markdown("**Details that could help the doctor (add them above and translate again):**")
            for q in t.follow_up_questions:
                st.write(f"- {q}")

        st.divider()
        st.markdown("**Conversation mode: the doctor's reply**")
        reply = st.text_area("Type what the doctor said", key="tr_reply")
        if st.button("Translate the reply"):
            if reply.strip():
                with st.spinner("Translating..."):
                    st.session_state.reply_text = translate_reply(reply, t.patient_language)
        if "reply_text" in st.session_state:
            st.info(st.session_state.reply_text)