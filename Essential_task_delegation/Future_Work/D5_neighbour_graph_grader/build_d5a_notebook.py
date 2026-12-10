"""Builds d5a-export-graph-inputs.ipynb (future-work D5, stage a) from R16c step 9's grader notebook (read, never changed).

D5a trains nothing. It loads step 9's three graders (E9) from Hugging Face and writes, for every SAM 3 outline of the
580 held-out training images and the validation images, the graders' log-probabilities, the outline's position and
size, and its true pixels per class; for the test pairs, position and size only (their grades are in step 9's file).
Run: python build_d5a_notebook.py [--full]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP9 = HERE.parents[1] / "Champion_Task" / "r16c-step9-grader-sees-more.ipynb"
FULL = "--full" in sys.argv
cells = json.loads(STEP9.read_text(encoding="utf-8"))["cells"]


def code_of(i, starts):
    s = "".join(cells[i]["source"])
    assert s.startswith(starts), f"step 9 cell {i} changed: {s[:80]!r}"
    return s


MANIFEST = code_of(4, "# ── Cell 3: Load manifest and build the 4-class masks")
SPLIT = code_of(5, "# ── Cell 4: Validation split")
CROPS = code_of(7, "# ── Cell 5: Crop helpers")
GRADER = code_of(10, "# ── Cell 7: The grading")
GRADER = GRADER[:GRADER.index("# Self-check: the search finds a bias")]   # the classes and helpers only, no training

MD = r"""# Future work D5a · The graph network's inputs: E9's grades and every outline's position (GPU T4, no training)

**What:** D5 corrects each building's grade with a small graph network over its neighbours. Its training data must be graded by graders that never trained on those images: the **580 held-out training images** of R16c step 9 (step 9 used them only to pick each grader's epoch and label biases). This notebook loads step 9's three graders (E9) from Hugging Face, grades every SAM 3 outline of those images, and writes each outline's position, size and true pixels per class. It does the same for the validation images (their grades must match step 9's file: a reproduction check) and writes the test outlines' positions and sizes (their grades are already in `instances_test_step9.csv`).

**Outputs:** `d5a_holdout.csv` and `d5a_val.csv` (image, outline id, area, centroid x and y, box, the three graders' log-probabilities, true pixels of background, intact, damaged and destroyed), `d5a_test_geometry.csv` (image, id, area, centroid, box), `config.json`. Nothing is scored here.

**Check fixed before the run:** on 2,000 validation outlines, the log-probabilities equal step 9's `instances_val_step9.csv` within 0.01 (the same graders on the same crops). About 1 to 1.5 h on a T4. `SMOKE_TEST = True` first.

**Inputs:** as step 9 (the DisasterM3 mirror, E3's and step 4's SAM 3 outputs, the test photos, the private `r16c-step9-test-outlines` and `l2-hf-write-token`). Internet on (the graders come from Hugging Face).
"""

ENV_CONFIG = r"""# ── Cell 1: Configuration and inputs (step 9's settings; nothing installed) ──
import glob
import json
import os
import random
import re
import time
import zipfile as _zipfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import torch
from huggingface_hub import hf_hub_download
from torch.utils.data import Dataset   # step 9's grader cell defines a Dataset subclass

DATA_ROOT = Path("/kaggle/input/datasets/abrarmohammedtanzim/disasterm3-mirror/DisasterM3_Instruct")
MANIFEST_PATH = DATA_ROOT / "train_release.json"
NUM_CLASSES = 4
CLASS_NAMES = ["Background", "Intact", "Damaged", "Destroyed"]
GRADES = CLASS_NAMES[1:]
SMOKE_TEST = __SMOKE__              # True = 4 held-out images, 8 validation images, 8 test pairs
TRAIN_OUTLINES = "sam3"
LABELS = GRADES + ["None"]
OUT_DIR = Path("/kaggle/working/d5a")
CROP, MARGIN, MIN_AREA = 160, 96, 20          # step 9's crops
MAX_PER_IMAGE = {"Intact": 12, "None": 4}
SEEDS = (42, 43, 44)
HOLD_OUT = 0.1
BIAS_GRID = np.round(np.arange(-4, 4.001, 0.25), 2)
NUM_WORKERS = 4
EPOCHS, BATCH, LR, WEIGHT_DECAY = 10, 128, 3e-4, 1e-4   # unused here (no training); kept so step 9's helpers import unchanged

for _f in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):
    os.environ["HF_TOKEN"] = Path(_f).read_text(encoding="utf-8").strip()


def hf_token():
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret("HF_TOKEN")
    except Exception:
        return os.environ.get("HF_TOKEN")


def find_dir(name, why):
    hits = sorted(glob.glob(f"/kaggle/input/**/{name}", recursive=True))
    if not hits:
        raise FileNotFoundError(f"No '{name}' folder under /kaggle/input: {why}")
    return Path(hits[0])


def found_file(name, why):
    hits = sorted(glob.glob(f"/kaggle/input/**/{name}", recursive=True))
    if not hits:
        raise FileNotFoundError(f"No {name} under /kaggle/input: {why}")
    return Path(hits[0])


SAM3_DIR = find_dir("pre_grid2", "add E3's output (e3-sam3-building-finding)")
SAM3_TRAIN_DIR = find_dir("pre_grid2_train", "add step 4's output (r16c-step4-sam3-training-images)")
TEST_PAIRS_CSV = found_file("test_pairs.csv", "attach the private dataset r16c-step9-test-outlines")
_zips = sorted(glob.glob("/kaggle/input/**/sam3_pre_grid2.zip", recursive=True))
if _zips:
    _ZF = _zipfile.ZipFile(_zips[0])
    TEST_MAPS = {n: n for n in _ZF.namelist() if n.endswith(".png")}
else:
    _ZF = None
    TEST_MAPS = {Path(p).name: p for p in glob.glob("/kaggle/input/**/r16c-step9-test-outlines/**/*.png", recursive=True)}
assert len(TEST_MAPS) >= 2000, f"{len(TEST_MAPS)} test outline maps: attach r16c-step9-test-outlines"


def read_test_map(name):
    raw = _ZF.read(TEST_MAPS[name]) if _ZF else Path(TEST_MAPS[name]).read_bytes()
    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_UNCHANGED)


OUT_DIR.mkdir(parents=True, exist_ok=True)
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
assert DEVICE.type == "cuda", "pick GPU T4"
print(f"✓ D5a{'  [SMOKE TEST]' if SMOKE_TEST else ''}: SAM 3 maps validation {len(list(SAM3_DIR.glob('*.png')))}, "
      f"training {len(list(SAM3_TRAIN_DIR.glob('*.png'))):,}; test maps {len(TEST_MAPS):,}")
"""

LOAD = r"""# ── Cell 5: E9's three graders from Hugging Face (step 9's weights), and the geometry of an outline map ──
from scipy import ndimage
from tqdm.auto import tqdm

graders = {}
for seed in SEEDS:
    path = hf_hub_download("AbrarAlam/disasterm3-qwen25vl3b-l2", f"r16c-step9/grader_seed{seed}.pth", token=hf_token())
    g = SiameseGrader().to(DEVICE)
    g.load_state_dict(torch.load(path, map_location=DEVICE))
    g.eval()
    graders[seed] = g
print(f"✓ Loaded E9's graders {list(graders)}")


def geometry(sam, present):
    # Centroid (x, y), box (x0, y0, x1, y1) and area of each outline id in `present`
    slices = ndimage.find_objects(sam)
    com = ndimage.center_of_mass(np.ones_like(sam, np.uint8), sam, present)
    area = np.bincount(sam.ravel(), minlength=int(sam.max()) + 1)[present]
    rows = []
    for k, lid in enumerate(present):
        sl = slices[lid - 1]
        rows.append({"id": int(lid), "area_px": int(area[k]), "cx": round(float(com[k][1]), 2), "cy": round(float(com[k][0]), 2),
                     "x0": sl[1].start, "y0": sl[0].start, "x1": sl[1].stop, "y1": sl[0].stop})
    return pd.DataFrame(rows)


def graded(name, pre, post, sam, gt=None):
    present = np.unique(sam)
    present = present[present > 0]
    if not len(present):
        return None
    f = geometry(sam, present)
    f.insert(0, "image", name)
    crops = building_crops(pre, post, sam, present)
    for seed, g in graders.items():
        lp = log_probs(g, crops)
        for j, l in enumerate(LABELS):
            f[f"logp_{l.lower()}_s{seed}"] = np.round(lp[:, j], 6)
    if gt is not None:
        size = int(sam.max()) + 1
        px = np.bincount(sam.ravel().astype(np.int64) * 4 + gt.ravel(), minlength=size * 4).reshape(size, 4)[present]
        for c, cname in enumerate(CLASS_NAMES):
            f[f"true_px_{cname.lower()}"] = px[:, c]
    return f


# Self-check: the centroid and box of a square outline
_s = np.zeros((50, 60), np.int32)
_s[10:20, 30:40] = 1
_g = geometry(_s, np.array([1]))
assert _g.iloc[0][["cx", "cy", "x0", "y0", "x1", "y1", "area_px"]].tolist() == [34.5, 14.5, 30, 10, 40, 20, 100]
print("✓ Geometry self-check passed")
"""

RUN = r"""# ── Cell 6: The held-out training images and the validation images (grades, geometry, truth); the test pairs (geometry) ──
t0 = time.time()
rows = []
for pair in tqdm(hold_pairs, desc="Held-out training images"):
    data = read_triplet(pair)
    if data is None:
        continue
    post, pre, gt = data
    f = graded(Path(pair["image_path"]).name, pre, post, read_sam(sam_train_path(pair), gt.shape), gt)
    if f is not None:
        rows.append(f)
HOLD = pd.concat(rows, ignore_index=True)
HOLD.to_csv(OUT_DIR / "d5a_holdout.csv", index=False)
print(f"✓ Held out: {len(HOLD):,} outlines on {HOLD['image'].nunique()} images ({(time.time() - t0) / 60:.1f} min)")

t0, rows = time.time(), []
for pair in tqdm(val_pairs, desc="Validation images"):
    data = read_triplet(pair)
    stem = Path(pair["image_path"]).stem
    if data is None or not (SAM3_DIR / f"{stem}.png").exists():
        continue
    post, pre, gt = data
    f = graded(Path(pair["image_path"]).name, pre, post, read_sam(SAM3_DIR / f"{stem}.png", gt.shape), gt)
    if f is not None:
        rows.append(f)
VAL = pd.concat(rows, ignore_index=True)
VAL.to_csv(OUT_DIR / "d5a_val.csv", index=False)
print(f"✓ Validation: {len(VAL):,} outlines on {VAL['image'].nunique()} images ({(time.time() - t0) / 60:.1f} min)")

tp = pd.read_csv(TEST_PAIRS_CSV)
tp = tp[tp["clean"].astype(str) == "True"]
if SMOKE_TEST:
    tp = tp.head(8)
t0, rows = time.time(), []
for r in tqdm(list(tp.itertuples()), desc="Test outline maps"):
    if r.after_image not in TEST_MAPS:
        continue
    sam = read_test_map(r.after_image).astype(np.int32)
    present = np.unique(sam)
    present = present[present > 0]
    if len(present):
        g = geometry(sam, present)
        g.insert(0, "image", r.after_image)
        g["map_h"], g["map_w"] = sam.shape
        rows.append(g)
TEST = pd.concat(rows, ignore_index=True)
TEST.to_csv(OUT_DIR / "d5a_test_geometry.csv", index=False)
print(f"✓ Test geometry: {len(TEST):,} outlines on {TEST['image'].nunique():,} pairs ({(time.time() - t0) / 60:.1f} min). "
      "The saved maps may be smaller than the photo; map_h and map_w record their size for the PC to rescale.")
"""

CHECK = r"""# ── Cell 7: The reproduction check against step 9's validation grades, and the config ──
ref = None
for _p in glob.glob("/kaggle/input/**/instances_val_step9.csv", recursive=True):
    ref = pd.read_csv(_p)
    break
if ref is None:
    print("⚠ instances_val_step9.csv isn't attached: the check runs on the PC instead (join on image and id)")
    check = "on the PC"
else:
    m = VAL.merge(ref, on=["image", "id"], suffixes=("", "_ref")).head(2000)
    cols = [c for c in VAL.columns if c.startswith("logp_")]
    diff = float(np.abs(m[cols].to_numpy() - m[[c + "_ref" for c in cols]].to_numpy()).max()) if len(m) else float("nan")
    check = {"outlines_compared": int(len(m)), "max_abs_diff": diff, "passes": bool(len(m) and diff <= 0.01)}
    print(f"Reproduction check: {check}")
    assert SMOKE_TEST or check["passes"], "the graders don't reproduce step 9's grades"
config = {"task": "Future work D5a: graph-network inputs", "smoke_test": SMOKE_TEST, "graders": "E9 (R16c step 9), seeds 42, 43, 44",
          "held_out_images": len(hold_pairs), "val_images": len(val_pairs), "rows": {"held_out": len(HOLD), "val": len(VAL), "test": len(TEST)},
          "reproduction_check": check}
(OUT_DIR / "config.json").write_text(json.dumps(config, indent=1, default=str), encoding="utf-8")
print(f"✓ Wrote {OUT_DIR}")
"""


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


SPLIT_SMOKE = SPLIT.replace("hold_pairs, val_pairs = hold_pairs[:4], val_pairs[:8]", "hold_pairs, val_pairs = hold_pairs[:4], val_pairs[:8]")
nb = {"cells": [cell("markdown", MD), cell("code", ENV_CONFIG.replace("__SMOKE__", "False" if FULL else "True")),
                cell("code", MANIFEST), cell("code", SPLIT_SMOKE), cell("code", CROPS),
                cell("code", GRADER), cell("code", LOAD), cell("code", RUN), cell("code", CHECK)],
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
out = HERE / "d5a-export-graph-inputs.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"wrote {out} (SMOKE_TEST = {not FULL})")
