"""Gives CSE499B_Final_Presentation_Signal.pptx the animated deck's look (others/slides/animated/): its fonts
(Source Serif 4, DM Sans, IBM Plex Mono), its colours and text shading (warm off-white on navy, muted greys, gold and
dark gold), and the navy 80 px grid background on the dark slides. Slides, text and charts are not otherwise changed.
The result is saved beside it as CSE499B_Final_Presentation_Signal_deckstyle.pptx; the Signal file is left as it is.
    D:\\CSE499AB_project\\cse499\\Scripts\\python.exe others\\slides\\restyle_signal_like_deck.py
"""
import shutil
from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_FILL
from pptx.util import Emu

HERE = Path(__file__).resolve().parent
SRC = HERE / "CSE499B_Final_Presentation_Signal.pptx"
OUT = HERE / "CSE499B_Final_Presentation_Signal_deckstyle.pptx"
GRID = HERE / "animated" / "navy_grid.png"

FONTS = {"Georgia": "Source Serif 4", "Segoe UI": "DM Sans", "Consolas": "IBM Plex Mono"}
# The deck's tokens: navy 1C2644, navy-alt 232F55, cream F0ECE3, cream-alt E6E0D4, text-warm E2DCD0, muted-dark 8A96A8,
# ink 1A2030, muted-light 5A6270, gold C8A870, gold-ink 7F6127, border-dark 2E3D5C, border-light CAC4B4, bar 8A93A0.
FILL = {"0F1B2D": "1C2644", "22324A": "232F55", "FBF8F1": "F0ECE3", "F6F0E4": "F0ECE3", "B8862B": "C8A870", "D9A940": "C8A870",
        "F1E8D4": "E6E0D4", "FFFFFF": "F6F3EC", "CDBF9F": "CAC4B4", "8A93A3": "8A93A0", "5B6475": "5A6270"}
TEXT_LIGHT = {"0F1B2D": "1A2030", "22324A": "1A2030", "B8862B": "7F6127", "5B6475": "5A6270", "F6F0E4": "E2DCD0", "D9A940": "7F6127"}
TEXT_DARK = {"F6F0E4": "E2DCD0", "D9A940": "C8A870", "B8862B": "C8A870", "D9D2C2": "E2DCD0", "C9C2B2": "8A96A8", "5B6475": "8A96A8", "0F1B2D": "E2DCD0"}
LINE = {"CDBF9F": "CAC4B4", "22324A": "2E3D5C", "0F1B2D": "1A2030", "B8862B": "C8A870"}


def make_grid(w=1920, h=1080, step=80):
    """The deck's dark-slide background: navy with 1 px lines at 3% white every 80 px."""
    im = Image.new("RGB", (w, h), (0x1C, 0x26, 0x44))
    d = ImageDraw.Draw(im)
    line = tuple(round(c + (255 - c) * 0.03) for c in (0x1C, 0x26, 0x44))
    for x in range(0, w, step):
        d.line([(x, 0), (x, h)], fill=line)
    for y in range(0, h, step):
        d.line([(0, y), (w, y)], fill=line)
    im.save(GRID)


def hexof(color):
    try:
        return str(color.rgb) if color.type is not None else None
    except AttributeError:
        return None


def deck_font(f, run):
    """The deck's weights: display titles Source Serif 4 Bold, headlines and big numbers Semibold, smaller serif
    text Regular; labels IBM Plex Mono Medium tracked 0.14 em; body DM Sans. (Installed from Google Fonts, 1 Dec.)"""
    size = f.size.pt if f.size is not None else 18
    if f.name == "Georgia":
        if size >= 50:
            f.name, f.bold = "Source Serif 4", True
        elif size >= 30:
            f.name = "Source Serif 4 Semibold"
        else:
            f.name = "Source Serif 4"
    elif f.name == "Consolas":
        f.name = "IBM Plex Mono Medium"
        run._r.get_or_add_rPr().set("spc", str(int(size * 14)))      # 0.14 em, in hundredths of a point
    elif f.name in FONTS:
        f.name = FONTS[f.name]


def recolor_runs(tf, text_map):
    for p in tf.paragraphs:
        for r in p.runs:
            f = r.font
            if f.name in FONTS:
                deck_font(f, r)
            h = hexof(f.color)
            if h in text_map:
                f.color.rgb = RGBColor.from_string(text_map[h])


def refill(fill):
    if fill.type == MSO_FILL.SOLID:
        h = str(fill.fore_color.rgb)
        if h in FILL:
            fill.fore_color.rgb = RGBColor.from_string(FILL[h])


make_grid()
prs = Presentation(SRC)
W, H = prs.slide_width, prs.slide_height
for slide in prs.slides:
    shapes = list(slide.shapes)
    bg = shapes[0]
    dark = bg.shape_type is not None and bg.fill.type == MSO_FILL.SOLID and str(bg.fill.fore_color.rgb) == "0F1B2D" and bg.width == W
    text_map = TEXT_DARK if dark else TEXT_LIGHT
    for sh in shapes:
        if sh.has_text_frame:
            recolor_runs(sh.text_frame, text_map)
        if getattr(sh, "fill", None) is not None and sh.shape_type != 13:   # 13 = picture
            try:
                refill(sh.fill)
            except (TypeError, AttributeError):
                pass
        try:
            h = str(sh.line.color.rgb) if sh.line.fill.type == MSO_FILL.SOLID else None
            if h in LINE:
                sh.line.color.rgb = RGBColor.from_string(LINE[h])
        except (AttributeError, TypeError, ValueError):
            pass
        if sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    refill(cell.fill)
                    head = cell.fill.type == MSO_FILL.SOLID and str(cell.fill.fore_color.rgb) == "1C2644"
                    recolor_runs(cell.text_frame, TEXT_DARK if head else TEXT_LIGHT)
        if sh.has_chart:
            ch = sh.chart
            for plot in ch.plots:
                if plot.has_data_labels:
                    plot.data_labels.font.name = "DM Sans"
                    h = hexof(plot.data_labels.font.color)
                    if h in TEXT_LIGHT:
                        plot.data_labels.font.color.rgb = RGBColor.from_string(TEXT_LIGHT[h])
                for series in plot.series:
                    refill(series.format.fill)
                    # Only points that already carry their own colour: reading .points[i].format on any other point
                    # adds an empty override, and PowerPoint then paints the series in its default palette.
                    for dpt in series._element.xpath("./c:dPt/c:idx"):
                        refill(series.points[int(dpt.get("val"))].format.fill)
            ax = ch.category_axis.tick_labels.font
            ax.name = "DM Sans"
            if hexof(ax.color) in TEXT_LIGHT:
                ax.color.rgb = RGBColor.from_string(TEXT_LIGHT[hexof(ax.color)])
            if ch.has_legend:
                ch.legend.font.name = "DM Sans"
    if dark:
        pic = slide.shapes.add_picture(str(GRID), 0, 0, W, H)          # the grid, just above the navy background
        tree = slide.shapes._spTree
        tree.remove(pic._element)
        tree.insert(tree.index(bg._element) + 1, pic._element)
RAW = HERE / "animated" / "signal_deckstyle_unembedded.pptx"
prs.save(RAW)
print(f"wrote {RAW.name}: {len(prs.slides)} slides restyled from {SRC.name}")
# Next: embed_fonts.ps1 opens it in PowerPoint and saves OUT with the fonts embedded, so it shows right on any PC.
