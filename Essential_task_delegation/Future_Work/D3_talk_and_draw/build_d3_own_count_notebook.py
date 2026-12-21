"""Builds d3_own_count/d3-eval-no-options.ipynb: D3's own counting answers with NO answer options on the 2,002 fair
questions, the "reported" item of D3's rule (README.md, "Rule"): the research question is whether training on masks
moves the 3B's own counting, against today's 3B (seed 42) and its seed 7.

A copy of ../B3_B4_counting/cs7_eval/cs7-eval-no-options.ipynb (left unchanged) with three changes: the model
(`d3-talk-draw/final` instead of `c-s7/final`), the output folder, and the account (acc5, torshaalam). D3's drawing
token <|quad_start|> is already in Qwen2.5-VL's vocabulary, so the adapter loads and merges like any other.

Usage: python build_d3_own_count_notebook.py [--full]   (default: SMOKE_TEST = True, 16 questions)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "B3_B4_counting" / "cs7_eval"
OUT = HERE / "d3_own_count"
FULL = "--full" in sys.argv

nb = json.loads((SRC / "cs7-eval-no-options.ipynb").read_text(encoding="utf-8"))
meta = json.loads((SRC / "kernel-metadata.json").read_text(encoding="utf-8"))


def swap(cell, old, new):
    s = "".join(nb["cells"][cell]["source"])
    assert s.count(old) == 1, f"cell {cell}: {old!r} found {s.count(old)} times"
    nb["cells"][cell]["source"] = s.replace(old, new).splitlines(keepends=True)


swap(0, "# B3 reference: today's 3B retrained with seed 7, counts with NO answer options",
     "# D3 (one model that answers and draws): its own counts with NO answer options")
swap(0, "The only change is the model: `c-s7/final` from Hugging Face, today's recipe (c) trained again with seed 7 (L2 step 2, finished 2 Dec). Cell 2c holds the change.",
     "Built 20 Dec by `Future_Work/D3_talk_and_draw/build_d3_own_count_notebook.py` from `B3_B4_counting/cs7_eval/` (seed 7's run, left unchanged). The only change is the model: `d3-talk-draw/final` from Hugging Face, D3's adapter (today's recipe plus drawing masks, finished 20 Dec). Cell 2c holds the change. This is the item D3's rule reports beside rules 1 to 3: does training on masks move the 3B's own counting, against seed 42 (21.90% exact, 35.60% snapped, mean error 4.12) and seed 7?")
swap(4, 'WINNER = "c-s7"', 'WINNER = "d3-talk-draw"')
swap(4, "# c-s7/final on Hugging Face: L2 step 2's seed-7 run (2 Dec)", "# d3-talk-draw/final on Hugging Face: D3's adapter (20 Dec)")
swap(4, 'OUT_DIR = Path("/kaggle/working/CS7-eval-no-options")', 'OUT_DIR = Path("/kaggle/working/D3-eval-no-options")')
swap(4, "SMOKE_TEST = False", f"SMOKE_TEST = {not FULL}")

meta.update(id="torshaalam/d3-eval-no-options", title="d3-eval-no-options", code_file="d3-eval-no-options.ipynb",
            dataset_sources=["redwannewaz/disasterm3-bench-mirror-v2", "torshaalam/l2-hf-write-token"])
OUT.mkdir(exist_ok=True)
(OUT / "d3-eval-no-options.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
(OUT / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {OUT} (SMOKE_TEST = {not FULL})")
