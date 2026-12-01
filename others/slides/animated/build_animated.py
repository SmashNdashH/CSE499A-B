"""Builds the animated final presentation: the "Signal" design system of the deck Abrar picked
(others/review_deck_skill_comparison/4_frontend-slides.html: its stylesheet, slide controller and inline editor,
unchanged) around the slides in slides_body.html, plus a few rules for the map pictures.
    D:\\CSE499AB_project\\cse499\\Scripts\\python.exe others\\slides\\animated\\build_animated.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE.parents[1] / "review_deck_skill_comparison" / "4_frontend-slides.html"
OUT = HERE / "CSE499B_Final_Presentation_Animated.html"

ref = REF.read_text(encoding="utf-8")
open_tag = '<main class="deck-stage" id="deckStage">'
head, rest = ref.split(open_tag, 1)
tail = rest[rest.index("</main>"):]

EXTRA_CSS = """
/* ===========================================
   MAP PICTURES (added for the final deck)
   The damage colours are data: green intact, amber damaged, red destroyed.
   =========================================== */
.trip { display: grid; grid-template-columns: repeat(3, 1fr); gap: 32px; }
.trip img { width: 100%; height: 560px; object-fit: cover; display: block; border: 1px solid var(--bd); }
.trip figcaption { margin-top: 12px; }
img.pic { width: 100%; object-fit: cover; display: block; border: 1px solid var(--bd); }
.dmg { display: flex; gap: 40px; align-items: center; font-size: 20px; }
.dmg i { display: inline-block; width: 22px; height: 22px; margin-right: 10px; vertical-align: -4px; border: 1px solid var(--bd); }

/* ===========================================
   SPEAKER SCALE (added for the final deck): larger nodes, bars and lists where a slide would otherwise sit
   in the top half of the stage
   =========================================== */
.big-nodes .node { min-height: 230px; font-size: 25px; padding: 22px 22px; }
.bars.tall { row-gap: 20px !important; }
.bars.tall .bar { height: 40px; }
.bars.tall > div:not(.plot) { font-size: 25px; }
.bars.tall .bar span { font-size: 20px; }
.big-list { font-size: 26px !important; gap: 22px !important; }
.tile p.big, p.big { font-size: 25px !important; }
</style>"""

head = head.replace("<title>CSE499B Review · Group 5</title>", "<title>CSE499B Final Presentation · Group 5</title>")
head = head.replace("</style>", EXTRA_CSS, 1)
head = head.replace('content: "%s"' % chr(0x2014), 'content: "%s"' % chr(0x2022))    # no em dashes in the deck (Abrar, 2 Dec): list markers are dots
tail = tail.replace("download: '4_frontend-slides.html'", "download: 'CSE499B_Final_Presentation_Animated.html'")
body = (HERE / "slides_body.html").read_text(encoding="utf-8")
OUT.write_text(head + open_tag + "\n\n" + body + "\n" + tail, encoding="utf-8")
print(f"wrote {OUT} ({body.count('<section class=\"slide')} slides)")
