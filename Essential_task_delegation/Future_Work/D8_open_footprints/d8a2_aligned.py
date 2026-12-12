"""D8 (a2): (a) again, with each pair's footprints shifted onto the photo before scoring; the shift is never chosen
from the truth. Rule and expectation in README (a2), written before the run.

Primary: the whole-pixel shift (-10..+10 px in x and y) with the highest IoU between the footprints and SAM 3's outlines
on the before-photo (E7 step 2, sam3_pre_grid2.zip). Information: the shift that puts the most footprint edge pixels
on the after-photo's Canny edges (no before-photo, no model). Shifts are searched by FFT cross-correlation (zero
padded, so nothing wraps around) and applied without wrapping. Re-draws the footprints with d8a_finding.py.
Writes results/d8a2_per_pair.csv, results/d8a2_by_event.csv, results/d8a2_summary.json. Run: python d8a2_aligned.py
"""
import io
import json
import runpy
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
g = runpy.run_path(str(HERE / "d8a_finding.py"))          # re-runs (a) and keeps its masks in memory
PAIRS, masks, SIZE, a4, OUT, PER_A = g["PAIRS"], g["masks"], g["SIZE"], g["a4"], g["OUT"], g["PER"]
CHAMP = g["CHAMP"]
R = int(sys.argv[1]) if len(sys.argv) > 1 else 10           # (a3): python d8a2_aligned.py 20
TAG = "" if R == 10 else f"_r{R}"
sam_zip = zipfile.ZipFile(CHAMP / "E7-results" / "step2" / "sam3_pre_grid2.zip")
label_of = pd.read_csv(HERE.parent / "A4_coordinates_metres" / "results" / "test_xbd_tier1_matches.csv").set_index("pair")["label_file"]


def best_shift(moving: np.ndarray, target: np.ndarray) -> tuple[int, int, float]:
    """Shift (dy, dx) within +-R maximising sum(shift(moving) * target), by zero-padded FFT cross-correlation."""
    n = 2 * SIZE
    corr = np.fft.irfft2(np.fft.rfft2(target, (n, n)) * np.conj(np.fft.rfft2(moving, (n, n))), (n, n))
    win = np.array([[corr[dy % n, dx % n] for dx in range(-R, R + 1)] for dy in range(-R, R + 1)])
    i, j = np.unravel_index(win.argmax(), win.shape)
    return i - R, j - R, float(win[i, j])


def shift(m: np.ndarray, dy: int, dx: int) -> np.ndarray:
    out = np.zeros_like(m)
    ys, yd = (slice(0, SIZE - dy), slice(dy, SIZE)) if dy >= 0 else (slice(-dy, SIZE), slice(0, SIZE + dy))
    xs, xd = (slice(0, SIZE - dx), slice(dx, SIZE)) if dx >= 0 else (slice(-dx, SIZE), slice(0, SIZE + dx))
    out[yd, xd] = m[ys, xs]
    return out


def check_shift() -> None:
    """Self-check: a mask moved by a known shift is found again by best_shift, and shift() moves it back exactly."""
    a = np.zeros((SIZE, SIZE), np.float64)
    a[300:340, 500:560] = 1
    a[700:720, 100:180] = 1
    b = shift(a, 4, -7)
    assert best_shift(a, b)[:2] == (4, -7), best_shift(a, b)
    assert (shift(b, -4, 7)[20:-20, 20:-20] == a[20:-20, 20:-20]).all()


check_shift()
rows = []
for pair, p in PAIRS.items():
    name = f"{pair}_post_disaster.png"
    gt = cv2.imdecode(np.frombuffer(masks.read(name), np.uint8), cv2.IMREAD_GRAYSCALE)
    true = (cv2.resize(gt, (SIZE, SIZE), interpolation=cv2.INTER_NEAREST) if gt.shape != (SIZE, SIZE) else gt) > 0
    sam = np.array(cv2.imdecode(np.frombuffer(sam_zip.read(name), np.uint8), cv2.IMREAD_UNCHANGED)) > 0
    after = cv2.imread(str(a4.XBD_IMAGES_DIR / label_of[pair].replace(".json", ".png")), cv2.IMREAD_GRAYSCALE)
    edges = cv2.Canny(cv2.GaussianBlur(after, (5, 5), 0), 50, 150) > 0
    fp = p["mask"].astype(bool)
    rim = fp & ~cv2.erode(fp.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)   # the footprints' edge pixels
    row = {"pair": pair, "event": p["event"], "true_px": int(true.sum()), "fp_pred": int(fp.sum())}
    if fp.any():
        dy, dx, tp_sam = best_shift(fp.astype(np.float64), sam.astype(np.float64))
        ey, ex, _ = best_shift(rim.astype(np.float64), edges.astype(np.float64))
    else:
        dy = dx = ey = ex = 0
    for tag, (sy, sx) in (("sam3", (dy, dx)), ("edges", (ey, ex))):
        moved = shift(fp, sy, sx)
        row.update({f"{tag}_dy": sy, f"{tag}_dx": sx, f"{tag}_tp": int((moved & true).sum()), f"{tag}_pred": int(moved.sum())})
    rows.append(row)
PER = pd.DataFrame(rows).merge(PER_A[["pair", "fp_tp", "sam_tp", "sam_pred"]], on="pair")
PER.to_csv(OUT / f"d8a2_per_pair{TAG}.csv", index=False)


def iou(tp, pred, true):
    return tp / max(pred + true - tp, 1)


def score(d):
    t = d.true_px.sum()
    return pd.Series({"pairs": len(d), "unaligned_iou": iou(d.fp_tp.sum(), d.fp_pred.sum(), t),
                      "aligned_sam3_iou": iou(d.sam3_tp.sum(), d.sam3_pred.sum(), t),
                      "aligned_edges_iou": iou(d.edges_tp.sum(), d.edges_pred.sum(), t),
                      "sam3_iou": iou(d.sam_tp.sum(), d.sam_pred.sum(), t),
                      "median_shift_sam3": f"{d.sam3_dx.median():+.0f},{d.sam3_dy.median():+.0f}",
                      "median_shift_edges": f"{d.edges_dx.median():+.0f},{d.edges_dy.median():+.0f}"})


EV = PER.groupby("event").apply(score, include_groups=False)
ALL = score(PER)
EV.to_csv(OUT / f"d8a2_by_event{TAG}.csv", float_format="%.4f")
bar = ALL.sam3_iou - 0.05
verdict = ("PASSES: aligned footprints beat SAM 3" if ALL.aligned_sam3_iou > ALL.sam3_iou else
           "PASSES: aligned footprints within 0.05 of SAM 3" if ALL.aligned_sam3_iou >= bar else
           "FAILS: aligned footprints more than 0.05 below SAM 3")
summary = {"pairs": int(ALL.pairs), "unaligned_building_iou": round(float(ALL.unaligned_iou), 4),
           "aligned_to_sam3_building_iou": round(float(ALL.aligned_sam3_iou), 4),
           "aligned_to_after_edges_building_iou": round(float(ALL.aligned_edges_iou), 4),
           "sam3_building_iou_same_pairs": round(float(ALL.sam3_iou), 4), "bar": round(float(bar), 4),
           "shift_at_search_edge_sam3": int(((PER.sam3_dx.abs() == R) | (PER.sam3_dy.abs() == R)).sum()),
           "shift_at_search_edge_edges": int(((PER.edges_dx.abs() == R) | (PER.edges_dy.abs() == R)).sum()),
           "verdict": verdict}
(OUT / f"d8a2_summary{TAG}.json").write_text(json.dumps({"search_radius_px": R, **summary}, indent=1), encoding="utf-8")
print(EV.round(4).to_string())
print(json.dumps(summary, indent=1))
