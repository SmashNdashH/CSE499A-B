# The helper's grading check (Aryan's brief, section 4): fed the GPU's SAM 3 outlines of the laptop test's 8 pairs, the
# helper's grading (ftg.grade) must give every one of the 249 outlines the grade in reference_grades.csv, made from the
# step-9 graders' saved log-probabilities (R16c-results/step9/helper_check/). No SAM 3 is needed.
#   python check_grading.py <folder with helper_check_8_photos.zip unpacked> <folder with the grader files>
import sys
import time
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

import ftg

sys.stdout.reconfigure(encoding="utf-8")
check, models_dir = Path(sys.argv[1]), Path(sys.argv[2])
if (check / "helper_check_8_photos.zip").exists():
    with zipfile.ZipFile(check / "helper_check_8_photos.zip") as z:
        z.extractall(check)
ref = pd.read_csv(check / "reference_grades.csv")
models, biases = ftg.load_graders({s: models_dir / f"grader_step9_seed{s}.pth" for s in (42, 43, 44)},
                                  models_dir / "calibration_step9.json")
names = {0: "none", 1: "intact", 2: "damaged", 3: "destroyed"}
rows, t0 = [], time.time()
for image in sorted(ref["image"].unique()):
    rgb = lambda p: cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB)
    pre, post = rgb(check / "photos" / image.replace("_post_", "_pre_")), rgb(check / "photos" / image)
    ids_map = cv2.imread(str(check / "sam3_gpu_outlines" / image), cv2.IMREAD_UNCHANGED)
    ids, cls, _ = ftg.grade(pre, post, ids_map, models, biases)
    got = dict(zip(ids.tolist(), [names[c] for c in cls.tolist()]))
    for r in ref[ref["image"] == image].itertuples():
        rows.append({"image": image, "id": r.id, "reference": r.grade, "helper": got.get(r.id, "missing")})
out = pd.DataFrame(rows)
same = int((out["reference"] == out["helper"]).sum())
print(f"{same} of {len(out)} outlines get the reference grade ({time.time() - t0:.1f} s for {out['image'].nunique()} pairs)")
if same != len(out):
    print(out[out["reference"] != out["helper"]].to_string(index=False))
    raise SystemExit(1)
print("✓ the helper's grading matches the scored notebooks on every outline")
