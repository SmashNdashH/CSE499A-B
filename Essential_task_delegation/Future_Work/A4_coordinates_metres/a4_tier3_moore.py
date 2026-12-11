"""A4 for Moore tornado 120, the gallery pair whose label is in xBD tier 3 (on this PC since 19 Oct, D:/.../dataset/).

Reuses geo_from_xbd.py's own functions unchanged: fits the pixel -> longitude-latitude transform from the tier-3 label,
checks its corner error, and checks that the gallery's photos are the tier-3 tiles pixel for pixel. Midwest 287 is in
neither the train nor the tier-3 labels on this PC (it is likely in xBD's "hold" split), so it stays pixel-only.
Writes results/tier3_moore.json. Run: python a4_tier3_moore.py
"""
import json
from pathlib import Path

import geo_from_xbd as a4

HERE = Path(__file__).resolve().parent
TIER3 = a4.REPO_ROOT / "dataset" / "xView2 Challenge Dataset - Tier 3 Data" / "tier3"
PAIR, STEM = "moore_tornado_00000120", "moore-tornado_00000120"
fit = a4.fit_affine_from_xbd_label(TIER3 / "labels" / f"{STEM}_post_disaster.json")
gallery = a4.GALLERY_DIR / PAIR
align = {k: a4.check_image_alignment(gallery / f"{k}.webp", TIER3 / "images" / f"{STEM}_{'pre' if k == 'before' else 'post'}_disaster.png")
         for k in ("before", "after")}
out = {"pair": PAIR, "label": f"tier3/labels/{STEM}_post_disaster.json", **fit, "alignment": align}
(HERE / "results" / "tier3_moore.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k not in ("vertices",)}, indent=1, default=str)[:2500])
