"""Builds b2-floodnet-harvey-zero-shot.ipynb (future-work B2) from Plan 4's A1 notebook (read, never changed).

B2 scores B1's three drone models (fine-tuned on RescueNet, Hurricane Michael) and R9, zero-shot, on FloodNet's test split
(drone photos of Hurricane Harvey): a new storm for the drone models. A1's setup and U-Net cells are copied verbatim;
the data loader, the class mapping, the model list and the results are new. CPU only; numbers only are saved.
Run: python build_b2_notebook.py [--full]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
A1 = HERE.parents[1] / "Tamanna_task_2" / "Plan_4" / "taska-a1-r9-rescuenet.ipynb"
FULL = "--full" in sys.argv
cells = json.loads(A1.read_text(encoding="utf-8"))["cells"]


def code_of(i, starts):
    s = "".join(cells[i]["source"])
    assert s.startswith(starts), f"A1 cell {i} changed: {s[:80]!r}"
    return s


ENV = code_of(1, "# ── Cell 1: Environment Setup")
UNET = code_of(6, "# ── Cell 5: The U-Nets (the D4 prediction code)")

MD = r"""# Future work B2 · B1's drone models on a new storm: FloodNet (Hurricane Harvey), zero-shot (CPU)

**What:** B1's three drone models (R9 fine-tuned on RescueNet's drone photos of Hurricane Michael, seeds 42, 7 and 123, epoch 40) and R9 itself (satellite only), scored once and unchanged on **FloodNet's test split**, drone photos taken after **Hurricane Harvey** (Houston, 2017) with the same kind of drone (DJI Mavic Pro). It is a new storm for the drone models; R9's satellite training (xBD) included Harvey, so for R9 it is a new camera, not a new storm.

**Data:** FloodNet (Rahnemoonfar et al., IEEE Access 9:89644, 2021), released under the Community Data License Agreement, permissive 1.0 (checked 11 Dec on https://github.com/BinaLab/FloodNet-Supervised_v1.0). The 13,057,835,433-byte zip is downloaded inside this notebook from the dataset's own Dropbox link and deleted after the test split is read; its size and MD5 are recorded. Numbers only are saved.

**Labels, fixed before the run:** FloodNet's classes are background, building flooded, building non-flooded, road flooded, road non-flooded, water, tree, vehicle, pool, grass. They grade flooding, not structural damage, and have no "destroyed". So:
- **building** = building flooded + building non-flooded (our intact, damaged and destroyed merged): **building IoU decides**;
- **a stand-in, deciding nothing:** non-flooded building -> our "intact" row, flooded building -> our "damaged" row, so the confusion shows how often each model calls a flooded building damaged; destroyed has no true pixels.
- The masks' class numbers (0 to 9 or 1 to 10) are read from the masks before scoring and recorded.

**Scale, fixed before the run:** A1's rule unchanged. Each photo's ground sample distance from its own header (DJI flight height and EXIF full-frame focal length), resized to 0.5 m per pixel (rule) and 1.25 m (information).

**The rule, fixed before the run:** at 0.5 m with 8-view TTA, **building IoU >= 0.47** (A1's building bar), per B1 seed and for the three-seed mean. R9 is a reference and decides nothing.

**Expectation, fixed before the run:** building IoU 0.35 to 0.55 for the B1 seeds (a new storm and a new city, but the same drone and scale they learned); R9 below them (A1 on RescueNet: 0.318). The flooded-as-damaged stand-in: more "damaged" calls on flooded than on non-flooded buildings, weakly.

**Run:** `SMOKE_TEST = True` first (8 photos, prints the zip's layout and the masks' values), then `False`. CPU, internet on; about 30 to 60 minutes with the download.
"""

CONFIG = r"""# ── Cell 2: Configuration and inputs: FloodNet's download, B1's three models and R9 ──
import glob
import hashlib
import io
import json
import os
import re
import shutil
import time
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import requests
import torch
from PIL import Image
from tqdm.auto import tqdm

NUM_CLASSES = 4                     # 0=Background, 1=Intact, 2=Damaged, 3=Destroyed
CLASS_NAMES = ["Background", "Intact", "Damaged", "Destroyed"]
SMOKE_TEST = __SMOKE__              # True = 8 test photos; prints the zip's layout and the masks' values
SMOKE_PHOTOS = 8
INPUT_ROOT = "/kaggle/input"
OUT_DIR = Path("/kaggle/working/B2-FloodNet-Harvey")
OUT_DIR.mkdir(parents=True, exist_ok=True)
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

FLOODNET_URL = ("https://www.dropbox.com/scl/fo/k33qdif15ns2qv2jdxvhx/ANGaa8iPRhvlrvcKXjnmNRc"
                "?rlkey=ao2493wzl1cltonowjdbrnp7f&dl=1")
ZIP_BYTES_11DEC = 13_057_835_433    # Content-Length seen on 11 Dec (information: Dropbox builds folder zips itself)
ZIP_DIR = max(("/tmp", "/kaggle/working"), key=lambda d: shutil.disk_usage(d).free)
ZIP_PATH = Path(ZIP_DIR) / "FloodNet.zip"
SCALES = (0.5, 1.25)
RULE_SCALE = 0.5
FULL_FRAME_DIAGONAL_MM = 43.27      # A1's GSD formula
GSD_LIMITS = (0.005, 0.10)          # 0.5 to 10 cm per pixel (FloodNet's flights may differ from RescueNet's)
RULE = {"building_iou": 0.47}
EXPECTATION = {"building_iou_b1": [0.35, 0.55]}
CHECKS = {}


def check(name, ok, detail=""):
    CHECKS[name] = {"passed": bool(ok), "detail": detail}
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}{': ' + detail if detail else ''}")
    if not ok:
        (OUT_DIR / "checks.json").write_text(json.dumps(CHECKS, indent=1), encoding="utf-8")
        raise RuntimeError(f"Check failed: {name}. Nothing more runs; tell Abrar before changing anything.")


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def find_one(pattern, attach):
    hits = sorted(glob.glob(f"{INPUT_ROOT}/**/{pattern}", recursive=True))
    if len(hits) != 1:
        raise FileNotFoundError(f"{len(hits)} files match {pattern} under {INPUT_ROOT}: {hits}. Attach {attach}.")
    return hits[0]


SEEDS = [42, 7, 123]
CKPTS = {}
for s in SEEDS:
    ch = json.load(open(find_one(f"B1-finetune-s{s}/choice.json", f"the output of B1 seed {s}"), encoding="utf-8"))
    CKPTS[f"B1_s{s}"] = find_one(f"B1-finetune-s{s}/b1_s{s}_epoch40.pth", f"the output of B1 seed {s}")
    check(f"b1_s{s}_fixed_epoch", ch["chosen_epoch"] == 40 and not ch["smoke_test"]
          and md5_of(CKPTS[f"B1_s{s}"]) == ch["checkpoint_md5"], f"B1 seed {s}: epoch 40 of its full run, MD5 matches")
CKPTS["R9"] = find_one("R9/final_model.pth", "abrarmohammedtanzim/disasterm3-r11-r9-checkpoints")
check("r9_checkpoint", os.path.getsize(CKPTS["R9"]) == 130_440_207 and md5_of(CKPTS["R9"]) == "06222115c3a7c1a819295b6b20031a69",
      "R9's size and MD5 as in B1's test")

free = shutil.disk_usage(ZIP_DIR).free
check("disk", free > 16e9, f"{free / 1e9:.0f} GB free in {ZIP_DIR} for the 13.1 GB zip")
print(f"✓ B2: models {list(CKPTS)} on {DEVICE}")
"""

DATA = r"""# ── Cell 3: FloodNet's zip: download, check, find the test split, read each photo's ground sample distance ──
t0 = time.time()
with requests.get(FLOODNET_URL, stream=True, timeout=120) as r:
    r.raise_for_status()
    ZIP_BYTES = int(r.headers.get("Content-Length", -1))
    with open(ZIP_PATH, "wb") as f:
        for chunk in r.iter_content(1 << 24):
            f.write(chunk)
size = ZIP_PATH.stat().st_size
ZIP_MD5 = md5_of(ZIP_PATH)
check("zip_complete", size == ZIP_BYTES, f"{size:,} of {ZIP_BYTES:,} bytes (11 Dec: {ZIP_BYTES_11DEC:,}), MD5 {ZIP_MD5}, "
      f"in {(time.time() - t0) / 60:.1f} min")
ZF = zipfile.ZipFile(ZIP_PATH)
NAMES = ZF.namelist()
print("  The zip's folders:", sorted({str(Path(n).parent) for n in NAMES})[:40])

is_test = lambda n: re.search(r"(?:^|/)test(?:/|-|_)", n, re.I) is not None
photos = sorted(n for n in NAMES if is_test(n) and n.lower().endswith(".jpg"))
masks = {Path(n).stem.removesuffix("_lab"): n for n in NAMES if is_test(n) and n.lower().endswith(".png")}
pairs = [(p, masks[Path(p).stem]) for p in photos if Path(p).stem in masks]
check("test_pairs", len(pairs) > 0 and len(pairs) == len(photos),
      f"{len(photos)} test photos, {len(masks)} test masks, {len(pairs)} paired by name")
if SMOKE_TEST:
    pairs = pairs[:SMOKE_PHOTOS]

XMP = {k: re.compile(rb"drone-dji:" + k.encode() + rb'(?:="|>)\s*([-+0-9.]+)') for k in ("RelativeAltitude", "GimbalPitchDegree")}


def photo_header(data):
    im = Image.open(io.BytesIO(data))
    exif = im.getexif()
    f35 = exif.get_ifd(0x8769).get(0xA405)
    head = {"width": im.size[0], "height": im.size[1], "orientation": exif.get(0x0112), "f35_mm": float(f35) if f35 else None}
    for key, pattern in XMP.items():
        m = pattern.search(data[: 1 << 21])
        head[key] = float(m.group(1)) if m else None
    return head


headers, COUNTS = [], np.zeros(256, np.int64)
for photo, mask_name in tqdm(pairs, desc="headers"):
    h = photo_header(ZF.read(photo))
    raw = np.array(Image.open(io.BytesIO(ZF.read(mask_name))))
    COUNTS += np.bincount(raw.ravel(), minlength=256)[:256]
    h["mask_width"], h["mask_height"] = raw.shape[1], raw.shape[0]
    h["photo"] = Path(photo).name
    h["gsd_m"] = (h["RelativeAltitude"] * FULL_FRAME_DIAGONAL_MM / (h["f35_mm"] * float(np.hypot(h["width"], h["height"])))
                  if h["RelativeAltitude"] and h["f35_mm"] else None)
    headers.append(h)
HDR = pd.DataFrame(headers).rename(columns={"RelativeAltitude": "altitude_m", "GimbalPitchDegree": "pitch_deg"})
HDR["gsd_m"] = HDR["gsd_m"].astype(float)
print(HDR.head().to_string())
# 11 Dec, after the first full run stopped here (flight data in 383 of 448 headers), fixed before any full score:
# the rule is scored on the photos whose own header gives their scale; the others get the measured photos' median
# scale (1.99 to 2.03 cm in the 383; every flight was at about 60 m) and appear only in the "all photos" rows.
HDR["gsd_source"] = np.where(HDR.gsd_m.notna(), "header", "median")
measured = HDR[HDR.gsd_source == "header"]
missing = HDR[HDR.gsd_source == "median"]
print(f"  no scale in {len(missing)} headers: flight height missing in {int(missing.altitude_m.isna().sum())}, "
      f"focal length missing in {int(missing.f35_mm.isna().sum())}")
check("flight_data", len(measured) >= 0.8 * len(HDR),
      f"flight height and focal length in {len(measured)} of {len(HDR)} headers (at least 80% needed)")
check("gsd_range", measured.gsd_m.between(*GSD_LIMITS).all(),
      f"GSD {measured.gsd_m.min() * 100:.2f} to {measured.gsd_m.max() * 100:.2f} cm per pixel, median {measured.gsd_m.median() * 100:.2f}")
HDR["gsd_m"] = HDR.gsd_m.fillna(measured.gsd_m.median())
for h, g, src in zip(headers, HDR.gsd_m, HDR.gsd_source):
    h["gsd_m"], h["gsd_source"] = float(g), src
print(f"  header size differs from the mask's in {int(((HDR.width != HDR.mask_width) | (HDR.height != HDR.mask_height)).sum())} "
      "photos (EXIF rotation; Cell 6 checks each photo after cv2 applies it)")
# FloodNet's pages list the ten classes as "1) Background ... 10) Grass" but don't say the masks' pixel values (checked
# 11 Dec). Rule fixed 11 Dec after the smoke test (its 8 masks held 2 and 4 to 9 only), before any full score: over
# every test mask, 0 without 10 means 0-9; 10 without 0 means 1-10; anything else stops the run. Building flooded and
# building non-flooded are the 2nd and 3rd classes either way. Cell 7 saves, per value, the share each model calls building.
values = set(np.flatnonzero(COUNTS).tolist())
print("  pixels per mask value:", {v: int(COUNTS[v]) for v in sorted(values)})
check("mask_values", values <= set(range(11)) and len(values & {0, 10}) == 1,
      f"mask values seen: {sorted(values)}: exactly one of 0 and 10 must appear")
OFFSET = 1 if 10 in values else 0
FLOODED, NOT_FLOODED = 1 + OFFSET, 2 + OFFSET
print(f"  building flooded = {FLOODED}, building non-flooded = {NOT_FLOODED}; at {RULE_SCALE} m a photo is about "
      f"{round((HDR.width * HDR.gsd_m).median() / RULE_SCALE)} x {round((HDR.height * HDR.gsd_m).median() / RULE_SCALE)} px")
"""

SCORE = r"""# ── Cell 6: each model on each photo at each scale; one 4x4 count per photo, scale and mode ──
LUT = np.zeros(256, np.uint8)
LUT[NOT_FLOODED], LUT[FLOODED] = 1, 2      # non-flooded building -> intact row, flooded building -> damaged row


def shrink(rgb, mask, gsd, target):
    h, w = mask.shape
    size = (max(1, round(w * gsd / target)), max(1, round(h * gsd / target)))
    return (cv2.resize(rgb, size, interpolation=cv2.INTER_AREA), cv2.resize(mask, size, interpolation=cv2.INTER_NEAREST))


data = []
for (photo, mask_name), hdr in tqdm(list(zip(pairs, headers)), desc="photos"):
    rgb = cv2.cvtColor(cv2.imdecode(np.frombuffer(ZF.read(photo), np.uint8), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    raw = np.array(Image.open(io.BytesIO(ZF.read(mask_name))))
    if raw.ndim != 2 or rgb.shape[:2] != raw.shape:      # A1's check (cv2 applies the photo's EXIF rotation)
        check("mask_matches_photo", False, f"{photo}: mask {raw.shape}, photo {rgb.shape}")
    data.append((hdr["photo"], hdr["gsd_source"], {t: shrink(rgb, raw, hdr["gsd_m"], t) for t in SCALES}))   # values mapped below
ZF.close()
ZIP_PATH.unlink()                          # the 13 GB zip is not kept
print(f"✓ {len(data)} photos read at {SCALES} m per pixel; the zip is deleted")

t0, rows, VALUE_ROWS = time.time(), [], []
for name, path in CKPTS.items():
    unet = load_unet(path, 3)
    check(f"{name}_loads", True, f"{name} loads into a 3-channel U-Net with every key matched")
    px, called = np.zeros(11, np.int64), np.zeros(11, np.int64)
    for photo, gsd_source, scaled in tqdm(data, desc=name):
        for target, (img, raw_small) in scaled.items():
            gt = LUT[raw_small]
            p_std, p_tta = predict_std_and_tta(unet, unet_input(img, None, 3))
            if target == RULE_SCALE:       # the cross-check: per FloodNet value, the pixels this model calls building
                px += np.bincount(raw_small.ravel(), minlength=11)[:11]
                called += np.bincount(raw_small[p_tta > 0], minlength=11)[:11]
            for mode, pred in (("std", p_std), ("tta", p_tta)):
                cm = confusion(gt, pred)
                rows.append({"model": name, "photo": photo, "gsd_source": gsd_source, "scored_at": f"{target}m", "mode": mode,
                             **{f"t{i}_p{j}": int(cm[i, j]) for i in range(NUM_CLASSES) for j in range(NUM_CLASSES)}})
    VALUE_ROWS += [{"model": name, "mask_value": v, "pixels": int(px[v]), "share_called_building": float(called[v] / px[v])}
                   for v in range(11) if px[v]]
MINUTES = round((time.time() - t0) / 60, 1)
print(f"✓ {len(CKPTS)} models x {len(data)} photos in {MINUTES} min")
"""

RESULTS = r"""# ── Cell 7: Results: building IoU (the rule), the flooded-as-damaged stand-in, the output files (numbers only) ──
CM_COLS = [f"t{i}_p{j}" for i in range(NUM_CLASSES) for j in range(NUM_CLASSES)]
PER = pd.DataFrame(rows)
PER.to_csv(OUT_DIR / "per_photo.csv", index=False)
score_rows = []
for photo_set, part in (("own_header_scale", PER[PER.gsd_source == "header"]), ("all_photos", PER)):   # the rule: the first
    for (model, scored_at, mode), g in part.groupby(["model", "scored_at", "mode"], sort=False):
        cm = g[CM_COLS].to_numpy().sum(0).reshape(NUM_CLASSES, NUM_CLASSES)
        m = metrics(cm)
        flooded, dry = cm[2].sum(), cm[1].sum()
        score_rows.append({"photo_set": photo_set, "model": model, "scored_at": scored_at, "mode": mode, "photos": len(g),
                           "building_iou": m["building_iou"],
                           "flooded_called_damaged_or_destroyed": float(cm[2, 2:].sum() / flooded) if flooded else None,
                           "dry_called_damaged_or_destroyed": float(cm[1, 2:].sum() / dry) if dry else None,
                           "true_px_flooded_building": int(flooded), "true_px_dry_building": int(dry)})
        if photo_set == "own_header_scale" and mode == "tta" and scored_at == f"{RULE_SCALE}m":
            pd.DataFrame(cm, index=["true background", "true building, not flooded", "true building, flooded", "true (none)"],
                         columns=[f"predicted {c}" for c in CLASS_NAMES]).to_csv(OUT_DIR / f"confusion_{model}_tta.csv")
SCORES = pd.DataFrame(score_rows)
SCORES.to_csv(OUT_DIR / "scores.csv", index=False)
VALUES = pd.DataFrame(VALUE_ROWS).pivot(index="mask_value", columns="model", values="share_called_building")
VALUES.insert(0, "pixels_at_0.5m", pd.DataFrame(VALUE_ROWS).groupby("mask_value").pixels.first())
VALUES.to_csv(OUT_DIR / "value_building_share.csv")
print(f"Cross-check, share of each mask value's pixels called building (0.5 m, TTA); values {FLOODED} and {NOT_FLOODED} "
      f"are the buildings:\n{VALUES.round(3).to_string()}\n")
rule_rows = SCORES[(SCORES.photo_set == "own_header_scale") & (SCORES.scored_at == f"{RULE_SCALE}m")
                   & (SCORES["mode"] == "tta")].set_index("model")
b1 = rule_rows.loc[[f"B1_s{s}" for s in SEEDS]]
summary = {"per_seed_building_iou": {k: round(float(v), 4) for k, v in b1.building_iou.items()},
           "three_seed_mean_building_iou": round(float(b1.building_iou.mean()), 4),
           "r9_building_iou_reference": round(float(rule_rows.loc["R9", "building_iou"]), 4),
           "per_seed_passes": {k: bool(v >= RULE["building_iou"]) for k, v in b1.building_iou.items()}}
summary["mean_passes"] = summary["three_seed_mean_building_iou"] >= RULE["building_iou"]
VERDICT = ("not decided: smoke test" if SMOKE_TEST else
           "B1 TRANSFERS to a new storm (building finding)" if all(summary["per_seed_passes"].values()) and summary["mean_passes"]
           else "B1 does NOT transfer to a new storm on every seed (building finding)")
print(SCORES.round(4).to_string(index=False))
print(json.dumps(summary, indent=1))
print(f"==> {VERDICT}")
config = {"task": "Future work B2: B1 on FloodNet (Hurricane Harvey), zero-shot", "smoke_test": SMOKE_TEST, "photos": len(data),
          "data": {"url": FLOODNET_URL, "zip_bytes": ZIP_BYTES, "zip_md5": ZIP_MD5, "licence": "CDLA-Permissive-1.0",
                   "citation": "Rahnemoonfar et al., FloodNet, IEEE Access 9:89644-89654, 2021"},
          "mask_values_seen": sorted(values), "mask_pixels_per_value": {int(v): int(COUNTS[v]) for v in sorted(values)},
          "numbering": f"{OFFSET} to {9 + OFFSET}", "flooded_id": FLOODED, "not_flooded_id": NOT_FLOODED,
          "gsd_cm_measured": {"min": round(measured.gsd_m.min() * 100, 3), "median": round(measured.gsd_m.median() * 100, 3),
                              "max": round(measured.gsd_m.max() * 100, 3)},
          "photos_by_scale_source": {"own_header (the rule)": len(measured), "median scale (information)": len(missing)},
          "scales_m_per_px": list(SCALES), "rule": RULE, "expectation": EXPECTATION, "summary": summary, "verdict": VERDICT,
          "minutes": MINUTES, "device": str(DEVICE)}
(OUT_DIR / "config.json").write_text(json.dumps(config, indent=1), encoding="utf-8")
(OUT_DIR / "checks.json").write_text(json.dumps(CHECKS, indent=1), encoding="utf-8")
print(f"\n✓ All {len(CHECKS)} checks passed. Wrote {sorted(p.name for p in OUT_DIR.iterdir())} (numbers only)")
"""


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


nb = {"cells": [cell("markdown", MD), cell("code", ENV), cell("code", CONFIG.replace("__SMOKE__", "False" if FULL else "True")),
                cell("markdown", "## 1. Data: FloodNet's test split\n"), cell("code", DATA),
                cell("markdown", "## 2. The models and the scoring code (A1's, unchanged)\n"), cell("code", UNET),
                cell("markdown", "## 3. Each model on each photo\n"), cell("code", SCORE),
                cell("markdown", "## 4. Results\n"), cell("code", RESULTS)],
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
out = HERE / "b2-floodnet-harvey-zero-shot.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"wrote {out} (SMOKE_TEST = {not FULL})")
