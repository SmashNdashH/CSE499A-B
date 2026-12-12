"""Builds the PC comparison for future-work D1a (or D1c with --d1c): the VLM-encoder graders against E9, step 9's way.

A copy of Champion_Task/r16c-step9-compare.ipynb: cells 1 and 2 verbatim but for the output folder (E8's published scores
are rebuilt first), then E9 is rebuilt (0.3905 validation, 0.4477 test) and the candidates fixed in the D1 notebook's first
cell are scored: the three heads averaged, and all six graders (E9's three and the three heads) averaged.
Run: python build_d1_compare.py [--d1c]; then execute the notebook in the cse499 venv from this folder.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
D1C = "--d1c" in sys.argv
D1B = "--d1b" in sys.argv          # D1b: one seed per account; merged here into one file in D1a's format
TAG = "d1c" if D1C else "d1b" if D1B else "d1a"
NAME = TAG.upper()[:1] + TAG[1:]
OUT_DIR = "d1c_7b/d1c_full_out" if D1C else "d1b/merged" if D1B else "d1a_full_out"
if D1B:
    import pandas as pd
    merged = HERE / OUT_DIR / TAG
    merged.mkdir(parents=True, exist_ok=True)
    cal = {}
    for split in ("val", "test"):
        frames = [pd.read_csv(HERE / "d1b" / f"seed{s}" / "full_out" / f"d1b_s{s}" / f"instances_{split}_d1b.csv") for s in (42, 43, 44)]
        out = frames[0]
        for f in frames[1:]:
            out = out.merge(f.drop(columns=["area_px"]), on=["image", "id"], how="outer", validate="one_to_one")
        assert out.notna().all().all() and len(out) == len(frames[0]), f"{split}: the three seeds don't grade the same outlines"
        out.to_csv(merged / f"instances_{split}_d1b.csv", index=False)
    for s in (42, 43, 44):
        cal.update(json.loads((HERE / "d1b" / f"seed{s}" / "full_out" / f"d1b_s{s}" / "calibration.json").read_text(encoding="utf-8")))
    (merged / "calibration.json").write_text(json.dumps(cal, indent=1), encoding="utf-8")
    print(f"merged the three D1b seeds into {merged}")
cmp_cells = json.loads((HERE.parents[1] / "Champion_Task" / "r16c-step9-compare.ipynb").read_text(encoding="utf-8"))["cells"]


def src(i, starts):
    s = "".join(cmp_cells[i]["source"])
    assert s.startswith(starts), f"compare cell {i} changed: {s[:80]!r}"
    return s


MD = f"""# Future work {NAME} · the comparison on the PC: do the VLM-encoder graders beat E9?

From saved files only. Cells 1 and 2 are step 9's comparison's (E8's), unchanged but for the output folder, so E8's published scores are rebuilt before anything new is scored. Then E9 (step 9's three ResNet-50 graders averaged, today's grading in the hybrid map) is rebuilt (validation 0.3905, test 0.4477), and {NAME}'s grades (`{OUT_DIR}/{TAG}/`) are scored the same way.

**The rule, copied from the {NAME} notebook's first cell (fixed before the run):**
1. **Pick on validation** (the 605 clean pairs, the hybrid map): the candidates are **{NAME}** (the three heads averaged) and **E9 + {NAME}** (all six graders averaged). One is picked only if it beats E9's 0.3905 destroyed IoU by at least 0.005 with mIoU at most 0.01 below E9's 0.6008; within 0.002 of each other, the one with fewer graders.
2. **Then the test pairs, once:** the pick must beat E9's 0.4477 with the middle 95% of 10,000 paired redraws above 0 and mIoU at most 0.01 below 0.5657; the interval over the 28 events is reported beside it.
"""

CHDIR = r"""# ── Cell 0: step 9's comparison runs from Champion_Task ──
import os
from pathlib import Path
D1_DIR = Path.cwd().resolve()
os.chdir(D1_DIR.parents[1] / "Champion_Task")
print("Working folder:", Path.cwd())
"""

cell1 = src(1, "# ── Cell 1 (E8's, unchanged but for OUT)")
OLD_OUT = 'OUT = Path("R16c-results/step9/compare")'
assert OLD_OUT in cell1
cell1 = cell1.replace(OLD_OUT, f'OUT = D1_DIR / "{TAG}_compare_out"      # {NAME}: the only change')
cell2 = src(2, "# ── Cell 2 (E8's and E7 step 2c's, unchanged)")

CMP3 = r"""# ── Cell 3: E9's and __NAME__'s grades, joined to the same outlines, with their label biases ──
STEP9 = Path("R16c-results/step9/step9")
D1_OUT = D1_DIR / "__OUT_DIR__" / "__TAG__"
NEW = (42, 43, 44)


def biases(path):
    cal = json.loads(Path(path).read_text(encoding="utf-8"))
    return {int(s): np.array([c["bias"][l.capitalize() if l != "none" else "None"] for l in LABELS]) for s, c in cal.items()}


BIASES = {"n": biases(STEP9 / "calibration.json"), "v": biases(D1_OUT / "calibration.json")}


def join(df, path, tag):
    new = pd.read_csv(path)
    cols = {f"logp_{l}_s{s}": f"logp_{l}_{tag}{s}" for l in LABELS for s in NEW}
    assert set(cols) <= set(new.columns), f"{path}: missing {set(cols) - set(new.columns)}"
    new = new[["image", "id"] + list(cols)].rename(columns=cols)
    out = df.merge(new, on=["image", "id"], how="left", validate="one_to_one")
    assert out[list(cols.values())].notna().all().all(), f"{path}: the grades don't cover every outline"
    return out


for tag, val_file, test_file in (("n", STEP9 / "instances_val_step9.csv", STEP9 / "instances_test_step9.csv"),
                                 ("v", D1_OUT / "instances_val___TAG__.csv", D1_OUT / "instances_test___TAG__.csv")):
    IV, IT = join(IV, val_file, tag), join(IT, test_file, tag)


def probs_each(df, tag):
    out = []
    for s in NEW:
        z = df[[f"logp_{l}_{tag}{s}" for l in LABELS]].to_numpy(np.float64) + BIASES[tag][s]
        z -= z.max(1, keepdims=True)
        p = np.exp(z)
        out.append(p / p.sum(1, keepdims=True))
    return out


def classes(p):
    label = p.argmax(1)
    return np.where(label < 3, label + 1, 0)


def map_cms(df, cls, images, gt_totals, r11_cms):
    ftg = per_image_cms(df, cls, images, gt_totals)
    return {i: (r11_cms[i] if source_of(i) == "xBD" else ftg[i]) for i in images}


PROBS = {"E9": lambda df: np.mean(probs_each(df, "n"), axis=0),
         "__NAME__": lambda df: np.mean(probs_each(df, "v"), axis=0),
         "E9 + __NAME__": lambda df: np.mean(probs_each(df, "n") + probs_each(df, "v"), axis=0)}
PARTS = {"E9": 3, "__NAME__": 3, "E9 + __NAME__": 6}
print(f"✓ E9's and __NAME__'s grades cover all {len(IV):,} validation and {len(IT):,} test outlines")
"""

CMP4 = r"""# ── Cell 4: On the 605 clean validation pairs: each head alone (reported only), E9, __NAME__, E9 + __NAME__; the rule ──
SHARP_VAL = [i for i in VAL_IMAGES if source_of(i) == "other"]
rows = []


def row(name, p, graders):
    cms = map_cms(IV, classes(p), VAL_IMAGES, GT_VAL, R11_VAL)
    t = total(cms, VAL_IMAGES)
    sc = scores(t)
    return {"map": name, "graders": graders, "destroyed_iou": sc["destroyed_iou"], "miou": sc["miou"],
            "building_iou": sc["building_iou"], "destroyed_recall": t[3, 3] / max(t[3, :].sum(), 1),
            "destroyed_precision": t[3, 3] / max(t[:, 3].sum(), 1),
            "sharper_photos_destroyed_iou": scores(total(cms, SHARP_VAL))["destroyed_iou"]}


for s, p in zip(NEW, probs_each(IV, "v")):
    rows.append(row(f"__NAME__ head seed {s} alone (reported only)", p, 1))
for name, fn in PROBS.items():
    rows.append(row(name, fn(IV), PARTS[name]))
VALD = pd.DataFrame(rows)
v = VALD.set_index("map")
assert abs(v.loc["E9", "destroyed_iou"] - 0.3905) < 0.0005, v.loc["E9", "destroyed_iou"]     # step 9's published value
VALD["gain_over_E9"] = VALD["destroyed_iou"] - v.loc["E9", "destroyed_iou"]
VALD.round(4).to_csv(OUT / "candidates_validation.csv", index=False)
print(VALD.round(4).to_string(index=False))
cand = VALD[VALD["map"].isin(["__NAME__", "E9 + __NAME__"])]
ok = cand[(cand["gain_over_E9"] >= 0.005) & (cand["miou"] >= v.loc["E9", "miou"] - 0.01)]
if ok.empty:
    PICK = None
    print("\nNeither __NAME__ nor E9 + __NAME__ beats E9 by 0.005 on validation: E9 stays, and the test pairs are not used.")
else:
    top = ok["destroyed_iou"].max()
    PICK = ok[ok["destroyed_iou"] >= top - TIE].sort_values(["graders", "destroyed_iou"], ascending=[True, False]).iloc[0]["map"]
    print(f"\n✓ The rule picks {PICK}: destroyed IoU {v.loc[PICK, 'destroyed_iou']:.4f} against E9's {v.loc['E9', 'destroyed_iou']:.4f}")
"""

CMP5 = r"""# ── Cell 5: only if picked, once on the 2,007 clean test pairs: 10,000 paired redraws, and the interval over the events ──
BREAKDOWN, RES = pd.DataFrame(), pd.DataFrame()
if PICK is None:
    print("No pick: the test pairs are not used.")
else:
    turkey = [i for i in TEST_IMAGES if event_of(i).startswith("turkey_earthquake")]
    scopes = {"all": TEST_IMAGES, "Turkey": turkey, "without Turkey": [i for i in TEST_IMAGES if i not in set(turkey)],
              "xBD photos": [i for i in TEST_IMAGES if source_of(i) == "xBD"],
              "sharper photos": [i for i in TEST_IMAGES if source_of(i) == "other"]}
    maps = {m: map_cms(IT, classes(PROBS[m](IT)), TEST_IMAGES, GT_TEST, R11_TEST) for m in ("E9", PICK)}
    rows = []
    for m, cms in maps.items():
        for scope, images in scopes.items():
            t = total(cms, images)
            s = scores(t)
            rows.append({"map": m, "scope": scope, "pairs": len(images), "destroyed_iou": s["destroyed_iou"], "miou": s["miou"],
                         "building_iou": s["building_iou"], "destroyed_precision": t[3, 3] / max(t[:, 3].sum(), 1),
                         "destroyed_recall": t[3, 3] / max(t[3, :].sum(), 1)})
    BREAKDOWN = pd.DataFrame(rows)
    b = BREAKDOWN.set_index(["map", "scope"])
    assert abs(b.loc[("E9", "all"), "destroyed_iou"] - 0.4477) < 0.0005, b.loc[("E9", "all"), "destroyed_iou"]
    BREAKDOWN.round(4).to_csv(OUT / "breakdown_test.csv", index=False)
    print(BREAKDOWN.round(4).to_string(index=False))

    def parts(cms, images):
        tp = np.array([cms[i][3, 3] for i in images], np.float64)
        union = np.array([cms[i][3, :].sum() + cms[i][:, 3].sum() - cms[i][3, 3] for i in images], np.float64)
        return tp, union

    def redraw(groups):
        # groups: one list of test pairs per unit (a pair, or an event); units redrawn with replacement 10,000 times
        rng = np.random.default_rng(RNG_SEED)
        (tp_e, un_e), (tp_p, un_p) = [np.array([[x.sum() for x in parts(maps[m], g)] for g in groups]).T for m in ("E9", PICK)]
        idx = rng.integers(0, len(groups), size=(N_RESAMPLES, len(groups)))
        counts = np.stack([np.bincount(r, minlength=len(groups)) for r in idx])
        return (counts @ tp_p) / (counts @ un_p) - (counts @ tp_e) / (counts @ un_e)

    events = pd.Series(TEST_IMAGES).groupby(pd.Series(TEST_IMAGES).map(event_of)).apply(list).tolist()
    observed = float(b.loc[(PICK, "all"), "destroyed_iou"] - b.loc[("E9", "all"), "destroyed_iou"])
    rows = []
    for unit, groups in (("pairs", [[i] for i in TEST_IMAGES]), (f"events ({len(events)})", events)):
        d = redraw(groups)
        rows.append({"comparison": f"{PICK} minus E9", "redrawn": unit, "observed": round(observed, 4),
                     "low_2.5%": round(float(np.percentile(d, 2.5)), 4), "high_97.5%": round(float(np.percentile(d, 97.5)), 4),
                     "share_above_0": round(float((d > 0).mean()), 4)})
    RES = pd.DataFrame(rows)
    RES.to_csv(OUT / "test_redraws.csv", index=False)
    print(RES.to_string(index=False))
"""

CMP6 = r"""# ── Cell 6: the verdict, against the expectation, and the README ──
def md(df):
    try:
        return df.to_markdown(index=False)
    except ImportError:
        return "```\n" + df.to_string(index=False) + "\n```"


v = VALD.set_index("map")
if PICK is None:
    VERDICT = "E9 stays: neither __NAME__ nor E9 + __NAME__ beats it by 0.005 on validation"
else:
    b, r = BREAKDOWN.set_index(["map", "scope"]), RES.iloc[0]
    confirmed = r["low_2.5%"] > 0 and b.loc[(PICK, "all"), "miou"] >= 0.5657 - 0.01
    VERDICT = (f"{PICK} replaces E9 in the hybrid map: confirmed on the test pairs" if confirmed
               else f"{PICK} is picked on validation but not confirmed on the test pairs: E9 stays")
held = json.loads((D1_OUT / "calibration.json").read_text(encoding="utf-8"))
held = [c["held_out_grade_iou"] for c in held.values()]
alone, both = v.loc["__NAME__", "destroyed_iou"], v.loc["E9 + __NAME__", "destroyed_iou"]
expect = pd.DataFrame([
    ("each head's held-out mean grade IoU __HELD__", all(__LO__ <= h <= __HI__ for h in held), ", ".join(f"{h:.4f}" for h in held)),
    ("__NAME__ alone on validation __ALONE__", bool(__ALO__ <= alone <= __AHI__), f"{alone:.4f}"),
    ("E9 + __NAME__ on validation __BOTH__", bool(__BLO__ <= both <= __BHI__), f"{both:.4f}"),
    ("__NAME__ alone within 0.02 of E9 (then D1b is likely to pass)", bool(alone >= v.loc["E9", "destroyed_iou"] - 0.02),
     f"{alone - v.loc['E9', 'destroyed_iou']:+.4f}")],
    columns=["expectation (fixed before the run)", "met", "result"])
print(f"Verdict: {VERDICT}\n")
print(expect.to_string(index=False))
expect.to_csv(OUT / "expectation.csv", index=False)
(OUT / "README.md").write_text("\n".join([
    "# __NAME__: do the VLM-encoder graders beat E9?", "",
    "From `__TAG__-compare.ipynb` on the PC (a copy of step 9's comparison), with __NAME__'s grades from Kaggle. "
    "The rule and the expectation were fixed in the __NAME__ notebook's first cell before the run.", "",
    f"**Verdict: {VERDICT}.**", "",
    "## On the 605 clean validation pairs, in the hybrid map", "", md(VALD.round(4)), "",
    *(["## Once on the 2,007 clean test pairs", "", md(BREAKDOWN.round(4)), "", md(RES), ""] if PICK else []),
    "## Expectation", "", md(expect), ""]), encoding="utf-8")
print(f"\n✓ Wrote {sorted(p.name for p in OUT.iterdir())}")
"""

# The expectation's numbers, from each notebook's first cell
EXP = {"d1a": dict(HELD="0.55 to 0.62", LO=0.55, HI=0.62, ALONE="0.33 to 0.38", ALO=0.33, AHI=0.38,
                   BOTH="0.385 to 0.400", BLO=0.385, BHI=0.400),
       # D1b's first cell: held-out 0.58 to 0.64; alone 0.32 to 0.38; with E9 0.375 to 0.395
       "d1b": dict(HELD="0.58 to 0.64", LO=0.58, HI=0.64, ALONE="0.32 to 0.38", ALO=0.32, AHI=0.38,
                   BOTH="0.375 to 0.395", BLO=0.375, BHI=0.395),
       # D1c's note: within 0.01 of D1a's held-out grade IoU (D1a's three heads average 0.5742); the rest as D1a's text
       "d1c": dict(HELD="within 0.01 of D1a's 0.5742 (0.5642 to 0.5842)", LO=0.5642, HI=0.5842, ALONE="0.33 to 0.38", ALO=0.33,
                   AHI=0.38, BOTH="0.385 to 0.400", BLO=0.385, BHI=0.400)}


def fill(text):
    text = text.replace("__NAME__", NAME).replace("__TAG__", TAG).replace("__OUT_DIR__", OUT_DIR)
    for k, val in EXP[TAG].items():
        text = text.replace(f"__{k}__", str(val))
    return text


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


nb = {"cells": [cell("markdown", MD), cell("code", CHDIR), cell("code", cell1), cell("code", cell2), cell("code", fill(CMP3)),
                cell("code", fill(CMP4)), cell("code", fill(CMP5)), cell("code", fill(CMP6))],
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
out = HERE / f"{TAG}-compare.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"wrote {out}")
