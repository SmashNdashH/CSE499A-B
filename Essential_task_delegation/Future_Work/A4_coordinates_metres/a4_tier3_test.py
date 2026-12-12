"""A4 for the clean test pairs whose xBD label is in tier 3 (on this PC since 19 Oct), beside the 433 found in tier 1.

Reuses geo_from_xbd.py's own functions unchanged: fits each pair's pixel -> longitude-latitude transform from its tier-3
label and checks the corner error, as geo_from_xbd.py did for the tier-1 test pairs. Also counts the xBD test pairs whose
label is on neither list (xBD's own test split, not on this PC: images only).
Writes results/test_xbd_tier3_matches.csv and results/tier3_test_summary.json. Run: python a4_tier3_test.py
"""
import csv
import json
from collections import Counter
from pathlib import Path

import geo_from_xbd as a4

HERE = Path(__file__).resolve().parent
TIER3 = a4.REPO_ROOT / "dataset" / "xView2 Challenge Dataset - Tier 3 Data" / "tier3" / "labels"


def norm(name: str) -> str:
    return name.replace("_post_disaster.json", "").replace("_post_disaster.png", "").replace("-", "_")


tier1 = set(a4.build_local_xbd_index())
tier3 = {norm(p.name): p for p in TIER3.glob("*_post_disaster.json")}
pairs = [norm(r["after_image"]) for r in csv.DictReader(a4.TEST_CSV.open(encoding="utf-8")) if "_post_disaster" in r["after_image"]]

rows, missing = [], Counter()
for stem in pairs:
    if stem in tier1:
        continue
    if stem not in tier3:
        missing[stem.rsplit("_", 1)[0]] += 1
        continue
    fit = a4.fit_affine_from_xbd_label(tier3[stem])
    rows.append({
        "pair": stem, "label_file": tier3[stem].name, "ok": fit["ok"], "reason": fit.get("reason", ""),
        "n_buildings": fit.get("n_buildings", 0), "n_vertices": fit.get("n_vertices", 0),
        "gsd_metadata_m": fit.get("gsd_metadata_m", ""), "effective_m_per_px": fit.get("effective_m_per_px", ""),
        "center_lng": fit.get("center_lng", ""), "center_lat": fit.get("center_lat", ""),
        "max_corner_err_px": round(fit["max_corner_err_px"], 6) if fit["ok"] else "",
        "within_1px": (fit["max_corner_err_px"] <= 1.0) if fit["ok"] else False,
    })

with (HERE / "results" / "test_xbd_tier3_matches.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

ok = [r for r in rows if r["ok"]]
summary = {
    "xbd_test_pairs": len(pairs),
    "tier1_located_before": sum(s in tier1 for s in pairs),
    "tier3_matched": len(rows),
    "tier3_fittable": len(ok),
    "tier3_within_1px": sum(r["within_1px"] for r in ok),
    "tier3_max_err_px": max((r["max_corner_err_px"] for r in ok), default=None),
    "not_fittable_reasons": dict(Counter(r["reason"] for r in rows if not r["ok"])),
    "no_label_on_this_pc": sum(missing.values()),
    "no_label_by_event": dict(missing.most_common()),
}
(HERE / "results" / "tier3_test_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(json.dumps(summary, indent=1))

# Self-check: every xBD test pair is counted exactly once.
assert summary["tier1_located_before"] + summary["tier3_matched"] + summary["no_label_on_this_pc"] == len(pairs)
