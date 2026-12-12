"""D8 (b) step 2: one outline per footprint, shifted onto each tile's after-photo, for the after-only grader (CPU).

For every tile in results/d8b_tiles.csv (train, clean validation, test): the label's transform (A4's function), the
Microsoft footprints inside the tile drawn as an instance map (0 = none, 1..N = one footprint each, uint16 PNG, the
tile's 1024 x 1024 grid), then moved by the whole-pixel shift within +-R px that puts the most footprint edge pixels on
the after-photo's Canny edges (d8a2's method; no before-photo, no model, no truth). R comes from (a3).
Writes results/d8b_instances/<split>/<pair>.png, results/d8b_instances.csv (footprints, shift per tile) and zips
results/d8b_instances_<split>.zip for the Kaggle dataset. Run: python d8b_instances.py <R>
"""
import gzip
import json
import sys
import time
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "A4_coordinates_metres"))
import geo_from_xbd as a4  # noqa: E402  (A4's own functions, unchanged)

R = int(sys.argv[1])
SIZE = 1024
OUT = HERE / "results" / "d8b_instances"
FOOT = ROOT / "data" / "footprints" / "microsoft"
t0 = time.time()

tiles = pd.read_csv(HERE / "results" / "d8b_tiles.csv", dtype={"quadkeys": str})
T = {}
for r in tiles.itertuples():
    fit = a4.fit_affine_from_xbd_label(ROOT / r.label)
    t = fit["affine_xy_to_lnglat"]
    m = np.array([[t["a"], t["b"]], [t["d"], t["e"]]])
    corners = [(t["a"] * x + t["b"] * y + t["c"], t["d"] * x + t["e"] * y + t["f"]) for x in (0, SIZE) for y in (0, SIZE)]
    T[(r.split, r.pair)] = {"inv": np.linalg.inv(m), "off": np.array([t["c"], t["f"]]), "label": r.label, "err": fit["max_corner_err_px"],
                            "bbox": (min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners), max(c[1] for c in corners)),
                            "quadkeys": r.quadkeys.split(), "inst": np.zeros((SIZE, SIZE), np.uint16), "n": 0}
print(f"{len(T)} tiles with transforms ({time.time() - t0:.0f} s)", flush=True)

files = pd.read_csv(HERE / "results" / "microsoft_downloaded.csv", dtype={"quadkey": str})
for f in files.itertuples():
    cand = [k for k, v in T.items() if f.quadkey in v["quadkeys"]]
    if not cand:
        continue
    boxes = np.array([T[k]["bbox"] for k in cand])
    with gzip.open(FOOT / f.file, "rt", encoding="utf-8") as fh:
        for line in fh:
            ring = np.array(json.loads(line)["geometry"]["coordinates"][0], dtype=np.float64)
            lo, hi = ring.min(0), ring.max(0)
            for i in np.flatnonzero((lo[0] <= boxes[:, 2]) & (hi[0] >= boxes[:, 0]) & (lo[1] <= boxes[:, 3]) & (hi[1] >= boxes[:, 1])):
                p = T[cand[i]]
                if p["n"] >= 65535:
                    continue
                p["n"] += 1
                cv2.fillPoly(p["inst"], [np.round((ring - p["off"]) @ p["inv"].T).astype(np.int32)], int(p["n"]))
    print(f"  {f.file}: {len(cand)} tiles ({time.time() - t0:.0f} s)", flush=True)


def best_shift(moving, target):
    n = 2 * SIZE
    corr = np.fft.irfft2(np.fft.rfft2(target, (n, n)) * np.conj(np.fft.rfft2(moving, (n, n))), (n, n))
    win = np.array([[corr[dy % n, dx % n] for dx in range(-R, R + 1)] for dy in range(-R, R + 1)])
    i, j = np.unravel_index(win.argmax(), win.shape)
    return int(i - R), int(j - R)


def shift(m, dy, dx):
    out = np.zeros_like(m)
    ys, yd = (slice(0, SIZE - dy), slice(dy, SIZE)) if dy >= 0 else (slice(-dy, SIZE), slice(0, SIZE + dy))
    xs, xd = (slice(0, SIZE - dx), slice(dx, SIZE)) if dx >= 0 else (slice(-dx, SIZE), slice(0, SIZE + dx))
    out[yd, xd] = m[ys, xs]
    return out


a = np.zeros((SIZE, SIZE), np.uint16)
a[300:340, 500:560], a[700:720, 100:180] = 1, 2
assert best_shift(a > 0, shift(a, 3, -5) > 0) == (3, -5) and (shift(shift(a, 3, -5), -3, 5)[20:-20, 20:-20] == a[20:-20, 20:-20]).all()

rows = []
for (split, pair), p in T.items():
    after = cv2.imread(str(ROOT / p["label"].replace("labels", "images").replace(".json", ".png")), cv2.IMREAD_GRAYSCALE)
    fp = p["inst"] > 0
    dy = dx = 0
    if fp.any() and after is not None:
        rim = fp & ~cv2.erode(fp.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        edges = cv2.Canny(cv2.GaussianBlur(after, (5, 5), 0), 50, 150) > 0
        dy, dx = best_shift(rim.astype(np.float64), edges.astype(np.float64))
    inst = shift(p["inst"], dy, dx)
    (OUT / split).mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT / split / f"{pair}.png"), inst)
    rows.append({"split": split, "pair": pair, "footprints": p["n"], "outlines_kept": int(len(np.unique(inst)) - 1),
                 "dy": dy, "dx": dx, "at_edge": abs(dy) == R or abs(dx) == R, "after_photo_found": after is not None,
                 "corner_err_px": round(p["err"], 4)})
S = pd.DataFrame(rows)
S.to_csv(HERE / "results" / "d8b_instances.csv", index=False)
for split in S.split.unique():
    with zipfile.ZipFile(HERE / "results" / f"d8b_instances_{split}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted((OUT / split).glob("*.png")):
            z.write(f, f.name)
print(S.groupby("split").agg(tiles=("pair", "size"), footprints=("footprints", "sum"), at_edge=("at_edge", "sum"),
                             no_photo=("after_photo_found", lambda s: int((~s).sum()))).to_string())
print(f"done in {(time.time() - t0) / 60:.1f} min")
