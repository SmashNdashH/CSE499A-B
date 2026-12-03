"""Builds the CSE499B final presentation (16:9 PPTX) with the poster's identity: a rapid-mapping product sheet.
Cool map-paper background, a dark ink neatline, Bahnschrift (condensed for headlines, regular for text; it ships with
Windows 10 and 11), and the damage colours (intact, damaged, destroyed) used only as data. Headlines state findings.
Charts are native PowerPoint charts. Every number is copied from a results file (README section 4,
Model_Comparison_Report.md). The map pictures come from others/poster/make_assets.py.

    D:\\CSE499AB_project\\cse499\\Scripts\\python.exe others\\slides\\build_slides.py
"""
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "poster" / "assets"
WIRE = HERE.parents[1] / "Essential_task_delegation" / "Wireframes"
OUT = HERE / "CSE499B_Final_Presentation_MapSheet.pptx"     # Neon's draft keeps CSE499B_Final_Presentation.pptx

SHEET, PANEL = RGBColor(0xEE, 0xF2, 0xF0), RGBColor(0xE4, 0xEB, 0xE9)
INK, SLATE, LINE = RGBColor(0x14, 0x23, 0x2B), RGBColor(0x4C, 0x5C, 0x63), RGBColor(0x9F, 0xB0, 0xAE)
PAPERM, OTHER = RGBColor(0x7F, 0x90, 0x92), RGBColor(0xB9, 0xC4, 0xC3)
INTACT, DAMAGED, DESTROYED = RGBColor(0x3C, 0x8D, 0x5A), RGBColor(0xE2, 0xA2, 0x1B), RGBColor(0xC3, 0x3D, 0x2E)
HEAD, BODY = "Bahnschrift SemiBold Condensed", "Bahnschrift"
FOOTER = "Group 5: Abrar Mohammed Tanzim Alam, Ridita Afrin Riya, Aryan Sami, Tamanna Akter Mou, Abdullah Al Noman"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = prs.slide_width, prs.slide_height
M = Inches(0.32)                     # the neatline's inset
L = Inches(0.75)                     # the content's left edge
page = [0]


def box(s, x, y, w, h, fill=None, line=None, weight=1.0):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    if fill is None:
        r.fill.background()
    else:
        r.fill.solid(); r.fill.fore_color.rgb = fill
    if line is None:
        r.line.fill.background()
    else:
        r.line.color.rgb = line; r.line.width = Pt(weight)
    r.shadow.inherit = False
    return r


def rule(s, x1, y1, x2, y2, color=INK, weight=1.0):
    c = s.shapes.add_connector(1, x1, y1, x2, y2); c.line.color.rgb = color; c.line.width = Pt(weight)
    return c


def text(s, x, y, w, h, paras, size=18, color=INK, font=BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space=1.12, after=0):
    """paras: a string, or a list of paragraphs, each a list of (text, style) runs."""
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    paras = [[(paras, {})]] if isinstance(paras, str) else paras
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = space; p.space_after = Pt(after)
        for t, st in para:
            r = p.add_run(); r.text = t; f = r.font
            f.name = st.get("font", font); f.size = Pt(st.get("size", size)); f.bold = st.get("bold", False)
            f.color.rgb = st.get("color", color)
    return tb


def sheet(title=None, notes=""):
    """A map-sheet slide: paper, a double neatline, a findings headline, and the course footer inside the frame."""
    s = prs.slides.add_slide(prs.slide_layouts[6]); page[0] += 1
    box(s, 0, 0, W, H, SHEET)
    box(s, M, M, W - 2 * M, H - 2 * M, None, INK, 2.25)
    box(s, M + Inches(0.06), M + Inches(0.06), W - 2 * M - Inches(0.12), H - 2 * M - Inches(0.12), None, INK, 0.5)
    if title:
        text(s, L, Inches(0.62), Inches(11.8), Inches(1.0), title, size=36, font=HEAD, space=0.95)
    fy = H - M - Inches(0.5)
    rule(s, M + Inches(0.06), fy, W - M - Inches(0.06), fy, INK, 0.75)
    text(s, L, fy + Inches(0.13), Inches(10.6), Inches(0.3), FOOTER, size=11, color=INK)
    text(s, W - L - Inches(0.6), fy + Inches(0.13), Inches(0.6), Inches(0.3), str(page[0]), size=11, font=HEAD, align=PP_ALIGN.RIGHT)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def block(s, x, y, w, head, body, size=16, head_size=20):
    """A finding: a short headline under an ink rule, then its text. No card, no accent stripe."""
    rule(s, x, y, x + w, y, INK, 1.5)
    text(s, x, y + Inches(0.1), w, Inches(0.45), head, size=head_size, font=HEAD)
    return text(s, x, y + Inches(0.55), w, Inches(2.6), body, size=size, color=INK)


def fact(s, x, y, w, big, label, size=54):
    text(s, x, y, w, Inches(0.95), big, size=size, font=HEAD)
    text(s, x, y + Inches(0.95), w, Inches(0.8), label, size=15, color=INK)


def legend(s, x, y, size=14):
    for i, (n, c) in enumerate((("Intact", INTACT), ("Damaged", DAMAGED), ("Destroyed", DESTROYED))):
        bx = x + i * Inches(1.45)
        box(s, bx, y + Inches(0.04), Inches(0.2), Inches(0.2), c, INK, 0.5)
        text(s, bx + Inches(0.28), y, Inches(1.1), Inches(0.3), n, size=size)


def picture(s, path, x, y, w, h):
    """Places a picture cropped to fill exactly w x h (centre crop), with a thin ink border."""
    pic = s.shapes.add_picture(str(path), x, y)
    iw, ih = pic.width, pic.height
    scale = max(w / iw, h / ih)
    cw, ch = (iw * scale - w) / (iw * scale), (ih * scale - h) / (ih * scale)
    pic.crop_left = pic.crop_right = cw / 2; pic.crop_top = pic.crop_bottom = ch / 2
    pic.left, pic.top, pic.width, pic.height = x, y, w, h
    pic.line.color.rgb = INK; pic.line.width = Pt(0.75)
    return pic


def hbar(s, x, y, w, h, rows, maxv, fmt='0.0'):
    """rows: (label, value, colour, dashed outline?). Native horizontal bar chart, quiet axes."""
    cd = CategoryChartData(); cd.categories = [r[0] for r in rows]; cd.add_series("", [r[1] for r in rows])
    ch = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, x, y, w, h, cd).chart
    ch.has_legend = False; ch.has_title = False
    pl = ch.plots[0]; pl.gap_width = 40; pl.has_data_labels = True
    dl = pl.data_labels; dl.number_format = fmt; dl.number_format_is_linked = False; dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(14); dl.font.name = HEAD; dl.font.color.rgb = INK
    for i, r in enumerate(rows):
        pt = pl.series[0].points[i]
        if r[2] is None:
            pt.format.fill.background(); pt.format.line.color.rgb = INK; pt.format.line.width = Pt(1.5); pt.format.line.dash_style = 4
        else:
            pt.format.fill.solid(); pt.format.fill.fore_color.rgb = r[2]
    ca, va = ch.category_axis, ch.value_axis
    ca.reverse_order = True; ca.tick_labels.font.size = Pt(14); ca.tick_labels.font.name = BODY; ca.tick_labels.font.color.rgb = INK
    ca.format.line.color.rgb = INK; ca.has_major_gridlines = False
    va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = maxv
    return ch


# 1. Cover: the triptych is the memorable element
s = sheet(notes="Who we are, and the one-sentence pitch: two satellite photos in, a damage map, counts and reports out, offline.")
text(s, L, Inches(0.7), Inches(12), Inches(1.6), "Building damage, mapped offline from two satellite photos", size=46, font=HEAD, space=0.92)
text(s, L, Inches(1.62), Inches(12), Inches(0.5), "A damage map, exact counts and rescue reports, made on one laptop with no internet.", size=19)
pw, gap, py = Inches(3.75), Inches(0.2), Inches(2.3)
for i, (f, cap) in enumerate((("before", "Before"), ("after", "After"), ("map", "Our damage map"))):
    x = L + i * (pw + gap)
    picture(s, ASSETS / f"santa_rosa_wildfire_00000058_{f}.jpg", x, py, pw, Inches(3.2))
    text(s, x, py + Inches(3.28), pw, Inches(0.3), cap, size=15, font=HEAD)
legend(s, L + 2 * (pw + gap) - Inches(0.1), py + Inches(3.62), size=13)
text(s, L, py + Inches(3.62), Inches(7.6), Inches(0.3), "Santa Rosa wildfire, a clean validation pair. Destroyed-building IoU 0.75 on this pair.", size=13, color=SLATE)
text(s, L, Inches(6.4), Inches(12), Inches(0.3), "CSE499B Senior Design II, Section 13, North South University. Final presentation, December 2026.", size=13, color=SLATE)

# 2. The problem
s = sheet([[("Coordinators need building-level damage in hours, often with no internet", {})]],
          notes="Why it matters: the first 72 hours; field teams often have no connectivity; a language model asked for counts guesses.")
block(s, L, Inches(1.95), Inches(5.6), "What they need",
      "Which buildings collapsed, how many, and where to search first, for an area hit by an earthquake, flood, storm or fire.")
block(s, L, Inches(3.75), Inches(5.6), "What gets in the way",
      "Manual review of satellite photos takes days. Cloud models need the internet. A language model asked \"how many are destroyed?\" guesses: passing a real map's count through one lost 10 points against the map's own count.")
block(s, Inches(6.9), Inches(1.95), Inches(5.7), "What we built",
      [[("1  ", {"font": HEAD}), ("A damage map from a before-and-after satellite pair", {})],
       [("2  ", {"font": HEAD}), ("A building table: exact counts, distances, a likely range", {})],
       [("3  ", {"font": HEAD}), ("Search hot spots and safe areas", {})],
       [("4  ", {"font": HEAD}), ("Six reports by our own 7B, with real guideline citations", {})],
       [("5  ", {"font": HEAD}), ("Questions answered by our 3B, on a laptop", {})]], size=17)
text(s, Inches(6.9), Inches(5.45), Inches(5.7), Inches(0.8), "All of it runs offline. Every output is a model's estimate, to be checked by people on the ground.", size=16, color=SLATE)

# 3. How the damage-map score moved
s = sheet([[("Changing what the model sees beat tuning how it learns", {})]],
          notes="Destroyed-building IoU on validation. Tuning stalled below 0.30 on two seeds; the before-photo and find-then-grade moved it; the mix C4 was chosen before the test.")
steps = [("0.166", "CSE499A baseline", "after-photo U-Net"), ("0.297", "15 recipes, two seeds", "the tuning ceiling"),
         ("0.307", "Find-then-grade", "SAM 3 outlines, our grader"), ("0.363", "The mix (C4)", "chosen on validation")]
sw = Inches(2.9)
for i, (v, h, b) in enumerate(steps):
    x = L + i * (sw + Inches(0.12))
    rule(s, x, Inches(2.0), x + sw, Inches(2.0), INK, 3.0 if i == 3 else 1.0)
    text(s, x, Inches(2.12), sw, Inches(1.0), v, size=60, font=HEAD, color=INK if i == 3 else SLATE)
    text(s, x, Inches(3.2), sw, Inches(0.4), h, size=19, font=HEAD)
    text(s, x, Inches(3.58), sw, Inches(0.4), b, size=15, color=SLATE)
block(s, L, Inches(4.35), Inches(5.75), "What moved it",
      "The before-photo cut the worst misses: 28% of missed destroyed pixels called background, against 58%. Find-then-grade outlines each building with SAM 3 and grades it with our 45 MB network.", size=16)
block(s, Inches(6.85), Inches(4.35), Inches(5.75), "What didn't",
      "Extra xBD tiles, majority voting, aligned crops, super-resolution (0.3025 and 0.3006 against 0.3066) and small EfficientSAM3 finders all failed their tests.", size=16)

# 4. Unseen test pairs
s = sheet([[("On 2,007 unseen pairs the mix reaches 0.438, above the goal of 0.30", {})]],
          notes="Test pairs used once. The U-Net fails on Turkey's oblique photos; find-then-grade holds there; the mix uses each where it works. Both gains are beyond chance. Since 2 Dec each building is graded by three graders averaged, which adds 0.008 more, also beyond chance; that is why the mix now beats find-then-grade on Turkey too.")
cd = CategoryChartData(); cd.categories = ["All pairs", "Turkey", "Other events"]
cd.add_series("U-Net, before and after", (0.3984, 0.0867, 0.4672)); cd.add_series("Find-then-grade", (0.3898, 0.3231, 0.4105)); cd.add_series("The mix, 3 graders (ours)", (0.4379, 0.3554, 0.4609))
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, L - Inches(0.1), Inches(1.85), Inches(7.3), Inches(4.7), cd).chart
ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
ch.legend.font.size = Pt(14); ch.legend.font.name = BODY
pl = ch.plots[0]; pl.gap_width = 55; pl.overlap = -6; pl.has_data_labels = True
pl.data_labels.number_format = '0.00'; pl.data_labels.number_format_is_linked = False
pl.data_labels.font.size = Pt(13); pl.data_labels.font.name = HEAD; pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
for sr, c in zip(pl.series, (OTHER, PAPERM, INK)):
    sr.format.fill.solid(); sr.format.fill.fore_color.rgb = c
ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False; ch.value_axis.maximum_scale = 0.55; ch.value_axis.minimum_scale = 0
ch.category_axis.tick_labels.font.size = Pt(15); ch.category_axis.tick_labels.font.name = BODY; ch.category_axis.format.line.color.rgb = INK
picture(s, ASSETS / "turkey_earthquake0_post_380_map.jpg", Inches(7.65), Inches(1.95), Inches(4.95), Inches(2.75))
text(s, Inches(7.65), Inches(4.78), Inches(4.95), Inches(0.6), "Turkey: the U-Net finds no destroyed building here; find-then-grade outlines and grades each one (IoU 0.46).", size=13, color=SLATE)
legend(s, Inches(7.65), Inches(5.42), size=13)
text(s, Inches(7.65), Inches(5.85), Inches(4.95), Inches(0.6), "The mix beats the U-Net by 0.031 and find-then-grade by 0.040, beyond chance (10,000 resamples).", size=14)

# 5. Distillation
s = sheet([[("A 3B model learned from our 7B, then beat it", {})]],
          notes="Two students, chosen on held-out training questions before the benchmark: (c), the 7B's checked answers, won 45.12 to 35.95.")
block(s, L, Inches(1.95), Inches(3.75), "The teacher", "Our 7B (Qwen2.5-VL), fine-tuned with QLoRA on DisasterM3 and trained again at full photo size: 39.20 on the benchmark.", size=16)
block(s, Inches(4.75), Inches(1.95), Inches(3.75), "Two students", "One learns the 7B's probabilities, one its checked answers plus 806 options examples. The choice was made on 1,962 held-out training questions.", size=16)
block(s, Inches(8.75), Inches(1.95), Inches(3.85), "The choice", "Checked answers won, 45.12 against 35.95 (p < 0.0001), before the benchmark was opened.", size=16)
fact(s, L, Inches(4.45), Inches(3.75), "43.7%", "our 3B in 16 bits, mean of six tasks, 10,675 questions")
fact(s, Inches(4.75), Inches(4.45), Inches(3.75), "44.5%", "our 3B in 4 bits: no loss from the smaller format (p = 1.0)")
fact(s, Inches(8.75), Inches(4.45), Inches(3.85), "+4.5", "points above its teacher: ahead on counting, roads and relations")

# 6. Benchmark ranking
s = sheet([[("Our 3B is above every model in the DisasterM3 paper, GPT-4.1 included", {})]],
          notes="Mid grey rows are the paper's own numbers (Table 2). Our scorer reproduces the paper: the untrained Qwen2.5-VL-3B scores 26.55 with ours, 26.25 in the paper.")
rows = [("Our 3B, 4-bit", 44.49, INK), ("Our 3B, 16-bit", 43.74, INK), ("GPT-4.1", 42.28, PAPERM), ("InternVL3-8B, fine-tuned", 41.73, PAPERM),
        ("Qwen2.5-VL-72B", 40.52, PAPERM), ("Qwen2.5-VL-7B, fine-tuned", 40.45, PAPERM), ("GPT-4o", 39.32, PAPERM), ("Our 7B, the teacher", 39.20, INK),
        ("Qwen3-VL-4B", 33.37, OTHER), ("InternVL3-2B", 26.97, OTHER), ("Qwen2.5-VL-3B, base", 26.55, OTHER), ("Qwen3-VL-2B", 26.50, OTHER)]
hbar(s, L - Inches(0.1), Inches(1.8), Inches(8.1), Inches(4.85), rows, 50)
block(s, Inches(8.95), Inches(2.0), Inches(3.65), "Question by question", "Ahead of all four small open models beyond chance: +15.7 to +19.1 points (p < 10⁻¹⁵⁹).", size=15)
block(s, Inches(8.95), Inches(3.9), Inches(3.65), "How to read it", "Dark: ours. Mid: the paper's own numbers. Light: small open models we ran with the same prompts and scorer.", size=15)

# 7. Counting
s = sheet([[("Counts come from the map: the benchmark's counting can be gamed", {})]],
          notes="On 1,580 counting questions the middle option is always right, so a blind rule scores 66.98%. On the 2,002 fair questions our 3B leads only when it reads the options; its own number falls below the rule.")
crow = [("Our 3B, reading the options", 57.45, INK), ("Our map, nearest option", 42.2, PAPERM), ("Blind rule, no photo", 40.9, None),
        ("Our 3B, its own number", 35.6, OTHER), ("Best small open model", 34.9, OTHER), ("Our 7B", 32.0, OTHER)]
hbar(s, L - Inches(0.1), Inches(1.85), Inches(7.6), Inches(4.6), crow, 65)
block(s, Inches(8.45), Inches(2.0), Inches(4.15), "The trap", "On 1,580 counting questions the middle option is always right: a rule that never sees the photo scores 66.98%.", size=15)
block(s, Inches(8.45), Inches(3.75), Inches(4.15), "Our answer", "Counts come from the map, each with a likely range frozen before the test: it covers 89% of test photos and is 2.2 times narrower than a blind rule's.", size=15)

# 8. In the field
s = sheet([[("Everything runs on a laptop with no GPU", {})]],
          notes="Memory and speed per format. On the laptop the 3B answers like the GPU on the same 360 questions, at 84 s each. The 8-bit map model loses 0.001 destroyed IoU.")
data = [("Model and format", "Where", "Memory", "Per item", "Score"),
        ("3B, 4-bit", "T4 GPU", "3.03 GB", "1.7 s", "44.5%"), ("3B, Q4_K_M", "Laptop CPU", "4.67 GB", "84 s", "as the GPU (p = 0.60)"),
        ("7B, 4-bit", "T4 GPU", "8.64 GB", "4.8 s", "37.6%, −1.6 points"), ("Map model, 8-bit", "CPU, 4 threads", "33 MB file", "1.75 s", "−0.0014 IoU"),
        ("Map model, 8-bit", "Web browser", "33 MB file", "3–5 s", "100% of pixels the same"), ("Full map (C4)", "Laptop CPU", "6.85 GB", "164 s", "7 of 8 photos the same")]
tbl = s.shapes.add_table(len(data), 5, L, Inches(1.95), Inches(8.3), Inches(4.3)).table
for c, wd in enumerate((2.0, 1.7, 1.3, 1.1, 2.2)):
    tbl.columns[c].width = Inches(wd)
for r, row in enumerate(data):
    for c, v in enumerate(row):
        cell = tbl.cell(r, c); cell.text = v; cell.fill.solid()
        cell.fill.fore_color.rgb = INK if r == 0 else (PANEL if r in (1, 4) else SHEET)
        f = cell.text_frame.paragraphs[0].runs[0].font
        f.size = Pt(15); f.name = HEAD if r == 0 else BODY; f.bold = r in (1, 4); f.color.rgb = SHEET if r == 0 else INK
fact(s, Inches(9.45), Inches(2.0), Inches(3.2), "4.67 GB", "for our 3B on a laptop's CPU, no GPU")
fact(s, Inches(9.45), Inches(4.0), Inches(3.2), "33 MB", "for the map model, which runs inside a web browser")

# 9. Trustworthy outputs
s = sheet([[("Every number in a report is checked before it is shown", {})]],
          notes="Reports: a fixed flow, every number checked against the facts and re-asked. Count ranges: frozen on validation, tested once on unseen photos.")
block(s, L, Inches(1.95), Inches(5.75), "Offline reports, written by our 7B",
      [[("Six reports per scene, from the map's facts and 405 guideline passages (EMS-98, INSARAG, Sphere), with the internet off.", {})], [("", {})],
       [("First run: 13 wrong numbers of 129. With every number checked and re-asked: 0 of 191. With a stricter rule: 0 wrong, unsourced or misused numbers in 12 reports.", {})], [("", {})],
       [("The cloud version we started from: 0 citations, 33 invented plan numbers.", {})]], size=16)
block(s, Inches(6.85), Inches(1.95), Inches(5.75), "A likely range for every count",
      [[("Frozen on validation before the test was opened, then tested once on 2,007 photos.", {})], [("", {})],
       [("Destroyed: 0.891 of photos covered, 0.811 of those with destroyed buildings. Damaged: 0.888.", {})], [("", {})],
       [("On benchmark questions, 2.23 times narrower than a blind rule's ranges. The unseen Noto earthquake fails (0.441): we state it as a limit.", {})]], size=16)

# 10. Negative results
s = sheet([[("Tested and dropped: each against a rule fixed before the run", {})]],
          notes="Negative results are reported, not hidden; each one tells us something.")
neg = [("Tuning the recipe", "15 one-change runs: none beat the reference beyond seed noise."),
       ("Super-resolution", "Sharper crops made grading worse: 0.3025 and 0.3006 against 0.3066."),
       ("The 7B as grader", "176 of 300 buildings right, against our 45 MB grader's 212."),
       ("The 7B in 4 bits", "37.56 against 39.20 in 16 bits (p < 10⁻⁴): it stays in 16 bits."),
       ("Reinforcement learning", "Two runs: mean count error fell, exact counts fell from 22.6% to 13.7%."),
       ("Drone photos", "The satellite U-Net: building IoU 0.32 on RescueNet. [Fine-tune: 5 Dec]")]
for i, (h, b) in enumerate(neg):
    block(s, L + (i % 3) * Inches(4.0), Inches(1.95) + (i // 3) * Inches(2.25), Inches(3.75), h, b, size=16)

# 11. Scope and what's next
s = sheet([[("Built for planning across an area, from photos taken straight down", {})]],
          notes="Scope and the results still to come; the bracketed items are filled in as results arrive.")
block(s, L, Inches(1.95), Inches(5.75), "What it is for",
      [[("Coordinators planning across an area, from satellite or straight-down aerial before-and-after photos.", {})], [("", {})],
       [("Not ground or phone photos of one building. Hot spots are places to check, not findings. Every output is a model's estimate, to be checked by people on the ground.", {})]], size=16)
block(s, Inches(6.85), Inches(1.95), Inches(5.75), "Still to come, before 8 Dec",
      [[("The 3B trained again with a second seed, to measure seed noise [3 Dec]", {})], [("", {})],
       [("Generated before-photos for disasters with none [3 Dec]", {})], [("", {})],
       [("The map model fine-tuned on drone photos [5 Dec]", {})], [("", {})],
       [("The app's local helper: the full map and the 3B on a laptop [6 Dec]", {})]], size=16)

# 12. Conclusion
s = sheet([[("Two satellite photos in; a map, counts and reports out, offline", {})]], notes="Close on the three results.")
fact(s, L, Inches(2.2), Inches(3.8), "0.438", "destroyed-building IoU on 2,007 unseen test pairs; the goal was 0.30", size=72)
fact(s, Inches(4.85), Inches(2.2), Inches(3.8), "44.5%", "our 3B on the benchmark, above every model in the DisasterM3 paper", size=72)
fact(s, Inches(8.95), Inches(2.2), Inches(3.7), "0", "wrong numbers in 12 reports written offline, each checked against the map", size=72)
text(s, L, Inches(5.3), Inches(11.9), Inches(0.8), "Questions?", size=40, font=HEAD)
text(s, L, Inches(6.0), Inches(11.9), Inches(0.4), "Every result, comparison and decision: github.com/SmashNdashH/CSE499A-B", size=15, color=SLATE)

prs.save(OUT)
print(f"wrote {OUT} ({page[0]} slides)")
