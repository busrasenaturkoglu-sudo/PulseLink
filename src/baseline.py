import re

RED_FLAG_KEYWORDS = [
    "chest pain", "chest pressure", "short of breath", "shortness of breath",
    "can't breathe", "cannot breathe", "difficulty breathing",
    "fainted", "passed out", "slurred", "suicid",
    "göğüs ağrisi", "nefes darliği", "bayil", "kanama",
]

# keyword -> English body location
BODY_WORDS = {
    "stomach": "stomach", "chest": "chest", "head": "head", "back": "back",
    "throat": "throat", "arm": "arm", "leg": "leg", "knee": "knee",
    "eye": "eye", "ear": "ear",
    "mide": "stomach", "göğüs": "chest", "göğs": "chest", "baş": "head",
    "sirt": "back", "boğaz": "throat", "kol": "arm", "bacak": "leg",
    "diz": "knee", "göz": "eye", "kulak": "ear",
}


def baseline_extract(text: str) -> dict:
    t = text.lower()
    red_flag = any(k in t for k in RED_FLAG_KEYWORDS)

    match = re.search(r"(\d{1,2})\s*(?:/|out of)\s*10", t)
    severity = int(match.group(1)) if match else None

    body_location = None
    for word, english in BODY_WORDS.items():
        if word in t:
            body_location = english
            break

    return {"red_flag": red_flag, "severity": severity, "body_location": body_location}