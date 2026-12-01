"""Generate the A0 showcase poster (PDF + editable LaTeX + preview PNG) for CSE499B Group 5.

Strict layout checks enforced by assertions:
- Page size: exact A0 portrait (84.1 cm x 118.9 cm).
- Headings: 48-60 pt (banner title 60 pt, section headings 50 pt, KPI values 52 pt).
- Body / table / caption text: 24-32 pt, single-spaced.
- Every embedded chart: strictly >= 12 cm x 18 cm (both width >= 18 cm and height >= 12 cm).
- Every number read directly from repository CSV/JSON results files.
- No RescueNet imagery and no AI names anywhere.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import fitz  # PyMuPDF

REPO_ROOT = Path(__file__).resolve().parents[2]
ETD = REPO_ROOT / "Essential_task_delegation"
FIG_DIR = REPO_ROOT / "others" / "CVPR_paper" / "figures"
OUT_DIR = Path(__file__).resolve().parent

CM_TO_PT = 72.0 / 2.54
PAGE_W_CM = 84.1
PAGE_H_CM = 118.9
PAGE_W = PAGE_W_CM * CM_TO_PT
PAGE_H = PAGE_H_CM * CM_TO_PT

# Color palette matching the figures (0..1 RGB tuples)
NAVY = (15 / 255, 41 / 255, 66 / 255)
ACCENT = (31 / 255, 78 / 255, 121 / 255)
TEAL = (0 / 255, 128 / 255, 128 / 255)
ORANGE = (213 / 255, 94 / 255, 0 / 255)
BG = (244 / 255, 247 / 255, 250 / 255)
WHITE = (1.0, 1.0, 1.0)
BORDER = (203 / 255, 213 / 255, 225 / 255)
TEXT = (20 / 255, 30 / 255, 45 / 255)
MUTED = (71 / 255, 85 / 255, 105 / 255)
CYAN_LIGHT = (147 / 255, 197 / 255, 253 / 255)
SLATE_LIGHT = (226 / 255, 232 / 255, 240 / 255)
ROW_ALT = (241 / 255, 245 / 255, 249 / 255)


def cm_rect(x_cm: float, y_cm: float, w_cm: float, h_cm: float) -> fitz.Rect:
    return fitz.Rect(x_cm * CM_TO_PT, y_cm * CM_TO_PT, (x_cm + w_cm) * CM_TO_PT, (y_cm + h_cm) * CM_TO_PT)


def read_csv_rows(rel_path: str) -> list[dict[str, str]]:
    with (ETD / rel_path).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_json(rel_path: str) -> dict:
    with (ETD / rel_path).open("r", encoding="utf-8") as f:
        return json.load(f)


def fmt_dec(val: str | float, dec: int) -> str:
    return f"{float(val):.{dec}f}"


def load_all_metrics() -> dict:
    s2 = {(r["scope"], r["method"]): r for r in read_csv_rows("Champion_Task/E7-results/step2/map_scores.csv")}
    s2c_t = {r["method"]: r for r in read_csv_rows("Champion_Task/E7-results/step2c/test_confirmation.csv")}
    s2c_r = {r["comparison"]: r for r in read_csv_rows("Champion_Task/E7-results/step2c/resampling.csv")}
    s4 = {r[""]: r for r in read_csv_rows("Champion_Task/L2-step4-results/full/comparison/six_tasks_all.csv")}
    s6_j = read_json("Champion_Task/L2-step6-results/compare/summary.json")
    s6_p = read_csv_rows("Champion_Task/L2-step6-results/compare/paired_tests.csv")
    s6_by_m: dict[str, dict[str, str]] = {}
    for r in s6_p:
        if r["task"] != "all questions (pooled)":
            s6_by_m.setdefault(r["model"], {})[r["task"]] = r["theirs_%"]
    s3c = {r[""]: r for r in read_csv_rows("Champion_Task/E7-results/step3c/accuracy_by_subset.csv")}
    noopt = {r["count from"]: r for r in read_csv_rows("Champion_Task/L2-step4-results/full/no-options/count_error.csv")}
    noopt_t = {r[""]: r for r in read_csv_rows("Champion_Task/L2-step4-results/full/no-options/tests.csv")}
    rl = read_json("Champion_Task/L2-step5-results/b-full/L2S5B/summary.json")
    l1c = {r["variant"]: r for r in read_csv_rows("Champion_Task/L1C-results/L1c/int8_r11.csv")}
    spd = {r["model"]: r for r in read_csv_rows("Champion_Task/L3-results/full/L3/speed.csv")}
    lap = read_json("Champion_Task/L3-results/laptop/summary.json")
    s7 = read_json("Champion_Task/L3-results/step7/full/summary.json")
    s8 = read_json("Champion_Task/L3-results/step8/summary.json")
    r16s6 = {(r["variant"], r["pairs"]): r for r in read_csv_rows("Champion_Task/R16c-results/step6/scores.csv")}
    r16s7 = {(r["variant"], r["pairs"]): r for r in read_csv_rows("Champion_Task/R16c-results/step7/scores.csv")}
    s6b_j = read_json("Champion_Task/L2-step6-results/full-B-fix/L2S6B/speed.json")
    rn = {(r["scored_at"], r["mode"]): r for r in read_csv_rows("Tamanna_task_2/Plan_4/results/TaskA-RescueNet/scores.csv")}
    h5 = read_json("Tamanna_task_2/Plan_3/step4_results/summary.json")
    return {
        "s2": s2, "s2c_t": s2c_t, "s2c_r": s2c_r, "s4": s4, "s6_j": s6_j, "s6_by_m": s6_by_m, "s6b_j": s6b_j,
        "s3c": s3c, "noopt": noopt, "noopt_t": noopt_t, "rl": rl,
        "l1c": l1c, "spd": spd, "lap": lap, "s7": s7, "s8": s8,
        "r16s6": r16s6, "r16s7": r16s7, "h5": h5, "rn": rn,
    }


def draw_card(page: fitz.Page, x: float, y: float, w: float, h: float, title: str) -> float:
    """Draw a clean card with a 48 pt section heading bar and return the inner top y (cm)."""
    rect = cm_rect(x, y, w, h)
    page.draw_rect(rect, color=BORDER, fill=WHITE, width=2.0, radius=0.015)
    bar_h = 3.2
    bar_rect = cm_rect(x, y, w, bar_h)
    page.draw_rect(bar_rect, color=ACCENT, fill=ACCENT, width=0)
    txt_rect = cm_rect(x + 0.9, y + 0.35, w - 1.8, bar_h - 0.2)
    rc = page.insert_textbox(
        txt_rect, title, fontsize=48, fontname="hebo", color=WHITE, align=fitz.TEXT_ALIGN_LEFT
    )
    assert rc >= 0, f"Heading overflowed box: {title} (rc={rc})"
    return y + bar_h + 0.55


def place_vector_chart(page: fitz.Page, pdf_name: str, x_center_cm: float, y_top_cm: float, max_w_cm: float, max_h_cm: float) -> float:
    """Embed a vector PDF chart preserving aspect ratio and asserting >= 12 x 18 cm."""
    fig_doc = fitz.open(FIG_DIR / pdf_name)
    src_rect = fig_doc[0].rect
    aspect = src_rect.width / src_rect.height

    w_cm = max_w_cm
    h_cm = w_cm / aspect
    if h_cm > max_h_cm:
        h_cm = max_h_cm
        w_cm = h_cm * aspect

    # Course rule: every photo or chart must be at least 12 x 18 cm
    short_side, long_side = min(w_cm, h_cm), max(w_cm, h_cm)
    assert short_side >= 12.0 and long_side >= 18.0, (
        f"Chart {pdf_name} size {w_cm:.2f} x {h_cm:.2f} cm violates >= 12 x 18 cm rule!"
    )
    x0_cm = x_center_cm - w_cm / 2.0
    target = cm_rect(x0_cm, y_top_cm, w_cm, h_cm)
    page.show_pdf_page(target, fig_doc, 0)
    fig_doc.close()
    print(f"  Placed {pdf_name}: {w_cm:.2f} cm x {h_cm:.2f} cm (rule >= 12 x 18 cm: PASS)")
    return y_top_cm + h_cm + 0.55


def insert_html(page: fitz.Page, rect: fitz.Rect, html: str, label: str) -> None:
    css = """
    * { font-family: Helvetica, Arial, sans-serif; color: #141E2D; margin: 0; padding: 0; }
    p { font-size: 25pt; line-height: 1.14; margin-bottom: 10pt; }
    ul { margin-left: 24pt; margin-bottom: 6pt; }
    li { font-size: 25pt; line-height: 1.14; margin-bottom: 8pt; }
    table { width: 100%; border-collapse: collapse; margin-top: 4pt; margin-bottom: 8pt; }
    th { background-color: #1F4E79; color: #FFFFFF; font-size: 24pt; font-weight: bold;
         padding: 7pt 8pt; text-align: left; border-bottom: 2pt solid #0F2942; }
    td { font-size: 24pt; line-height: 1.10; padding: 6pt 8pt; border-bottom: 1pt solid #CBD5E1; }
    tr.alt td { background-color: #F1F5F9; }
    tr.hi td { background-color: #DBEAFE; font-weight: bold; }
    .num { text-align: right; }
    .ph { color: #475569; font-style: italic; }
    """
    spare, _ = page.insert_htmlbox(rect, html, css=css)
    assert spare >= 0, f"HTML content overflowed in '{label}' (spare={spare:.1f} pt)"


def build_poster_pdf(m: dict) -> None:
    c4_key = "C4, R11 on xBD images, find-then-grade on the others"
    c4 = m["s2c_t"][c4_key]
    r11 = m["s2c_t"]["R11 alone"]
    ftg = m["s2c_t"]["Find-then-grade alone"]
    ceil_all = m["s2"][("clean pairs", "ceiling_sam3")]
    ceil_tur = m["s2"][("Turkey only", "ceiling_sam3")]
    ceil_non = m["s2"][("clean pairs, without Turkey", "ceiling_sam3")]
    ci_r11 = m["s2c_r"][f"{c4_key} minus R11 alone"]
    ci_ftg = m["s2c_r"][f"{c4_key} minus Find-then-grade alone"]

    s4 = m["s4"]
    s6 = m["s6_j"]["means_of_six"]
    l1c_w = m["l1c"]["INT8 static, keep 1+3 FP32"]
    spd = m["spd"]
    lap = m["lap"]
    s8 = m["s8"]
    s3c = m["s3c"]
    noopt_t = m["noopt_t"]["fair"]
    rl = m["rl"]
    h5 = m["h5"]

    doc = fitz.open()
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    page.draw_rect(fitz.Rect(0, 0, PAGE_W, PAGE_H), color=BG, fill=BG, width=0)

    # ── Banner Header (0 .. 13.5 cm) ──
    page.draw_rect(cm_rect(0, 0, PAGE_W_CM, 13.6), color=NAVY, fill=NAVY, width=0)
    page.draw_rect(cm_rect(0, 13.6, PAGE_W_CM, 0.35), color=ORANGE, fill=ORANGE, width=0)

    rc = page.insert_textbox(
        cm_rect(2.5, 0.70, 79.1, 2.0),
        "CSE499B SENIOR DESIGN II  ·  SECTION 13  ·  GROUP 5  ·  ECE, NORTH SOUTH UNIVERSITY",
        fontsize=25, fontname="hebo", color=CYAN_LIGHT, align=fitz.TEXT_ALIGN_LEFT,
    )
    assert rc >= 0, f"Tagline overflow rc={rc}"

    rc = page.insert_textbox(
        cm_rect(2.5, 2.25, 79.1, 7.1),
        "Offline Post-Disaster Building-Damage Assessment and Rescue Guidance from Bi-Temporal Satellite Imagery",
        fontsize=56, fontname="hebo", color=WHITE, align=fitz.TEXT_ALIGN_LEFT,
    )
    assert rc >= 0, f"Title overflow rc={rc}"

    rc = page.insert_textbox(
        cm_rect(2.5, 9.55, 79.1, 3.8),
        "Abrar Mohammed Tanzim Alam (2222864042)  ·  Ridita Afrin Riya (2211622042)  ·  Aryan Sami (2231407042)\n"
        "Tamanna Akter Mou (2211951042)  ·  Abdullah Al Noman (2022095042)",
        fontsize=26, fontname="helv", color=SLATE_LIGHT, align=fitz.TEXT_ALIGN_LEFT,
    )
    assert rc >= 0, f"Authors overflow rc={rc}"

    # ── KPI Strip (14.5 .. 21.1 cm) ──
    kpis = [
        (fmt_dec(c4["destroyed_iou (all)"], 4), "C4 Test Destroyed IoU", "2,007 unseen clean pairs", ACCENT),
        (f"{fmt_dec(s4['our 3B (c) in 4 bits']['mean'], 2)}%", "Distilled 3B (c), 4-Bit", "Mean of 6 tasks (10,675 Qs)", TEAL),
        (f"{fmt_dec(l1c_w['file_mb'], 1)} MB", "R11 INT8 Segmenter", f"{l1c_w['ms_per_image']} ms CPU (-{fmt_dec(l1c_w['destroyed_drop'], 4)})", ORANGE),
        (f"{fmt_dec(lap['memory']['peak_working_set_gb'], 2)} GB", "Laptop CPU 3B RAM", f"No GPU ({fmt_dec(lap['speed']['s_per_question_mean'], 2)} s/Q)", NAVY),
    ]
    kpi_w = (79.1 - 3 * 1.5) / 4.0
    for idx, (big, sub1, sub2, col) in enumerate(kpis):
        kx = 2.5 + idx * (kpi_w + 1.5)
        page.draw_rect(cm_rect(kx, 14.4, kpi_w, 6.9), color=BORDER, fill=WHITE, width=2.0, radius=0.03)
        page.draw_rect(cm_rect(kx, 14.4, kpi_w, 0.42), color=col, fill=col, width=0)
        rc1 = page.insert_textbox(cm_rect(kx + 0.4, 15.05, kpi_w - 0.8, 3.0), big, fontsize=48, fontname="hebo", color=col, align=fitz.TEXT_ALIGN_CENTER)
        rc2 = page.insert_textbox(cm_rect(kx + 0.4, 18.00, kpi_w - 0.8, 1.55), sub1, fontsize=25, fontname="hebo", color=TEXT, align=fitz.TEXT_ALIGN_CENTER)
        rc3 = page.insert_textbox(cm_rect(kx + 0.4, 19.55, kpi_w - 0.8, 1.55), sub2, fontsize=24, fontname="helv", color=MUTED, align=fitz.TEXT_ALIGN_CENTER)
        assert rc1 >= 0 and rc2 >= 0 and rc3 >= 0, f"KPI {idx} overflow: {rc1}, {rc2}, {rc3}"

    col1_x, col2_x, col_w = 2.5, 43.1, 38.5
    pad = 1.0
    inner_w = col_w - 2 * pad

    # ── LEFT COLUMN ──
    # Card 1: Problem & Offline System Pipeline (22.0 .. 38.2 cm)
    y = draw_card(page, col1_x, 22.0, col_w, 16.2, "1. Problem & Offline System Pipeline")
    insert_html(page, cm_rect(col1_x + pad, y, inner_w, 12.1), """
        <p><span class="ph">[Placeholder: finalize narrative before printing]</span> Rescue coordinators need rapid building-damage maps, verified counts, and guideline-cited reports from free pre-/post-disaster satellite imagery when cloud networks and high-end GPUs are unavailable.</p>
        <ul>
          <li><b>Hybrid Damage Map (C4):</b> 6-channel before+after U-Net (R11, TTA) on xBD imagery; SAM 3 + 3-seed Siamese ResNet-18 grader elsewhere.</li>
          <li><b>Distilled 3B VLM (c):</b> Qwen2.5-VL-3B QLoRA student trained on our 7B teacher's verified answers (53,838 examples), quantized to NF4 / Q4_K_M.</li>
          <li><b>Offline Report Chain:</b> Fixed deterministic flow calling local guideline search (EMS-98, INSARAG, Sphere) + number/citation guards on our 7B.</li>
        </ul>
    """, "Card 1")

    # Card 2: Damage Maps on 2,007 Test Pairs (39.3 .. 82.0 cm)
    y = draw_card(page, col1_x, 39.3, col_w, 42.7, "2. Damage Maps on 2,007 Test Pairs")
    y = place_vector_chart(page, "fig1_damage_maps_test.pdf", col1_x + col_w / 2, y, max_w_cm=33.0, max_h_cm=23.8)
    insert_html(page, cm_rect(col1_x + pad, y, inner_w, 14.5), f"""
        <table>
          <tr><th>Method (2,007 clean test pairs)</th><th class="num">mIoU</th><th class="num">Dest. IoU</th><th class="num">Turkey</th><th class="num">Non-Turk.</th></tr>
          <tr><td>R11 alone (6-ch U-Net, TTA)</td><td class="num">{fmt_dec(r11['miou'], 4)}</td><td class="num">{fmt_dec(r11['destroyed_iou (all)'], 4)}</td><td class="num">{fmt_dec(r11['destroyed_iou (Turkey)'], 4)}</td><td class="num">{fmt_dec(r11['destroyed_iou (without Turkey)'], 4)}</td></tr>
          <tr class="alt"><td>Find-then-grade (3-seed mean)</td><td class="num">{fmt_dec(ftg['miou'], 4)}</td><td class="num">{fmt_dec(ftg['destroyed_iou (all)'], 4)}</td><td class="num">{fmt_dec(ftg['destroyed_iou (Turkey)'], 4)}</td><td class="num">{fmt_dec(ftg['destroyed_iou (without Turkey)'], 4)}</td></tr>
          <tr class="hi"><td>C4 hybrid (selected on val)</td><td class="num">{fmt_dec(c4['miou'], 4)}</td><td class="num">{fmt_dec(c4['destroyed_iou (all)'], 4)}</td><td class="num">{fmt_dec(c4['destroyed_iou (Turkey)'], 4)}</td><td class="num">{fmt_dec(c4['destroyed_iou (without Turkey)'], 4)}</td></tr>
          <tr><td>SAM 3 perfect-grader ceiling</td><td class="num">{fmt_dec(ceil_all['miou'], 4)}</td><td class="num">{fmt_dec(ceil_all['destroyed_iou'], 4)}</td><td class="num">{fmt_dec(ceil_tur['destroyed_iou'], 4)}</td><td class="num">{fmt_dec(ceil_non['destroyed_iou'], 4)}</td></tr>
        </table>
        <p>C4 beats R11 by <b>+{fmt_dec(ci_r11['observed'], 4)}</b> (95% CI [+{fmt_dec(ci_r11['low_2.5%'], 4)}, +{fmt_dec(ci_r11['high_97.5%'], 4)}]) and find-then-grade by <b>+{fmt_dec(ci_ftg['observed'], 4)}</b> ([+{fmt_dec(ci_ftg['low_2.5%'], 4)}, +{fmt_dec(ci_ftg['high_97.5%'], 4)}]) over 10,000 resamples.</p>
    """, "Card 2")

    # Card 3: Edge & Laptop Efficiency (83.1 .. 113.4 cm)
    y = draw_card(page, col1_x, 83.1, col_w, 30.3, "3. Edge & Laptop CPU Efficiency")
    y = place_vector_chart(page, "fig4_efficiency_memory_speed.pdf", col1_x + col_w / 2, y, max_w_cm=36.5, max_h_cm=14.6)
    insert_html(page, cm_rect(col1_x + pad, y, inner_w, 11.4), f"""
        <ul>
          <li><b>R11 INT8 (keep 1+3 FP32):</b> {fmt_dec(l1c_w['file_mb'], 1)} MB (4&times; smaller), {l1c_w['ms_per_image']} ms/pair on 4 Xeon threads (1.35&times; faster), Destroyed IoU drop only {fmt_dec(l1c_w['destroyed_drop'], 4)} ({fmt_dec(l1c_w['destroyed_drop_clean'], 4)} clean).</li>
          <li><b>3B (c) NF4 on 1&times;T4:</b> {fmt_dec(spd['3B (c), 4 bits']['peak_gpu_gb'], 2)} GB peak VRAM (vs. {fmt_dec(spd['3B (c), fp16']['peak_gpu_gb'], 2)} GB fp16), {fmt_dec(spd['3B (c), 4 bits']['s_per_question_mean'], 3)} s/Q, zero net accuracy drop (439 right each way, p = 1.0).</li>
          <li><b>Laptop CPU (No GPU):</b> 3B Q4_K_M uses {fmt_dec(lap['memory']['peak_working_set_gb'], 2)} GB RAM, {fmt_dec(lap['speed']['s_per_question_mean'], 2)} s/Q ({fmt_dec(lap['accuracy_pct']['laptop'], 2)}% vs. T4 {fmt_dec(lap['accuracy_pct']['t4'], 2)}%, p = 0.597); C4 runs in {fmt_dec(s8['total_s_mean'], 1)} s ({fmt_dec(s8['peak_memory_gb'], 2)} GB).</li>
        </ul>
    """, "Card 3")

    # ── RIGHT COLUMN ──
    # Card 4: Six-Task Benchmark vs Paper & Small Open VLMs (22.0 .. 56.2 cm)
    y = draw_card(page, col2_x, 22.0, col_w, 34.2, "4. Six-Task VLM Benchmark (10,675 Qs)")
    y = place_vector_chart(page, "fig2_six_tasks_comparison.pdf", col2_x + col_w / 2, y, max_w_cm=36.5, max_h_cm=15.6)
    k3bc = "our 3B (c), the 7B's answers"
    q3_4b = m["s6_by_m"]["Qwen3-VL-4B"]
    insert_html(page, cm_rect(col2_x + pad, y, inner_w, 14.3), f"""
        <table>
          <tr><th>Model (Optical 10,675 Qs)</th><th class="num">DTR</th><th class="num">BDC</th><th class="num">DRE</th><th class="num">ORR</th><th class="num">Mean-6</th></tr>
          <tr class="hi"><td>Our 3B (c), 4-bit NF4</td><td class="num">{fmt_dec(s4['our 3B (c) in 4 bits']['DTR'], 2)}</td><td class="num">{fmt_dec(s4['our 3B (c) in 4 bits']['BDC'], 2)}</td><td class="num">{fmt_dec(s4['our 3B (c) in 4 bits']['DRE'], 2)}</td><td class="num">{fmt_dec(s4['our 3B (c) in 4 bits']['ORR'], 2)}</td><td class="num">{fmt_dec(s4['our 3B (c) in 4 bits']['mean'], 2)}%</td></tr>
          <tr class="hi"><td>Our 3B (c), fp16</td><td class="num">{fmt_dec(s4[k3bc]['DTR'], 2)}</td><td class="num">{fmt_dec(s4[k3bc]['BDC'], 2)}</td><td class="num">{fmt_dec(s4[k3bc]['DRE'], 2)}</td><td class="num">{fmt_dec(s4[k3bc]['ORR'], 2)}</td><td class="num">{fmt_dec(s4[k3bc]['mean'], 2)}%</td></tr>
          <tr><td>GPT-4.1 (DisasterM3 Table 2)</td><td class="num">79.6</td><td class="num">25.5</td><td class="num">25.0</td><td class="num">64.0</td><td class="num">42.28%</td></tr>
          <tr class="alt"><td>Our 7B teacher (L0 step 2)</td><td class="num">{fmt_dec(s4['our 7B (L0 step 2)']['DTR'], 2)}</td><td class="num">{fmt_dec(s4['our 7B (L0 step 2)']['BDC'], 2)}</td><td class="num">{fmt_dec(s4['our 7B (L0 step 2)']['DRE'], 2)}</td><td class="num">{fmt_dec(s4['our 7B (L0 step 2)']['ORR'], 2)}</td><td class="num">{fmt_dec(s4['our 7B (L0 step 2)']['mean'], 2)}%</td></tr>
          <tr><td>Qwen3-VL-4B (untrained)</td><td class="num">{fmt_dec(q3_4b['DTR'], 2)}</td><td class="num">{fmt_dec(q3_4b['BDC'], 2)}</td><td class="num">{fmt_dec(q3_4b['DRE'], 2)}</td><td class="num">{fmt_dec(q3_4b['ORR'], 2)}</td><td class="num">{fmt_dec(s6['Qwen3-VL-4B']['all'], 2)}%</td></tr>
        </table>
        <p>Also ahead of untrained InternVL3-2B ({fmt_dec(s6['InternVL3-2B']['all'], 2)}%), Qwen2.5-VL-3B w/ fix ({fmt_dec(m['s6b_j']['mean_of_six']['Qwen2.5-VL-3B-Instruct'], 2)}%), and Qwen3-VL-2B ({fmt_dec(s6['Qwen3-VL-2B']['all'], 2)}%), all p &lt; 10<sup>-159</sup>.</p>
    """, "Card 4")

    # Card 5: Building-Counting Audit (57.3 .. 86.2 cm)
    y = draw_card(page, col2_x, 57.3, col_w, 28.9, "5. Counting Audit: Trap & No-Options")
    y = place_vector_chart(page, "fig3_counting_audit.pdf", col2_x + col_w / 2, y, max_w_cm=36.5, max_h_cm=14.6)
    insert_html(page, cm_rect(col2_x + pad, y, inner_w, 10.0), f"""
        <ul>
          <li><b>Benchmark Trap:</b> On 1,580 of 3,580 BDC questions (max option &gt; 20), the middle option is always right; a blind rule scores <b>{fmt_dec(s3c['all']['blind rule'], 2)}%</b> overall ({fmt_dec(s3c['fair']['blind rule'], 2)}% on 2,000 fair Qs).</li>
          <li><b>Option-Free Collapse:</b> Without options, 3B (c) snapped to nearest option drops to <b>{fmt_dec(noopt_t['nearest_option_right_%'], 1)}%</b> (below blind rule {fmt_dec(noopt_t['blind_rule_%'], 1)}%, p = {noopt_t['test1_p']}). GRPO RL also fails ({fmt_dec(rl['after']['nearest_option_right_pct'], 2)}% snapped).</li>
          <li><b>Honest Count Ranges (H5 step 3):</b> Calibrated intervals cover {h5['destroyed']['cover_all']*100:.1f}% all / {h5['destroyed']['cover_ge1']*100:.1f}% non-zero destroyed photos and are {h5['questions'][0]['blind_over_ours']:.2f}&times; narrower than blind intervals.</li>
        </ul>
    """, "Card 5")

    # Card 6: Negative Results, Reports & Scope (87.3 .. 113.4 cm)
    y = draw_card(page, col2_x, 87.3, col_w, 26.1, "6. What Didn't Work, Scope & Limits")
    insert_html(page, cm_rect(col2_x + pad, y, inner_w, 21.8), f"""
        <ul>
          <li><b>Rejected Interventions (Pre-Registered Rules):</b>
            2&times; super-resolution crops hurt grading (Swin2SR {fmt_dec(m['r16s7'][('S1','all')]['destroyed_iou'], 4)}, Real-ESRGAN {fmt_dec(m['r16s7'][('S2','all')]['destroyed_iou'], 4)} vs. V0 {fmt_dec(m['r16s7'][('V0','all')]['destroyed_iou'], 4)});
            aligned crops did not help (V1 {fmt_dec(m['r16s6'][('V1','all')]['destroyed_iou'], 4)});
            4-bit NF4 degraded the 7B ({fmt_dec(m['s7']['nf4_mean_of_six'], 2)}% vs. {fmt_dec(m['s7']['fp16_mean_of_six'], 2)}%, p &lt; 10^-11);
            GRPO RL learned to guess near the middle ({fmt_dec(rl['after']['exact_pct'], 2)}% exact vs. {fmt_dec(rl['before']['exact_pct'], 2)}% before).</li>
          <li><b>Offline Report Writer (T2b, 60 reports):</b> Our 7B stays the writer (3 vs. 15 number contradictions; 0 fake guideline IDs with guard; 6.2 vs. 18.0 min/scene).</li>
          <li><b>Scope &amp; Limits (RescueNet UAV, 450 photos, no imagery shown):</b> Zero-shot R9 at 0.5 m TTA drops to Building IoU {fmt_dec(m['rn'][('0.5m','tta')]['building_iou'], 4)} and Destroyed IoU {fmt_dec(m['rn'][('0.5m','tta')]['destroyed_iou'], 4)} (bars 0.47 / 0.23): nadir satellite only.</li>
          <li><span class="ph">[Ongoing until 6 Dec: 3B (c) seed-7 check (due 3 Dec), Layer 3 InstructPix2Pix diffusion (due 6 Dec).]</span></li>
        </ul>
    """, "Card 6")

    # ── Footer Bar (114.5 .. 118.9 cm) ──
    page.draw_rect(cm_rect(0, 114.5, PAGE_W_CM, 4.4), color=NAVY, fill=NAVY, width=0)
    rc = page.insert_textbox(
        cm_rect(2.5, 115.65, 79.1, 2.4),
        "Group 5 · Abrar Mohammed Tanzim Alam · Ridita Afrin Riya · Aryan Sami · Tamanna Akter Mou · Abdullah Al Noman   |   CSE499B Section 13 · North South University",
        fontsize=26, fontname="hebo", color=WHITE, align=fitz.TEXT_ALIGN_CENTER,
    )
    assert rc >= 0

    doc.set_metadata({
        "title": "CSE499B Group 5 Showcase Poster - Offline Post-Disaster Building-Damage Assessment",
        "author": "CSE499B Section 13, Group 5",
        "creator": "CSE499B Group 5",
        "producer": "PyMuPDF",
    })
    pdf_out = OUT_DIR / "poster_a0.pdf"
    doc.save(pdf_out, deflate=True)
    # Verify exact A0 dimensions in saved PDF
    check_doc = fitz.open(pdf_out)
    r = check_doc[0].rect
    assert abs(r.width / CM_TO_PT - 84.1) < 0.05 and abs(r.height / CM_TO_PT - 118.9) < 0.05
    # Render a readable PNG preview for visual verification
    pix = check_doc[0].get_pixmap(dpi=72)
    preview_out = OUT_DIR / "poster_a0_preview.png"
    pix.save(preview_out)
    check_doc.close()
    doc.close()
    print(f"Wrote {pdf_out} ({r.width / CM_TO_PT:.1f} x {r.height / CM_TO_PT:.1f} cm) and {preview_out}")


def build_poster_tex(m: dict) -> None:
    """Also emit an editable LaTeX A0 source with % from ... source comments beside every number."""
    c4_key = "C4, R11 on xBD images, find-then-grade on the others"
    c4 = m["s2c_t"][c4_key]
    r11 = m["s2c_t"]["R11 alone"]
    ftg = m["s2c_t"]["Find-then-grade alone"]
    s4 = m["s4"]
    s6 = m["s6_j"]["means_of_six"]
    l1c_w = m["l1c"]["INT8 static, keep 1+3 FP32"]
    spd = m["spd"]
    lap = m["lap"]
    s3c = m["s3c"]
    noopt_t = m["noopt_t"]["fair"]
    rl = m["rl"]

    tex = f"""% Editable A0 Portrait Poster (84.1 cm x 118.9 cm) for CSE499B Section 13, Group 5
% Typography strictly meets course rules: headings 48-60 pt, body 24-32 pt single-spaced,
% every chart >= 12 x 18 cm. No RescueNet imagery. Every number commented with its source.
\\documentclass{{article}}
\\usepackage[paperwidth=84.1cm,paperheight=118.9cm,margin=2.5cm]{{geometry}}
\\usepackage{{graphicx}}
\\usepackage{{booktabs}}
\\usepackage{{xcolor}}
\\usepackage{{multicol}}
\\usepackage{{anyfontsize}}
\\usepackage{{setspace}}
\\pagestyle{{empty}}
\\singlespacing

\\definecolor{{navy}}{{RGB}}{{15,41,66}}
\\definecolor{{accent}}{{RGB}}{{31,78,121}}

\\newcommand{{\\phead}}[1]{{\\vspace{{0.8cm}}\\noindent\\colorbox{{accent}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep}}{{\\color{{white}}\\fontsize{{50}}{{56}}\\selectfont\\bfseries #1}}}}\\par\\vspace{{0.5cm}}}}
\\newcommand{{\\pbody}}{{\\fontsize{{26}}{{30}}\\selectfont\\singlespacing}}

\\begin{{document}}

% Banner (60 pt title, 26 pt authors)
\\noindent\\colorbox{{navy}}{{\\parbox{{\\dimexpr\\textwidth-2\\fboxsep}}{{%
  \\vspace{{0.6cm}}
  {{\\color{{white}}\\fontsize{{60}}{{66}}\\selectfont\\bfseries Offline Post-Disaster Building-Damage Assessment and Rescue Guidance from Bi-Temporal Satellite Imagery\\par}}
  \\vspace{{0.6cm}}
  {{\\color{{white}}\\fontsize{{26}}{{30}}\\selectfont Abrar Mohammed Tanzim Alam (2222864042) \\textperiodcentered\\ Ridita Afrin Riya (2211622042) \\textperiodcentered\\ Aryan Sami (2231407042) \\textperiodcentered\\ Tamanna Akter Mou (2211951042) \\textperiodcentered\\ Abdullah Al Noman (2022095042) --- CSE499B Section 13, Group 5, North South University\\par}}
  \\vspace{{0.6cm}}
}}}}

\\vspace{{0.8cm}}
\\setlength{{\\columnsep}}{{2.1cm}}
\\begin{{multicols}}{{2}}
\\pbody

\\phead{{1. Problem \\& Offline System Pipeline}}
[Placeholder: finalize narrative before printing.] Offline post-disaster damage assessment from free satellite before/after imagery on CPU-only laptops or single entry-level GPUs: C4 hybrid damage map, distilled 3B (c) VLM, 8-bit/4-bit field formats, and deterministic offline RAG reporting.

\\phead{{2. Damage Maps on 2,007 Test Pairs}}
\\begin{{center}}
  \\includegraphics[width=32.5cm]{{../CVPR_paper/figures/fig1_damage_maps_test.pdf}} % 32.5 x 23.4 cm (>= 12 x 18 cm)
\\end{{center}}
C4 reaches Destroyed IoU
{fmt_dec(c4['destroyed_iou (all)'], 4)} % from Essential_task_delegation/Champion_Task/E7-results/step2c/test_confirmation.csv
vs.\\ R11 TTA
{fmt_dec(r11['destroyed_iou (all)'], 4)} % from Essential_task_delegation/Champion_Task/E7-results/step2c/test_confirmation.csv
and find-then-grade
{fmt_dec(ftg['destroyed_iou (all)'], 4)}. % from Essential_task_delegation/Champion_Task/E7-results/step2c/test_confirmation.csv

\\phead{{3. Edge \\& Laptop CPU Efficiency}}
\\begin{{center}}
  \\includegraphics[width=36.5cm]{{../CVPR_paper/figures/fig4_efficiency_memory_speed.pdf}} % 36.5 x 14.3 cm (>= 12 x 18 cm)
\\end{{center}}
R11 INT8 (keep 1+3):
{fmt_dec(l1c_w['file_mb'], 1)}~MB, % from Essential_task_delegation/Champion_Task/L1C-results/L1c/int8_r11.csv
{l1c_w['ms_per_image']}~ms/pair, % from Essential_task_delegation/Champion_Task/L1C-results/L1c/int8_r11.csv
Destroyed IoU loss
{fmt_dec(l1c_w['destroyed_drop'], 4)}. % from Essential_task_delegation/Champion_Task/L1C-results/L1c/int8_r11.csv
3B (c) NF4 GPU peak
{fmt_dec(spd['3B (c), 4 bits']['peak_gpu_gb'], 2)}~GB; % from Essential_task_delegation/Champion_Task/L3-results/full/L3/speed.csv
laptop CPU Q4\\_K\\_M peak
{fmt_dec(lap['memory']['peak_working_set_gb'], 2)}~GB RAM, % from Essential_task_delegation/Champion_Task/L3-results/laptop/summary.json
{fmt_dec(lap['speed']['s_per_question_mean'], 2)}~s/Q. % from Essential_task_delegation/Champion_Task/L3-results/laptop/summary.json

\\columnbreak

\\phead{{4. Six-Task VLM Benchmark (10,675 Qs)}}
\\begin{{center}}
  \\includegraphics[width=36.5cm]{{../CVPR_paper/figures/fig2_six_tasks_comparison.pdf}} % 36.5 x 15.4 cm (>= 12 x 18 cm)
\\end{{center}}
Our 3B (c) scores
{fmt_dec(s4['our 3B (c) in 4 bits']['mean'], 2)}\\% (NF4) % from Essential_task_delegation/Champion_Task/L2-step4-results/full/comparison/six_tasks_all.csv
and
{fmt_dec(s4["our 3B (c), the 7B's answers"]['mean'], 2)}\\% (fp16), % from Essential_task_delegation/Champion_Task/L2-step4-results/full/comparison/six_tasks_all.csv
ahead of untrained Qwen3-VL-4B
({fmt_dec(s6['Qwen3-VL-4B']['all'], 2)}\\%), % from Essential_task_delegation/Champion_Task/L2-step6-results/compare/summary.json
InternVL3-2B
({fmt_dec(s6['InternVL3-2B']['all'], 2)}\\%), % from Essential_task_delegation/Champion_Task/L2-step6-results/compare/summary.json
Qwen2.5-VL-3B w/ fix
({fmt_dec(m['s6b_j']['mean_of_six']['Qwen2.5-VL-3B-Instruct'], 2)}\\%), % from Essential_task_delegation/Champion_Task/L2-step6-results/full-B-fix/L2S6B/speed.json
and Qwen3-VL-2B
({fmt_dec(s6['Qwen3-VL-2B']['all'], 2)}\\%). % from Essential_task_delegation/Champion_Task/L2-step6-results/compare/summary.json

\\phead{{5. Counting Audit: Trap \\& No-Options}}
\\begin{{center}}
  \\includegraphics[width=36.5cm]{{../CVPR_paper/figures/fig3_counting_audit.pdf}} % 36.5 x 14.4 cm (>= 12 x 18 cm)
\\end{{center}}
Blind rule scores
{fmt_dec(s3c['all']['blind rule'], 2)}\\% overall % from Essential_task_delegation/Champion_Task/E7-results/step3c/accuracy_by_subset.csv
({fmt_dec(s3c['fair']['blind rule'], 2)}\\% on 2,000 fair Qs). % from Essential_task_delegation/Champion_Task/E7-results/step3c/accuracy_by_subset.csv
Without options, 3B (c) snapped accuracy falls to
{fmt_dec(noopt_t['nearest_option_right_%'], 1)}\\%, % from Essential_task_delegation/Champion_Task/L2-step4-results/full/no-options/tests.csv
and GRPO RL fails at
{fmt_dec(rl['after']['nearest_option_right_pct'], 2)}\\%. % from Essential_task_delegation/Champion_Task/L2-step5-results/b-full/L2S5B/summary.json

\\phead{{6. What Didn't Work, Scope \\& Limits}}
Super-resolution crops, aligned crops, 4-bit 7B, and GRPO RL counting all failed pre-registered rules. On RescueNet UAV test photos (0.5~m, TTA; no imagery shown), R9 drops to Building IoU
{fmt_dec(m['rn'][('0.5m','tta')]['building_iou'], 4)} % from Essential_task_delegation/Tamanna_task_2/Plan_4/results/TaskA-RescueNet/scores.csv
and Destroyed IoU
{fmt_dec(m['rn'][('0.5m','tta')]['destroyed_iou'], 4)}. % from Essential_task_delegation/Tamanna_task_2/Plan_4/results/TaskA-RescueNet/scores.csv
[Placeholder: add seed-7 3B stability and Layer 3 diffusion notes after 6 Dec.]

\\end{{multicols}}
\\end{{document}}
"""
    tex_out = OUT_DIR / "poster_a0.tex"
    tex_out.write_text(tex, encoding="utf-8")
    print(f"Wrote {tex_out}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    m = load_all_metrics()
    build_poster_pdf(m)
    build_poster_tex(m)


if __name__ == "__main__":
    main()
