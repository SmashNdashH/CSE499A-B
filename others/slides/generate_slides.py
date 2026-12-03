"""Generate the final CSE499B Group 5 presentation deck (PPTX) from repository results files.

Matches earlier decks (16:9 widescreen, Group 5 + all five names footer on EVERY slide).
No RescueNet imagery and no AI names anywhere.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

REPO_ROOT = Path(__file__).resolve().parents[2]
ETD = REPO_ROOT / "Essential_task_delegation"
FIG_DIR = REPO_ROOT / "others" / "CVPR_paper" / "figures"
OUT_DIR = Path(__file__).resolve().parent

FOOTER_TEXT = "Group 5 · Abrar Mohammed Tanzim Alam · Ridita Afrin Riya · Aryan Sami · Tamanna Akter Mou · Abdullah Al Noman"

C_NAVY = RGBColor(15, 41, 66)
C_ACCENT = RGBColor(31, 78, 121)
C_TEAL = RGBColor(0, 128, 128)
C_ORANGE = RGBColor(213, 94, 0)
C_BG = RGBColor(248, 250, 252)
C_WHITE = RGBColor(255, 255, 255)
C_TEXT = RGBColor(20, 30, 45)
C_MUTED = RGBColor(100, 116, 139)
C_BORDER = RGBColor(203, 213, 225)
C_ALT = RGBColor(241, 245, 249)
C_HI = RGBColor(219, 234, 254)


def read_csv_rows(rel_path: str) -> list[dict[str, str]]:
    with (ETD / rel_path).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_json(rel_path: str) -> dict:
    with (ETD / rel_path).open("r", encoding="utf-8") as f:
        return json.load(f)


def fmt_dec(val: str | float, dec: int) -> str:
    return f"{float(val):.{dec}f}"


def add_footer(slide, slide_num: int, total_slides: int, dark: bool = False) -> None:
    # Subtle rule above footer
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(6.90), Inches(12.13), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(51, 85, 119) if dark else C_BORDER
    line.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(6.98), Inches(10.8), Inches(0.32))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = FOOTER_TEXT
    r.font.name = "Arial"
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(203, 213, 225) if dark else C_MUTED

    nb = slide.shapes.add_textbox(Inches(11.6), Inches(6.98), Inches(1.13), Inches(0.32))
    ntf = nb.text_frame
    ntf.margin_left = ntf.margin_right = ntf.margin_top = ntf.margin_bottom = 0
    np_ = ntf.paragraphs[0]
    np_.alignment = PP_ALIGN.RIGHT
    nr = np_.add_run()
    nr.text = f"{slide_num:02d} / {total_slides:02d}"
    nr.font.name = "Arial"
    nr.font.size = Pt(11)
    nr.font.bold = True
    nr.font.color.rgb = RGBColor(203, 213, 225) if dark else C_MUTED


def add_header(slide, kicker: str, title: str) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_NAVY
    bar.line.fill.background()

    kb = slide.shapes.add_textbox(Inches(0.6), Inches(0.24), Inches(12.1), Inches(0.26))
    ktf = kb.text_frame
    ktf.margin_left = ktf.margin_top = ktf.margin_bottom = 0
    kp = ktf.paragraphs[0]
    kr = kp.add_run()
    kr.text = kicker.upper()
    kr.font.name = "Arial"
    kr.font.size = Pt(10.5)
    kr.font.bold = True
    kr.font.color.rgb = C_ORANGE

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.48), Inches(12.1), Inches(0.55))
    ttf = tb.text_frame
    ttf.margin_left = ttf.margin_top = ttf.margin_bottom = 0
    tp = ttf.paragraphs[0]
    tr = tp.add_run()
    tr.text = title
    tr.font.name = "Arial"
    tr.font.size = Pt(24)
    tr.font.bold = True
    tr.font.color.rgb = C_NAVY


def add_bullets(slide, left: float, top: float, width: float, height: float, items: list[tuple[str, str]], font_size: float = 14.0) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.05)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(8)
        p.line_spacing = 1.15
        r0 = p.add_run()
        r0.text = "▪  "
        r0.font.name = "Arial"
        r0.font.size = Pt(font_size)
        r0.font.color.rgb = C_ORANGE
        if lead:
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = "Arial"
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = C_NAVY
        r2 = p.add_run()
        r2.text = body
        r2.font.name = "Arial"
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = C_TEXT


def add_fitted_image(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float) -> None:
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    w = max_w
    h = w / aspect
    if h > max_h:
        h = max_h
        w = h * aspect
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_styled_table(slide, left: float, top: float, width: float, height: float,
                     headers: list[str], rows: list[list[str]], highlight_rows: set[int] | None = None,
                     font_size: float = 12.0) -> None:
    highlight_rows = highlight_rows or set()
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    for c_idx, h_txt in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.RIGHT
        r = p.add_run()
        r.text = h_txt
        r.font.name = "Arial"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for r_idx, row in enumerate(rows):
        is_hi = r_idx in highlight_rows
        bg = C_HI if is_hi else (C_ALT if r_idx % 2 == 1 else C_WHITE)
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.RIGHT
            r = p.add_run()
            r.text = val
            r.font.name = "Arial"
            r.font.size = Pt(font_size)
            r.font.bold = is_hi
            r.font.color.rgb = C_NAVY if is_hi else C_TEXT


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load exact results from repository CSV/JSON files
    s2 = {(r["scope"], r["method"]): r for r in read_csv_rows("Champion_Task/E7-results/step2/map_scores.csv")}
    s2c_t = {r["method"]: r for r in read_csv_rows("Champion_Task/E7-results/step2c/test_confirmation.csv")}
    s2c_r = {r["comparison"]: r for r in read_csv_rows("Champion_Task/E7-results/step2c/resampling.csv")}
    s4 = {r[""]: r for r in read_csv_rows("Champion_Task/L2-step4-results/full/comparison/six_tasks_all.csv")}
    s6_j = read_json("Champion_Task/L2-step6-results/compare/summary.json")
    s6b_j = read_json("Champion_Task/L2-step6-results/full-B-fix/L2S6B/speed.json")
    s3c = {r[""]: r for r in read_csv_rows("Champion_Task/E7-results/step3c/accuracy_by_subset.csv")}
    noopt_t = {r[""]: r for r in read_csv_rows("Champion_Task/L2-step4-results/full/no-options/tests.csv")}["fair"]
    rl = read_json("Champion_Task/L2-step5-results/b-full/L2S5B/summary.json")
    l1b = {r["variant"]: r for r in read_csv_rows("Champion_Task/L1B-results/L1b/int8_retry.csv")}
    l1c = {r["variant"]: r for r in read_csv_rows("Champion_Task/L1C-results/L1c/int8_r11.csv")}
    spd = {r["model"]: r for r in read_csv_rows("Champion_Task/L3-results/full/L3/speed.csv")}
    lap = read_json("Champion_Task/L3-results/laptop/summary.json")
    s7 = read_json("Champion_Task/L3-results/step7/full/summary.json")
    s8 = read_json("Champion_Task/L3-results/step8/summary.json")
    r16s6 = {(r["variant"], r["pairs"]): r for r in read_csv_rows("Champion_Task/R16c-results/step6/scores.csv")}
    r16s7 = {(r["variant"], r["pairs"]): r for r in read_csv_rows("Champion_Task/R16c-results/step7/scores.csv")}
    rn = {(r["scored_at"], r["mode"]): r for r in read_csv_rows("Tamanna_task_2/Plan_4/results/TaskA-RescueNet/scores.csv")}
    h5 = read_json("Tamanna_task_2/Plan_3/step4_results/summary.json")

    c4_key = "C4, R11 on xBD images, find-then-grade on the others"
    c4 = s2c_t[c4_key]
    r11 = s2c_t["R11 alone"]
    ftg = s2c_t["Find-then-grade alone"]
    ci_r11 = s2c_r[f"{c4_key} minus R11 alone"]
    ci_ftg = s2c_r[f"{c4_key} minus Find-then-grade alone"]
    k3bc = "our 3B (c), the 7B's answers"

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.author = "CSE499B Section 13, Group 5"
    prs.core_properties.title = "CSE499B Final Presentation - Offline Post-Disaster Damage Assessment"
    blank = prs.slide_layouts[6]
    TOTAL = 12

    # ── SLIDE 1: Title Slide ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_NAVY)
    accent_bar = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.15), Inches(1.4), Inches(0.08))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = C_ORANGE
    accent_bar.line.fill.background()

    tb = sl.shapes.add_textbox(Inches(0.6), Inches(1.38), Inches(12.1), Inches(0.35))
    r = tb.text_frame.paragraphs[0].add_run()
    r.text = "CSE499B · SENIOR DESIGN II · FINAL PRESENTATION · SECTION 13 · GROUP 5"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(147, 197, 253)

    tb2 = sl.shapes.add_textbox(Inches(0.6), Inches(1.88), Inches(12.1), Inches(1.9))
    tb2.text_frame.word_wrap = True
    r2 = tb2.text_frame.paragraphs[0].add_run()
    r2.text = "Offline Post-Disaster Building-Damage Assessment and Rescue Guidance from Bi-Temporal Satellite Imagery"
    r2.font.name = "Arial"
    r2.font.size = Pt(34)
    r2.font.bold = True
    r2.font.color.rgb = C_WHITE

    tb3 = sl.shapes.add_textbox(Inches(0.6), Inches(3.85), Inches(11.8), Inches(0.65))
    tb3.text_frame.word_wrap = True
    r3 = tb3.text_frame.paragraphs[0].add_run()
    r3.text = "Hybrid damage mapping (C4), distilled 3B vision-language reasoning, low-bit CPU deployment, and verified offline reporting"
    r3.font.name = "Arial"
    r3.font.size = Pt(16)
    r3.font.color.rgb = RGBColor(203, 213, 225)

    members = [
        ("Abrar Mohammed Tanzim Alam", "2222864042"),
        ("Ridita Afrin Riya", "2211622042"),
        ("Aryan Sami", "2231407042"),
        ("Tamanna Akter Mou", "2211951042"),
        ("Abdullah Al Noman", "2022095042"),
    ]
    for i, (name, sid) in enumerate(members):
        mx = 0.6 + (0.0 if i == 0 else (2.85 + (i - 1) * 2.35))
        mw = 2.75 if i == 0 else 2.25
        mb = sl.shapes.add_textbox(Inches(mx), Inches(5.15), Inches(mw), Inches(0.7))
        mtf = mb.text_frame
        mtf.word_wrap = True
        p1 = mtf.paragraphs[0]
        rm1 = p1.add_run()
        rm1.text = name
        rm1.font.name = "Arial"
        rm1.font.size = Pt(12.5)
        rm1.font.bold = True
        rm1.font.color.rgb = C_WHITE
        p2 = mtf.add_paragraph()
        rm2 = p2.add_run()
        rm2.text = sid
        rm2.font.name = "Arial"
        rm2.font.size = Pt(11)
        rm2.font.color.rgb = RGBColor(148, 163, 184)

    dept = sl.shapes.add_textbox(Inches(0.6), Inches(6.18), Inches(12.1), Inches(0.35))
    rd = dept.text_frame.paragraphs[0].add_run()
    rd.text = "Department of Electrical and Computer Engineering, North South University · December 2026"
    rd.font.name = "Arial"
    rd.font.size = Pt(12)
    rd.font.color.rgb = RGBColor(203, 213, 225)
    add_footer(sl, 1, TOTAL, dark=True)

    # ── SLIDE 2: Introduction & Motivation ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "1. Introduction", "Why Offline Post-Disaster Assessment Matters")
    add_bullets(sl, 0.6, 1.35, 12.1, 5.2, [
        ("[Placeholder: Motivation]", "Rescue coordinators need building-level damage maps, counts, and cited field guidance immediately after earthquakes, floods, and fires using free satellite before-and-after imagery."),
        ("Operational Constraint:", "Cloud VLM APIs (GPT-4o / GPT-4.1) fail when telecom infrastructure is down, and multi-GPU servers are unavailable at field command posts."),
        ("Hardware Target:", "End-to-end execution offline on a CPU-only laptop (no GPU) or a single entry-level T4 GPU."),
        ("Core Contributions:", "C4 hybrid damage map (0.4379 test Destroyed IoU, three graders averaged), distilled 3B (c) VLM (44.49% NF4 mean-of-six), rigorous counting audit, 8-bit/4-bit laptop formats, and a deterministic offline RAG report chain."),
    ], font_size=15.5)
    add_footer(sl, 2, TOTAL)

    # ── SLIDE 3: Related Work & Research Gap ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "2. Related Work", "Datasets, Concept Segmentation, Distillation, and Low-Bit Inference")
    add_bullets(sl, 0.6, 1.35, 12.1, 5.2, [
        ("Satellite & UAV Benchmarks:", "xBD (Gupta et al., CVPRW 2019) established bi-temporal satellite building grading; DisasterM3 (Wang et al., NeurIPS 2025) adds 6 multimodal reasoning tasks; RescueNet (Rahnemoonfar et al., Scientific Data 2023) covers low-altitude UAV scenes."),
        ("Promptable Concept Segmentation:", "SAM 3 (Carion et al., 2025) enables text-prompted ('building') instance outlining on pre-disaster imagery without task-specific mask training."),
        ("Open VLMs & Quantized Adaptation:", "Qwen2.5-VL, InternVL3, and Qwen3-VL provide strong multimodal backbones; QLoRA (Dettmers et al., NeurIPS 2023) enables 4-bit adapter training on constrained GPUs."),
        ("RL, Diffusion & Edge Gap:", "GRPO (DeepSeekMath, Shao et al., 2024) optimizes verifiable rewards; InstructPix2Pix (Brooks et al., CVPR 2023) motivates synthetic before-photo generation; we evaluate INT8 ONNX + NF4/Q4_K_M on field hardware."),
        ("[Placeholder: Literature Synthesis]", "Insert 2-line gap statement linking these four threads to our modular architecture."),
    ], font_size=14.5)
    add_footer(sl, 3, TOTAL)

    # ── SLIDE 4: System Method ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "3. Method", "Modular Offline Architecture: Each Component Does What It Does Best")
    add_bullets(sl, 0.6, 1.35, 12.1, 5.2, [
        ("1. Hybrid Damage Map (C4):", "Routes xBD-style pairs to R11 (6-channel before+after ResNet-50 U-Net, TTA) and non-xBD sources (e.g., Turkey earthquake) to find-then-grade (SAM 3 on 2x2 pre-disaster quarters + 3-seed Siamese ResNet-18 grader)."),
        ("2. Distilled 3B VLM (Mode c):", "Qwen2.5-VL-3B-Instruct trained via QLoRA (r=64, alpha=16, 211 steps) on 53,838 examples incorporating our 7B teacher's verified answers and 806 checked option examples, plus an fp32 overflow fix on visual.blocks.31.mlp.down_proj."),
        ("3. Laptop & Browser Formats:", "Static INT8 ONNX U-Net keeping 1+3 sensitive layers in FP32 (33.2 MB); NF4 4-bit 3B on GPU (2.40 GB on disk) and Q4_K_M + f16 vision GGUF on llama.cpp laptop CPU (3.27 GB)."),
        ("4. Deterministic Offline Reporting:", "Fixed code-orchestrated flow querying local Chroma/BM25 guideline index (EMS-98, INSARAG, Sphere) with automated number and citation-ID guards on our 7B writer."),
        ("[Placeholder: Diagram]", "Add clean end-to-end system block diagram before final rehearsal."),
    ], font_size=14.5)
    add_footer(sl, 4, TOTAL)

    # ── SLIDE 5: Damage Maps Chart (Section 3.6) ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "4. Experiments · Damage Maps (Section 3.6)", "C4 Combines R11's Strength Outside Turkey with Find-Then-Grade on Turkey")
    add_fitted_image(sl, FIG_DIR / "fig1_damage_maps_test.png", 0.55, 1.15, 8.2, 5.45)
    add_bullets(sl, 8.9, 1.45, 3.9, 5.0, [
        ("Unseen Test Split:", "2,007 clean optical pairs (E6); nothing was tuned on test."),
        ("Complementary Errors:", f"R11 leads outside Turkey ({fmt_dec(r11['destroyed_iou (without Turkey)'], 4)}) but collapses on Turkey ({fmt_dec(r11['destroyed_iou (Turkey)'], 4)}). Find-then-grade holds up on Turkey ({fmt_dec(ftg['destroyed_iou (Turkey)'], 4)})."),
        ("Bootstrap Confirmation:", f"C4 reaches {fmt_dec(c4['destroyed_iou (all)'], 4)}: +{fmt_dec(ci_r11['observed'], 4)} over R11 and +{fmt_dec(ci_ftg['observed'], 4)} over FTG (95% CIs above 0)."),
    ], font_size=13.5)
    add_footer(sl, 5, TOTAL)

    # ── SLIDE 6: Damage Maps Table (Section 3.6) ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "4. Experiments · Damage Maps Table (Section 3.6)", "Detailed Metrics on the 2,007 Unseen Clean Test Pairs (E7 Step 2 & 2c)")
    t1_headers = ["Method", "mIoU", "Destroyed IoU", "Building IoU", "Turkey Dest.", "Non-Turkey Dest."]
    t1_rows = [
        ["R11, single view", fmt_dec(s2[("clean pairs", "R11_std")]["miou"], 4), fmt_dec(s2[("clean pairs", "R11_std")]["destroyed_iou"], 4),
         fmt_dec(s2[("clean pairs", "R11_std")]["building_iou"], 4), fmt_dec(s2[("Turkey only", "R11_std")]["destroyed_iou"], 4), fmt_dec(s2[("clean pairs, without Turkey", "R11_std")]["destroyed_iou"], 4)],
        ["R11, TTA", fmt_dec(r11["miou"], 4), fmt_dec(r11["destroyed_iou (all)"], 4), fmt_dec(r11["building_iou"], 4),
         fmt_dec(r11["destroyed_iou (Turkey)"], 4), fmt_dec(r11["destroyed_iou (without Turkey)"], 4)],
        ["Find-then-grade, mean (3 seeds)", fmt_dec(ftg["miou"], 4), fmt_dec(ftg["destroyed_iou (all)"], 4), fmt_dec(ftg["building_iou"], 4),
         fmt_dec(ftg["destroyed_iou (Turkey)"], 4), fmt_dec(ftg["destroyed_iou (without Turkey)"], 4)],
        ["C4 hybrid (R11 xBD / FTG other)", fmt_dec(c4["miou"], 4), fmt_dec(c4["destroyed_iou (all)"], 4), fmt_dec(c4["building_iou"], 4),
         fmt_dec(c4["destroyed_iou (Turkey)"], 4), fmt_dec(c4["destroyed_iou (without Turkey)"], 4)],
        ["Perfect grader on SAM 3 (ceiling)", fmt_dec(s2[("clean pairs", "ceiling_sam3")]["miou"], 4), fmt_dec(s2[("clean pairs", "ceiling_sam3")]["destroyed_iou"], 4),
         fmt_dec(s2[("clean pairs", "ceiling_sam3")]["building_iou"], 4), fmt_dec(s2[("Turkey only", "ceiling_sam3")]["destroyed_iou"], 4), fmt_dec(s2[("clean pairs, without Turkey", "ceiling_sam3")]["destroyed_iou"], 4)],
    ]
    add_styled_table(sl, 0.6, 1.4, 12.13, 3.6, t1_headers, t1_rows, highlight_rows={3}, font_size=13.5)
    add_bullets(sl, 0.6, 5.25, 12.1, 1.4, [
        ("Trade-off:", f"R11 retains highest mIoU ({fmt_dec(r11['miou'], 4)}) and Building IoU ({fmt_dec(r11['building_iou'], 4)}); C4 trades some mIoU ({fmt_dec(c4['miou'], 4)}) to gain +0.0312 Destroyed IoU across all events; averaging three graders (E8) adds +0.0084 more, to 0.4379."),
        ("Headroom:", f"SAM 3 perfect-grader ceiling ({fmt_dec(s2[('clean pairs', 'ceiling_sam3')]['destroyed_iou'], 4)}) shows grading, not building detection, is the primary remaining bottleneck."),
    ], font_size=13.5)
    add_footer(sl, 6, TOTAL)

    # ── SLIDE 7: Six-Task VLM Benchmark (Sections 4.3 & 4.10) ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "4. Experiments · Vision-Language Models (Sections 4.3 & 4.10)", "Distilled 3B (c) Leads All Paper & Small Open Baselines on Mean of Six")
    add_fitted_image(sl, FIG_DIR / "fig2_six_tasks_comparison.png", 0.5, 1.15, 12.33, 4.55)
    add_bullets(sl, 0.6, 5.78, 12.1, 1.05, [
        ("Summary:", f"Our 3B (c) scores {fmt_dec(s4['our 3B (c) in 4 bits']['mean'], 2)}% (NF4) and {fmt_dec(s4[k3bc]['mean'], 2)}% (fp16) vs. GPT-4.1 (42.28%), DisasterM3 7B-FT (40.45%), Our 7B ({fmt_dec(s4['our 7B (L0 step 2)']['mean'], 2)}%), and untrained Qwen3-VL-4B ({fmt_dec(s6_j['means_of_six']['Qwen3-VL-4B']['all'], 2)}%), InternVL3-2B ({fmt_dec(s6_j['means_of_six']['InternVL3-2B']['all'], 2)}%), Qwen2.5-VL-3B w/ fix ({fmt_dec(s6b_j['mean_of_six']['Qwen2.5-VL-3B-Instruct'], 2)}%), Qwen3-VL-2B ({fmt_dec(s6_j['means_of_six']['Qwen3-VL-2B']['all'], 2)}%)."),
    ], font_size=12.5)
    add_footer(sl, 7, TOTAL)

    # ── SLIDE 8: Building-Counting Audit (Section 4.6 & 4.10) ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "4. Experiments · Counting Audit (Sections 4.6 & 4.10)", "Exposing the Benchmark Trap and Option-Free Reality")
    add_fitted_image(sl, FIG_DIR / "fig3_counting_audit.png", 0.5, 1.15, 12.33, 4.45)
    add_bullets(sl, 0.6, 5.68, 12.1, 1.15, [
        ("Key Finding:", f"Blind rule gets {fmt_dec(s3c['all']['blind rule'], 2)}% on all 3,580 BDC questions (100.0% on 1,580 pattern Qs). On 2,000 fair Qs, removing options drops 3B (c) from {fmt_dec(s3c['fair']['3B (c)'], 2)}% to {fmt_dec(noopt_t['nearest_option_right_%'], 1)}% snapped (below blind {fmt_dec(noopt_t['blind_rule_%'], 1)}%, p = {noopt_t['test1_p']}); GRPO RL also fails ({fmt_dec(rl['after']['nearest_option_right_pct'], 2)}% snapped, MAE {fmt_dec(rl['after']['mean_abs_error'], 2)})."),
    ], font_size=12.5)
    add_footer(sl, 8, TOTAL)

    # ── SLIDE 9: Edge & Laptop Efficiency (Sections 3.8, 4.4 & 4.10) ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "4. Experiments · Quantization & Laptop CPU (Sections 3.8, 4.4 & 4.10)", "4x Smaller Segmenter and 4.67 GB CPU-Only VLM")
    add_fitted_image(sl, FIG_DIR / "fig4_efficiency_memory_speed.png", 0.5, 1.15, 12.33, 4.35)
    l1c_w = l1c["INT8 static, keep 1+3 FP32"]
    add_bullets(sl, 0.6, 5.60, 12.1, 1.2, [
        ("Deployment Numbers:", f"R11 INT8 (keep 1+3): {fmt_dec(l1c_w['file_mb'], 1)} MB, {l1c_w['ms_per_image']} ms/pair on 4 Xeon threads (drop {fmt_dec(l1c_w['destroyed_drop'], 4)}). 3B (c) NF4: {fmt_dec(spd['3B (c), 4 bits']['peak_gpu_gb'], 2)} GB VRAM, {fmt_dec(spd['3B (c), 4 bits']['s_per_question_mean'], 3)} s/Q. Laptop CPU (Q4_K_M): {fmt_dec(lap['memory']['peak_working_set_gb'], 2)} GB RAM, {fmt_dec(lap['speed']['s_per_question_mean'], 2)} s/Q ({fmt_dec(lap['accuracy_pct']['laptop'], 2)}% vs. T4 {fmt_dec(lap['accuracy_pct']['t4'], 2)}%, p = 0.597). C4 on laptop CPU: {fmt_dec(s8['total_s_mean'], 1)} s, {fmt_dec(s8['peak_memory_gb'], 2)} GB."),
    ], font_size=12.2)
    add_footer(sl, 9, TOTAL)

    # ── SLIDE 10: Offline Reports, Calibrated Ranges & Ongoing Checks ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "4. Experiments · Reports, Count Ranges & Ongoing Checks", "Grounded Offline Reporting (T2b) & Calibrated Count Ranges (H5)")
    add_bullets(sl, 0.6, 1.35, 12.1, 5.3, [
        ("Offline Report Writer (T2b, 60 reports across 10 scenes):", "Our 7B stays the writer over Qwen2.5-3B-Instruct: 3 vs. 15 number contradictions left after re-asking, 0 fake guideline IDs with the ID guard, and 6.2 vs. 18.0 min/scene (all 60 reports finished offline)."),
        ("Fixed Queries Over Building Table (H2b):", "No VLM or Coder model met the 90% accuracy & RS(10) > 0 bar (best Coder-3B fp16: 73.9%, RS(10) -151.5), so counting and spatial lookups use deterministic SQL templates."),
        ("Calibrated Count Ranges (H5 step 3, done 1 Dec):", f"Frozen prediction intervals cover {h5['destroyed']['cover_all']*100:.1f}% of all 2,007 test photos ({h5['destroyed']['cover_ge1']*100:.1f}% where destroyed >= 1) and {h5['damaged']['cover_all']*100:.1f}% / {h5['damaged']['cover_ge1']*100:.1f}% for damaged, at {h5['questions'][0]['blind_over_ours']:.2f}x narrower width than blind intervals."),
        ("[Placeholder: Seed-7 3B Stability (due 3 Dec)]", "Insert seed-7 3B (c) mean-of-six variance once sessions 5–6 and scoring complete on 3 Dec."),
    ], font_size=14.2)
    add_footer(sl, 10, TOTAL)

    # ── SLIDE 11: What Didn't Work ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "5. What Didn't Work", "Pre-Registered Negative Results That Shaped the Final System")
    t5_headers = ["Intervention", "Baseline", "Observed Result", "Decision"]
    t5_rows = [
        ["Aligned crops at grading (R16c step 6)", f"V0 {fmt_dec(r16s6[('V0', 'all')]['destroyed_iou'], 4)}",
         f"V1 {fmt_dec(r16s6[('V1', 'all')]['destroyed_iou'], 4)} (CI [-0.0072, +0.0029])", "Rejected"],
        ["2x Super-resolution (Swin2SR, S1)", f"V0 {fmt_dec(r16s7[('V0', 'all')]['destroyed_iou'], 4)}",
         f"S1 {fmt_dec(r16s7[('S1', 'all')]['destroyed_iou'], 4)} (-0.0041, worse beyond noise)", "Rejected"],
        ["2x Super-resolution (Real-ESRGAN, S2)", f"V0 {fmt_dec(r16s7[('V0', 'all')]['destroyed_iou'], 4)}",
         f"S2 {fmt_dec(r16s7[('S2', 'all')]['destroyed_iou'], 4)} (-0.0060, worse beyond noise)", "Rejected"],
        ["4-bit NF4 quantization of 7B (L3 step 7)", f"fp16 {fmt_dec(s7['fp16_mean_of_six'], 2)}%",
         f"NF4 {fmt_dec(s7['nf4_mean_of_six'], 2)}% ({fmt_dec(s7['change'], 2)} pts, p < 10^-11)", "Keep 7B in fp16"],
        ["GRPO RL for option-free counting (L2 5b)", f"Exact {fmt_dec(rl['before']['exact_pct'], 2)}%",
         f"Exact {fmt_dec(rl['after']['exact_pct'], 2)}%, snapped {fmt_dec(rl['after']['nearest_option_right_pct'], 2)}% vs. blind {fmt_dec(rl['blind_rule_pct'], 2)}%", "Rejected"],
        ["Generated before-photos (Layer 3)", "R9 / copy-after",
         "[Placeholder: InstructPix2Pix diffusion check ongoing until 6 Dec]", "Pending (6 Dec)"],
    ]
    add_styled_table(sl, 0.6, 1.4, 12.13, 4.6, t5_headers, t5_rows, highlight_rows=set(), font_size=12.8)
    add_footer(sl, 11, TOTAL)

    # ── SLIDE 12: Limits, Scope & Conclusion ──
    sl = prs.slides.add_slide(blank)
    set_slide_bg(sl, C_BG)
    add_header(sl, "6–7. Limits, Scope & Conclusion", "Operational Boundaries and Final Takeaways")
    add_bullets(sl, 0.6, 1.35, 12.1, 5.2, [
        ("Imaging Scope:", f"Validated on nadir (straight-down) bi-temporal optical satellite imagery only. On RescueNet's 450 UAV test photos (0.5 m, TTA; no RescueNet imagery reproduced), zero-shot R9 drops to Building IoU {fmt_dec(rn[('0.5m', 'tta')]['building_iou'], 4)} and Destroyed IoU {fmt_dec(rn[('0.5m', 'tta')]['destroyed_iou'], 4)} (bars 0.47 / 0.23)."),
        ("Counting Scope:", "No evaluated VLM or map counter beats the blind rule without options; calibrated count ranges (H5) provide honest uncertainty bounds instead of overconfident point counts."),
        ("System Takeaway:", "Separating pixel-level damage mapping (C4 / INT8 R11), distilled scene reasoning (3B NF4 / Q4_K_M), deterministic queries, and guarded offline reporting delivers state-of-the-art benchmark accuracy on laptop-class hardware."),
        ("[Placeholder: Final Demo & Q&A]", "Add live offline showcase URL / QR code and booth demo cue once deployment is frozen on 7 Dec."),
    ], font_size=14.8)
    add_footer(sl, 12, TOTAL)

    pptx_out = OUT_DIR / "CSE499B_Final_Presentation.pptx"
    prs.save(pptx_out)

    # Self-verify: every slide has the exact Group 5 footer and all five names
    check = Presentation(pptx_out)
    assert len(check.slides) == TOTAL
    for idx, s in enumerate(check.slides, 1):
        texts = [sh.text_frame.text for sh in s.shapes if sh.has_text_frame]
        assert any(FOOTER_TEXT in t for t in texts), f"Slide {idx} missing exact Group 5 footer!"
    print(f"Wrote {pptx_out} ({TOTAL} slides, Group 5 footer verified on all {TOTAL}/{TOTAL} slides)")


if __name__ == "__main__":
    main()
