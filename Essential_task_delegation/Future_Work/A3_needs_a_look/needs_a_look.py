# A3 "needs a look": mark the SAM 3 outlines the three context graders are unsure about, and measure how often sure and
# unsure outlines are graded right. CPU only, from saved files; it trains and runs no model. The rule is in README.md,
# written before the first run. Run from Essential_task_delegation/Champion_Task:
#   D:\CSE499AB_project\cse499\Scripts\python.exe ..\Future_Work\A3_needs_a_look\needs_a_look.py           (validation: chooses t)
#   D:\CSE499AB_project\cse499\Scripts\python.exe ..\Future_Work\A3_needs_a_look\needs_a_look.py --test    (test, once; reads t)
# Loading and grading are copied from r16c-step9-compare.ipynb (cells 1 and 3), which built the published maps.
import io
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
TEST = "--test" in sys.argv
LABELS = ["intact", "damaged", "destroyed", "none"]          # the graders' labels, in their output order
SEEDS = (42, 43, 44)
GT_COLS = ["gt_background_px", "gt_intact_px", "gt_damaged_px", "gt_destroyed_px"]
GRID = [round(0.40 + 0.05 * k, 2) for k in range(11)]       # 0.40 to 0.90
CAP = 0.25                                                  # at most this share of outlines marked (README, step 7)
N_RESAMPLES, RNG_SEED = 10_000, 0
STEP9 = Path("R16c-results/step9/step9")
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


cal9 = json.loads((STEP9 / "calibration.json").read_text(encoding="utf-8"))
BIAS9 = {int(s): np.array([c["bias"][l.capitalize() if l != "none" else "None"] for l in LABELS]) for s, c in cal9.items()}
assert sorted(BIAS9) == list(SEEDS), BIAS9


def grader_probs(df, seed):
    """One grader's calibrated probabilities (log-probabilities plus its label biases, then softmax)."""
    z = df[[f"logp_{l}_s{seed}" for l in LABELS]].to_numpy(np.float64) + BIAS9[seed]
    z -= z.max(1, keepdims=True)
    p = np.exp(z)
    return p / p.sum(1, keepdims=True)


def grade(df):
    """Each grader's top label (3 x n), the averaged probabilities (n x 4), and whether all three top labels agree."""
    p = np.stack([grader_probs(df, s) for s in SEEDS])
    tops = p.argmax(2)
    return tops, p.mean(0), (tops == tops[0]).all(0)


def unsure(agree, top_p, t):
    return ~agree if t is None else (~agree | (top_p < t))


def true_label(df):
    """The class most of the outline's true pixels have, background included; background is "none" (label index 3)."""
    return (df[GT_COLS].to_numpy(np.float64).argmax(1) - 1) % 4


# Self-checks on made-up outlines
_t = pd.DataFrame([[0, 0, 0, 10], [10, 3, 0, 0], [2, 1, 5, 0]], columns=GT_COLS)
assert true_label(_t).tolist() == [2, 3, 1]
assert unsure(np.array([True, True, False]), np.array([0.9, 0.5, 0.95]), 0.6).tolist() == [False, True, True]
assert unsure(np.array([True, False]), np.array([0.3, 0.99]), None).tolist() == [False, True]


def load_step9(df, path):
    new = pd.read_csv(path)
    cols = [f"logp_{l}_s{s}" for l in LABELS for s in SEEDS]
    out = df.merge(new[["image", "id"] + cols], on=["image", "id"], how="left", validate="one_to_one")
    assert out[cols].notna().all().all(), f"{path}: the grades don't cover every outline"
    return out


# ---------- Data ----------
if not TEST:
    leaks = pd.read_csv("E5-results/step1/val_train_leaks_hash.csv")
    LEAKED = set(leaks.loc[leaks["counted"].astype(str) == "True", "val_image"])
    pc = pd.read_csv("E5-results/step2/per_image_counts.csv")
    r11v = pc[(pc["model"] == "R11") & (pc["mode"] == "tta")].set_index("image")
    CM_COLS = [f"t{t}_p{p}" for t in range(4) for p in range(4)]
    IMAGES = sorted(set(r11v.index) - LEAKED)
    assert len(IMAGES) == 605, len(IMAGES)
    R11_VAL = {i: r11v.loc[i, CM_COLS].to_numpy(np.int64).reshape(4, 4) for i in IMAGES}
    GT_VAL = {i: cm.sum(1) for i, cm in R11_VAL.items()}
    iv = pd.read_csv("R16c-results/step5/instances_val.csv").query("found_by == 'sam3'")[["image", "id"] + GT_COLS]
    DF = load_step9(iv[iv["image"].isin(IMAGES)], STEP9 / "instances_val_step9.csv").reset_index(drop=True)
else:
    rule = json.loads((OUT / "rule.json").read_text(encoding="utf-8"))           # t was chosen on validation
    assert not (OUT / "test_results.csv").exists(), "The test pairs were already used once for A3: stop."
    inputs = zipfile.ZipFile("E7-inputs/e7-inputs.zip")
    pairs = pd.read_csv(io.BytesIO(inputs.read("test_pairs.csv")))
    IMAGES = sorted(pairs.loc[pairs["clean"].astype(str) == "True", "after_image"])
    assert len(IMAGES) == 2007, len(IMAGES)
    it = pd.read_csv("E7-results/step2/instances_test.csv", usecols=["image", "id"] + GT_COLS)
    DF = load_step9(it[it["image"].isin(IMAGES)], STEP9 / "instances_test_step9.csv").reset_index(drop=True)

TOPS, AVG, AGREE = grade(DF)
MAP = AVG.argmax(1)
TOP_P = AVG.max(1)
RIGHT = MAP == true_label(DF)
print(f"{'Test' if TEST else 'Validation'}: {len(IMAGES):,} clean pairs, {len(DF):,} SAM 3 outlines on {DF['image'].nunique():,} of them")

# ---------- Check first (validation): rebuild the final map's published validation scores ----------
if not TEST:
    def per_image_cms(df, cls, images, gt_totals):      # r16c-step9-compare.ipynb, cell 1
        out = {i: np.zeros((4, 4), np.int64) for i in images}
        gt = df[GT_COLS].to_numpy(np.int64)
        for img, idx in df.groupby("image").indices.items():
            for c in range(4):
                out[img][:, c] += gt[idx][cls[idx] == c].sum(0)
        for img in images:
            out[img][:, 0] += gt_totals[img] - out[img].sum(1)
        return out

    def destroyed_iou(cms, images):
        cm = sum((cms[i] for i in images), np.zeros((4, 4), np.int64))
        return cm[3, 3] / max(cm[3, :].sum() + cm[:, 3].sum() - cm[3, 3], 1)

    ftg = per_image_cms(DF, np.where(MAP < 3, MAP + 1, 0), IMAGES, GT_VAL)
    hybrid = {i: (R11_VAL[i] if source_of(i) == "xBD" else ftg[i]) for i in IMAGES}
    sharp = [i for i in IMAGES if source_of(i) == "other"]
    got = (destroyed_iou(hybrid, IMAGES), destroyed_iou(hybrid, sharp))
    print(f"Check: final hybrid destroyed IoU {got[0]:.4f} (published 0.3905), sharper photos {got[1]:.4f} (published 0.3449)")
    if abs(got[0] - 0.3905) > 0.0005 or abs(got[1] - 0.3449) > 0.0005:
        raise RuntimeError("The rebuilt map doesn't reproduce the published validation scores: stop.")

# ---------- The threshold: chosen on validation from the marked share only (no true labels read) ----------
if not TEST:
    shares = {t: float(unsure(AGREE, TOP_P, t).mean()) for t in GRID}
    ok = [t for t in GRID if shares[t] <= CAP]
    T = max(ok) if ok else None
    rule = {"rule": "unsure = the three graders' top labels are not all the same, or the averaged top probability < t",
            "t": T, "cap": CAP, "grid_marked_share": {str(t): round(s, 4) for t, s in shares.items()},
            "disagreement_only_marked_share": round(float((~AGREE).mean()), 4),
            "chosen_on": "the 605 clean validation pairs, all SAM 3 outlines, without the true labels"}
    (OUT / "rule.json").write_text(json.dumps(rule, indent=1), encoding="utf-8")
    print(f"Chosen t = {T} (largest grid value with at most {CAP:.0%} marked); shares {rule['grid_marked_share']}")
T = rule["t"]
FLAG = unsure(AGREE, TOP_P, T)

# ---------- Sure against unsure, with redraws of pairs and of events ----------
IMG_INDEX = {i: k for k, i in enumerate(IMAGES)}
IMG = DF["image"].map(IMG_INDEX).to_numpy()


def redraw_counts(n_units, rng):
    idx = rng.integers(0, n_units, size=(N_RESAMPLES, n_units))
    return np.bincount((np.arange(N_RESAMPLES)[:, None] * n_units + idx).ravel(), minlength=N_RESAMPLES * n_units).reshape(N_RESAMPLES, n_units)


def summarize(scope, images, keep, flag):
    """Share marked, accuracy of sure and unsure outlines, the gap, and 95% intervals over 10,000 redraws."""
    img_pos = np.array([IMG_INDEX[i] for i in images])
    loc = {g: k for k, g in enumerate(img_pos)}
    sel = keep & np.isin(IMG, img_pos)
    where = np.array([loc[g] for g in IMG[sel]], np.int64)
    f, r = flag[sel], RIGHT[sel]
    n = len(images)
    parts = [np.bincount(where, weights=w.astype(np.float64), minlength=n) for w in (~f, ~f & r, f, f & r)]
    n_s, r_s, n_u, r_u = (p.sum() for p in parts)
    acc_s, acc_u = r_s / max(n_s, 1), r_u / max(n_u, 1)
    row = {"scope": scope, "pairs": n, "outlines": int(sel.sum()), "marked_share": n_u / max(n_s + n_u, 1),
           "acc_all": (r_s + r_u) / max(n_s + n_u, 1), "acc_sure": acc_s, "acc_unsure": acc_u, "gap": acc_s - acc_u,
           "wrong_caught": (n_u - r_u) / max(n_s + n_u - r_s - r_u, 1)}
    events = sorted({event_of(i) for i in images})
    ev_of = np.array([events.index(event_of(i)) for i in images])
    for level, counts in (("pair", redraw_counts(n, np.random.default_rng(RNG_SEED))),
                          ("event", redraw_counts(len(events), np.random.default_rng(RNG_SEED))[:, ev_of])):
        if level == "event" and len(events) < 2:
            row["event_low"] = row["event_high"] = np.nan
            continue
        a, b, c, d = (counts @ p for p in parts)
        gap = b / np.maximum(a, 1) - d / np.maximum(c, 1)
        row[f"{level}_low"], row[f"{level}_high"] = np.percentile(gap, 2.5), np.percentile(gap, 97.5)
    row["events"] = len(events)
    return row


ALL = np.ones(len(DF), bool)
TURKEY = [i for i in IMAGES if event_of(i).startswith("turkey_earthquake")]
SCOPES = [("all outlines", IMAGES, ALL),
          ("drawn buildings (map label not 'none')", IMAGES, MAP < 3),
          ("xBD photos", [i for i in IMAGES if source_of(i) == "xBD"], ALL),
          ("sharper (non-xBD) photos", [i for i in IMAGES if source_of(i) == "other"], ALL),
          ("Turkey earthquake", TURKEY, ALL)] + \
         [(f"map label {l}", IMAGES, MAP == k) for k, l in enumerate(LABELS)]
RES = pd.DataFrame([summarize(s, imgs, keep, FLAG) for s, imgs, keep in SCOPES])
name = "test" if TEST else "validation"
RES.round(4).to_csv(OUT / f"{name}_results.csv", index=False)
pd.set_option("display.width", 250)
print(f"\nRule: t = {T}\n" + RES.round(4).to_string(index=False))

if not TEST:
    # Reported only (true labels read after t was fixed): disagreement alone, and every grid value of t
    GRID_ROWS = [{"t": "none (disagreement only)", **summarize("all outlines", IMAGES, ALL, unsure(AGREE, TOP_P, None))}]
    GRID_ROWS += [{"t": t, **summarize("all outlines", IMAGES, ALL, unsure(AGREE, TOP_P, t))} for t in GRID]
    GRID_DF = pd.DataFrame(GRID_ROWS).drop(columns=["scope", "pairs", "outlines", "events"])
    GRID_DF.round(4).to_csv(OUT / "validation_threshold_grid.csv", index=False)
    print("\nReported only, all outlines:\n" + GRID_DF.round(4).to_string(index=False))
    # Per outline, for the later site step (the gallery pairs are validation pairs)
    outl = DF[["image", "id"]].copy()
    for k, s in enumerate(SEEDS):
        outl[f"top_s{s}"] = np.array(LABELS)[TOPS[k]]
    outl["map_label"] = np.array(LABELS)[MAP]
    outl["avg_top_prob"] = TOP_P.round(4)
    outl["unsure"] = FLAG.astype(int)
    outl["true_label"] = np.array(LABELS)[true_label(DF)]
    outl.to_csv(OUT / "validation_outlines.csv", index=False)
