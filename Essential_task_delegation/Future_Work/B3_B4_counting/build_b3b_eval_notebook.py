"""Builds b3b_eval/b3b-eval-no-options.ipynb: B3b's score, its counts with NO answer options on the 2,002 fair questions.

B3b's rule (README.md, "B3b"; fixed 17 Dec, before any run) is B3's: snapped accuracy above the blind rule's 40.9% with
exact McNemar p < 0.05, and mean error below 4.12. The seed-7 evaluation (cs7_eval/cs7-eval-no-options.ipynb, left
unchanged) already applies exactly that rule in its `pass_rule_for_reference` block, so this is a copy of it with three
changes: the model (`b3b-balanced-count/final`, trained 19 to 22 Dec), the output folder, and the account (acc5).

Usage: python build_b3b_eval_notebook.py [--full]   (default: SMOKE_TEST = True, 16 questions)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "cs7_eval"
OUT = HERE / "b3b_eval"
FULL = "--full" in sys.argv

nb = json.loads((SRC / "cs7-eval-no-options.ipynb").read_text(encoding="utf-8"))
meta = json.loads((SRC / "kernel-metadata.json").read_text(encoding="utf-8"))


def swap(cell, old, new):
    s = "".join(nb["cells"][cell]["source"])
    assert s.count(old) == 1, f"cell {cell}: {old!r} found {s.count(old)} times"
    nb["cells"][cell]["source"] = s.replace(old, new).splitlines(keepends=True)


swap(0, "# B3 reference: today's 3B retrained with seed 7, counts with NO answer options",
     "# B3b (count-balanced exact counts): its counts with NO answer options")
swap(0, "The only change is the model: `c-s7/final` from Hugging Face, today's recipe (c) trained again with seed 7 (L2 step 2, finished 2 Dec). Cell 2c holds the change.",
     "Built 22 Dec by `Future_Work/B3_B4_counting/build_b3b_eval_notebook.py` from `cs7_eval/` (seed 7's run, left unchanged). The only change is the model: `b3b-balanced-count/final` from Hugging Face, B3's training with at most 300 exact-count examples per count (finished 22 Dec). Cell 2c holds the change. B3b's rule is B3's, which the block `pass_rule_for_reference` applies.")
swap(4, 'WINNER = "c-s7"', 'WINNER = "b3b-balanced-count"')
swap(4, "# c-s7/final on Hugging Face: L2 step 2's seed-7 run (2 Dec)", "# b3b-balanced-count/final on Hugging Face: B3b (22 Dec)")
swap(4, 'OUT_DIR = Path("/kaggle/working/CS7-eval-no-options")', 'OUT_DIR = Path("/kaggle/working/B3b-eval-no-options")')
swap(4, "SMOKE_TEST = False", f"SMOKE_TEST = {not FULL}")

meta.update(id="torshaalam/b3b-eval-no-options", title="b3b-eval-no-options", code_file="b3b-eval-no-options.ipynb",
            dataset_sources=["redwannewaz/disasterm3-bench-mirror-v2", "torshaalam/l2-hf-write-token"])
OUT.mkdir(exist_ok=True)
(OUT / "b3b-eval-no-options.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
(OUT / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {OUT} (SMOKE_TEST = {not FULL})")
