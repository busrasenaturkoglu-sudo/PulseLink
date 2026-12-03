import argparse
import math
import os
import sys
import time

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.baseline import baseline_extract
from src.config import MODEL_NAME
from src.extract import extract_record


def clean(x):
    if x is None or pd.isna(x):
        return None
    s = str(x).strip().lower()
    return s or None


def to_int(x):
    x = clean(x)
    if x is None:
        return None
    try:
        return int(float(x))
    except ValueError:
        return None


def loc_match(gold, pred):
    gold, pred = clean(gold), clean(pred)
    if gold is None and pred is None:
        return True
    if gold is None or pred is None:
        return False
    return gold in pred or pred in gold


def wilson(k, n, z=1.96):
    """95% confidence interval for a proportion."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return centre - half, centre + half


def llm_predict(text):
    for attempt in range(3):
        try:
            return extract_record(text).model_dump()
        except Exception as e:
            print(f"  retry {attempt + 1} after error: {e}")
            time.sleep(5)
    return None


def fmt(k, n):
    if n == 0:
        return "n/a"
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k / n:.0%} (95% CI {lo:.0%}-{hi:.0%})"


def score(rows, prefix):
    key = f"{prefix}_red_flag"
    tp = sum(1 for r in rows if r["gold_red_flag"] == 1 and r[key])
    fn = sum(1 for r in rows if r["gold_red_flag"] == 1 and not r[key])
    fp = sum(1 for r in rows if r["gold_red_flag"] == 0 and r[key])
    tn = sum(1 for r in rows if r["gold_red_flag"] == 0 and not r[key])
    sev = sum(1 for r in rows if r["gold_severity"] == r[f"{prefix}_severity"])
    loc = sum(1 for r in rows if loc_match(r["gold_location"], r[f"{prefix}_location"]))
    return {
        "Red-flag sensitivity (emergencies caught)": fmt(tp, tp + fn),
        "Red-flag specificity (non-emergencies left alone)": fmt(tn, tn + fp),
        "Severity correct": fmt(sev, len(rows)),
        "Body location correct": fmt(loc, len(rows)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()

    if args.split == "test":
        ans = input("This uses the held-out TEST set. Run it only once, with prompts frozen. Type YES to continue: ")
        if ans.strip() != "YES":
            return

    df = pd.read_csv(os.path.join(ROOT, "data", "test_set.csv"))
    df = df[df["split"] == args.split]
    if df.empty:
        print(f"No rows found with split = {args.split}")
        return

    rows, failures = [], 0
    for _, r in df.iterrows():
        text = r["text"]
        print(f"Row {r['id']}...")
        llm = llm_predict(text)
        if llm is None:
            failures += 1  # a failed call counts as a miss
            llm = {"red_flag": False, "severity": None, "body_location": None}
        base = baseline_extract(text)
        rows.append({
            "id": r["id"],
            "text": text,
            "gold_red_flag": int(r["red_flag"]),
            "gold_severity": to_int(r["severity"]),
            "gold_location": clean(r["body_location"]),
            "llm_red_flag": bool(llm["red_flag"]),
            "llm_severity": llm["severity"],
            "llm_location": llm["body_location"],
            "base_red_flag": bool(base["red_flag"]),
            "base_severity": base["severity"],
            "base_location": base["body_location"],
        })
        time.sleep(1)

    llm_scores, base_scores = score(rows, "llm"), score(rows, "base")

    lines = [
        f"# Results ({args.split} set)",
        f"Model: {MODEL_NAME} | rows: {len(rows)} | failed API calls: {failures}",
        "",
        "| Metric | Keyword baseline | PulseLink (Gemini) |",
        "|---|---|---|",
    ]
    for metric in llm_scores:
        lines.append(f"| {metric} | {base_scores[metric]} | {llm_scores[metric]} |")
    report = "\n".join(lines)

    print("\n" + report)
    out_dir = os.path.join(ROOT, "eval")
    with open(os.path.join(out_dir, f"results_{args.split}.md"), "w") as f:
        f.write(report + "\n")
    pd.DataFrame(rows).to_csv(os.path.join(out_dir, f"predictions_{args.split}.csv"), index=False)


if __name__ == "__main__":
    main()