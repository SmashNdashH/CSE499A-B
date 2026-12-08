"""Generate publication-grade matplotlib figures directly from repository results files.

Outputs vector PDFs (for CVPR LaTeX) and 300-DPI PNGs (for the A0 poster and PPTX slides)
into others/CVPR_paper/figures/. No RescueNet imagery is used anywhere.
"""

from __future__ import annotations

import csv
import json
import os
import tempfile
from pathlib import Path

# Keep matplotlib cache inside temp dir so sandboxed runs stay clean
os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "mpl_cache_cvpr"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
CHAMP = REPO_ROOT / "Essential_task_delegation" / "Champion_Task"
OUT_DIR = Path(__file__).resolve().parent

# Colorblind-safe academic palette (Okabe-Ito inspired)
C_NAVY = "#1F4E79"
C_TEAL = "#008080"
C_ORANGE = "#D55E00"
C_GOLD = "#E69F00"
C_SLATE = "#64748B"
C_LIGHT = "#94A3B8"
C_RED = "#B91C1C"
C_GREEN = "#15803D"

META_PDF = {"Creator": "CSE499B Group 5", "Author": "CSE499B Group 5"}
META_PNG = {"Author": "CSE499B Group 5"}


def configure_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "--",
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#CBD5E1",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })


def read_csv_rows(rel_path: str) -> list[dict[str, str]]:
    with (CHAMP / rel_path).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_json(rel_path: str) -> dict:
    with (CHAMP / rel_path).open("r", encoding="utf-8") as f:
        return json.load(f)


def save_fig(fig: plt.Figure, stem: str) -> None:
    pdf_path = OUT_DIR / f"{stem}.pdf"
    png_path = OUT_DIR / f"{stem}.png"
    fig.savefig(pdf_path, bbox_inches="tight", metadata=META_PDF)
    fig.savefig(png_path, dpi=300, bbox_inches="tight", metadata=META_PNG)
    plt.close(fig)
    print(f"Saved {pdf_path.name} and {png_path.name}")


def plot_fig1_damage_maps() -> None:
    """Section 3.6: Destroyed IoU across All 2,007 test pairs, Non-Turkey, and Turkey."""
    s2 = {(r["scope"], r["method"]): r for r in read_csv_rows("E7-results/step2/map_scores.csv")}
    s2c = {r["method"]: r for r in read_csv_rows("E7-results/step2c/test_confirmation.csv")}
    res = {r["comparison"]: r for r in read_csv_rows("E7-results/step2c/resampling.csv")}

    c4_key = "C4, R11 on xBD images, find-then-grade on the others"
    r11 = s2c["R11 alone"]
    ftg = s2c["Find-then-grade alone"]

    # Per-seed spread on Find-then-grade for transparency
    ftg_seeds_all = [float(s2[("clean pairs", k)]["destroyed_iou"]) for k in ("chain_s42", "chain_s43", "chain_s44")]
    ftg_seeds_non = [float(s2[("clean pairs, without Turkey", k)]["destroyed_iou"]) for k in ("chain_s42", "chain_s43", "chain_s44")]
    ftg_seeds_tur = [float(s2[("Turkey only", k)]["destroyed_iou"]) for k in ("chain_s42", "chain_s43", "chain_s44")]

    groups = ["All 2,007\nclean test pairs", "Non-Turkey\n(1,593 pairs)", "Turkey earthquake\n(414 pairs)"]
    r11_vals = [float(r11["destroyed_iou (all)"]), float(r11["destroyed_iou (without Turkey)"]), float(r11["destroyed_iou (Turkey)"])]
    ftg_vals = [float(ftg["destroyed_iou (all)"]), float(ftg["destroyed_iou (without Turkey)"]), float(ftg["destroyed_iou (Turkey)"])]
    # The C4 bar is the final map: C4 with three graders that see each building's surroundings, averaged (R16c step 9, 2 Dec)
    e8_res = {r["comparison"]: r for r in read_csv_rows("E8-results/resampling.csv")}["E minus today's C4"]
    e9 = {(r["map"], r["scope"]): r for r in read_csv_rows("R16c-results/step9/compare/breakdown_test.csv")}
    e9_res = {r["comparison"]: r for r in read_csv_rows("R16c-results/step9/compare/resampling.csv")}["E9 minus E"]
    c4_vals = [float(e9[("E9", s)]["destroyed_iou"]) for s in ("all", "without Turkey", "Turkey")]
    ceil_vals = [
        float(s2[("clean pairs", "ceiling_sam3")]["destroyed_iou"]),
        float(s2[("clean pairs, without Turkey", "ceiling_sam3")]["destroyed_iou"]),
        float(s2[("Turkey only", "ceiling_sam3")]["destroyed_iou"]),
    ]

    # Drawn at one column's width (3.4 in) so its 6.5 to 7.5 pt text prints at that size; the confidence
    # intervals are in Table 1's caption (res, e8_res and e9_res are read above to keep the inputs checked).
    _ = (res, e8_res, e9_res)
    groups = ["All\n(2,007)", "Other events\n(1,593)", "Turkey\n(414)"]
    x = np.arange(len(groups))
    w = 0.25

    fig, ax = plt.subplots(figsize=(3.45, 2.75))
    b1 = ax.bar(x - w, r11_vals, width=w, color=C_SLATE, label="U-Net alone (TTA)")
    b2 = ax.bar(x, ftg_vals, width=w, color=C_GOLD, label="Find-then-grade (3 seeds)")
    b3 = ax.bar(x + w, c4_vals, width=w, color=C_NAVY, label="Hybrid map (final)")

    seed_groups = [ftg_seeds_all, ftg_seeds_non, ftg_seeds_tur]
    for idx, seed_vals in enumerate(seed_groups):
        ax.scatter([x[idx]] * 3, seed_vals, color="#78350F", s=7, zorder=5,
                   label="Single grader seeds" if idx == 0 else None)
    for idx, cv in enumerate(ceil_vals):
        ax.plot([x[idx] - 1.5 * w, x[idx] + 1.5 * w], [cv, cv], color=C_RED, linestyle=":", linewidth=1.2,
                label="Perfect-grader ceiling" if idx == 0 else None)
    for bars in (b1, b2, b3):
        for idx, bar in enumerate(bars):
            h = bar.get_height()
            y_txt = max(h, max(seed_groups[idx])) + 0.01 if bars is b2 else h + 0.01
            ax.text(bar.get_x() + bar.get_width() / 2, y_txt, f"{h:.3f}", ha="center", va="bottom", fontsize=5.6,
                    fontweight="bold" if bars is b3 else "normal")

    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontsize=7)
    ax.tick_params(axis="y", labelsize=6.5)
    ax.set_ylabel("Destroyed-building IoU", fontsize=7)
    ax.set_ylim(0, 0.75)
    ax.set_xlim(-0.5, 2.5)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=6.2, frameon=False,
              handlelength=1.4, columnspacing=0.9)
    ax.set_axisbelow(True)
    save_fig(fig, "fig1_damage_maps_test")


def plot_fig2_six_tasks() -> None:
    """Task 2(a): Mean of six leaderboard (README §4.4) + per-task breakdown vs small open VLMs."""
    s4 = {r[""]: r for r in read_csv_rows("L2-step4-results/full/comparison/six_tasks_all.csv")}
    s6_j = read_json("L2-step6-results/compare/summary.json")
    s6_p = read_csv_rows("L2-step6-results/compare/paired_tests.csv")
    s6b_j = read_json("L2-step6-results/full-B-fix/L2S6B/speed.json")
    s7_j = read_json("L3-results/step7/full/summary.json")

    s6_by_m: dict[str, dict[str, float]] = {}
    for r in s6_p:
        if r["task"] != "all questions (pooled)":
            s6_by_m.setdefault(r["model"], {})[r["task"]] = float(r["theirs_%"])

    # Panel A: Mean of six (ordered top to bottom, reading every local score from CSV/JSON)
    leaderboard = [
        ("Our 3B, 4-bit NF4", float(s4["our 3B (c) in 4 bits"]["mean"]), C_NAVY),
        ("Our 3B, fp16", float(s4["our 3B (c), the 7B's answers"]["mean"]), C_TEAL),
        ("GPT-4.1 (paper)", 42.28, C_SLATE),
        ("InternVL3-8B FT (paper)", 41.73, C_SLATE),
        ("Qwen2.5-VL-72B (paper)", 40.52, C_LIGHT),
        ("Qwen2.5-VL-7B FT (paper)", 40.45, C_SLATE),
        ("Our 7B, fp16", float(s4["our 7B (L0 step 2)"]["mean"]), C_GOLD),
        ("Our 7B, 4-bit NF4", float(s7_j["nf4_mean_of_six"]), C_RED),
        ("Qwen3-VL-4B (untrained)", float(s6_j["means_of_six"]["Qwen3-VL-4B"]["all"]), C_ORANGE),
        ("Our 3B, soft-label variant", float(s4["our 3B (b), soft labels"]["mean"]), "#60A5FA"),
        ("InternVL3-2B (untrained)", float(s6_j["means_of_six"]["InternVL3-2B"]["all"]), C_ORANGE),
        ("Qwen2.5-VL-3B (untrained)", float(s6b_j["mean_of_six"]["Qwen2.5-VL-3B-Instruct"]), C_ORANGE),
        ("Qwen3-VL-2B (untrained)", float(s6_j["means_of_six"]["Qwen3-VL-2B"]["all"]), C_ORANGE),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.2), gridspec_kw={"width_ratios": [1.05, 1.25]})

    names = [x[0] for x in leaderboard][::-1]
    vals = [x[1] for x in leaderboard][::-1]
    cols = [x[2] for x in leaderboard][::-1]
    y = np.arange(len(names))
    bars = ax1.barh(y, vals, color=cols, height=0.68)
    for bar, v in zip(bars, vals):
        ax1.text(v + 0.5, bar.get_y() + bar.get_height() / 2, f"{v:.2f}%", va="center", ha="left", fontsize=8.5,
                 fontweight="bold" if v >= 43.0 else "normal")
    ax1.set_yticks(y)
    ax1.set_yticklabels(names, fontsize=8.8)
    ax1.set_xlim(0, 52)
    ax1.set_xlabel("Mean of Six Optical Tasks (%)")
    ax1.set_title("A. Overall Benchmark Mean (10,675 Questions)")
    ax1.set_axisbelow(True)

    # Panel B: Per-task profile (Our 3B (c) fp16 vs Our 7B vs Small open models)
    tasks = ["DTR", "BBR", "BDC", "DRE", "DSR", "ORR"]
    x2 = np.arange(len(tasks))
    w2 = 0.16
    series = [
        ("Our 3B, fp16", [float(s4["our 3B (c), the 7B's answers"][t]) for t in tasks], C_NAVY),
        ("Our 7B", [float(s4["our 7B (L0 step 2)"][t]) for t in tasks], C_GOLD),
        ("Qwen3-VL-4B (untr.)", [s6_by_m["Qwen3-VL-4B"][t] for t in tasks], C_ORANGE),
        ("InternVL3-2B (untr.)", [s6_by_m["InternVL3-2B"][t] for t in tasks], C_TEAL),
        ("Qwen3-VL-2B (untr.)", [s6_by_m["Qwen3-VL-2B"][t] for t in tasks], C_SLATE),
    ]
    offsets = np.linspace(-2 * w2, 2 * w2, len(series))
    for off, (lbl, vals_t, col) in zip(offsets, series):
        ax2.bar(x2 + off, vals_t, width=w2, label=lbl, color=col)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(tasks)
    ax2.set_ylim(0, 86)
    ax2.set_ylabel("Task Accuracy (%)")
    ax2.set_title("B. Per-Task Breakdown vs. Teacher & Small Open VLMs")
    ax2.legend(loc="upper right", fontsize=8)
    ax2.set_axisbelow(True)

    fig.tight_layout()
    save_fig(fig, "fig2_six_tasks_comparison")


def plot_fig3_counting_audit() -> None:
    """Sections 4.6 & 4.10: The counting benchmark trap + option-free & GRPO RL test."""
    sub = {r[""]: r for r in read_csv_rows("E7-results/step3c/accuracy_by_subset.csv")}
    noopt = {r["count from"]: r for r in read_csv_rows("L2-step4-results/full/no-options/count_error.csv")}
    noopt_t = {r[""]: r for r in read_csv_rows("L2-step4-results/full/no-options/tests.csv")}
    rl = read_json("Champion_Task/L2-step5-results/b-full/L2S5B/summary.json" if False else "L2-step5-results/b-full/L2S5B/summary.json")

    # One column wide (3.45 in), the two panels stacked, so the text prints at 5.5 to 7.5 pt.
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.45, 5.0))

    # Panel A: All 3,580 vs Fair 2,000 vs Pattern 1,580
    methods = [
        ("Blind\nrule", "blind rule"),
        ("Our 3B\nfp16", "3B (c)"),
        ("Our 3B\n4-bit", "3B (c), 4 bits"),
        ("Hybrid\nmap", "C4 (blobs)"),
        ("U-Net\nalone", "R11 alone"),
        ("Our 7B", "our 7B"),
    ]
    x = np.arange(len(methods))
    w = 0.26
    v_all = [float(sub["all"][k]) for _, k in methods]
    v_fair = [float(sub["fair"][k]) for _, k in methods]
    v_pat = [float(sub["pattern (largest above 20)"][k]) for _, k in methods]

    ax1.bar(x - w, v_all, width=w, color=C_SLATE, label="All 3,580")
    ax1.bar(x, v_fair, width=w, color=C_NAVY, label="Fair 2,000")
    ax1.bar(x + w, v_pat, width=w, color=C_ORANGE, label="Pattern 1,580")

    ax1.axhline(float(sub["fair"]["blind rule"]), color=C_RED, linestyle="--", linewidth=0.9,
                label=f"Blind rule, fair ({float(sub['fair']['blind rule']):.1f}%)")
    for idx in range(len(methods)):
        ax1.text(x[idx], v_fair[idx] + 1.3, f"{v_fair[idx]:.1f}", ha="center", va="bottom", fontsize=5.3, fontweight="bold")
    ax1.text(x[0] + w, 101.3, "100", ha="center", va="bottom", fontsize=5.3, color=C_ORANGE, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels([m[0] for m in methods], fontsize=5.6)
    ax1.tick_params(axis="y", labelsize=6)
    ax1.set_ylabel("Accuracy (%)", fontsize=6.5)
    ax1.set_ylim(0, 118)
    ax1.set_title("A. With options: pattern and fair questions", fontsize=7)
    ax1.legend(loc="upper right", fontsize=5.2, ncol=2, frameon=False, handlelength=1.2, columnspacing=0.8)
    ax1.set_axisbelow(True)

    # Panel B: Fair 2,000, the option-free reality check (Snapped Accuracy vs MAE)
    b_labels = [
        "Our 3B,\noptions",
        "Hybrid\nmap",
        "Blind\nrule",
        "Our 3B,\nno options",
        "Our 3B\n+ GRPO",
    ]
    b_acc = [
        float(noopt["3B, with options (its pick)"]["exact_%"]),
        float(noopt["C4 nearest option"]["exact_%"]),
        float(noopt["blind rule"]["exact_%"]),
        float(noopt_t["fair"]["nearest_option_right_%"]),
        float(rl["after"]["nearest_option_right_pct"]),
    ]
    b_mae = [
        float(noopt["3B, with options (its pick)"]["mean_error"]),
        float(noopt["C4 nearest option"]["mean_error"]),
        float(noopt["blind rule"]["mean_error"]),
        float(noopt["3B, no options (its number)"]["mean_error"]),
        float(rl["after"]["mean_abs_error"]),
    ]
    b_cols = [C_NAVY, C_TEAL, C_SLATE, C_ORANGE, C_RED]

    b_acc_txt = [
        f"{float(noopt['3B, with options (its pick)']['exact_%']):.1f}%",
        f"{float(noopt['C4 nearest option']['exact_%']):.1f}%",
        f"{float(noopt['blind rule']['exact_%']):.1f}%",
        f"{float(noopt_t['fair']['nearest_option_right_%']):.1f}%",
        f"{float(rl['after']['nearest_option_right_pct']):.1f}%",
    ]
    xb = np.arange(len(b_labels))
    bars2 = ax2.bar(xb, b_acc, width=0.52, color=b_cols, alpha=0.92, label="Accuracy (%)")
    ax2.axhline(float(noopt["blind rule"]["exact_%"]), color=C_RED, linestyle="--", linewidth=0.9)
    for bar, txt in zip(bars2, b_acc_txt):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.2, txt, ha="center", va="bottom", fontsize=5.3, fontweight="bold")
    ax2.set_xticks(xb)
    ax2.set_xticklabels(b_labels, fontsize=5.3)
    ax2.tick_params(axis="y", labelsize=6)
    ax2.set_ylabel("Accuracy, fair 2,000 (%)", fontsize=6.5)
    ax2.set_ylim(0, 75)

    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.plot(xb, b_mae, color="#111827", marker="D", linewidth=1.0, markersize=3, label="Mean error (buildings)")
    for xi, mv in zip(xb, b_mae):
        ax2_r.text(xi, mv + 0.18, f"{mv:.2f}", ha="center", va="bottom", fontsize=5.2, color="#111827")
    ax2_r.set_ylabel("Mean error (buildings)", fontsize=6.5)
    ax2_r.tick_params(axis="y", labelsize=6)
    ax2_r.set_ylim(0, 5.6)
    ax2_r.grid(False)

    ax2.set_title("B. Without options our 3B falls below the blind rule", fontsize=7)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=5.2, frameon=False)
    ax2.set_axisbelow(True)

    fig.tight_layout()
    save_fig(fig, "fig3_counting_audit")


def plot_fig4_efficiency() -> None:
    """Sections 3.8, 4.4 & 4.10: U-Net INT8 CPU speedup + VLM memory/accuracy trade-off."""
    l1b = {r["variant"]: r for r in read_csv_rows("L1B-results/L1b/int8_retry.csv")}
    l1c = {r["variant"]: r for r in read_csv_rows("L1C-results/L1c/int8_r11.csv")}
    spd = {r["model"]: r for r in read_csv_rows("L3-results/full/L3/speed.csv")}
    lap = read_json("L3-results/laptop/summary.json")
    s4 = {r[""]: r for r in read_csv_rows("L2-step4-results/full/comparison/six_tasks_all.csv")}
    s7 = read_json("L3-results/step7/full/summary.json")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.7))

    # Panel A: U-Net CPU latency & disk size (R9 & R11 FP32 vs INT8 keep 1+3)
    u_labels = ["After-only\nFP32", "After-only\nINT8", "Before-and-after\nFP32", "Before-and-after\nINT8"]
    u_ms = [
        float(l1b["ONNX FP32 (accuracy from L1)"]["ms_per_image"]),
        float(l1b["INT8 static, keep 1+3 FP32"]["ms_per_image"]),
        float(l1c["ONNX FP32"]["ms_per_image"]),
        float(l1c["INT8 static, keep 1+3 FP32"]["ms_per_image"]),
    ]
    u_mb = [
        float(l1b["ONNX FP32 (accuracy from L1)"]["file_mb"]),
        float(l1b["INT8 static, keep 1+3 FP32"]["file_mb"]),
        float(l1c["ONNX FP32"]["file_mb"]),
        float(l1c["INT8 static, keep 1+3 FP32"]["file_mb"]),
    ]
    u_iou = [
        float(l1b["ONNX FP32 (accuracy from L1)"]["destroyed_iou"]),
        float(l1b["INT8 static, keep 1+3 FP32"]["destroyed_iou"]),
        float(l1c["ONNX FP32"]["destroyed_iou"]),
        float(l1c["INT8 static, keep 1+3 FP32"]["destroyed_iou"]),
    ]
    xu = np.arange(len(u_labels))
    u_cols = [C_LIGHT, C_TEAL, C_SLATE, C_NAVY]
    bars = ax1.bar(xu, u_ms, width=0.52, color=u_cols)
    for bar, ms, mb, iou in zip(bars, u_ms, u_mb, u_iou):
        ax1.text(bar.get_x() + bar.get_width() / 2, ms + 55,
                 f"{int(ms)} ms\n({mb:.1f} MB)\nIoU {iou:.4f}",
                 ha="center", va="bottom", fontsize=8)
    ax1.set_xticks(xu)
    ax1.set_xticklabels(u_labels, fontsize=8.8)
    ax1.set_ylabel("CPU Latency per 1024 px Pair (ms, 4 Xeon threads)")
    ax1.set_ylim(0, 3150)
    ax1.set_title("A. U-Net 8-Bit Quantization: 4× Smaller, <0.0015 IoU Loss")
    ax1.set_axisbelow(True)

    # Panel B: VLM Peak Memory vs. Benchmark Accuracy
    pts = [
        ("Our 7B fp16\n(2×T4: 16.6 GB)", 16.6, float(s4["our 7B (L0 step 2)"]["mean"]), C_SLATE, (-12, -12), "right"),
        ("Our 7B NF4\n(1×T4: 8.64 GB)", float(spd["new 7B, 4 bits, full size"]["peak_gpu_gb"]), float(s7["nf4_mean_of_six"]), C_RED, (10, -18), "left"),
        ("Our 3B fp16\n(1×T4: 8.13 GB)", float(spd["3B (c), fp16"]["peak_gpu_gb"]), float(s4["our 3B (c), the 7B's answers"]["mean"]), C_TEAL, (10, 4), "left"),
        ("Our 3B NF4\n(1×T4: 3.03 GB)", float(spd["3B (c), 4 bits"]["peak_gpu_gb"]), float(s4["our 3B (c) in 4 bits"]["mean"]), C_NAVY, (10, -6), "left"),
        ("Our 3B Q4_K_M\n(Laptop CPU: 4.67 GB,\n360-Q sample)", float(lap["memory"]["peak_working_set_gb"]), float(lap["accuracy_pct"]["laptop"]), C_GOLD, (10, -14), "left"),
    ]
    for lbl, mem, acc, col, offset, align in pts:
        marker = "s" if "Laptop" in lbl else "o"
        ax2.scatter(mem, acc, s=115, color=col, marker=marker, edgecolors="#111827", linewidths=0.8, zorder=5)
        ax2.annotate(f"{lbl}\n[{acc:.2f}%]", xy=(mem, acc), xytext=offset, textcoords="offset points",
                     ha=align, fontsize=8, fontweight="bold" if col == C_NAVY else "normal")

    ax2.set_xlabel("Peak Memory (GB: GPU VRAM or Laptop RAM)")
    ax2.set_ylabel("Accuracy (%: Mean of Six, or 360-Q Sample for Laptop)")
    ax2.set_xlim(1.5, 18.2)
    ax2.set_ylim(34.8, 47.2)
    ax2.set_title("B. VLM Memory vs. Accuracy Across Formats")
    ax2.set_axisbelow(True)

    fig.tight_layout()
    save_fig(fig, "fig4_efficiency_memory_speed")


def main() -> None:
    configure_style()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    plot_fig1_damage_maps()
    plot_fig2_six_tasks()
    plot_fig3_counting_audit()
    plot_fig4_efficiency()


if __name__ == "__main__":
    main()
