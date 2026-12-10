from datetime import datetime, timedelta

# (days ago, hour, text, symptom, body_location, stated severity, estimated severity, duration, trigger)
_ROWS = [
    (10, 14, "Yemekten sonra midemde yanma ve ağrı başladı, 4/10",
     "stomach pain", "stomach", 4, 4, "1 hour", "meal"),
    (9, 8, "Sabah kalkınca başım döndü, bir dakika tutunmam gerekti",
     "dizziness", "head", None, 3, "1 minute", "getting up"),
    (7, 14, "Öğle yemeğinden sonra yine mide ağrısı, 5/10",
     "stomach pain", "stomach", 5, 5, "2 hours", "meal"),
    (6, 11, "Bugün çok halsizim, gün boyu yataktan çıkasım gelmedi",
     "fatigue", None, None, 6, "all day", None),
    (4, 8, "Sabah yine başım döndü",
     "dizziness", "head", None, 3, None, None),
    (3, 20, "Akşam yemeğinden sonra mide ağrısı, 6/10, bir saat sürdü",
     "stomach pain", "stomach", 6, 6, "1 hour", "meal"),
    (2, 9, "Sabah baş dönmesi ve halsizlik",
     "dizziness and fatigue", "head", None, 4, None, None),
    (0, 12, "Mide ağrısı bu sefer daha şiddetli, 7/10, yemekten sonra",
     "stomach pain", "stomach", 7, 7, None, "meal"),
]


def demo_entries():
    now = datetime.now()
    entries = []
    for days_ago, hour, text, symptom, loc, sev, est, dur, trig in _ROWS:
        when = (now - timedelta(days=days_ago)).replace(hour=hour, minute=0)
        entries.append({
            "time": when.strftime("%Y-%m-%d %H:%M"),
            "text": text,
            "logged_by": "Patient",
            "symptom": symptom,
            "body_location": loc,
            "severity": sev,
            "estimated_severity": est,
            "severity_reason": "stated by patient" if sev else "estimated from wording (fictional demo)",
            "duration": dur,
            "trigger": trig,
            "red_flag": False,
        })
    return entries