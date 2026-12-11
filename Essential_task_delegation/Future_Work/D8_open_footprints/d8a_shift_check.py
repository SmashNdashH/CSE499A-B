"""D8 (a), a diagnostic after the rule's verdict (information only, decides nothing): are the footprints shifted
against the photos? For every pair, the footprint mask is moved by -6 to +6 px in x and y; the shift that maximises
building IoU over each event's pairs is reported with its IoU. A large gain at one consistent shift means registration,
not missing buildings. Re-draws the footprints as d8a_finding.py does. Writes results/d8a_shift_check.csv.
Run: python d8a_shift_check.py
"""
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
g = runpy.run_path(str(HERE / "d8a_finding.py"))          # re-runs (a) and keeps its masks in memory
PAIRS, masks, SIZE = g["PAIRS"], g["masks"], g["SIZE"]
import cv2  # noqa: E402

R = 6
truth = {}
for pair in PAIRS:
    gt = cv2.imdecode(np.frombuffer(masks.read(f"{pair}_post_disaster.png"), np.uint8), cv2.IMREAD_GRAYSCALE)
    truth[pair] = cv2.resize(gt, (SIZE, SIZE), interpolation=cv2.INTER_NEAREST) > 0 if gt.shape != (SIZE, SIZE) else gt > 0
rows = []
for event in sorted({p["event"] for p in PAIRS.values()}):
    names = [k for k, v in PAIRS.items() if v["event"] == event]
    tp = np.zeros((2 * R + 1, 2 * R + 1))
    pred = sum(int(PAIRS[n]["mask"].sum()) for n in names)
    true = sum(int(truth[n].sum()) for n in names)
    for n in names:
        fp = PAIRS[n]["mask"].astype(bool)
        for i, dy in enumerate(range(-R, R + 1)):
            for j, dx in enumerate(range(-R, R + 1)):
                tp[i, j] += (np.roll(fp, (dy, dx), (0, 1)) & truth[n]).sum()
    iou = tp / np.maximum(pred + true - tp, 1)
    i, j = np.unravel_index(iou.argmax(), iou.shape)
    rows.append({"event": event, "pairs": len(names), "iou_no_shift": round(float(iou[R, R]), 4),
                 "best_shift_dx_px": j - R, "best_shift_dy_px": i - R, "iou_best_shift": round(float(iou[i, j]), 4)})
OUT = pd.DataFrame(rows)
OUT.to_csv(HERE / "results" / "d8a_shift_check.csv", index=False)
print(OUT.to_string(index=False))
