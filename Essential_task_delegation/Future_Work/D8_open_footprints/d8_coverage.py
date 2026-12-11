"""D8 step 2: which open-footprint files cover our xBD pairs with coordinates (no footprint download).

Reads the xBD tier-1 label of every pair A4 located (433 clean test pairs + the 3 gallery pairs), takes each tile's
bounding box from its buildings' longitude-latitude outlines, finds the zoom-9 map tiles (quadkeys) under it, and lists
Microsoft's Global ML Building Footprints files for those tiles from Microsoft's own index (dataset-links.csv, a few MB).
Writes results/coverage_tiles.csv (pair -> bbox, quadkeys) and results/microsoft_files.csv (the files and their sizes).
Run: python d8_coverage.py
"""
import io
import json
import math
import re
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
A4 = HERE.parent / "A4_coordinates_metres" / "results"
LABELS = ROOT / "data" / "xView2 Challenge Dataset - train and test" / "train" / "labels"
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
MS_INDEX = "https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv"
ZOOM = 9                       # Microsoft partitions its files by zoom-9 quadkeys
NUM = re.compile(r"-?\d+\.?\d*(?:e-?\d+)?")


def quadkey(lng, lat, z=ZOOM):
    lat = max(min(lat, 85.05112878), -85.05112878)
    n = 2 ** z
    x = int((lng + 180) / 360 * n)
    s = math.sin(math.radians(lat))
    y = int((0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n)
    return "".join(str(((x >> i) & 1) + 2 * ((y >> i) & 1)) for i in range(z - 1, -1, -1))


assert quadkey(0.0, 0.0, 1) == "3" and quadkey(-0.1, 0.1, 1) == "0"     # the four zoom-1 tiles around (0, 0)


def bbox_of(label_file):
    data = json.loads((LABELS / label_file).read_text(encoding="utf-8"))
    xs, ys = [], []
    for f in data["features"]["lng_lat"]:
        v = [float(t) for t in NUM.findall(f["wkt"].split("(", 1)[1])]
        xs += v[0::2]
        ys += v[1::2]
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


matches = pd.read_csv(A4 / "test_xbd_tier1_matches.csv")
matches = matches[matches["ok"].astype(str) == "True"][["pair", "label_file"]].assign(set="test")
gallery = json.loads((A4 / "gallery_pair_geo_fields.json").read_text(encoding="utf-8"))
matches = pd.concat([matches, pd.DataFrame([{"pair": k, "label_file": v["source_label"], "set": "gallery"} for k, v in gallery.items()])])
rows = []
for r in matches.itertuples():
    b = bbox_of(r.label_file)
    if b is None:
        continue
    keys = sorted({quadkey(x, y) for x in (b[0], b[2]) for y in (b[1], b[3])})
    rows.append({"pair": r.pair, "set": r.set, "event": re.sub(r"_\d{8}$", "", r.pair), "min_lng": b[0], "min_lat": b[1],
                 "max_lng": b[2], "max_lat": b[3], "quadkeys": " ".join(keys)})
TILES = pd.DataFrame(rows)
TILES.to_csv(OUT / "coverage_tiles.csv", index=False)
needed = sorted({k for ks in TILES.quadkeys for k in ks.split()})

index = pd.read_csv(io.StringIO(requests.get(MS_INDEX, timeout=120).text), dtype={"QuadKey": str})
files = index[index["QuadKey"].isin(needed)].copy()
files.to_csv(OUT / "microsoft_files.csv", index=False)
by_event = TILES.groupby("event").agg(pairs=("pair", "size"), quadkeys=("quadkeys", lambda s: len({k for ks in s for k in ks.split()})))
print(by_event.to_string())
print(f"\n{len(TILES)} pairs with labels; {len(needed)} zoom-9 quadkeys; Microsoft files covering them: {len(files)}; "
      f"quadkeys with no Microsoft file: {sorted(set(needed) - set(files.QuadKey))}")
print(files[["Location", "QuadKey", "Size"]].to_string(index=False))
