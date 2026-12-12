"""D8 step 3: download the Microsoft footprint files listed by d8_coverage.py into data/footprints/microsoft/ (git-ignored).

Each file is checked against the size in Microsoft's index (rounded there, so within 5%) and skipped if already present.
Writes results/microsoft_downloaded.csv (file, bytes, MD5). Run: python d8_download.py
"""
import hashlib
import sys
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
DEST = HERE.parents[2] / "data" / "footprints" / "microsoft"
DEST.mkdir(parents=True, exist_ok=True)
UNITS = {"B": 1, "KB": 2 ** 10, "MB": 2 ** 20, "GB": 2 ** 30}     # the index's sizes are binary (9.0MB = 9,437,184 bytes)
# (b): python d8_download.py results/d8b_files_needed.csv  (all 46 files; the 30 already here are only re-checked)
files = pd.read_csv(HERE / (sys.argv[1] if len(sys.argv) > 1 else "results/microsoft_files.csv"), dtype={"QuadKey": str})
rows = []
for r in files.itertuples():
    out = DEST / f"{r.Location}_{r.QuadKey}.csv.gz"
    if not out.exists():
        tmp = out.with_suffix(".part")
        with requests.get(r.Url, stream=True, timeout=120) as resp:
            resp.raise_for_status()
            with open(tmp, "wb") as f:
                for chunk in resp.iter_content(1 << 20):
                    f.write(chunk)
        tmp.rename(out)
    size = out.stat().st_size
    num, unit = float(r.Size[:-2] if r.Size[-2:] in UNITS else r.Size[:-1]), r.Size[-2:] if r.Size[-2:] in UNITS else r.Size[-1:]
    expected = num * UNITS[unit]
    assert abs(size - expected) <= max(0.05 * expected, 2048), f"{out.name}: {size} bytes, index says {r.Size}"
    rows.append({"file": out.name, "location": r.Location, "quadkey": r.QuadKey, "bytes": size,
                 "md5": hashlib.md5(out.read_bytes()).hexdigest()})
    print(f"✓ {out.name} {size / 1e6:.1f} MB", flush=True)
pd.DataFrame(rows).to_csv(HERE / "results" / "microsoft_downloaded.csv", index=False)
print(f"✓ {len(rows)} files, {sum(r['bytes'] for r in rows) / 1e6:.0f} MB in {DEST}")
