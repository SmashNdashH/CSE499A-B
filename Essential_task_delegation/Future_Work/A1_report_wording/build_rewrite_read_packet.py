"""Report rewriting (19 Dec): a reading packet for a person, reported beside the rule (not gating). 20 sections the
7B was asked to rewrite for wording, drawn with seed 0: each shows the sentence(s) the checker flagged in the first
draft and the section as it stands in the final report. The reader judges whether the problem is gone and whether
anything important was lost or changed. Run: python build_rewrite_read_packet.py
Writes rewrite_run/read_packet/sections_to_read.csv (and its README.md, written by hand).
"""
import csv
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEW = HERE / "rewrite_run" / "full_out" / "a1_rewrite_ten"
OUT = HERE / "rewrite_run" / "read_packet"

items = []
for scene_dir in sorted(NEW.glob("run_*")):
    for rec in map(json.loads, open(scene_dir / "llm_calls.jsonl", encoding="utf-8")):
        if rec.get("kind") != "check":
            continue
        flagged = [str(p).split(": ", 1)[1] if ": " in str(p) else str(p)
                   for p in rec.get("problems", []) if str(p).startswith("wording_")]
        if not flagged:
            continue
        report = (scene_dir / "reports" / "offline" / rec["report"]).read_text(encoding="utf-8")
        parts = re.split(r"^## (.+)$", report, flags=re.MULTILINE)
        final = next((b.strip() for h, b in zip(parts[1::2], parts[2::2]) if h.strip() == rec["section"]), "")
        items.append({"scene": scene_dir.name[4:], "report": rec["report"], "section": rec["section"],
                      "flagged_in_first_draft": " || ".join(flagged), "final_section": final})
rng = random.Random(0)
sample = rng.sample(items, min(20, len(items)))
OUT.mkdir(parents=True, exist_ok=True)
with (OUT / "sections_to_read.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["item", "scene", "report", "section", "flagged_in_first_draft", "final_section",
                "YOUR_LABEL (fixed / still_wrong / lost_or_changed_meaning)", "YOUR_NOTE"])
    for k, it in enumerate(sample, 1):
        w.writerow([k, it["scene"], it["report"], it["section"], it["flagged_in_first_draft"], it["final_section"], "", ""])
print(f"{len(items)} sections were asked again for wording; {len(sample)} in the packet")
