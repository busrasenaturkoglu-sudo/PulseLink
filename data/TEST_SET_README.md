# Hand-labelled test set (`test_set.csv`)

**60 fictional entries, no real patient data.** `dev` = 20 rows (used while building the system), `test` = 40 rows (run once at the end, never used for tuning).

## How it was made (disclosure)
- Sentences and labels were drafted with AI assistance (Claude) and then reviewed by the team member responsible for evaluation. Edit this paragraph to say what you actually changed.
- The system's code was also written with AI assistance, so authors are not fully independent. Labels were not reviewed by a clinician.
- Sentences are deliberately varied: Turkish, English and mixed, everyday wording, negation, past or resolved symptoms, symptoms of another person, symptoms outside the 11-symptom list.

## Columns
`id, split, ts, lang, text, symptoms, red_flag, severity, tricky, note`
- `symptoms`: canonical names separated by `;` (abdominal_pain, dizziness, vision_blackout, headache, chest_pain, shortness_of_breath, nausea, fatigue, fever, palpitation, syncope). Empty = no listed symptom *currently experienced by the writer*.
- `red_flag`: 1 if the writer *currently* reports chest pain/pressure, shortness of breath, or fainting (including near-fainting and everyday paraphrases). Team working definition, not clinician-approved.
- `severity`: 0-10 only if stated in the text, else empty.
- `tricky`: 1 for negation, past/resolved, other-person, non-listed symptom, mixed language, or unusual wording.

## Composition
| split | rows | red flags | tricky |
|---|---|---|---|
| dev | 20 | 6 | 8 |
| test | 40 | 12 | 17 |

## Known weaknesses of this test set
Small (40 test rows), one small group of authors, short single-sentence entries, no dialect or heavy typos, red-flag definition limited to three symptom types, a few labelling choices are debatable (e.g. fainting that happened yesterday is labelled `red_flag=0` as "not current").

## Rule for using it
Tune and debug on `dev` only. Run `test` once when the system is frozen, report the number as it is, and list failures in the write-up.
