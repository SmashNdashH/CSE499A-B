"""D8 (a): do open building footprints find buildings as well as SAM 3 on the before-photo? (CPU, no training)

On the 433 clean test pairs A4 located (xBD tier-1 labels on this PC), each pair's pixel -> longitude-latitude transform
is fitted from its own label (A4's function, unchanged), Microsoft's footprints inside the tile are drawn onto its
1024 x 1024 grid, and building IoU is scored against the true mask (any of intact, damaged, destroyed). SAM 3's building
IoU on the same pairs comes from its saved outlines (E7 step 2: the true pixels under each outline).
The rule (README, fixed before scoring): footprints beat SAM 3's building IoU on the same pairs, or come within 0.05 of it.
Writes results/d8a_per_pair.csv, results/d8a_by_event.csv, results/d8a_summary.json. Run: python d8a_finding.py
"""
import gzip
import io
import json
import re
import sys
import time
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
A4 = HERE.parent / "A4_coordinates_metres"
sys.path.insert(0, str(A4))
import geo_from_xbd as a4  # noqa: E402  (A4's own functions, unchanged)

CHAMP = ROOT / "Essential_task_delegation" / "Champion_Task"
FOOT = ROOT / "data" / "footprints" / "microsoft"
OUT = HERE / "results"
SIZE = 1024
t0 = time.time()

# The pairs and their transforms (pixel -> lng, lat), fitted from each tile's own label
matches = pd.read_csv(A4 / "results" / "test_xbd_tier1_matches.csv")
matches = matches[matches["ok"].astype(str) == "True"]
tiles = pd.read_csv(OUT / "coverage_tiles.csv")
tiles = tiles[tiles["set"] == "test"].set_index("pair")
PAIRS = {}
for r in matches.itertuples():
    fit = a4.fit_affine_from_xbd_label(a4.XBD_LABELS_DIR / r.label_file)
    t = fit["affine_xy_to_lnglat"]
    m = np.array([[t["a"], t["b"]], [t["d"], t["e"]]])
    corners = [(t["a"] * x + t["b"] * y + t["c"], t["d"] * x + t["e"] * y + t["f"]) for x in (0, SIZE) for y in (0, SIZE)]
    PAIRS[r.pair] = {"inv": np.linalg.inv(m), "off": np.array([t["c"], t["f"]]), "event": re.sub(r"_\d{8}$", "", r.pair),
                     "bbox": (min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners), max(c[1] for c in corners)),
                     "quadkeys": tiles.loc[r.pair, "quadkeys"].split(), "mask": np.zeros((SIZE, SIZE), np.uint8), "n": 0}
print(f"{len(PAIRS)} pairs with transforms ({time.time() - t0:.0f} s)")

# Footprints: stream each file once; draw every polygon that falls inside a candidate pair's tile
files = pd.read_csv(OUT / "microsoft_downloaded.csv", dtype={"quadkey": str})
for f in files.itertuples():
    cand = [p for p, v in PAIRS.items() if f.quadkey in v["quadkeys"]]
    if not cand:
        continue
    boxes = np.array([PAIRS[p]["bbox"] for p in cand])
    with gzip.open(FOOT / f.file, "rt", encoding="utf-8") as fh:
        for line in fh:
            ring = np.array(json.loads(line)["geometry"]["coordinates"][0], dtype=np.float64)
            lo, hi = ring.min(0), ring.max(0)
            hit = np.flatnonzero((lo[0] <= boxes[:, 2]) & (hi[0] >= boxes[:, 0]) & (lo[1] <= boxes[:, 3]) & (hi[1] >= boxes[:, 1]))
            for k in hit:
                p = PAIRS[cand[k]]
                px = (ring - p["off"]) @ p["inv"].T          # lng, lat -> x, y
                cv2.fillPoly(p["mask"], [np.round(px).astype(np.int32)], 1)
                p["n"] += 1
    print(f"  {f.file}: {len(cand)} candidate pairs ({time.time() - t0:.0f} s)", flush=True)

# The truth and SAM 3's outlines on the same pairs
zf = zipfile.ZipFile(CHAMP / "E7-inputs" / "e7-inputs.zip")
masks = zipfile.ZipFile(io.BytesIO(zf.read("test_masks_4class.zip")))
inst = pd.read_csv(CHAMP / "E7-results" / "step2" / "instances_test.csv")
inst = inst[inst["found_by"] == "sam3"] if "found_by" in inst.columns else inst
inst = inst.assign(tp=inst[["gt_intact_px", "gt_damaged_px", "gt_destroyed_px"]].sum(1)).groupby("image")[["tp", "area_px"]].sum()
rows = []
for pair, p in PAIRS.items():
    name = f"{pair}_post_disaster.png"
    gt = cv2.imdecode(np.frombuffer(masks.read(name), np.uint8), cv2.IMREAD_GRAYSCALE)
    if gt.shape != (SIZE, SIZE):
        gt = cv2.resize(gt, (SIZE, SIZE), interpolation=cv2.INTER_NEAREST)
    true = gt > 0
    fp = p["mask"].astype(bool)
    sam = inst.loc[name] if name in inst.index else pd.Series({"tp": 0, "area_px": 0})
    rows.append({"pair": pair, "event": p["event"], "footprints": p["n"], "true_px": int(true.sum()),
                 "fp_tp": int((fp & true).sum()), "fp_pred": int(fp.sum()), "sam_tp": int(sam["tp"]), "sam_pred": int(sam["area_px"])})
PER = pd.DataFrame(rows)
PER.to_csv(OUT / "d8a_per_pair.csv", index=False)


def iou(tp, pred, true):
    return tp / max(pred + true - tp, 1)


def score(g):
    return pd.Series({"pairs": len(g), "true_px": g.true_px.sum(), "footprints": g.footprints.sum(),
                      "footprint_iou": iou(g.fp_tp.sum(), g.fp_pred.sum(), g.true_px.sum()),
                      "sam3_iou": iou(g.sam_tp.sum(), g.sam_pred.sum(), g.true_px.sum()),
                      "footprint_recall": g.fp_tp.sum() / max(g.true_px.sum(), 1), "footprint_precision": g.fp_tp.sum() / max(g.fp_pred.sum(), 1)})


EV = PER.groupby("event").apply(score, include_groups=False)
ALL = score(PER)
EV.round(4).to_csv(OUT / "d8a_by_event.csv")
verdict = ("PASSES: footprints beat SAM 3" if ALL.footprint_iou > ALL.sam3_iou else
           "PASSES: footprints within 0.05 of SAM 3, with no before-photo" if ALL.footprint_iou >= ALL.sam3_iou - 0.05 else
           "FAILS: footprints more than 0.05 below SAM 3")
summary = {"pairs": int(ALL.pairs), "footprint_building_iou": round(float(ALL.footprint_iou), 4),
           "sam3_building_iou_same_pairs": round(float(ALL.sam3_iou), 4), "footprint_recall": round(float(ALL.footprint_recall), 4),
           "footprint_precision": round(float(ALL.footprint_precision), 4), "verdict": verdict, "minutes": round((time.time() - t0) / 60, 1)}
(OUT / "d8a_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(EV.round(4).to_string())
print(json.dumps(summary, indent=1))
