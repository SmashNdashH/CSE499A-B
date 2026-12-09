"""
B1 CPU analysis: derive a steady epoch selection rule from saved RescueNet area-split
validation curves (seed 42 and seed 7), without touching the held-out test set.

Reads:
- Tamanna_task_2/Plan_4/results/TaskA3-finetune/val_per_epoch.csv (seed 42)
- Tamanna_task_2/Plan_4/results/TaskA3s7-finetune/val_per_epoch.csv (seed 7)

Writes:
- epoch_rule_analysis.csv
- epoch_rule_summary.json
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PLAN4 = HERE.parent.parent / "Tamanna_task_2" / "Plan_4" / "results"
S42_CSV = PLAN4 / "TaskA3-finetune" / "val_per_epoch.csv"
S7_CSV = PLAN4 / "TaskA3s7-finetune" / "val_per_epoch.csv"


def eval_rules(df: pd.DataFrame, seed: int) -> list[dict]:
    e = df[df["epoch"] >= 1].copy()
    rules = {
        "old_min_ratio_all_epochs": e.loc[e["score"].idxmax()],
        "fixed_epoch_31_pre_lovasz": e[e["epoch"] == 31].iloc[0],
        "fixed_epoch_35_mid_lovasz": e[e["epoch"] == 35].iloc[0],
        "fixed_epoch_40_last_e_protocol": e[e["epoch"] == 40].iloc[0],
        "max_tta_miou_epochs_20_to_40": e[e["epoch"] >= 20].loc[e[e["epoch"] >= 20]["tta_miou"].idxmax()],
        "max_tta_bldg_iou_epochs_20_to_40": e[e["epoch"] >= 20].loc[e[e["epoch"] >= 20]["tta_building_iou"].idxmax()],
    }
    rows = []
    for rule_name, r in rules.items():
        rows.append({
            "rule": rule_name,
            "seed": seed,
            "chosen_epoch": int(r["epoch"]),
            "val_tta_building_iou": round(float(r["tta_building_iou"]), 4),
            "val_tta_destroyed_iou": round(float(r["tta_destroyed_iou"]), 4),
            "val_tta_miou": round(float(r["tta_miou"]), 4),
            "val_tta_intact_iou": round(float(r["tta_intact_iou"]), 4),
            "val_tta_damaged_iou": round(float(r["tta_damaged_iou"]), 4),
            "val_old_score": round(float(r["score"]), 4),
        })
    return rows


def main() -> None:
    s42 = pd.read_csv(S42_CSV)
    s7 = pd.read_csv(S7_CSV)

    rows = eval_rules(s42, 42) + eval_rules(s7, 7)
    out_df = pd.DataFrame(rows)
    out_df.to_csv(HERE / "epoch_rule_analysis.csv", index=False)

    # Check how often destroyed IoU alone set the old min-ratio bottleneck
    bottleneck = {}
    plateau = {}
    for seed, df in ((42, s42), (7, s7)):
        e = df[df["epoch"] >= 1]
        dest_sets_min = int(((e["tta_destroyed_iou"] / 0.23) < (e["tta_building_iou"] / 0.47)).sum())
        bottleneck[str(seed)] = {"epochs_destroyed_was_min": dest_sets_min, "total_epochs": int(len(e))}
        p = e[e["epoch"] >= 33]
        plateau[str(seed)] = {
            "epochs": "33..40",
            "bldg_iou_mean": round(float(p["tta_building_iou"].mean()), 4),
            "bldg_iou_std": round(float(p["tta_building_iou"].std()), 4),
            "dest_iou_mean": round(float(p["tta_destroyed_iou"].mean()), 4),
            "dest_iou_std": round(float(p["tta_destroyed_iou"].std()), 4),
            "miou_mean": round(float(p["tta_miou"].mean()), 4),
            "miou_std": round(float(p["tta_miou"].std()), 4),
            "epoch40_bldg_iou": round(float(e[e["epoch"] == 40]["tta_building_iou"].iloc[0]), 4),
            "epoch40_dest_iou": round(float(e[e["epoch"] == 40]["tta_destroyed_iou"].iloc[0]), 4),
            "epoch40_miou": round(float(e[e["epoch"] == 40]["tta_miou"].iloc[0]), 4),
        }

    summary = {
        "chosen_rule": "fixed_epoch_40_last_e_protocol",
        "chosen_epoch_full_run": 40,
        "why": (
            "On the 425-photo south-east validation zone (only 44 photos with destroyed buildings), "
            "destroyed IoU set min(building/0.47, destroyed/0.23) on 40 of 40 epochs for both seeds, "
            "ignoring building IoU completely and letting epoch 1 win seed 7 by 0.0007 destroyed IoU. "
            "Fixing the final epoch (epoch 40, matching D4 E-protocol across R1..R12) eliminates "
            "validation-noise epoch selection and sits on the converged post-Lovasz plateau "
            "(epochs 33..40 std <= 0.003; epoch 40 matches across seeds 42 and 7 to 3 decimals on "
            "destroyed IoU and mIoU)."
        ),
        "pre_registered_pass_rule": {
            "held_out_photos": 436,
            "scale_m_per_px": 0.5,
            "mode": "8-view TTA",
            "per_seed_building_iou_min": 0.47,
            "per_seed_destroyed_iou_min": 0.23,
            "three_seed_mean_building_iou_min": 0.47,
            "three_seed_mean_destroyed_iou_min": 0.23,
            "seeds": [42, 7, 123],
        },
        "old_rule_bottleneck": bottleneck,
        "post_lovasz_plateau_33_to_40": plateau,
    }
    (HERE / "epoch_rule_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(out_df.to_string(index=False))
    print("\nSaved epoch_rule_analysis.csv and epoch_rule_summary.json")


if __name__ == "__main__":
    main()
