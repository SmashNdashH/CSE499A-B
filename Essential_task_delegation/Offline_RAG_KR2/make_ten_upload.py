"""
make_ten_upload.py
------------------
New file (7 Dec 2026, T2 step 8). make_t2b_upload.py's packing (itself make_t2_step5_upload.py's), into its own folder
and zip, kaggle_upload/disasteller-offline-ten/, for a dataset of its own on account 3: the flow's files (now with
ten_flow.py), run 4's c4_scenes/, and T2b's t2b_scenes/ (the ten scenes' table, hot spots, list and 20 photos). The
manifest (each file's sha256 and the git commit) works as before.

Usage, from this folder:  python make_ten_upload.py
"""
import os

import make_t2b_upload as t2b

t2b.up.OUT_DIR = os.path.join(t2b.up.script_dir, "kaggle_upload", "disasteller-offline-ten")

if __name__ == "__main__":
    for needed in ("ten_flow.py", os.path.join("t2b_scenes", "scenes.json")):
        if not os.path.isfile(os.path.join(t2b.up.SRC, needed)):
            raise SystemExit(f"{needed} is missing in disasteller_offline/")
    t2b.up.main()
