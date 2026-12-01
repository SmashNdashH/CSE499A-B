"""The PPTX copy of the animated deck, for the course upload: one full-slide picture per slide (as it looks after
its entrance animation), with the speaker notes. Run check_and_export.mjs first; it writes shots/ and checks.json.
The HTML deck stays the version to present: it keeps the animations and in-browser editing.
    D:\\CSE499AB_project\\cse499\\Scripts\\python.exe others\\slides\\animated\\make_pptx.py
"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

HERE = Path(__file__).resolve().parent
OUT = HERE / "CSE499B_Final_Presentation_Animated.pptx"
checks = json.loads((HERE / "checks.json").read_text(encoding="utf-8"))

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
for c in checks:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.shapes.add_picture(str(HERE / "shots" / f"s{c['slide']:02d}.png"), 0, 0, prs.slide_width, prs.slide_height)
    s.notes_slide.notes_text_frame.text = c["notes"]
prs.core_properties.title = "CSE499B Final Presentation, Group 5"
prs.save(OUT)
print(f"wrote {OUT} ({len(checks)} slides)")
