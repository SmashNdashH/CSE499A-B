"""
ten_flow.py
-----------
New file (7 Dec 2026, T2 step 8: run 4's report flow on ten scenes). fixed_flow_c4.py, unchanged (with fixed_flow.py
under it), on T2b's ten test scenes instead of step 5's two, so the "0 wrong numbers" result rests on ten scenes,
not two.
What changes from fixed_flow_c4.py, and only this: the scenes are T2b's ten (t2b_scenes/, made by
make_t2b_scenes.py: C4's table, hot spots and scene list, and the 20 photos).
Unlike t2b_flow.py, everything else is run 4's: the photo tool is on (the 7B describes the photos, as in run 4), the
Expert team's request and sections are unchanged, and each report's first line is run 4's mode line. The number check
while writing, the last guard, the guideline-ID guard, the grades and the map reading by the code are unchanged.
Run it like fixed_flow_c4.py, with DISASTELLER_FLOW=ten (in the run's own copy of run_with_netlog.py) and
C4_SCENE=<one of the ten after-photos>.
"""
import json
import os

import fixed_flow_c4 as c4

c4.SCENE_DIR = os.path.join(c4.HERE, "t2b_scenes")
c4.DB = os.path.join(c4.SCENE_DIR, "buildings_c4_scenes.sqlite")
c4.HOTSPOTS = os.path.join(c4.SCENE_DIR, "hotspots_c4_scenes.json")
c4.SCENES = json.load(open(os.path.join(c4.SCENE_DIR, "scenes.json"), encoding="utf-8"))

if __name__ == "__main__":
    c4.main()
