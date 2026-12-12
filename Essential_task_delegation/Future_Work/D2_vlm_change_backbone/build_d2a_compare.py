"""Builds d2a-compare.ipynb (future-work D2a): the frozen-VLM-encoder damage map against R11, then inside the hybrid map
against E9, by D2's README rule. A copy of Champion_Task/r16c-step9-compare.ipynb: cells 1 and 2 verbatim but for the
output folder (E8's published scores are rebuilt first). D2a's per-photo counts come from each seed's final evaluation
(d2a/<seed folder>/final_out/**/per_image_counts.csv, E5 step 2's format).
Run: python build_d2a_compare.py [--selftest]   (--selftest feeds R11's own counts in place of D2a's: step 1 must show a
gain of exactly 0 and step 2 must rebuild E9's 0.3905)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SELFTEST = "--selftest" in sys.argv
cmp_cells = json.loads((HERE.parents[1] / "Champion_Task" / "r16c-step9-compare.ipynb").read_text(encoding="utf-8"))["cells"]


def src(i, starts):
    s = "".join(cmp_cells[i]["source"])
    assert s.startswith(starts), f"compare cell {i} changed: {s[:80]!r}"
    return s


MD = """# Future work D2a · the comparison on the PC: does the frozen VLM encoder's damage map beat R11, and the hybrid map?

From saved files only. Cells 1 and 2 are step 9's comparison's (E8's), unchanged but for the output folder, so E8's published scores are rebuilt before anything new is scored. D2a's per-photo counts (single view and 8-view TTA, all 645 validation photos) come from each seed's final evaluation.

**The rule (D2's README, fixed before the run):**
1. **As a map model, against R11 with TTA on the 605 clean validation pairs** (0.2692 destroyed IoU, 0.5805 mIoU): destroyed IoU must rise by more than 0.013 (the seed noise), on both seeds (42 and 7) or their mean; mIoU may not drop by more than 0.005.
2. **Then in the hybrid map:** D2a in R11's place on the xBD photos, E9's graders on the others, must beat E9's 0.3905 by at least 0.005 (both seeds or their mean), with mIoU at most 0.01 lower. Only then the test pairs, once, through a separate notebook that saves D2a's test maps.

Seed 123 is reported beside the rule's two seeds.

**Expectation (D2's README, fixed before the run):** roughly 0.20 to 0.27 destroyed IoU on the clean validation pairs; Turkey above R11's 0.087. (12 Dec, interim: seed 7's in-training validation reached 0.290 at epoch 4 of 15, above this range.)
"""

CHDIR = r"""# ── Cell 0: step 9's comparison runs from Champion_Task ──
import os
from pathlib import Path
D2_DIR = Path.cwd().resolve()
os.chdir(D2_DIR.parents[1] / "Champion_Task")
print("Working folder:", Path.cwd())
"""

cell1 = src(1, "# ── Cell 1 (E8's, unchanged but for OUT)")
OLD_OUT = 'OUT = Path("R16c-results/step9/compare")'
assert OLD_OUT in cell1
cell1 = cell1.replace(OLD_OUT, f'OUT = D2_DIR / "{"d2a_compare_selftest" if SELFTEST else "d2a_compare_out"}"      # D2a: the only change')
cell2 = src(2, "# ── Cell 2 (E8's and E7 step 2c's, unchanged)")

CMP3 = r"""# ── Cell 3: E9's grades on the same outlines (step 9), and D2a's per-photo counts ──
STEP9 = Path("R16c-results/step9/step9")
NEW = (42, 43, 44)
cal9 = json.loads((STEP9 / "calibration.json").read_text(encoding="utf-8"))
BIAS9 = {int(s): np.array([c["bias"][l.capitalize() if l != "none" else "None"] for l in LABELS]) for s, c in cal9.items()}
new = pd.read_csv(STEP9 / "instances_val_step9.csv")
cols = {f"logp_{l}_s{s}": f"logp_{l}_n{s}" for l in LABELS for s in NEW}
IV = IV.merge(new[["image", "id"] + list(cols)].rename(columns=cols), on=["image", "id"], how="left", validate="one_to_one")
assert IV[list(cols.values())].notna().all().all()


def e9_probs(df):
    ps = []
    for s in NEW:
        z = df[[f"logp_{l}_n{s}" for l in LABELS]].to_numpy(np.float64) + BIAS9[s]
        z -= z.max(1, keepdims=True)
        p = np.exp(z)
        ps.append(p / p.sum(1, keepdims=True))
    return np.mean(ps, axis=0)


def classes(p):
    label = p.argmax(1)
    return np.where(label < 3, label + 1, 0)


E9_CLS = classes(e9_probs(IV))
FTG_VAL = per_image_cms(IV, E9_CLS, VAL_IMAGES, GT_VAL)


def hybrid(map_cms_xbd):
    # the hybrid map: a map model's own counts on the xBD photos, E9's find-then-grade on the others
    return {i: (map_cms_xbd[i] if source_of(i) == "xBD" else FTG_VAL[i]) for i in VAL_IMAGES}


SELFTEST = __SELFTEST__
if SELFTEST:   # R11's own counts in place of D2a's: step 1 must show a gain of exactly 0, step 2 must rebuild E9's 0.3905
    D2 = {"selftest_R11": {i: R11_VAL[i] for i in VAL_IMAGES}}
else:
    D2 = {}
    for f in sorted(D2_DIR.glob("d2a/*/final_out/**/per_image_counts.csv")):
        p = pd.read_csv(f)
        p = p[p["mode"] == "tta"].set_index("image")
        missing = sorted(set(VAL_IMAGES) - set(p.index))
        assert not missing, f"{f}: {len(missing)} clean validation photos missing, e.g. {missing[:3]}"
        D2[p["model"].iloc[0]] = {i: p.loc[i, CM_COLS].to_numpy(np.int64).reshape(4, 4) for i in VAL_IMAGES}
    assert D2, "no D2a per_image_counts.csv yet: download each seed's final session output into d2a/<seed folder>/final_out/"
print(f"✓ E9 on {len(IV):,} validation outlines; D2a runs: {list(D2)}")
"""

CMP4 = r"""# ── Cell 4: step 1, D2a against R11 (TTA, 605 clean pairs); step 2, in the hybrid map against E9 ──
TURKEY_VAL = [i for i in VAL_IMAGES if event_of(i).startswith("turkey_earthquake")]
XBD_VAL = [i for i in VAL_IMAGES if source_of(i) == "xBD"]


def row(name, cms):
    t = total(cms, VAL_IMAGES)
    s = scores(t)
    return {"map": name, "destroyed_iou": s["destroyed_iou"], "miou": s["miou"], "building_iou": s["building_iou"],
            "destroyed_recall": t[3, 3] / max(t[3, :].sum(), 1), "destroyed_precision": t[3, 3] / max(t[:, 3].sum(), 1),
            "xbd_photos_destroyed_iou": scores(total(cms, XBD_VAL))["destroyed_iou"],
            "turkey_destroyed_iou": scores(total(cms, TURKEY_VAL))["destroyed_iou"] if TURKEY_VAL else None}


r11 = row("R11 (TTA)", R11_VAL)
assert abs(r11["destroyed_iou"] - 0.2692) < 0.0005 and abs(r11["miou"] - 0.5805) < 0.0005, r11
STEP1 = pd.DataFrame([r11] + [row(f"{k} (TTA)", v) for k, v in D2.items()])
STEP1["gain_over_R11"] = STEP1["destroyed_iou"] - r11["destroyed_iou"]
STEP1["miou_change"] = STEP1["miou"] - r11["miou"]
e9 = row("E9 hybrid", hybrid(R11_VAL))
assert abs(e9["destroyed_iou"] - 0.3905) < 0.0005, e9
STEP2 = pd.DataFrame([e9] + [row(f"hybrid with {k}", hybrid(v)) for k, v in D2.items()])
STEP2["gain_over_E9"] = STEP2["destroyed_iou"] - e9["destroyed_iou"]
STEP2["miou_change"] = STEP2["miou"] - e9["miou"]
STEP1.round(4).to_csv(OUT / "step1_vs_r11.csv", index=False)
STEP2.round(4).to_csv(OUT / "step2_hybrid_vs_e9.csv", index=False)
print("Step 1, as a map model (605 clean pairs, TTA):")
print(STEP1.round(4).to_string(index=False))
print("\nStep 2, in the hybrid map:")
print(STEP2.round(4).to_string(index=False))

RULE_SEEDS = [k for k in ("D2a", "D2as7") if k in D2]
s1 = STEP1.set_index("map")
s2 = STEP2.set_index("map")


def rule_passes(table, keys, gain_col, margin, miou_floor):
    gains = [table.loc[k, gain_col] for k in keys]
    mious = [table.loc[k, "miou_change"] for k in keys]
    both = all(g > margin if margin == 0.013 else g >= margin for g in gains) and all(m >= miou_floor for m in mious)
    mean = (np.mean(gains) > margin if margin == 0.013 else np.mean(gains) >= margin) and np.mean(mious) >= miou_floor
    return both or mean


if SELFTEST:
    k = "selftest_R11"
    assert abs(s1.loc[f"{k} (TTA)", "gain_over_R11"]) < 1e-12 and abs(s2.loc[f"hybrid with {k}", "gain_over_E9"]) < 1e-12
    VERDICT = "self-test passed: R11's own counts give a gain of exactly 0 in step 1 and rebuild E9's 0.3905 in step 2"
elif len(RULE_SEEDS) < 2:
    VERDICT = f"not decided: only {RULE_SEEDS} of the rule's two seeds (D2a, D2as7) have finished"
else:
    p1 = rule_passes(s1, [f"{k} (TTA)" for k in RULE_SEEDS], "gain_over_R11", 0.013, -0.005)
    p2 = p1 and rule_passes(s2, [f"hybrid with {k}" for k in RULE_SEEDS], "gain_over_E9", 0.005, -0.01)
    VERDICT = ("D2a passes both steps: the test pairs next, once (a separate notebook saves D2a's test maps)" if p2 else
               "D2a passes step 1 (beats R11) but not step 2 (the hybrid map): E9's hybrid stays" if p1 else
               "D2a does not beat R11 by the margin: R11 stays in the hybrid map")
print(f"\nVerdict: {VERDICT}")
(OUT / "README.md").write_text("\n".join([
    "# D2a: the frozen VLM encoder's damage map against R11 and in the hybrid map", "",
    "From `d2a-compare.ipynb` (a copy of step 9's comparison) with each D2a seed's per-photo counts. The rule was fixed in D2's README.", "",
    f"**Verdict: {VERDICT}.**", "", "## Step 1: against R11 (605 clean validation pairs, 8-view TTA)", "",
    "```", STEP1.round(4).to_string(index=False), "```", "", "## Step 2: in the hybrid map, against E9", "",
    "```", STEP2.round(4).to_string(index=False), "```", ""]), encoding="utf-8")
print(f"✓ Wrote {sorted(p.name for p in OUT.iterdir())}")
"""


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


nb = {"cells": [cell("markdown", MD), cell("code", CHDIR), cell("code", cell1), cell("code", cell2),
                cell("code", CMP3.replace("__SELFTEST__", str(SELFTEST))), cell("code", CMP4)],
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
out = HERE / ("d2a-compare-selftest.ipynb" if SELFTEST else "d2a-compare.ipynb")
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"wrote {out}")
