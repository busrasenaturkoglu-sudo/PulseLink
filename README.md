# PulseLink

> **"Don't trust your memory at the doctor's. Trust your data."**

PulseLink is a patient–doctor bridge that turns memory-based symptom descriptions into timestamped data. Patients log symptoms the moment they happen, by text or voice. Before the visit, the doctor sees everything on a single screen: a timeline, an AI-generated summary, highlighted red flags and suggested tests.

> **The AI never diagnoses, recommends treatment or prescribes medication. The decision always belongs to the doctor.**

**Kiroween category:** Frankenstein

---

## The Problem

During an appointment, doctors mostly decide based on what the patient can remember and explain at that moment. But symptoms may have started days ago, come and gone, or be forgotten under stress. The result is an incomplete medical history (anamnesis) and late or wrong diagnoses.

PulseLink converts "remembered narration" into "timestamped data".

## Who It Is For

**1. Outpatients (before an appointment)**

- Log a symptom at the moment it is felt, by typing or by voice
- A timestamp is added automatically
- Optionally add severity (1–10), duration and trigger (food, exertion, stress)
- Short daily check-in notification: "How are you today?"

**2. Inpatients (post-surgery, discharged from intensive care)**

- Voice-first input for patients who find writing difficult
- A relative or nurse can log entries on the patient's behalf

**3. Doctors**

- See the patient's full timeline on one screen
- Read the AI summary, and drill down to the raw records when needed

## Doctor Dashboard

- **Timeline:** symptoms by day and hour
- **AI summary:** a 5–6 line summary
- **Red flags:** statements that may indicate an emergency are highlighted
- **Suggestions box:** "Tests that may be considered". The doctor approves or ignores each one
- **Original records:** the patient's own words, always accessible

## The Role of AI (Clear Boundaries)

| The AI does | The AI does not |
|---|---|
| Transcribes speech to text (when voice input is integrated) | Diagnose |
| Summarizes and categorizes symptoms | Recommend treatment |
| Detects patterns over time | Prescribe medication |
| Flags noteworthy points | Tell the patient "you have disease X" |
| Suggests follow-up questions or tests to the doctor | Make the final decision |

The sentence **"The decision always belongs to the doctor"** is shown in the interface as well.

## Tech Stack

- **Frontend:** Streamlit
- **Backend:** Python
- **Database / Data Storage:** CSV files (prototype dataset)
- **AI / LLM:** Google Gemini API using the `google-genai` Python SDK
- **Speech-to-text:** Planned integration; current implementation should be checked for voice-input support
- **Dataset:** Synthetic patient symptom records stored in `data/test_set.csv`

## Getting Started

### Requirements

- Python 3.11 or later
- Google Gemini API key
- pip (Python package manager)

### Installation

```bash
git clone https://github.com/busrasenaturkoglu-sudo/PulseLink.git

cd PulseLink

pip install -r requirements.txt
```

Make sure your `requirements.txt` includes the project's dependencies, including:

```text
streamlit
google-genai
```

Configure your Google Gemini API key according to the environment variable or configuration setting used in `src/config.py`.

Then run the application:

```bash
streamlit run app.py
```

The app will be available at:

`http://localhost:8501`

### Demo Accounts

The current prototype does not have verified separate patient and doctor demo credentials. Demo access is provided through the local application.

## Live Demo

Not deployed yet.

## Data

The dataset is stored in the `data/` directory.

It contains synthetic patient symptom records designed for development and evaluation. The records include Turkish and English examples, symptom categories, red-flag labels and tricky non-emergency cases.

**No real patient data is used in this project.**

## Built with Kiro

This project was developed with [Kiro](https://kiro.dev/).

Kiro was used to support the development process, organize project requirements and assist with implementation. It helped structure the AI-powered symptom extraction and evaluation workflow while keeping the project's medical safety boundaries clear.

## Disclaimer

PulseLink is a decision-support and record-keeping tool. It is not a medical device and does not provide medical advice, diagnosis or treatment. All clinical decisions are made by the treating physician.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
