"""D8 (b) step 1: which footprint files the after-only grader needs (no footprint download).

Tiles: DisasterM3's xBD training images whose label is on this PC (tier 1 or tier 3), its clean validation pairs likewise,
and the test pairs A4 located (tier 1 and tier 3). Each tile's bounding box comes from its label's longitude-latitude
outlines; its zoom-9 quadkeys select Microsoft's files from Microsoft's index (d8_coverage.py's functions).
Writes results/d8b_tiles.csv and results/d8b_files_needed.csv, and prints the size still to download.
Run: python d8b_coverage.py
"""
import io
import json
import math  # noqa: F401  (used by quadkey, taken from d8_coverage.py below)
import re
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHAMP = ROOT / "Essential_task_delegation" / "Champion_Task"
DIRS = [ROOT / "data" / "xView2 Challenge Dataset - train and test" / "train" / "labels",
        ROOT / "dataset" / "xView2 Challenge Dataset - Tier 3 Data" / "tier3" / "labels"]
MS_INDEX = "https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv"
NUM = re.compile(r"-?\d+\.?\d*(?:e-?\d+)?")
ZOOM = 9
src = (HERE / "d8_coverage.py").read_text(encoding="utf-8")
exec(src[src.index("def quadkey"):src.index("def bbox_of")])          # quadkey() and its self-check, unchanged

labels = {}
for d in DIRS:
    for p in d.glob("*_post_disaster.json"):
        labels.setdefault(p.name.replace("_post_disaster.json", "").replace("-", "_"), p)


def stem(name: str) -> str:
    return re.sub(r"(_post_disaster)?\.png$", "", name).replace("-", "_")


train = [stem(p.name) for p in (ROOT / "dataset" / "DisasterM3 Dataset" / "DisasterM3_Instruct" / "masks" / "train_building_intact_mask").glob("*.png")]
val_all = sorted(set(pd.read_csv(CHAMP / "R16c-results" / "step9" / "step9" / "instances_val_step9.csv", usecols=["image"]).image))
leaked = set(pd.read_csv(CHAMP / "E5-results" / "E5" / "leaked_pairs_40.csv").iloc[:, 0].map(lambda s: stem(str(s))))
val = [stem(n) for n in val_all if stem(n) not in leaked]
test = [stem(r) for r in pd.read_csv(CHAMP / "E7-results" / "step2b" / "per_pair_destroyed.csv").after_image]
rows = []
for split, names in (("train", train), ("val", val), ("test", test)):
    for n in names:
        if n not in labels:
            continue
        data = json.loads(labels[n].read_text(encoding="utf-8"))
        xs, ys = [], []
        for f in data["features"]["lng_lat"]:
            v = [float(t) for t in NUM.findall(f["wkt"].split("(", 1)[1])]
            xs += v[0::2]
            ys += v[1::2]
        if not xs:                      # a tile with no buildings: no box, nothing to draw
            continue
        keys = sorted({quadkey(x, y) for x in (min(xs), max(xs)) for y in (min(ys), max(ys))})
        rows.append({"pair": n, "split": split, "event": re.sub(r"_\d{8}$", "", n), "label": str(labels[n].relative_to(ROOT)),
                     "min_lng": min(xs), "min_lat": min(ys), "max_lng": max(xs), "max_lat": max(ys), "quadkeys": " ".join(keys)})
T = pd.DataFrame(rows)
T.to_csv(HERE / "results" / "d8b_tiles.csv", index=False)
needed = sorted({k for ks in T.quadkeys for k in ks.split()})
index = pd.read_csv(io.StringIO(requests.get(MS_INDEX, timeout=120).text), dtype={"QuadKey": str})
files = index[index["QuadKey"].isin(needed)].copy()
have = set(pd.read_csv(HERE / "results" / "microsoft_downloaded.csv", dtype={"quadkey": str}).quadkey)
files["downloaded"] = files.QuadKey.isin(have)
files.to_csv(HERE / "results" / "d8b_files_needed.csv", index=False)


def mib(s: str) -> float:
    v, u = float(re.findall(r"[\d.]+", s)[0]), re.findall(r"[KMG]?B", s)[0]
    return v * {"B": 1 / 2**20, "KB": 1 / 1024, "MB": 1, "GB": 1024}[u]


print(T.groupby(["split", "event"]).size().unstack(0).fillna(0).astype(int).to_string())
print(f"\ntiles: {T.split.value_counts().to_dict()}; quadkeys {len(needed)}; files {len(files)} "
      f"({files.downloaded.sum()} already here); quadkeys with no file: {sorted(set(needed) - set(files.QuadKey))}")
print(f"still to download: {(~files.downloaded).sum()} files, {sum(mib(s) for s in files.loc[~files.downloaded, 'Size']):.0f} MiB")
