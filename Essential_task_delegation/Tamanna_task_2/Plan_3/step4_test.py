"""H5 step 4: the one test run with the frozen ranges (count_ranges.py, ranges.json, question_ranges.json).

    python step4_test.py --code-check                    validation only: checks this script's scoring code
    python step4_test.py --test-dir C:\\path\\to\\h5-inputs  reproduce first, then the one test run

CPU only. --test-dir is the folder holding r11_tta_maps/ and test_masks_4class/ from the private Kaggle dataset
tamannamou123/h5-inputs, kept outside the repository. Other inputs, already in the repository:
  Champion_Task/E6-results/E6/test_clean_pairs.csv        the 2,007 clean test pairs, the only ones used
  Champion_Task/E7-results/step2/instances_test.csv       SAM 3 outlines on the test photos, grader log-probabilities
  Champion_Task/E7-results/step3b/counting_per_question.csv   the clean test counting questions (Part 2)
  the validation files of step 2, only to calibrate C0, the comparison in the plan's section 7

Counting is the same as on validation (step2_validation.load_counts): 8-connected blobs of at least 20 pixels in
R11's map and in the true mask; SAM 3 outlines the seed-42 grader gives the class, at least 20 pixels.

Writes step4_results/: repro_log.txt (the reproduction checks), one_run_started.txt, run_log.txt, checks.json, photo_ranges_test.csv, coverage_destroyed.csv,
coverage_damaged.csv, questions_test.csv, expectations.csv, summary.json. The code check writes only
step4_results/code_check_log.txt.
"""
import argparse
import io
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd
from PIL import Image

ARGS = argparse.ArgumentParser()
ARGS.add_argument("--code-check", action="store_true")
ARGS.add_argument("--test-dir")
ARGS = ARGS.parse_args()
if not ARGS.code_check and not ARGS.test_dir:
    raise SystemExit("give --code-check or --test-dir")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = sys.argv[:1]               # the pilots read sys.argv[1] as a folder
import count_ranges as R              # noqa: E402  the frozen function
import pilot_count_ranges as P        # noqa: E402  count_blobs, event_of, hazard_of, MIN_PX, ALPHA
import pilot_count_ranges_c4 as C     # noqa: E402  ranges (for the C0 check)
import step2_validation as S          # noqa: E402  load_counts, variants

CT = P.CT
OUT = os.path.join(HERE, "step4_results")
FREEZE = "676fc00db"
FROZEN = ["count_ranges.py", "ranges.json", "question_ranges.json"]
REL = "Essential_task_delegation/Tamanna_task_2/Plan_3/"
CLASSES = {"intact": 1, "damaged": 2, "destroyed": 3}        # pixel value in the masks and maps
GRADER_IDX = {"damaged": 1, "destroyed": 2}                  # column in [intact, damaged, destroyed, none]
SHIP = {"destroyed": "G", "damaged": "G2"}
QCLASS = {1: "intact", 2: "damaged", 3: "destroyed"}         # class codes in counting_per_question.csv
UNSEEN = {"mexico": 191, "noto": 44, "joplin": 148, "ian": 104, "guatemala": 26}   # plan section 6, step 4
REPRO_IOU = 0.3984
REPRO_ACC = {"C4 blobs": 34.89, "R11": 32.53, "chain_s42": 32.70}
LOG = io.StringIO()
CHECKS = {}
STATE = {"log": "repro_log.txt"}        # the log's name until the one run starts
STARTED = "one_run_started.txt"         # written just before the one run; a second run is refused


def say(text=""):
    print(text)
    LOG.write(text + "\n")


def finish(name):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(LOG.getvalue())
    if name != "code_check_log.txt":
        with open(os.path.join(OUT, "checks.json"), "w", encoding="utf-8") as fh:
            json.dump(CHECKS, fh, indent=2)


def check(name, ok, detail=""):
    CHECKS[name] = {"passed": bool(ok), "detail": detail}
    say(f"  [{'PASS' if ok else 'FAIL'}] {name}{': ' + detail if detail else ''}")
    if not ok:
        say("STOPPED: a check failed. Nothing more runs; ask Abrar before changing anything.")
        finish(STATE["log"])
        sys.exit(1)


# ---------------------------------------------------------------- scoring, the same code for validation and test
def photo_ranges(df, cls):
    """The frozen ranges for every photo: arrays low, high, note."""
    out = [R.count_range(int(r), int(g), s, h, cls)
           for r, g, s, h in zip(df[f"r11_{cls}"], df[f"grader42_{cls}"], df.source, df.hazard)]
    return (np.array([o[1] for o in out], float), np.array([o[2] for o in out], float), [o[3] for o in out])


def c0_q(val):
    """C0 (C4's count, plain scale sqrt(c4) + 1, one group), q from all 605 validation photos. Comparison only."""
    c4, plain, _ = S.variants(val, "destroyed", 42)["C0"]
    t = val.truth_destroyed.values.astype(float)
    return R.q_hat(list(np.abs(t - c4) / plain), P.ALPHA)


def c0_ranges(df, q):
    c4 = np.where(df.source.values == "xBD", df.r11_destroyed.values, df.grader42_destroyed.values).astype(float)
    lohi = np.array([R.bounds(c, q, np.sqrt(c) + 1) for c in c4], float)
    return lohi[:, 0], lohi[:, 1]


def summarise(df, t, lo, hi, m=None):
    """Coverage and median width on the photos in m: overall, the plan's columns, and the paired widths."""
    m = np.ones(len(t), bool) if m is None else np.asarray(m, bool)
    inside = (t >= lo) & (t <= hi)
    w = hi - lo
    pos = t > 0
    quake = (df.hazard == "quake").values
    other = (df.source != "xBD").values

    def cov(k):
        k = k & m
        return float(inside[k].mean()) if k.any() else np.nan, int(k.sum())

    row = {"photos": int(m.sum())}
    for name, k in (("all", np.ones(len(t), bool)), ("ge1", pos), ("quake_ge1", pos & quake),
                    ("quake_ge10", (t >= 10) & quake), ("ge5", t >= 5), ("other_ge1", pos & other)):
        row[f"cover_{name}"], row[f"n_{name}"] = cov(k)
    for name, k in (("all", np.ones(len(t), bool)), ("ge1", pos), ("quake_ge1", pos & quake)):
        k = k & m
        row[f"med_w_{name}"] = float(np.median(w[k])) if k.any() else np.nan
    zero = m & (lo == 0) & (hi == 0)
    row["none_found"] = int(zero.sum())
    row["none_found_hiding"] = int((zero & pos).sum())
    row["none_found_buildings_hidden"] = int(t[zero].sum())
    row["buildings"] = int(t[m].sum())
    return row


def breakdown(df, t, lo, hi):
    """One row per slice: all, each hazard, each source, the five unseen events, the seen events, each event."""
    ev = df.event.values
    unseen = np.array([e.split("_")[0] in UNSEEN for e in ev])
    rows = [("all", "all", np.ones(len(t), bool))]
    rows += [("hazard", f"hazard {h}", (df.hazard == h).values) for h in sorted(df.hazard.unique())]
    rows += [("source", f"source {s}", (df.source == s).values) for s in sorted(df.source.unique())]
    rows += [("unseen", "five unseen events", unseen), ("unseen", "seen events", ~unseen)]
    rows += [("event", e, ev == e) for e in sorted(set(ev))]
    return pd.DataFrame([{"slice": a, "name": b, **summarise(df, t, lo, hi, m)} for a, b, m in rows])


def score_questions(image, cls, truth, r11, chain):
    """Ours (question_range) and the blind rule (blind_question_range) for each question, as in Part 2."""
    src = np.where(pd.Series(image).str.contains("_post_disaster"), "xBD", "other")
    hz = [P.hazard_of(P.event_of(i)) for i in image]
    ours = np.array([R.question_range(int(a), int(b), s, c)[1:] for a, b, s, c in zip(r11, chain, src, cls)], float)
    blind = np.array([R.blind_question_range(s, h, c)[1:] for s, h, c in zip(src, hz, cls)], float)
    t = np.asarray(truth, float)
    sel = {"all": np.ones(len(t), bool), "intact": np.array(cls) == "intact",
           "damaged": np.array(cls) == "damaged", "destroyed": np.array(cls) == "destroyed", "truth>=20": t >= 20}
    rows = []
    for k, m in sel.items():
        row = {"questions": k, "n": int(m.sum())}
        for name, lh in (("blind", blind), ("ours", ours)):
            row[f"{name}_cover"] = float(((t >= lh[:, 0]) & (t <= lh[:, 1]))[m].mean())
            row[f"{name}_width"] = float(np.median((lh[:, 1] - lh[:, 0])[m]))
        row["blind_over_ours"] = row["blind_width"] / row["ours_width"] if row["ours_width"] > 0 else np.inf
        rows.append(row)
    return pd.DataFrame(rows)


def show_questions(tab):
    say(f"  {'questions':10s} {'n':>5s} {'blind cover':>11s} {'blind width':>11s} {'our cover':>9s} "
        f"{'our width':>9s} {'blind/ours':>10s}")
    for _, r in tab.iterrows():
        say(f"  {r.questions:10s} {r.n:5d} {r.blind_cover:11.3f} {r.blind_width:11.1f} {r.ours_cover:9.3f} "
            f"{r.ours_width:9.1f} {r.blind_over_ours:9.2f}x")


def show_slices(tab, title):
    say(f"\n  {title}")
    say(f"  {'slice':28s} {'photos':>6s} {'all':>6s} {'>=1':>6s} {'(n)':>5s} {'>=5':>6s} {'med w':>6s} "
        f"{'w >=1':>6s} {'none found (hiding)':>20s}")
    for _, r in tab.iterrows():
        f = (lambda v: f"{v:6.3f}" if v == v else "     -")
        g = (lambda v: f"{v:6.1f}" if v == v else "     -")
        say(f"  {str(r['name'])[:28]:28s} {r.photos:6d} {f(r.cover_all)} {f(r.cover_ge1)} {r.n_ge1:5d} "
            f"{f(r.cover_ge5)} {g(r.med_w_all)} {g(r.med_w_ge1)} {r.none_found:>12d} ({r.none_found_hiding})")


# ---------------------------------------------------------------- the code check, validation only
def code_check():
    STATE["log"] = "code_check_log.txt"
    say("H5 step 4, code check: validation only, no test file read")
    val = S.load_counts()
    per = pd.read_csv(os.path.join(HERE, "step3_results", "ranges_val_per_photo.csv"))
    summ = json.load(open(os.path.join(HERE, "step3_results", "summary.json"), encoding="utf-8"))
    for cls in SHIP:
        lo, hi, _ = photo_ranges(val, cls)
        same = (lo == per[f"{cls}_low"].values).all() and (hi == per[f"{cls}_high"].values).all()
        check(f"code_{cls}_ranges_as_step3", same, "photo_ranges() equals step3_results/ranges_val_per_photo.csv")
        t = val[f"truth_{cls}"].values.astype(float)
        s = summarise(val, t, lo, hi)
        w = summ[cls]["width_in_sample"]
        z = summ[cls]["zero_case"]
        ok = (s["med_w_all"], s["med_w_ge1"], s["med_w_quake_ge1"]) == (w["all"], w["ge1"], w["quake_ge1"]) and \
             (s["none_found"], s["none_found_hiding"]) == (z["all605_zero_ranges"], z["all605_zero_hiding"])
        check(f"code_{cls}_summary_as_step3", ok,
              f"in-sample: cover {s['cover_all']:.3f} / {s['cover_ge1']:.3f}; widths {s['med_w_all']} / "
              f"{s['med_w_ge1']} / {s['med_w_quake_ge1']}; none found {s['none_found']} ({s['none_found_hiding']} "
              f"hiding)")
        tab = breakdown(val, t, lo, hi)
        show_slices(tab.head(9), f"{cls}, validation in-sample, first slices (information only)")
    q0 = c0_q(val)
    c4, plain, grp = S.variants(val, "destroyed", 42)["C0"]
    lo_ref, hi_ref = C.ranges(val.truth_destroyed.values.astype(float), c4, plain, grp, np.arange(len(val)))
    lo0, hi0 = c0_ranges(val, q0)
    check("code_c0_as_pilot", (lo0 == lo_ref).all() and (hi0 == hi_ref).all(),
          f"C0 q {q0:.4f} from all 605; its ranges equal pilot_count_ranges_c4.ranges()")
    pq = pd.read_csv(os.path.join(CT, "E7-results", "step1", "e7_step1_per_question.csv"))
    pq = pq[pq.clean]
    tab = score_questions(pq.image.tolist(), pq["class"].tolist(), pq.truth.tolist(),
                          pq["R11 | count"].tolist(), pq["chain_s42 | count"].tolist())
    say("  validation questions, in-sample (information only):")
    show_questions(tab)
    say("\ncode check passed")
    finish("code_check_log.txt")


# ---------------------------------------------------------------- the test run
def frozen_check():
    for f in FROZEN:
        got = subprocess.run(["git", "show", f"{FREEZE}:{REL}{f}"], cwd=HERE, capture_output=True)
        if got.returncode != 0:
            check(f"frozen_{f}", False, f"not in commit {FREEZE}")
        committed = got.stdout.replace(b"\r\n", b"\n")
        local = open(os.path.join(HERE, f), "rb").read().replace(b"\r\n", b"\n")
        check(f"frozen_{f}", committed == local, f"the same as commit {FREEZE}")
    when = subprocess.run(["git", "log", "-1", "--format=%H %cI", FREEZE], cwd=HERE, capture_output=True, text=True)
    say(f"  freeze commit: {when.stdout.strip()}")


def load_test(test_dir):
    pairs = pd.read_csv(os.path.join(CT, "E6-results", "E6", "test_clean_pairs.csv"))
    maps_dir, masks_dir = os.path.join(test_dir, "r11_tta_maps"), os.path.join(test_dir, "test_masks_4class")
    missing = [a for a, m in zip(pairs.after_image, pairs.mask_file)
               if not (os.path.exists(os.path.join(maps_dir, a)) and os.path.exists(os.path.join(masks_dir, m)))]
    check("test_files_present", not missing and len(pairs) == 2007,
          f"{len(pairs)} clean pairs, {len(missing)} missing a map or a mask")
    cm = np.zeros((4, 4), np.int64)
    rows, bad = [], []
    for a, m, src in zip(pairs.after_image, pairs.mask_file, pairs.source):
        gt = np.array(Image.open(os.path.join(masks_dir, m)))
        r11 = np.array(Image.open(os.path.join(maps_dir, a)))
        if gt.shape != r11.shape or gt.ndim != 2 or gt.max() > 3 or r11.max() > 3:
            bad.append(a)
            continue
        cm += np.bincount(gt.ravel().astype(np.int64) * 4 + r11.ravel(), minlength=16).reshape(4, 4)
        row = dict(image=a, event=P.event_of(a), source=src)
        for cls, v in CLASSES.items():
            row[f"truth_{cls}"] = P.count_blobs(gt == v)
            row[f"r11_{cls}"] = P.count_blobs(r11 == v)
        rows.append(row)
    check("test_files_shape", not bad, f"map and mask the same size, 2-D, classes 0-3 ({len(bad)} bad)")
    df = pd.DataFrame(rows)
    df["hazard"] = df.event.map(P.hazard_of)

    inst = pd.read_csv(os.path.join(CT, "E7-results", "step2", "instances_test.csv"))
    label = inst[[f"logp_{k}_s42" for k in ("intact", "damaged", "destroyed", "none")]].values.argmax(1)
    for cls, idx in GRADER_IDX.items():
        hit = (label == idx) & (inst.area_px.values >= P.MIN_PX)
        per_image = pd.Series(hit, index=inst.image.values).groupby(level=0).sum()
        df[f"grader42_{cls}"] = df.image.map(per_image).fillna(0).astype(int)
    return df, cm


def test_run(test_dir):
    say("H5 step 4: the one test run with the frozen ranges")
    say("\nREPRODUCE FIRST")
    frozen_check()
    df, cm = load_test(test_dir)
    iou = cm[3, 3] / (cm[3, :].sum() + cm[:, 3].sum() - cm[3, 3])
    check("repro_r11_destroyed_iou", round(float(iou), 4) == REPRO_IOU,
          f"{iou:.4f} over {len(df)} clean pairs, expected {REPRO_IOU}")
    by_name = df.source.eq(np.where(df.image.str.contains("_post_disaster"), "xBD", "other"))
    say(f"  source from test_clean_pairs.csv agrees with the file-name rule on {int(by_name.sum())} of {len(df)}")
    counts = {e: int((df.event.str.split("_").str[0] == e).sum()) for e in UNSEEN}
    check("repro_unseen_pairs", counts == UNSEEN, f"{counts}")

    pq = pd.read_csv(os.path.join(CT, "E7-results", "step3b", "counting_per_question.csv"))
    pq = pq[pq.e5_clean].reset_index(drop=True)
    acc = {k: round(100 * pq[f"{k} | correct"].mean(), 2) for k in REPRO_ACC}
    check("repro_question_accuracy", acc == REPRO_ACC and len(pq) == 3514, f"{len(pq)} questions: {acc}")
    pq["cls"] = pq["class"].map(QCLASS)
    on = pq[pq.image.isin(df.image)]
    mine = [int(df.set_index("image").at[i, f"r11_{c}"]) for i, c in zip(on.image, on.cls)]
    same = (on["R11 | count"].astype(int).values == np.array(mine)).mean()
    check("repro_class_codes", same == 1.0,
          f"R11 | count equals the R11 blob count of the class on {same:.3f} of the {len(on)} clean questions "
          f"whose photo is a clean pair (1 intact, 2 damaged, 3 destroyed)")

    finish("repro_log.txt")
    with open(os.path.join(OUT, STARTED), "w", encoding="utf-8") as fh:
        fh.write("the one test run started after every reproduction check passed (repro_log.txt)\n")
    STATE["log"] = "run_log.txt"
    say("\nTHE ONE RUN (photo level, 2,007 clean test pairs)")
    val = S.load_counts()
    q0 = c0_q(val)
    out = df[["image", "event", "hazard", "source"]].copy()
    summary, expect = {}, []
    for cls, variant in SHIP.items():
        t = df[f"truth_{cls}"].values.astype(float)
        lo, hi, note = photo_ranges(df, cls)
        tab = breakdown(df, t, lo, hi)
        tab.to_csv(os.path.join(OUT, f"coverage_{cls}.csv"), index=False)
        show_slices(tab, f"{cls} ({variant}): coverage all / >=1 (n) / >=5; median width all / >=1; none found")
        a = tab.iloc[0]
        summary[cls] = {"variant": variant, **{k: (v.item() if hasattr(v, "item") else v)
                                               for k, v in a.drop(["slice", "name"]).items()}}
        for col in ("truth", "r11", "grader42"):
            out[f"{cls}_{col}"] = df[f"{col}_{cls}"]
        out[f"{cls}_low"], out[f"{cls}_high"], out[f"{cls}_note"] = lo.astype(int), hi.astype(int), note
        out[f"{cls}_inside"] = (t >= lo) & (t <= hi)
        say(f"  zero case: {a.none_found} 'none found' photos, {a.none_found_hiding} hide some "
            f"({a.none_found_hiding / max(a.none_found, 1):.3f}); {a.none_found_buildings_hidden} of "
            f"{a.buildings} {cls} buildings ({a.none_found_buildings_hidden / max(a.buildings, 1):.3f})")
        keep = a.cover_all >= 0.85
        if cls == "destroyed":
            lo0, hi0 = c0_ranges(df, q0)
            c0 = summarise(df, t, lo0, hi0)
            summary["destroyed"]["C0"] = c0
            say(f"  C0 (q {q0:.3f} from validation): all {c0['cover_all']:.3f}, >=1 {c0['cover_ge1']:.3f}, "
                f"quake >=1 {c0['cover_quake_ge1']:.3f}, >=5 {c0['cover_ge5']:.3f}, median width {c0['med_w_all']}")
            expect += [
                ("destroyed", "1. overall coverage 0.85 to 0.95", f"{a.cover_all:.3f}", 0.85 <= a.cover_all <= 0.95),
                ("destroyed", "2. quake >=1: G beats C0 by at least 0.15",
                 f"G {a.cover_quake_ge1:.3f}, C0 {c0['cover_quake_ge1']:.3f}",
                 a.cover_quake_ge1 - c0["cover_quake_ge1"] >= 0.15),
                ("destroyed", "3. >=5 destroyed: G beats C0", f"G {a.cover_ge5:.3f}, C0 {c0['cover_ge5']:.3f}",
                 a.cover_ge5 > c0["cover_ge5"]),
                ("destroyed", "4. median width at most 4", f"{a.med_w_all}", a.med_w_all <= 4),
                ("destroyed", "5. five unseen events", "reported", None),
                ("destroyed", "6. zero case", f"{a.none_found_hiding} of {a.none_found} hide some", None),
                ("destroyed", "7. coverage on photos with >=1", f"{a.cover_ge1:.3f} ({a.n_ge1} photos)", None),
                ("destroyed", "keep rule: overall coverage at least 0.85", f"{a.cover_all:.3f}", keep)]
        else:
            expect += [
                ("damaged", "1. overall coverage 0.85 to 0.95", f"{a.cover_all:.3f} (>=1: {a.cover_ge1:.3f})",
                 0.85 <= a.cover_all <= 0.95),
                ("damaged", "2. median width at most 5", f"{a.med_w_all}", a.med_w_all <= 5),
                ("damaged", "3. 'none found' does not appear", f"{a.none_found} photos", a.none_found == 0),
                ("damaged", "keep rule: overall coverage at least 0.85", f"{a.cover_all:.3f}", keep)]
    out.to_csv(os.path.join(OUT, "photo_ranges_test.csv"), index=False)

    say("\nTHE ONE RUN (question level, Part 2, 3,514 clean test questions; the O2 score)")
    qt = score_questions(pq.image.tolist(), pq.cls.tolist(), pq.truth.tolist(),
                         pq["R11 | count"].tolist(), pq["chain_s42 | count"].tolist())
    qt.to_csv(os.path.join(OUT, "questions_test.csv"), index=False)
    show_questions(qt)
    q_all = qt.set_index("questions")
    expect += [
        ("questions", "1. our coverage 0.85 to 0.95", f"{q_all.at['all', 'ours_cover']:.3f}",
         0.85 <= q_all.at["all", "ours_cover"] <= 0.95),
        ("questions", "2. at least 2x narrower than blind overall, narrower on each class",
         ", ".join(f"{k} {q_all.at[k, 'blind_over_ours']:.2f}x" for k in ("all", "intact", "damaged", "destroyed")),
         q_all.at["all", "blind_over_ours"] >= 2 and all(q_all.at[k, "blind_over_ours"] > 1
                                                        for k in ("intact", "damaged", "destroyed")))]
    summary["questions"] = qt.to_dict(orient="records")

    ex = pd.DataFrame(expect, columns=["part", "expectation", "result", "met"])
    ex["met"] = ex.met.map({True: "met", False: "not met", None: "reported"})
    ex.to_csv(os.path.join(OUT, "expectations.csv"), index=False)
    say("\nEXPECTATIONS (plan section 7, fixed before the run)")
    for _, r in ex.iterrows():
        say(f"  [{r.met:8s}] {r.part:9s} {r.expectation}: {r.result}")
    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, default=float)
    say("\ndone; wrote step4_results/")
    finish("run_log.txt")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if ARGS.code_check:
        code_check()
    else:
        if os.path.exists(os.path.join(OUT, STARTED)):
            raise SystemExit(f"step4_results/{STARTED} exists: the one test run has started once already")
        test_run(ARGS.test_dir)
