# Audit re-checks for the paper (9 Dec 2026). CPU only, from files already on this PC; trains and runs no model.
# Run from Essential_task_delegation/Champion_Task:
#   D:\CSE499AB_project\cse499\Scripts\python.exe E7-results\audit_recheck_9dec\recheck_9dec.py
# The helpers below are copied unchanged from r16c-step9-compare.ipynb (cells 1 and 3), which built the published
# maps, so every map here is built the same way. Part 0 must reproduce the published scores before anything else runs.
import io
import json
import re
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

OUT = Path("E7-results/audit_recheck_9dec")
LABELS = ["intact", "damaged", "destroyed", "none"]
SEEDS = (42, 43, 44)
GT_COLS = ["gt_background_px", "gt_intact_px", "gt_damaged_px", "gt_destroyed_px"]
N_RESAMPLES, RNG_SEED = 10_000, 0
XBD_NAME = re.compile(r"^(.+?)_(\d{8})_post_disaster")
OTHER_NAME = re.compile(r"^(.+?)_post")


def event_of(name):
    m = XBD_NAME.match(Path(name).stem)
    if m:
        return m.group(1)
    m = OTHER_NAME.match(Path(name).stem)
    return re.sub(r"\d+$", "", m.group(1) if m else Path(name).stem)


def source_of(name):
    return "xBD" if XBD_NAME.match(Path(name).stem) else "other"


def load_bias(paths):
    bias = {}
    for path in paths:
        for seed, chosen in json.loads(Path(path).read_text(encoding="utf-8")).items():
            bias[int(seed)] = np.array([chosen["bias"][l.capitalize() if l != "none" else "None"] for l in LABELS])
    assert sorted(bias) == list(SEEDS), bias
    return bias


BIAS = load_bias(("R16c-results/step5/calibration.json", "R16c-results/step5b/calibration.json"))   # the first graders (ResNet-18)
BIAS9 = load_bias(("R16c-results/step9/step9/calibration.json",))                                  # the final context graders (ResNet-50)

# ---------- Test data: the 2,007 clean pairs, the true masks, the U-Net's saved maps, every SAM 3 outline ----------
inputs = zipfile.ZipFile("E7-inputs/e7-inputs.zip")
pairs = pd.read_csv(io.BytesIO(inputs.read("test_pairs.csv")))
TEST_IMAGES = sorted(pairs.loc[pairs["clean"].astype(str) == "True", "after_image"])
masks = zipfile.ZipFile(io.BytesIO(inputs.read("test_masks_4class.zip")))
r11_maps = zipfile.ZipFile("E7-results/step2/r11_tta_maps.zip")
GT_TEST, R11_TEST = {}, {}
for name in TEST_IMAGES:
    pred = cv2.imdecode(np.frombuffer(r11_maps.read(name), np.uint8), cv2.IMREAD_GRAYSCALE)
    gt = cv2.imdecode(np.frombuffer(masks.read(name), np.uint8), cv2.IMREAD_GRAYSCALE)
    if gt.shape != pred.shape:
        gt = cv2.resize(gt, (pred.shape[1], pred.shape[0]), interpolation=cv2.INTER_NEAREST)
    GT_TEST[name] = np.bincount(gt.ravel(), minlength=4)[:4]
    R11_TEST[name] = np.bincount(gt.ravel().astype(np.int64) * 4 + pred.ravel(), minlength=16).reshape(4, 4)
IT = pd.read_csv("E7-results/step2/instances_test.csv")
IT = IT[IT["image"].isin(TEST_IMAGES)].reset_index(drop=True)
new = pd.read_csv("R16c-results/step9/step9/instances_test_step9.csv")
cols = {f"logp_{l}_s{s}": f"logp_{l}_n{s}" for l in LABELS for s in SEEDS}
IT = IT.merge(new[["image", "id"] + list(cols)].rename(columns=cols), on=["image", "id"], how="left", validate="one_to_one")
assert IT[list(cols.values())].notna().all().all(), "step 9's grades don't cover every outline"


def probs(df, prefix, bias, seed):
    z = df[[f"logp_{l}_{prefix}{seed}" for l in LABELS]].to_numpy(np.float64) + bias[seed]
    z -= z.max(1, keepdims=True)
    p = np.exp(z)
    return p / p.sum(1, keepdims=True)


def classes(p):
    label = p.argmax(1)
    return np.where(label < 3, label + 1, 0)


def per_image_cms(df, cls, images, gt_totals):
    out = {i: np.zeros((4, 4), np.int64) for i in images}
    gt = df[GT_COLS].to_numpy(np.int64)
    for img, idx in df.groupby("image").indices.items():
        if img in out:
            for c in range(4):
                out[img][:, c] += gt[idx][cls[idx] == c].sum(0)
    for img in images:
        out[img][:, 0] += gt_totals[img] - out[img].sum(1)
    return out


def c4(cls):
    """The hybrid map: the U-Net's map on xBD file names, these outline classes on the others."""
    ftg = per_image_cms(IT, cls, TEST_IMAGES, GT_TEST)
    return {i: (R11_TEST[i] if source_of(i) == "xBD" else ftg[i]) for i in TEST_IMAGES}


def scores(cm):
    tp = np.diag(cm).astype(np.float64)
    iou = tp / np.maximum(cm.sum(0) + cm.sum(1) - tp, 1)
    b_tp = cm[1:, 1:].sum()
    return {"miou": iou.mean(), "destroyed_iou": iou[3], "building_iou": b_tp / max(b_tp + cm[0, 1:].sum() + cm[1:, 0].sum(), 1),
            "destroyed_recall": cm[3, 3] / max(cm[3, :].sum(), 1)}


def total(cms, images):
    return sum((cms[i] for i in images), np.zeros((4, 4), np.int64))


# The maps. A "method" is a list of per-image confusion dicts; a score is the mean over its members (seeds), as published.
FTG = [per_image_cms(IT, classes(probs(IT, "s", BIAS, s)), TEST_IMAGES, GT_TEST) for s in SEEDS]
METHODS = {
    "U-Net (TTA)": [R11_TEST],
    "find-then-grade, first graders (mean of 3 seeds)": FTG,
    "first hybrid (E7 step 2c: U-Net on xBD, first graders per seed, mean of 3)": [c4(classes(probs(IT, "s", BIAS, s))) for s in SEEDS],
    "hybrid, first graders averaged (E8, 'E')": [c4(classes(np.mean([probs(IT, "s", BIAS, s) for s in SEEDS], axis=0)))],
    "final hybrid, context graders averaged (R16c step 9, 'E9')": [c4(classes(np.mean([probs(IT, "n", BIAS9, s) for s in SEEDS], axis=0)))],
}
TURKEY = [i for i in TEST_IMAGES if event_of(i).startswith("turkey_earthquake")]
SCOPES = {"all": TEST_IMAGES, "Turkey": TURKEY, "without Turkey": [i for i in TEST_IMAGES if i not in set(TURKEY)],
          "xBD photos": [i for i in TEST_IMAGES if source_of(i) == "xBD"], "sharper photos": [i for i in TEST_IMAGES if source_of(i) == "other"],
          "sharper photos without Turkey": [i for i in TEST_IMAGES if source_of(i) == "other" and i not in set(TURKEY)]}


def score_method(members, images, key):
    return float(np.mean([scores(total(m, images))[key] for m in members]))


# ---------- Part 0: reproduce the published scores (stop if any fails) ----------
pub = pd.read_csv("E7-results/step2/map_scores.csv")
P = {(r.scope, r.method): r for r in pub.itertuples()}
checks = [
    ("U-Net destroyed IoU, all", score_method(METHODS["U-Net (TTA)"], TEST_IMAGES, "destroyed_iou"), 0.3984, 0.0005),
    ("U-Net mIoU, all", score_method(METHODS["U-Net (TTA)"], TEST_IMAGES, "miou"), 0.5721, 0.0005),
    ("find-then-grade seed 42 destroyed IoU, all", scores(total(FTG[0], TEST_IMAGES))["destroyed_iou"], 0.4055, 0.0005),
    ("first hybrid destroyed IoU, all (E7 step 2c)", score_method(METHODS[list(METHODS)[2]], TEST_IMAGES, "destroyed_iou"), 0.4296, 0.0005),
    ("hybrid E destroyed IoU, all (E8)", score_method(METHODS[list(METHODS)[3]], TEST_IMAGES, "destroyed_iou"), 0.4379, 0.0005),
    ("final hybrid E9 destroyed IoU, all (step 9)", score_method(METHODS[list(METHODS)[4]], TEST_IMAGES, "destroyed_iou"), 0.4477, 0.0005),
    ("final hybrid E9 destroyed IoU, Turkey", score_method(METHODS[list(METHODS)[4]], TURKEY, "destroyed_iou"), 0.3760, 0.0005),
]
CHECKS = pd.DataFrame([{"check": c, "rebuilt": round(v, 4), "published": p, "pass": abs(v - p) <= tol} for c, v, p, tol in checks])
CHECKS.to_csv(OUT / "reproduction_check.csv", index=False)
print(CHECKS.to_string(index=False))
assert CHECKS["pass"].all(), "The rebuilt maps don't reproduce the published scores: stop."

# ---------- Part 1 (A4): the perfect-grader ceiling on SAM 3's outlines, as published and corrected ----------
gt_px = IT[GT_COLS].to_numpy(np.float64)
building_px = gt_px[:, 1:].sum(1)
CEIL = {
    "published (every outline forced to its main building class)": gt_px[:, 1:].argmax(1) + 1,
    "corrected (an outline with no true building pixel is background)": np.where(building_px > 0, gt_px[:, 1:].argmax(1) + 1, 0),
    "alternative (each outline takes its most common true class, background included)": gt_px.argmax(1),
}
rows = []
for name, cls in CEIL.items():
    for scope_name, ceiling_cms in (("on every photo (as published)", per_image_cms(IT, cls, TEST_IMAGES, GT_TEST)),
                                    ("the hybrid's ceiling (U-Net on xBD photos, perfect grader on the others)", c4(cls))):
        for scope, images in SCOPES.items():
            s = scores(total(ceiling_cms, images))
            rows.append({"ceiling": name, "applied": scope_name, "scope": scope, "pairs": len(images), **{k: round(float(v), 4) for k, v in s.items()}})
CEILING = pd.DataFrame(rows)
CEILING.to_csv(OUT / "ceiling.csv", index=False)
pub_ceiling = {s: P[(s, "ceiling_sam3")].destroyed_iou for s in ("clean pairs", "clean pairs, without Turkey", "Turkey only")}
c0 = CEILING[(CEILING["ceiling"].str.startswith("published")) & (CEILING["applied"].str.startswith("on every"))].set_index("scope")
assert abs(c0.loc["all", "destroyed_iou"] - pub_ceiling["clean pairs"]) < 0.0005, "the published ceiling doesn't reproduce"
assert abs(c0.loc["all", "miou"] - P[("clean pairs", "ceiling_sam3")].miou) < 0.0005
assert abs(c0.loc["Turkey", "destroyed_iou"] - pub_ceiling["Turkey only"]) < 0.0005
assert abs(c0.loc["without Turkey", "destroyed_iou"] - pub_ceiling["clean pairs, without Turkey"]) < 0.0005
n_empty = int((building_px == 0).sum())
print(f"\nCeiling: {n_empty:,} of {len(IT):,} outlines on the clean test pairs hold no true building pixel")
print(CEILING[CEILING["scope"].isin(["all", "Turkey", "without Turkey"])].to_string(index=False))

# ---------- Part 2 (A2): pair-level and event-level 95% intervals, 10,000 draws, seed 0 ----------
def parts(cms):
    tp = np.array([cms[i][3, 3] for i in TEST_IMAGES], np.float64)
    union = np.array([cms[i][3, :].sum() + cms[i][:, 3].sum() - cms[i][3, 3] for i in TEST_IMAGES], np.float64)
    return tp, union


PARTS = {m: [parts(c) for c in members] for m, members in METHODS.items()}
rng = np.random.default_rng(RNG_SEED)
idx = rng.integers(0, len(TEST_IMAGES), size=(N_RESAMPLES, len(TEST_IMAGES)))
PAIR_COUNTS = np.stack([np.bincount(r, minlength=len(TEST_IMAGES)) for r in idx])
EVENTS = sorted({event_of(i) for i in TEST_IMAGES})
ev_of_img = np.array([EVENTS.index(event_of(i)) for i in TEST_IMAGES])
rng = np.random.default_rng(RNG_SEED)
ev_idx = rng.integers(0, len(EVENTS), size=(N_RESAMPLES, len(EVENTS)))
EVENT_COUNTS = np.stack([np.bincount(r, minlength=len(EVENTS)) for r in ev_idx])[:, ev_of_img]   # each pair weighted by its event's draws


def draws(m, counts):
    return np.mean([(counts @ tp) / np.maximum(counts @ un, 1) for tp, un in PARTS[m]], axis=0)


M = list(METHODS)
COMPARISONS = [(M[2], M[0], "first hybrid minus U-Net"), (M[2], M[1], "first hybrid minus find-then-grade"),
               (M[3], M[2], "averaging the graders (E minus first hybrid)"), (M[4], M[3], "context graders (E9 minus E)"),
               (M[4], M[0], "final hybrid minus U-Net"), (M[4], M[1], "final hybrid minus find-then-grade")]
rows = []
for a, b, label in COMPARISONS:
    observed = score_method(METHODS[a], TEST_IMAGES, "destroyed_iou") - score_method(METHODS[b], TEST_IMAGES, "destroyed_iou")
    for level, counts in (("by pair (2,007 units)", PAIR_COUNTS), (f"by event ({len(EVENTS)} units)", EVENT_COUNTS)):
        d = draws(a, counts) - draws(b, counts)
        rows.append({"comparison": label, "level": level, "observed": round(observed, 4), "low_2.5%": round(float(np.percentile(d, 2.5)), 4),
                     "high_97.5%": round(float(np.percentile(d, 97.5)), 4), "share_above_0": round(float((d > 0).mean()), 4)})
BOOT = pd.DataFrame(rows)
BOOT.to_csv(OUT / "resampling_pair_and_event.csv", index=False)
print("\n" + BOOT.to_string(index=False))

# ---------- Part 3 (A3): every event, and which events have no training pairs ----------
TRAIN_MASKS = Path("../../dataset/DisasterM3 Dataset/DisasterM3_Instruct/masks")
train_events = set()
for d in TRAIN_MASKS.iterdir():
    for f in d.iterdir():
        train_events.add(re.sub(r"\d+$", "", re.sub(r"(_\d+)+$", "", f.stem)))
rows = []
for ev in EVENTS:
    images = [i for i in TEST_IMAGES if event_of(i) == ev]
    row = {"event": ev, "pairs": len(images), "source": source_of(images[0]), "in_training": ev in train_events,
           "true_destroyed_px": int(total(R11_TEST, images)[3].sum())}
    for m in M:
        row[m] = round(score_method(METHODS[m], images, "destroyed_iou"), 4)
    rows.append(row)
PER_EVENT = pd.DataFrame(rows).sort_values("pairs", ascending=False)
PER_EVENT.to_csv(OUT / "per_event.csv", index=False)
unseen = [i for i in TEST_IMAGES if event_of(i) not in train_events]
other_sharper = SCOPES["sharper photos without Turkey"]
POOLED = pd.DataFrame([{"scope": scope, "pairs": len(images), "events": len({event_of(i) for i in images}),
                        **{m: round(score_method(METHODS[m], images, "destroyed_iou"), 4) for m in M}}
                       for scope, images in (("events with no training pairs", unseen), ("sharper photos, without Turkey", other_sharper),
                                             ("Turkey", TURKEY), ("xBD photos", SCOPES["xBD photos"]))])
POOLED.to_csv(OUT / "pooled_scopes.csv", index=False)
print("\n" + PER_EVENT.to_string(index=False))
print("\n" + POOLED.to_string(index=False))

# ---------- Part 4 (A13): find-then-grade on Turkey, original maps against maps rebuilt from rounded scores ----------
rows = []
for k, s in enumerate(SEEDS):
    rows.append({"seed": s, "published (E7 step 2, original maps)": P[("Turkey only", f"chain_s{s}")].destroyed_iou,
                 "rebuilt from instances_test.csv (6-decimal scores)": round(scores(total(FTG[k], TURKEY))["destroyed_iou"], 4)})
A13 = pd.DataFrame(rows)
A13.loc[len(A13)] = {"seed": "mean of 3", "published (E7 step 2, original maps)": P[("Turkey only", "chain, mean of three")].destroyed_iou,
                     "rebuilt from instances_test.csv (6-decimal scores)": round(score_method(FTG, TURKEY, "destroyed_iou"), 4)}
A13.to_csv(OUT / "turkey_a13.csv", index=False)
print("\n" + A13.to_string(index=False))

# ---------- Part 5 (A9): twins inside the 2,007 clean test pairs, from E5 step 1's saved pixel hashes ----------
# pixel_md5 hashes the decoded pixels with the image size in front, so a re-saved PNG still matches (E5 step 1).
clean = pairs[pairs["clean"].astype(str) == "True"]
fp = pd.read_csv("E5-results/step1/fingerprints_bench.csv").set_index("file")
missing = sorted(set(clean["before_image"]) - set(fp.index)) + sorted(set(clean["after_image"]) - set(fp.index))
assert not missing, f"{len(missing)} test photos have no saved hash, e.g. {missing[:3]}"
rows = []
for side in ("before_image", "after_image"):
    h = clean[side].map(fp["pixel_md5"])
    print(f"\nA9: {clean[side].duplicated().sum()} repeated {side} file names among the clean pairs")
    for digest, group in clean.assign(hash=h).groupby("hash"):
        if len(group) > 1:
            rows.append({"photo": side.split("_")[0], "pixel_md5": digest, "pairs": len(group), "after_images": " | ".join(group["after_image"]),
                         "photo_files": " | ".join(group[side]), "events": " | ".join(sorted(set(group["after_image"].map(event_of))))})
TWINS = pd.DataFrame(rows, columns=["photo", "pixel_md5", "pairs", "after_images", "photo_files", "events"])
TWINS.to_csv(OUT / "a9_test_twins.csv", index=False)
print(f"A9: {len(TWINS)} groups of clean test pairs share an identical photo (by pixel hash):")
print(TWINS.to_string(index=False))
if len(TWINS):
    twin_imgs = sorted({a for s in TWINS["after_images"] for a in s.split(" | ")})
    keep = [i for i in TEST_IMAGES if i not in set(twin_imgs)]
    TW = pd.DataFrame([{"map": m, "all 2,007": round(score_method(METHODS[m], TEST_IMAGES, "destroyed_iou"), 4),
                        f"without the {len(twin_imgs)} twin pairs": round(score_method(METHODS[m], keep, "destroyed_iou"), 4)} for m in M])
    TW.to_csv(OUT / "a9_scores_without_twins.csv", index=False)
    print("\n" + TW.to_string(index=False))
