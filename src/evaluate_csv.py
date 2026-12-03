"""Evaluate an extractor on the hand-written CSV test set.
Usage: python -m carebridge.evaluate_csv data/test_set.csv dev      (tune on dev freely)
       python -m carebridge.evaluate_csv data/test_set.csv test     (run ONCE at the end, do not tune on it)
"""
import csv
import sys

from .extract import extract

SYMS = {"abdominal_pain", "dizziness", "vision_blackout", "headache", "chest_pain", "shortness_of_breath",
        "nausea", "fatigue", "fever", "palpitation", "syncope"}


def load(path, split):
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            if r["split"].strip() != split:
                continue
            gold = {s.strip() for s in r["symptoms"].split(";") if s.strip()}
            bad = gold - SYMS
            if bad:
                raise ValueError(f"line {i}: unknown symptom name(s) {bad}. Allowed: {sorted(SYMS)}")
            if r["red_flag"].strip() not in ("0", "1"):
                raise ValueError(f"line {i}: red_flag must be 0 or 1")
            rows.append({"id": r["id"], "text": r["text"], "symptoms": gold, "red_flag": r["red_flag"].strip() == "1",
                         "severity": int(r["severity"]) if r["severity"].strip() else None, "tricky": r["tricky"].strip() == "1"})
    return rows


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else float("nan")
    r = tp / (tp + fn) if tp + fn else float("nan")
    return p, r, (2 * p * r / (p + r) if p + r else float("nan"))


def evaluate(rows, extract_fn=extract):
    tp = fp = fn = rtp = rfp = rfn = 0
    ttp = tfn = 0
    errors = []
    for r in rows:
        pred = extract_fn(r["text"])
        ps = set(pred["symptoms"])
        tp, fp, fn = tp + len(ps & r["symptoms"]), fp + len(ps - r["symptoms"]), fn + len(r["symptoms"] - ps)
        if r["tricky"]:
            ttp, tfn = ttp + len(ps & r["symptoms"]), tfn + len(r["symptoms"] - ps)
        rtp += pred["red_flag"] and r["red_flag"]
        rfp += pred["red_flag"] and not r["red_flag"]
        rfn += (not pred["red_flag"]) and r["red_flag"]
        if ps != r["symptoms"] or pred["red_flag"] != r["red_flag"]:
            errors.append((r["id"], r["text"], sorted(r["symptoms"]), sorted(ps), r["red_flag"], pred["red_flag"]))
    p, rc, f1 = prf(tp, fp, fn)
    rp, rr, _ = prf(rtp, rfp, rfn)
    return {"n": len(rows), "symptom_precision": p, "symptom_recall": rc, "symptom_f1": f1, "redflag_precision": rp,
            "redflag_recall": rr, "redflag_missed": rfn, "redflag_false_alarms": rfp,
            "tricky_recall": ttp / (ttp + tfn) if ttp + tfn else float("nan")}, errors


if __name__ == "__main__":
    path, split = sys.argv[1], sys.argv[2]
    m, errs = evaluate(load(path, split))
    print(f"[{split}] " + ", ".join(f"{k}={v:.2f}" if isinstance(v, float) else f"{k}={v}" for k, v in m.items()))
    print("\nErrors (id | text | gold | predicted | gold_red | pred_red):")
    for e in errs:
        print(" |", *e)
