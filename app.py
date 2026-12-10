from datetime import datetime, time

import altair as alt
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


def build_dataframe(entries):
    df = pd.DataFrame(entries)
    for col in ["severity", "estimated_severity", "severity_reason"]:
        if col not in df.columns:
            df[col] = None
    if "red_flag" not in df.columns:
        df["red_flag"] = False
    df["red_flag"] = df["red_flag"].fillna(False).astype(bool)
    df["severity"] = pd.to_numeric(df["severity"], errors="coerce")
    df["estimated_severity"] = pd.to_numeric(df["estimated_severity"], errors="coerce")
    df["severity_display"] = df["severity"].fillna(df["estimated_severity"]).clip(1, 10)
    df["severity_source"] = df["severity"].notna().map({True: "stated", False: "estimated"})
    df["when"] = pd.to_datetime(df["time"])
    return df.sort_values("when").reset_index(drop=True)


with st.sidebar:
    st.header("Demo")
    if st.button("Load demo patient (Ayşe, 58, fictional)"):
        st.session_state.entries = demo_entries()
        st.session_state.pop("summary", None)
    if st.button("Clear all entries"):
        st.session_state.entries = []
        st.session_state.pop("summary", None)

    st.header("Save / load log")
    st.caption("Nothing is stored on the server. Download your log to keep it, then load it next time.")
    if st.session_state.entries:
        csv = pd.DataFrame(st.session_state.entries).to_csv(index=False)
        st.download_button(
            "Download my log (CSV)", csv, file_name="pulselink_log.csv", mime="text/csv"
        )
    uploaded = st.file_uploader("Load a saved log", type="csv")
    if uploaded is not None and st.button("Load this file"):
        loaded = pd.read_csv(uploaded)
        loaded = loaded.astype(object).where(loaded.notna(), None)
        st.session_state.entries = loaded.to_dict("records")
        st.session_state.pop("summary", None)
        st.success(f"Loaded {len(loaded)} entries.")

patient_tab, doctor_tab, translator_tab = st.tabs(["Patient", "Doctor", "Translator"])

with patient_tab:
    st.subheader("How are you feeling?")
    who = st.selectbox("Who is logging this?", ["Patient", "Family member", "Nurse"])
    happening_now = st.checkbox("This is happening now", value=True)
    if happening_now:
        when = datetime.now()
    else:
        c1, c2 = st.columns(2)
        d = c1.date_input("Date", value=datetime.now().date(), key="entry_date")
        t = c2.time_input("Time", value=time(12, 0), key="entry_time")
        when = datetime.combine(d, t)

    with st.form("entry_form", clear_on_submit=True):
        text = st.text_area("Describe it in your own words (Turkish or English)")
        st.caption(
            "No number needed. PulseLink estimates how strong it is from your words."
        )
        submitted = st.form_submit_button("Save entry")

    if submitted:
        if text.strip():
            with st.spinner("Saving..."):
                record = extract_record(text)
            st.session_state.entries.append(
                {
                    "time": when.strftime("%Y-%m-%d %H:%M"),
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
            shown = record.severity or record.estimated_severity
            if shown:
                source = "you said" if record.severity else "estimated from your words"
                st.caption(f"Severity: {shown}/10 ({source}).")
        else:
            st.warning("Please write something first.")

with doctor_tab:
    entries = st.session_state.entries
    if not entries:
        st.write("No entries yet. Add some in the Patient tab, or load the demo patient in the sidebar.")
    else:
        df = build_dataframe(entries)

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
        show_cols = [
            "time", "logged_by", "symptom", "body_location",
            "severity_display", "severity_source", "duration", "trigger", "red_flag",
        ]
        show_cols = [c for c in show_cols if c in df.columns]
        table = df[show_cols].rename(
            columns={"severity_display": "severity", "severity_source": "severity source"}
        )
        st.dataframe(table)

        st.subheader("Severity over time")
        plot_df = df.dropna(subset=["severity_display"])
        if plot_df.empty:
            st.write("No severity data yet.")
        else:
            options = ["All symptoms"] + sorted(plot_df["symptom"].dropna().unique())
            choice = st.selectbox("Show severity for", options)
            if choice != "All symptoms":
                plot_df = plot_df[plot_df["symptom"] == choice]
            chart = (
                alt.Chart(plot_df)
                .mark_line(point=True)
                .encode(
                    x=alt.X("when:T", title="Date and time"),
                    y=alt.Y(
                        "severity_display:Q",
                        title="Severity (1-10)",
                        scale=alt.Scale(domain=[0, 10]),
                    ),
                    color=alt.Color("symptom:N", title="Symptom"),
                    tooltip=[
                        "time", "symptom", "severity_display",
                        "severity_source", "severity_reason",
                    ],
                )
                .properties(width="container", height=320)
            )
            st.altair_chart(chart)
            st.caption(
                "Severity is either the number the patient gave, or an estimate from their "
                "wording (hover a point to see which). Estimates are not clinical measurements."
            )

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

    t_res = st.session_state.get("translation")
    if t_res:
        if t_res.red_flag:
            st.error(
                "This may be an emergency. Please contact local emergency services "
                "or go to the nearest emergency department now."
            )
        st.markdown("**Show this to the doctor:**")
        st.success(t_res.target_text)
        st.markdown("**Check: this is what it says, translated back for you**")
        st.write(t_res.back_translation)
        if t_res.follow_up_questions:
            st.markdown("**Details that could help the doctor (add them above and translate again):**")
            for q in t_res.follow_up_questions:
                st.write(f"- {q}")

        st.divider()
        st.markdown("**Conversation mode: the doctor's reply**")
        reply = st.text_area("Type what the doctor said", key="tr_reply")
        if st.button("Translate the reply"):
            if reply.strip():
                with st.spinner("Translating..."):
                    st.session_state.reply_text = translate_reply(reply, t_res.patient_language)
        if "reply_text" in st.session_state:
            st.info(st.session_state.reply_text)