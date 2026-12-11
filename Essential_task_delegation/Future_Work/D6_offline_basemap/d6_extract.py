"""D6: cut each located gallery pair's area out of Protomaps' OpenStreetMap build into T3_Website_v2/public/basemap/<pair>.pmtiles.

The box is the photo's four corners (A4's pixel -> longitude-latitude transform) plus MARGIN_M on every side. Only the tiles
inside it are read from the remote build (HTTP range requests); nothing else is downloaded. Data: OpenStreetMap (ODbL)
through Protomaps (build 20261210). Run: python d6_extract.py <path to pmtiles.exe>
"""
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
A4 = HERE.parent / "A4_coordinates_metres" / "results" / "gallery_pair_geo_fields.json"
OUT = HERE.parents[1] / "T3_Website_v2" / "public" / "basemap"
BUILD = "https://build.protomaps.com/20261210.pmtiles"
MARGIN_M, MAX_ZOOM, SIZE = 1000, 15, 1024
tool = sys.argv[1]
OUT.mkdir(parents=True, exist_ok=True)
PAIRS = {p: g["affine_xy_to_lnglat"] for p, g in json.loads(A4.read_text(encoding="utf-8")).items()}
for extra in sorted(A4.parent.glob("tier3_*.json")):     # Moore 120, from the tier-3 label (a4_tier3_moore.py, 11 Dec)
    g = json.loads(extra.read_text(encoding="utf-8"))
    PAIRS[g["pair"]] = g["affine_xy_to_lnglat"]
only = sys.argv[2:]                                        # optional: just these pairs
for pair, t in PAIRS.items():
    if only and pair not in only:
        continue
    corners = [(t["a"] * x + t["b"] * y + t["c"], t["d"] * x + t["e"] * y + t["f"]) for x in (0, SIZE) for y in (0, SIZE)]
    lat0 = sum(c[1] for c in corners) / 4
    dlat = MARGIN_M / 111_320
    dlng = MARGIN_M / (111_320 * math.cos(math.radians(lat0)))
    bbox = (min(c[0] for c in corners) - dlng, min(c[1] for c in corners) - dlat,
            max(c[0] for c in corners) + dlng, max(c[1] for c in corners) + dlat)
    out = OUT / f"{pair}.pmtiles"
    subprocess.run([tool, "extract", BUILD, str(out), f"--bbox={','.join(f'{v:.6f}' for v in bbox)}", f"--maxzoom={MAX_ZOOM}"], check=True)
    print(f"✓ {pair}: bbox {', '.join(f'{v:.5f}' for v in bbox)}; {out.stat().st_size / 1e6:.2f} MB")
