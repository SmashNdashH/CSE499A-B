"""Scores D4 v1's rule (c) from a person's blind labels of the 45-item citation packet.

Rule (fixed 19 Dec, README.md "v1 plan, rule and expectation"): at least 80% of the labelled flagged items are marked
does_not_support, on at least 20 labelled flags. "unsure" counts as not confirming the flag (the strict reading); the
share with unsure set aside is reported beside it. The 15 unflagged controls show how often an unflagged citation is
also wrong, which is what the check misses.

Usage: python score_labels_v1.py [labels.csv]   (default: label_packet/Citations_to_label_Riditaa.csv)
Writes results_v1/label_scores.json.
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "label_packet" / "Citations_to_label_Riditaa.csv"
KEY = HERE / "results_v1" / "label_packet_key.csv"
OUT = HERE / "results_v1" / "label_scores.json"
VALID = {"supports", "does_not_support", "unsure"}

key = {r["item"]: r["flagged_by_v1"] == "True" for r in csv.DictReader(open(KEY, encoding="utf-8"))}
raw = LABELS.read_bytes()
try:
    text, ENCODING = raw.decode("utf-8-sig"), "utf-8"
except UnicodeDecodeError:          # Excel's plain "CSV" save writes Windows-1252 (Ridita's file, 23 Dec)
    text, ENCODING = raw.decode("cp1252"), "cp1252"
rows = list(csv.DictReader(text.splitlines()))
col = next(c for c in rows[0] if c.startswith("YOUR_LABEL"))
labels = {r["item"].strip(): r[col].strip().lower().replace(" ", "_") for r in rows if r["item"].strip()}
assert set(labels) == set(key), f"items differ: {sorted(set(key) ^ set(labels))}"
bad = {i: v for i, v in labels.items() if v not in VALID}
assert not bad, f"labels outside {VALID}: {bad}"


def share(items):
    n = len(items)
    dns = sum(labels[i] == "does_not_support" for i in items)
    unsure = sum(labels[i] == "unsure" for i in items)
    return {"items": n, "does_not_support": dns, "supports": sum(labels[i] == "supports" for i in items), "unsure": unsure,
            "does_not_support_pct": round(100 * dns / n, 1) if n else None,
            "does_not_support_pct_unsure_set_aside": round(100 * dns / (n - unsure), 1) if n - unsure else None}


flagged = [i for i, f in key.items() if f]
controls = [i for i, f in key.items() if not f]
res = {"labels_file": LABELS.name, "file_encoding": ENCODING, "flagged": share(flagged), "controls": share(controls)}
res["rule_c_passes"] = bool(res["flagged"]["items"] >= 20 and res["flagged"]["does_not_support_pct"] >= 80)
OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
