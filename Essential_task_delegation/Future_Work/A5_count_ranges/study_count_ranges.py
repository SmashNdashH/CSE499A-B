"""
A5: Validation-only study of count-range grouping, scaling, asymmetric bounds,
and final 3-grader ensemble (step 9) counts on the 605 clean validation photos.

CPU only. Reads NO test file. Leaves Tamanna_task_2/Plan_3 untouched.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
A5_DIR = Path(__file__).resolve().parent
RESULTS_DIR = A5_DIR / "results"

COUNTS_VAL_CSV = REPO_ROOT / "Essential_task_delegation" / "Tamanna_task_2" / "Plan_3" / "step2_results" / "counts_val.csv"
STEP9_INST_CSV = REPO_ROOT / "Essential_task_delegation" / "Champion_Task" / "R16c-results" / "step9" / "step9" / "instances_val_step9.csv"
STEP9_CAL_JSON = REPO_ROOT / "Essential_task_delegation" / "Champion_Task" / "R16c-results" / "step9" / "step9" / "calibration.json"

ALPHA = 0.10
REPEATS = 300
MIN_PX = 20

# Plan 3 published benchmarks (seed 42, 300 random 50/50 splits, seed 0)
EXPECTED_DESTROYED = {
    "C0": [0.904, 0.725, 0.613, 0.211, 0.580, 0.561, 1.4],
    "C1": [0.920, 0.759, 0.794, 0.788, 0.700, 0.730, 2.0],
    "G": [0.920, 0.776, 0.836, 0.997, 0.777, 0.851, 2.1],
    "G2": [0.916, 0.753, 0.841, 1.000, 0.731, 0.855, 1.8],
    "G3": [0.921, 0.778, 0.836, 0.997, 0.781, 0.851, 2.1],
}
EXPECTED_DAMAGED = {
    "C0": [0.910, 0.837, 0.706, 0.340, 0.756, 0.702, 3.2],
    "C1": [0.920, 0.847, 0.711, 0.353, 0.816, 0.733, 3.1],
    "G": [0.933, 0.867, 0.887, 0.821, 0.862, 0.893, 4.5],
    "G2": [0.931, 0.865, 0.873, 0.789, 0.854, 0.880, 3.9],
    "G3": [0.931, 0.867, 0.887, 0.821, 0.861, 0.879, 4.5],
}


def q_hat(scores: np.ndarray, alpha: float = ALPHA) -> float:
    """Finite-sample split conformal quantile ceil((1-alpha)*(n+1))/n; inf if group too small."""
    n = len(scores)
    k = math.ceil((1.0 - alpha) * (n + 1))
    if k > n:
        return float("inf")
    return float(np.sort(scores)[k - 1])


def ranges_sym(t: np.ndarray, centre: np.ndarray, scale: np.ndarray, groups: np.ndarray, cal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    score = np.abs(t - centre) / scale
    pooled = q_hat(score[cal], ALPHA)
    q = np.full(len(t), pooled, dtype=float)
    for g in np.unique(groups):
        cg = cal[groups[cal] == g]
        qg = q_hat(score[cg], ALPHA) if len(cg) else float("inf")
        q[groups == g] = qg if np.isfinite(qg) else pooled
    lo = np.maximum(0.0, np.ceil(centre - q * scale - 1e-9))
    hi = np.floor(centre + q * scale + 1e-9)
    return lo, hi


def ranges_asym(t: np.ndarray, centre: np.ndarray, scale: np.ndarray, groups: np.ndarray, cal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Two-sided asymmetric split conformal bounds at alpha/2 on each side."""
    s_lo = (centre - t) / scale  # positive when centre overcounts
    s_hi = (t - centre) / scale  # positive when centre undercounts
    half_a = ALPHA / 2.0
    p_lo = q_hat(s_lo[cal], half_a)
    p_hi = q_hat(s_hi[cal], half_a)
    ql = np.full(len(t), p_lo, dtype=float)
    qh = np.full(len(t), p_hi, dtype=float)
    for g in np.unique(groups):
        cg = cal[groups[cal] == g]
        if len(cg):
            v_lo = q_hat(s_lo[cg], half_a)
            v_hi = q_hat(s_hi[cg], half_a)
            ql[groups == g] = v_lo if np.isfinite(v_lo) else p_lo
            qh[groups == g] = v_hi if np.isfinite(v_hi) else p_hi
    lo = np.maximum(0.0, np.ceil(centre - ql * scale - 1e-9))
    hi = np.maximum(lo, np.floor(centre + qh * scale + 1e-9))
    return lo, hi


def compute_e9_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Reconstruct E9 (final 3-grader ResNet-50 averaged calibrated probabilities) counts on 605 val photos."""
    inst = pd.read_csv(STEP9_INST_CSV)
    cal = json.loads(STEP9_CAL_JSON.read_text(encoding="utf-8"))
    keys = ["intact", "damaged", "destroyed", "none"]
    bias_names = ["Intact", "Damaged", "Destroyed", "None"]

    probs_sum = np.zeros((len(inst), 4), dtype=np.float64)
    for seed in ("42", "43", "44"):
        logp = inst[[f"logp_{k}_s{seed}" for k in keys]].to_numpy(dtype=np.float64)
        bias = np.array([cal[seed]["bias"][bn] for bn in bias_names], dtype=np.float64)
        logits = logp + bias
        logits -= logits.max(axis=1, keepdims=True)
        p = np.exp(logits)
        p /= p.sum(axis=1, keepdims=True)
        probs_sum += p
    avg_p = probs_sum / 3.0
    pred = avg_p.argmax(axis=1)

    out = df.copy()
    for cls, idx in (("damaged", 1), ("destroyed", 2)):
        hit = (pred == idx) & (inst["area_px"].to_numpy() >= MIN_PX)
        per_img = pd.Series(hit, index=inst["image"].to_numpy()).groupby(level=0).sum()
        out[f"e9_grader_{cls}"] = out["image"].map(per_img).fillna(0).astype(int)
    return out


def eval_variant(
    t: np.ndarray,
    centre: np.ndarray,
    scale: np.ndarray,
    groups: np.ndarray,
    masks: list[np.ndarray],
    events: np.ndarray,
    asym: bool = False,
) -> dict[str, float]:
    fn = ranges_asym if asym else ranges_sym
    rng = np.random.default_rng(0)
    splits = []
    for _ in range(REPEATS):
        perm = rng.permutation(len(t))
        cal, chk = perm[: len(t) // 2], perm[len(t) // 2 :]
        lo, hi = fn(t, centre, scale, groups, cal)
        hit = (t >= lo) & (t <= hi)
        w = hi - lo
        row = [hit[chk].mean()] + [
            hit[chk[m[chk]]].mean() if m[chk].any() else np.nan for m in masks
        ] + [float(np.median(w[chk])), float(np.median(w[chk[masks[0][chk]]])) if masks[0][chk].any() else np.nan]
        splits.append(row)
    m_spl = np.nanmean(np.array(splits), axis=0)

    # 24-event leave-one-event-out
    hit_loeo = np.zeros(len(t), dtype=bool)
    w_loeo = np.zeros(len(t), dtype=float)
    for ev in np.unique(events):
        out = events == ev
        lo, hi = fn(t, centre, scale, groups, np.flatnonzero(~out))
        hit_loeo[out] = (t[out] >= lo[out]) & (t[out] <= hi[out])
        w_loeo[out] = (hi - lo)[out]

    pos = masks[0]
    quake_pos = masks[1]
    return {
        "groups": int(len(np.unique(groups))),
        "all": float(m_spl[0]),
        "ge1": float(m_spl[1]),
        "quake_ge1": float(m_spl[2]),
        "quake_ge10": float(m_spl[3]),
        "ge5": float(m_spl[4]),
        "other_ge1": float(m_spl[5]),
        "med_w": float(m_spl[6]),
        "med_w_ge1": float(m_spl[7]),
        "loeo_all": float(hit_loeo.mean()),
        "loeo_ge1": float(hit_loeo[pos].mean()),
        "loeo_quake_ge1": float(hit_loeo[quake_pos].mean()) if quake_pos.any() else float("nan"),
        "loeo_med_w": float(np.median(w_loeo)),
        "loeo_med_w_ge1": float(np.median(w_loeo[pos])),
    }


def build_candidates(df: pd.DataFrame, cls: str) -> list[tuple[str, str, np.ndarray, np.ndarray, np.ndarray, bool]]:
    r = df[f"r11_{cls}"].to_numpy(dtype=float)
    g42 = df[f"grader42_{cls}"].to_numpy(dtype=float)
    ge9 = df[f"e9_grader_{cls}"].to_numpy(dtype=float)
    src = df["source"].to_numpy(dtype=str)
    hz = df["hazard"].to_numpy(dtype=str)

    c4_s42 = np.where(src == "xBD", r, g42)
    c4_e9 = np.where(src == "xBD", r, ge9)

    plain_42 = np.sqrt(c4_s42) + 1.0
    second_42 = np.sqrt(np.maximum(r, g42)) + 1.0 + np.abs(r - g42)
    half_42 = np.sqrt(np.maximum(r, g42)) + 1.0 + 0.5 * np.abs(r - g42)
    src_scale_42 = np.where(src == "xBD", np.sqrt(r) + 1.0, second_42)

    second_e9 = np.sqrt(np.maximum(r, ge9)) + 1.0 + np.abs(r - ge9)
    src_scale_e9 = np.where(src == "xBD", np.sqrt(r) + 1.0, second_e9)

    busy_42 = np.where(np.maximum(r, g42) >= 3, "busy", "calm")
    busy_e9 = np.where(np.maximum(r, ge9) >= 3, "busy", "calm")
    busy_c4 = np.where(c4_s42 >= 3, "busy", "calm")

    hzb_42 = np.char.add(hz, busy_42)
    srcb_42 = np.char.add(src, busy_42)
    hzbs_42 = np.char.add(hzb_42, src)

    hzb_e9 = np.char.add(hz, busy_e9)
    srcb_e9 = np.char.add(src, busy_e9)
    srcb_c4 = np.char.add(src, busy_c4)

    return [
        ("C0", "Plan 3 baseline: plain scale, 1 group", c4_s42, plain_42, np.zeros(len(r), int), False),
        ("C1", "Plan 3 baseline: plain scale, hazard x busy", c4_s42, plain_42, hzb_42, False),
        ("G", "Plan 3 frozen destroyed: 2nd-opinion scale, hazard x busy", c4_s42, second_42, hzb_42, False),
        ("G2", "Plan 3 frozen damaged: 2nd-opinion scale, source x busy", c4_s42, second_42, srcb_42, False),
        ("G3", "Plan 3 baseline: 2nd-opinion scale, hazard x busy x source", c4_s42, second_42, hzbs_42, False),
        ("src_scale_G", "xBD uses U-Net scale; other uses 2nd-opinion; hazard x busy", c4_s42, src_scale_42, hzb_42, False),
        ("src_scale_G2", "xBD uses U-Net scale; other uses 2nd-opinion; source x busy", c4_s42, src_scale_42, srcb_42, False),
        ("src_scale_G2_c4busy", "xBD uses U-Net scale; busy by C4 count; source x busy", c4_s42, src_scale_42, srcb_c4, False),
        ("src_scale_G3", "xBD uses U-Net scale; other uses 2nd-opinion; hazard x busy x source", c4_s42, src_scale_42, hzbs_42, False),
        ("half_disagree_G", "Half disagreement weight (0.5*|r-g|); hazard x busy", c4_s42, half_42, hzb_42, False),
        ("half_disagree_G2", "Half disagreement weight (0.5*|r-g|); source x busy", c4_s42, half_42, srcb_42, False),
        ("asym_G", "Asymmetric split conformal (alpha/2 each side); hazard x busy", c4_s42, second_42, hzb_42, True),
        ("asym_G2", "Asymmetric split conformal (alpha/2 each side); source x busy", c4_s42, second_42, srcb_42, True),
        ("E9_G", "Final 3-grader ensemble (step 9) counts; 2nd-opinion; hazard x busy", c4_e9, second_e9, hzb_e9, False),
        ("E9_G2", "Final 3-grader ensemble (step 9) counts; 2nd-opinion; source x busy", c4_e9, second_e9, srcb_e9, False),
        ("E9_src_G2", "Final 3-grader ensemble + xBD U-Net scale; source x busy", c4_e9, src_scale_e9, srcb_e9, False),
    ]


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(COUNTS_VAL_CSV)
    df = compute_e9_counts(df)

    # Structural check on earthquake photos in validation
    qk = df[df["hazard"] == "quake"]
    quake_summary = (
        qk.groupby(["event", "source"])
        .agg(
            photos=("image", "count"),
            photos_ge1_destroyed=("truth_destroyed", lambda s: int((s > 0).sum())),
            total_truth_destroyed=("truth_destroyed", "sum"),
            total_r11_destroyed=("r11_destroyed", "sum"),
            total_grader42_destroyed=("grader42_destroyed", "sum"),
            total_e9_destroyed=("e9_grader_destroyed", "sum"),
        )
        .reset_index()
    )
    quake_summary.to_csv(RESULTS_DIR / "validation_quake_gate.csv", index=False)

    all_rows: list[dict[str, Any]] = []
    repro_checks: list[dict[str, Any]] = []

    for cls in ("destroyed", "damaged"):
        t = df[f"truth_{cls}"].to_numpy(dtype=float)
        quake = (df["hazard"] == "quake").to_numpy()
        other = (df["source"] != "xBD").to_numpy()
        pos = t > 0
        masks = [pos, pos & quake, (t >= 10) & quake, t >= 5, pos & other]
        events = df["event"].to_numpy(dtype=str)

        exp_map = EXPECTED_DESTROYED if cls == "destroyed" else EXPECTED_DAMAGED
        for name, desc, centre, scale, groups, asym in build_candidates(df, cls):
            res = eval_variant(t, centre, scale, groups, masks, events, asym=asym)
            row = {"cls": cls, "variant": name, "description": desc, **res}
            all_rows.append(row)

            if name in exp_map:
                got = [res[k] for k in ("all", "ge1", "quake_ge1", "quake_ge10", "ge5", "other_ge1", "med_w")]
                exp = exp_map[name]
                max_diff = max(abs(round(a, 3) - b) for a, b in zip(got[:-1], exp[:-1]))
                w_diff = abs(round(got[-1], 1) - exp[-1])
                repro_checks.append(
                    {
                        "cls": cls,
                        "variant": name,
                        "max_cov_diff": round(max_diff, 4),
                        "med_w_diff": round(w_diff, 4),
                        "passed": (max_diff <= 0.001) and (w_diff <= 0.1),
                    }
                )

    res_df = pd.DataFrame(all_rows)
    res_df.to_csv(RESULTS_DIR / "candidates_validation.csv", index=False)
    repro_df = pd.DataFrame(repro_checks)
    repro_df.to_csv(RESULTS_DIR / "reproduction_check.csv", index=False)

    # Evaluate against pre-registered pass rules
    dest = res_df[res_df["cls"] == "destroyed"].set_index("variant")
    g_base = dest.loc["G"]
    dest_passes = []
    for name, row in dest.iterrows():
        if name in {"C0", "C1", "G", "G2", "G3"}:
            continue
        ok = (
            row["all"] >= 0.88
            and row["loeo_all"] >= 0.88
            and row["med_w"] <= 3.0
            and row["ge1"] >= g_base["ge1"] + 0.02
            and row["loeo_quake_ge1"] >= g_base["loeo_quake_ge1"]
            and row["med_w_ge1"] <= g_base["med_w_ge1"] + 2.0
        )
        if ok:
            dest_passes.append(name)

    dam = res_df[res_df["cls"] == "damaged"].set_index("variant")
    g2_base = dam.loc["G2"]
    dam_passes = []
    for name, row in dam.iterrows():
        if name in {"C0", "C1", "G", "G2", "G3"}:
            continue
        ok = (
            row["all"] >= 0.88
            and row["loeo_all"] >= 0.88
            and row["ge1"] >= g2_base["ge1"] - 0.01
            and row["loeo_ge1"] >= g2_base["loeo_ge1"] - 0.01
            and row["med_w"] <= 3.5
            and row["loeo_med_w"] <= 3.5
        )
        if ok:
            dam_passes.append(name)

    summary = {
        "repro_all_passed": bool(repro_df["passed"].all()),
        "destroyed_passing_candidates": dest_passes,
        "damaged_passing_candidates": dam_passes,
        "quake_events_in_val": quake_summary.to_dict(orient="records"),
    }
    (RESULTS_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("\n=== DESTROYED ===")
    cols = ["variant", "groups", "all", "ge1", "quake_ge1", "ge5", "med_w", "loeo_all", "loeo_ge1", "loeo_quake_ge1", "loeo_med_w"]
    print(dest.reset_index()[cols].to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print("\n=== DAMAGED ===")
    print(dam.reset_index()[cols].to_string(index=False, float_format=lambda x: f"{x:.3f}"))


if __name__ == "__main__":
    main()
