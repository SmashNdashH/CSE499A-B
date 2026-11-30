"""H5 step 3, validation only: write ranges.json and question_ranges.json, then check them. No test file is read.

    python step3_build.py

CPU only, about a minute. Reads only validation files:
  through step2_validation.load_counts(), the same files as step 2:
    Champion_Task/E1-results/E1/gt/, Champion_Task/R16-results/R16/R11_tta/,
    Champion_Task/R16c-results/step5/instances_val.csv, Champion_Task/R16c-results/step5b/instances_val.csv,
    Champion_Task/E5-results/E5/leaked_pairs_40.csv
  Champion_Task/E7-results/step1/e7_step1_per_question.csv   the validation counting questions (Part 2)
  step2_results/                                             step 2's outputs, to check against
Writes ranges.json and question_ranges.json next to this file, and step3_results/:
  run_log.txt, checks.json, ranges_val_per_photo.csv (every validation photo's frozen ranges, in-sample).

The frozen choices:
  destroyed  G, the variant step 2's rule picked under all three grader seeds;
  damaged    G2, by Abrar's answer of 30 Nov (option ii): rule 2's width limit is 5 for damaged instead of 3, decided
             after seeing step 2's numbers; rules 3 and 4 are unchanged. This script applies that rule to step 2's
             part1.csv and stops if it doesn't pick G2.
"""
import io
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = sys.argv[:1]
import count_ranges as R              # noqa: E402  the frozen function
import pilot_count_ranges as P        # noqa: E402  q_hat, event_of, hazard_of, ALPHA
import pilot_count_ranges_c4 as C     # noqa: E402  ranges (the reference), REPEATS
import step2_validation as S          # noqa: E402  load_counts, variants, masks, zero_case, COLS

CT = P.CT
STEP2 = os.path.join(HERE, "step2_results")
OUT = os.path.join(HERE, "step3_results")
DATE = "2026-11-30"
BUSY_AT = 3
WIDE = 10
SPEC = {"destroyed": {"variant": "G", "groups": ["hazard", "busy"]},
        "damaged": {"variant": "G2", "groups": ["source", "busy"]}}
WIDTH_LIMIT = {"destroyed": 3, "damaged": 5}     # rule 2's median-width limit; damaged by Abrar's option (ii)
COVERAGE_FLOOR = 0.88                            # rule 2's overall-coverage floor, unchanged
PART2_PLAN = {  # plan section 5, Part 2, as printed: blind cover, blind width, our cover, our width, ratio
    "all": (0.913, 60.7, 0.908, 19.3, 3.15), "intact": (0.907, 95.9, 0.906, 22.6, 4.24),
    "damaged": (0.919, 60.6, 0.907, 14.9, 4.05), "destroyed": (0.921, 24.2, 0.914, 15.5, 1.56),
    "truth>=20": (0.767, 95.9, 0.837, 48.6, 1.97)}
INPUTS = ["Champion_Task/E1-results/E1/gt/", "Champion_Task/R16-results/R16/R11_tta/",
          "Champion_Task/R16c-results/step5/instances_val.csv",
          "Champion_Task/E5-results/E5/leaked_pairs_40.csv"]
LOG = io.StringIO()
CHECKS = {}


def say(text=""):
    print(text)
    LOG.write(text + "\n")


def check(name, ok, detail=""):
    CHECKS[name] = {"passed": bool(ok), "detail": detail}
    say(f"  [{'PASS' if ok else 'FAIL'}] {name}{': ' + detail if detail else ''}")
    if not ok:
        finish()
        sys.exit(1)


def finish():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "run_log.txt"), "w", encoding="utf-8") as fh:
        fh.write(LOG.getvalue())
    with open(os.path.join(OUT, "checks.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECKS, fh, indent=2)


def choose(tab, width_limit):
    """Step 2's rule (README, 'The choosing rule'), with the width limit as a parameter."""
    tab = tab.set_index("variant")
    keep = [v for v in S.RULE_VARIANTS if tab.loc[v, "all"] >= COVERAGE_FLOOR and tab.loc[v, "med_w"] <= width_limit]
    if not keep:
        return None
    best = max(keep, key=lambda v: tab.loc[v, "ge5"])
    near = [v for v in keep if tab.loc[best, "ge5"] - tab.loc[v, "ge5"] <= 0.02]
    fewest = min(tab.loc[v, "groups"] for v in near)
    return max((v for v in near if tab.loc[v, "groups"] == fewest), key=lambda v: tab.loc[v, "ge5"])


def photo_arrays(df, cls):
    t = df[f"truth_{cls}"].astype(int).tolist()
    r = df[f"r11_{cls}"].astype(int).tolist()
    g = df[f"grader42_{cls}"].astype(int).tolist()
    src, hz = df.source.astype(str).tolist(), df.hazard.astype(str).tolist()
    centre = [R.centre_of(a, b, s) for a, b, s in zip(r, g, src)]
    s = [R.scale(a, b) for a, b in zip(r, g)]
    keys = [R.group_key(SPEC[cls]["groups"], a, b, x, h, BUSY_AT) for a, b, x, h in zip(r, g, src, hz)]
    return t, r, g, src, hz, centre, s, keys


# ---------------------------------------------------------------- per photo
def build_photo_ranges(df, p1):
    say("PER PHOTO: ranges.json")
    # the choice, re-derived from step 2's part1.csv
    for cls in SPEC:
        picks = {seed: choose(p1[(p1.cls == cls) & (p1.seed == seed)], WIDTH_LIMIT[cls]) for seed in (42, 43, 44)}
        say(f"  {cls}: width limit {WIDTH_LIMIT[cls]}, coverage floor {COVERAGE_FLOOR}: the rule picks "
            f"{picks[42]} (seed 42); by seed {picks}")
        check(f"choice_{cls}", picks[42] == SPEC[cls]["variant"], f"expected {SPEC[cls]['variant']}, got {picks[42]}")
        SPEC[cls]["by_seed"] = {str(k): v for k, v in picks.items()}

    classes = {}
    for cls, spec in SPEC.items():
        t, r, g, src, hz, centre, s, keys = photo_arrays(df, cls)
        table = R.calibrate(t, centre, s, keys, P.ALPHA)
        row = p1[(p1.cls == cls) & (p1.seed == 42) & (p1.variant == spec["variant"])].iloc[0]
        chosen_by = ("step 2's rule (README, 'The choosing rule'), fixed before step 2 ran; the same pick under "
                     "grader seeds 42, 43 and 44" if cls == "destroyed" else
                     "Abrar's answer of 30 Nov, option (ii): step 2's rule with a median-width limit of 5 instead of "
                     "3 for damaged, decided after seeing step 2's numbers; the 0.88 coverage floor and rules 3 and 4 "
                     "unchanged")
        classes[cls] = {
            "variant": spec["variant"], "groups": spec["groups"], "chosen_by": chosen_by,
            "decided_after_seeing_the_numbers": cls == "damaged",
            "rule_pick_by_grader_seed": spec["by_seed"],
            "validation_300_splits": {c: float(row[c]) for c in S.COLS},
            "validation_columns": "all 605 / >=1 / quake >=1 / quake >=10 / >=5 / other source >=1 / median width; "
                                  "mean over 300 random 50/50 splits (step2_results/part1.csv)",
            "q_pooled": table["q_pooled"], "q": table["q"]}
        small = [k for k, v in table["q"].items() if v["q"] is None]
        say(f"  {cls} ({spec['variant']}): {len(table['q'])} groups, pooled q {table['q_pooled']:.3f}; "
            + ", ".join(f"{k} {v['q']:.3f} (n {v['n']})" for k, v in table["q"].items() if v["q"] is not None)
            + (f"; too small, pooled q: {', '.join(f'{k} (n {table['q'][k]['n']})' for k in small)}" if small else ""))

    spec_json = {
        "what": "H5 honest count ranges, per photo: the q of each calibration group, read by count_ranges.count_range()",
        "task": "H5 step 3", "date": DATE,
        "frozen": "committed before any test file is opened (Abrar's rule of 24 Nov)",
        "alpha": P.ALPHA, "scale": R.SCALE, "busy_at": BUSY_AT, "check_by_eye_above": WIDE,
        "centre": "C4's count: R11's on xBD photos, the grader's (seed 42) on all others",
        "count_rule": "8-connected blobs of the class in R11's map (and in the true mask), at least 20 pixels; "
                      "SAM 3 outlines the grader gives the class, at least 20 pixels",
        "small_groups": "a group with fewer than 9 calibration photos, or one never seen, uses q_pooled",
        "calibration": {"photos": int(len(df)), "set": "the 605 clean validation photos (E5's 40 leaked pairs left out)",
                        "inputs": INPUTS + ["Champion_Task/R16c-results/step5b/instances_val.csv (seed check only)"]},
        "classes": classes}
    with open(os.path.join(HERE, "ranges.json"), "w", encoding="utf-8") as fh:
        json.dump(spec_json, fh, indent=2)
    R._loaded.clear()


def check_photo_ranges(df, p1, zc2):
    say("\nPER PHOTO: checks")
    rows = {}
    for cls, spec in SPEC.items():
        t, r, g, src, hz, centre, s, keys = photo_arrays(df, cls)
        n = len(t)
        # A. the frozen function gives exactly the pilot's ranges, calibrated on all 605
        ref_c, ref_s, ref_g = S.variants(df, cls, 42)[spec["variant"]]
        lo_ref, hi_ref = C.ranges(np.array(t, float), ref_c, ref_s, ref_g, np.arange(n))
        out = [R.count_range(a, b, x, h, cls) for a, b, x, h in zip(r, g, src, hz)]
        same = all(o[1] == lo and o[2] == hi for o, lo, hi in zip(out, lo_ref, hi_ref))
        check(f"A_{cls}_same_as_pilot", same, f"{n} photos, count_range() against pilot_count_ranges_c4.ranges()")
        check(f"A_{cls}_centre_inside", all(o[1] <= o[0] <= o[2] for o in out), "the range contains C4's count")

        # B. the function's own calibration, over step 2's 300 splits, reproduces step 2's coverage exactly
        tt = np.array(t, float)
        _, ms = S.masks(df, cls)
        rng = np.random.default_rng(0)
        res = []
        for _ in range(C.REPEATS):
            perm = rng.permutation(n)
            cal, chk = perm[: n // 2], perm[n // 2:]
            table = R.calibrate([t[i] for i in cal], [centre[i] for i in cal], [s[i] for i in cal],
                                [keys[i] for i in cal], P.ALPHA)
            lohi = np.array([R.bounds(centre[i], R.q_of(table, keys[i]), s[i]) for i in range(n)], float)
            hit = (tt >= lohi[:, 0]) & (tt <= lohi[:, 1])
            res.append([hit[chk].mean()] + [hit[chk[m[chk]]].mean() if m[chk].any() else np.nan for m in ms]
                       + [np.median((lohi[:, 1] - lohi[:, 0])[chk])])
        mine = np.nanmean(np.array(res), axis=0)
        ref = p1[(p1.cls == cls) & (p1.seed == 42) & (p1.variant == spec["variant"])].iloc[0]
        diff = max(abs(mine[j] - ref[c]) for j, c in enumerate(S.COLS))
        check(f"B_{cls}_reproduces_step2", diff < 1e-9,
              f"{spec['variant']}: " + " / ".join(f"{v:.3f}" for v in mine) + f"; largest difference {diff:.1e}")

        # C. the zero case: "none found" on validation
        z = S.zero_case(df, cls, spec["variant"])
        zero = [o for o, tv in zip(out, t) if o[1] == 0 and o[2] == 0]
        hiding = sorted((tv for o, tv in zip(out, t) if o[1] == 0 and o[2] == 0 and tv > 0), reverse=True)
        same_z = len(zero) == z["all605_zero_ranges"] and len(hiding) == z["all605_zero_hiding"]
        check(f"C_{cls}_zero_case", same_z,
              f"check halves: {z['check_half_zero_ranges']:.0f} '0 to 0' per half, {z['check_half_share_hiding']:.3f} "
              f"hide some, {z['check_half_share_of_all_buildings']:.3f} of all {cls} buildings; calibrated on all 605: "
              f"{len(hiding)} of {len(zero)} hide some, true counts {' '.join(map(str, hiding))}")
        if cls == "destroyed":
            prev = zc2[zc2.cls == "destroyed"].iloc[0]
            check("C_destroyed_zero_case_as_step2",
                  abs(z["check_half_share_hiding"] - prev.check_half_share_hiding) < 1e-12
                  and z["all605_zero_hiding"] == prev.all605_zero_hiding, "the same as step2_results/zero_case.csv")
        SPEC[cls]["zero_case"] = z

        # the paired width (in-sample, illustration): photos with >=1 of the class, and quake photos with >=1
        w = np.array([o[2] - o[1] for o in out], float)
        pos = tt > 0
        qk = pos & (df.hazard == "quake").values
        SPEC[cls]["width_in_sample"] = {"all": float(np.median(w)), "ge1": float(np.median(w[pos])),
                                        "quake_ge1": float(np.median(w[qk]))}
        say(f"  {cls}: in-sample median width: all {np.median(w):.1f}, photos with >=1 {np.median(w[pos]):.1f}, "
            f"quake photos with >=1 {np.median(w[qk]):.1f} ({int(qk.sum())} photos)")
        for col, vals in (("truth", t), ("r11", r), ("grader_s42", g)):
            rows[f"{cls}_{col}"] = vals
        rows[f"{cls}_centre"] = [o[0] for o in out]
        rows[f"{cls}_low"] = [o[1] for o in out]
        rows[f"{cls}_high"] = [o[2] for o in out]
        rows[f"{cls}_note"] = [o[3] for o in out]
        rows[f"{cls}_inside"] = [o[1] <= tv <= o[2] for o, tv in zip(out, t)]
    per = pd.concat([df[["image", "event", "hazard", "source"]].reset_index(drop=True), pd.DataFrame(rows)], axis=1)
    os.makedirs(OUT, exist_ok=True)
    per.to_csv(os.path.join(OUT, "ranges_val_per_photo.csv"), index=False)


# ---------------------------------------------------------------- per question (the O2 score)
def questions():
    pq = pd.read_csv(os.path.join(CT, "E7-results", "step1", "e7_step1_per_question.csv"))
    pq = pq[pq.clean].reset_index(drop=True)
    src = np.where(pq.image.str.contains("_post_disaster"), "xBD", "other").tolist()
    hz = pq.image.map(P.event_of).map(P.hazard_of).astype(str).tolist()
    cls = pq["class"].astype(str).tolist()
    t = pq.truth.astype(float).tolist()
    r = pq["R11 | count"].astype(int).tolist()
    g = pq["chain_s42 | count"].astype(int).tolist()
    return pq, src, hz, cls, t, r, g


def blind_table(t, src, hz, cls, idx):
    """The blind rule calibrated on rows idx, as in pilot_count_ranges_c4.part2: centre = the group's median truth
    (class x source x hazard), or the class x source median when the group has fewer than 9 rows; then q by group."""
    member, fallback = {}, {}
    for i in idx:
        member.setdefault(f"{cls[i]}|{src[i]}|{hz[i]}", []).append(t[i])
        fallback.setdefault(f"{cls[i]}|{src[i]}", []).append(t[i])
    fallback_centre = {k: float(np.median(v)) for k, v in fallback.items()}

    def centre(i):
        k = f"{cls[i]}|{src[i]}|{hz[i]}"
        v = member.get(k, [])
        return float(np.median(v)) if len(v) >= 9 else fallback_centre[f"{cls[i]}|{src[i]}"]

    keys = [f"{cls[i]}|{src[i]}|{hz[i]}" for i in idx]
    cents = [centre(i) for i in idx]
    table = R.calibrate([t[i] for i in idx], cents, [1.0] * len(idx), keys, P.ALPHA)
    groups = {}
    for k, v in table["q"].items():
        groups[k] = {"n": v["n"], "centre": float(np.median(member[k])) if v["q"] is not None else None, "q": v["q"]}
    return {"q_pooled": table["q_pooled"], "fallback_centre": fallback_centre, "groups": groups}


def blind_apply(table, src, hz, cls, i):
    e = table["groups"].get(f"{cls[i]}|{src[i]}|{hz[i]}")
    if e is not None and e["q"] is not None:
        return R.bounds(e["centre"], e["q"], 1.0)
    return R.bounds(table["fallback_centre"][f"{cls[i]}|{src[i]}"], table["q_pooled"], 1.0)


def build_and_check_questions():
    say("\nPER QUESTION: question_ranges.json (the O2 score only, never for reports)")
    pq, src, hz, cls, t, r, g = questions()
    n = len(t)
    centre = [R.centre_of(a, b, x) for a, b, x in zip(r, g, src)]
    s = [R.scale(a, b) for a, b in zip(r, g)]
    keys = [f"{c}|{x}" for c, x in zip(cls, src)]
    ours = R.calibrate(t, centre, s, keys, P.ALPHA)
    blind = blind_table(t, src, hz, cls, range(n))
    say(f"  {n} clean validation questions; ours: " + ", ".join(f"{k} {v['q']:.3f}" for k, v in ours["q"].items()))
    with open(os.path.join(HERE, "question_ranges.json"), "w", encoding="utf-8") as fh:
        json.dump({"what": "H5 Part 2, the option-free counting score: q per group for count_ranges.question_range() "
                           "and the blind rule for count_ranges.blind_question_range(). For the O2 score only, never "
                           "for reports: the benchmark's true answers are always at least 1",
                   "task": "H5 step 3", "date": DATE,
                   "frozen": "committed before any test file is opened (Abrar's rule of 24 Nov)",
                   "alpha": P.ALPHA, "scale": R.SCALE,
                   "calibration": {"questions": n,
                                   "by_class": {k: int(v) for k, v in pd.Series(cls).value_counts().items()},
                                   "set": "the clean validation counting questions of E7 step 1",
                                   "inputs": ["Champion_Task/E7-results/step1/e7_step1_per_question.csv"]},
                   "ours": {"centre": "C4's count: R11's on xBD photos, the grader's (seed 42) on the others",
                            "groups": ["class", "source"], **ours},
                   "blind": {"what": "never sees the photo; knows the class, the source and the hazard; centre = the "
                                     "group's median true answer, or the class x source median below 9 questions",
                             "groups": ["class", "source", "hazard"], **blind}}, fh, indent=2)
    R._loaded.clear()

    # D. the frozen functions give exactly the pilot's ranges, calibrated on all questions
    tt = np.array(t)
    c4 = np.array(centre, float)
    lo_o, hi_o = C.ranges(tt, c4, np.array(s), np.array(keys), np.arange(n))
    mine_o = [R.question_range(a, b, x, c) for a, b, x, c in zip(r, g, src, cls)]
    check("D_ours_same_as_pilot", all(m[1] == lo and m[2] == hi for m, lo, hi in zip(mine_o, lo_o, hi_o)),
          f"{n} questions")
    bg = np.array([f"{c}|{x}|{h}" for c, x, h in zip(cls, src, hz)])
    bc = np.zeros(n)
    for k in np.unique(bg):
        m = bg == k
        cm = np.flatnonzero(m)
        if len(cm) < 9:
            cm = np.flatnonzero(np.array(keys) == keys[int(np.flatnonzero(m)[0])])
        bc[m] = np.median(tt[cm])
    lo_b, hi_b = C.ranges(tt, bc, np.ones(n), bg, np.arange(n))
    mine_b = [R.blind_question_range(x, h, c) for x, h, c in zip(src, hz, cls)]
    check("D_blind_same_as_pilot", all(m[1] == lo and m[2] == hi for m, lo, hi in zip(mine_b, lo_b, hi_b)),
          f"{n} questions")

    # E. the same 300 splits reproduce the plan's Part 2 table
    sel = {"all": np.ones(n, bool), "intact": np.array(cls) == "intact", "damaged": np.array(cls) == "damaged",
           "destroyed": np.array(cls) == "destroyed", "truth>=20": tt >= 20}
    acc = {"blind": [], "ours": []}
    rng = np.random.default_rng(0)
    for _ in range(C.REPEATS):
        perm = rng.permutation(n)
        cal, chk = perm[: n // 2], perm[n // 2:]
        o_tab = R.calibrate([t[i] for i in cal], [centre[i] for i in cal], [s[i] for i in cal],
                            [keys[i] for i in cal], P.ALPHA)
        b_tab = blind_table(t, src, hz, cls, cal)
        lo_hi = {"ours": np.array([R.bounds(centre[i], R.q_of(o_tab, keys[i]), s[i]) for i in range(n)], float),
                 "blind": np.array([blind_apply(b_tab, src, hz, cls, i) for i in range(n)], float)}
        for name, lh in lo_hi.items():
            hit = (tt >= lh[:, 0]) & (tt <= lh[:, 1])
            acc[name].append([v for k in sel for v in (hit[chk[sel[k][chk]]].mean(),
                                                       np.median((lh[:, 1] - lh[:, 0])[chk[sel[k][chk]]]))])
    b, o = np.array(acc["blind"]).mean(0), np.array(acc["ours"]).mean(0)
    say(f"  {'questions':10s} {'blind cover':>11s} {'blind width':>11s} {'our cover':>9s} {'our width':>9s} {'blind/ours':>10s}")
    worst = 0.0
    for j, k in enumerate(sel):
        got = (round(b[2 * j], 3), round(b[2 * j + 1], 1), round(o[2 * j], 3), round(o[2 * j + 1], 1),
               round(b[2 * j + 1] / o[2 * j + 1], 2))
        worst = max(worst, max(abs(x - y) for x, y in zip(got, PART2_PLAN[k])))
        say(f"  {k:10s} {got[0]:11.3f} {got[1]:11.1f} {got[2]:9.3f} {got[3]:9.1f} {got[4]:9.2f}x")
    check("E_part2_reproduces_plan", worst < 1e-9, "the plan's section 5, Part 2, at its printed rounding")


def main():
    say(f"H5 step 3, {DATE}: validation only, no test file read")
    df = S.load_counts()
    prev = pd.read_csv(os.path.join(STEP2, "counts_val.csv"))
    check("counts_as_step2", df.reset_index(drop=True).astype(str).equals(prev[df.columns].astype(str)),
          f"{len(df)} photos, the same counts as step2_results/counts_val.csv")
    p1 = pd.read_csv(os.path.join(STEP2, "part1.csv"))
    zc2 = pd.read_csv(os.path.join(STEP2, "zero_case.csv"))
    build_photo_ranges(df, p1)
    check_photo_ranges(df, p1, zc2)
    build_and_check_questions()
    say("\nSELF-TEST (count_ranges.py, the plan's five worked examples)")
    ok = R.selftest()
    check("F_selftest", ok)
    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump({cls: {"variant": v["variant"], "by_seed": v["by_seed"], "zero_case": v["zero_case"],
                         "width_in_sample": v["width_in_sample"]} for cls, v in SPEC.items()}, fh, indent=2,
                  default=float)
    say("\nall checks passed; wrote ranges.json, question_ranges.json and step3_results/")
    finish()


if __name__ == "__main__":
    main()
