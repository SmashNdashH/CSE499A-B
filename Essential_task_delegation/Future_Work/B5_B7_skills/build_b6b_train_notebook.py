"""B6b, step 2 (19 Dec): the 3B trained again with the "why?" skill, on step 1's new explanations (1,593 of 2,000, none
naming masks or verified facts) in place of B6's (942 of whose 1,724 did). The rule and expectation are in README.md,
"B6b" (fixed 17 Dec, before step 1 ran).

Copies b6_train_3b/b6-train-3b-two-skill.ipynb (untouched; it trained B6 over six sessions on acc1) to b6b_train_3b/ and
changes only: the explanations file (b6b-why-explanations/full/), the Hugging Face folders (b6b-two-skill/, so it can
never resume from B6's checkpoints), the working folder name, the first cell's text and the smoke-test line.
Run: python build_b6b_train_notebook.py [--smoke] [--acc5]
--acc5 (21 Dec): the same notebook for acc5 (torshaalam), for the last session once acc1's weekly hours run low. acc5
can't read the two kernel outputs, so it attaches torshaalam/l2-step1-teacher-files instead, a private copy of the two
files the notebook reads (same paths; checked identical by MD5 on 20 Dec), and its own token dataset. Written to
b6b_train_acc5/. Every account resumes from the same Hugging Face checkpoints (b6b-two-skill/checkpoints).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SMOKE = "--smoke" in sys.argv
ACC5 = "--acc5" in sys.argv
nb = json.loads((HERE / "b6_train_3b" / "b6-train-3b-two-skill.ipynb").read_text(encoding="utf-8"))
cells = nb["cells"]


def src(i):
    return "".join(cells[i]["source"])


def put(i, text):
    cells[i]["source"] = text.splitlines(keepends=True)
    if cells[i]["cell_type"] == "code":
        cells[i]["outputs"], cells[i]["execution_count"] = [], None


def swap(text, old, new, count=1):
    assert text.count(old) == count, f"expected {count}x: {old[:70]!r} ({text.count(old)})"
    return text.replace(old, new)


put(0, """# Future Work B6b (step 2): the 3B trained again with "Why?" explanations that don't name hidden sources (GPU T4 x2)

B6's training notebook (`b6_train_3b/b6-train-3b-two-skill.ipynb`, unchanged otherwise), with step 1's new explanations: **1,593** checked `"Explain your answer."` examples from `b6b-gen-why-explanations-7b`, none of which names masks, verified facts, metadata or ground truth (B6 trained on 1,724, of which 942 did, and its 3B then wrote "the verified mask facts confirm..." in 23 of 50 held-out explanations).
- Normal prompts keep short answers; prompts ending with `"Explain your answer."` teach 2 to 3 sentence explanations.
- Pushes checkpoints and the final adapter to `AbrarAlam/disasterm3-qwen25vl3b-l2` under `b6b-two-skill/` BEFORE scoring.

## Rule (fixed 17 Dec, before step 1 ran; `Future_Work/B5_B7_skills/README.md`, "B6b")
B6's rule (six-task accuracy not worse than today's 3B by the paired test; explanations through the code fact-check and a 50-sample human check), plus **at most 2 of the 50 held-out explanations name a hidden source** (B6: 23).
""")

c = src(2)
c = swap(c, 'B6_WHY_HF_FILE = "b6-why-explanations/full/b6_checked_why_explanations.jsonl"',
         'B6_WHY_HF_FILE = "b6b-why-explanations/full/b6_checked_why_explanations.jsonl"   # B6b: step 1\'s explanations')
c = swap(c, '"hub_dir": "b6-two-skill/checkpoints", "final_dir": "b6-two-skill/final",',
         '"hub_dir": "b6b-two-skill/checkpoints", "final_dir": "b6b-two-skill/final",')
c = swap(c, 'path_in_repo="b6-two-skill/config.json"', 'path_in_repo="b6b-two-skill/config.json"')
c = swap(c, 'WORK = Path("/kaggle/working/B6-train-two-skill")', 'WORK = Path("/kaggle/working/B6b-train-two-skill")')
smoke_line = next(l for l in c.splitlines() if l.startswith("SMOKE_TEST = "))
c = swap(c, smoke_line, f"SMOKE_TEST = {SMOKE}             # B6b step 2 (19 Dec): B6's notebook ran six sessions; only the data changed"
         + ("" if SMOKE else "; full run, auto-resumes from HF b6b-two-skill/"))
assert "b6-two-skill" not in c and "b6-why-explanations" not in c
put(2, c)
for i in range(1, len(cells)):
    assert "b6-two-skill/" not in src(i) and "b6-why-explanations/" not in src(i), f"cell {i} still points at B6"

nb["cells"] = cells
out = HERE / ("b6b_train_acc5" if ACC5 else "b6b_train_3b")
out.mkdir(exist_ok=True)
(out / "b6b-train-3b-two-skill.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = json.loads((HERE / "b6_train_3b" / "kernel-metadata.json").read_text(encoding="utf-8"))
owner = "torshaalam" if ACC5 else "abrarmohammedtanzim"
meta.update(id=f"{owner}/b6b-train-3b-two-skill", title="b6b-train-3b-two-skill",
            code_file="b6b-train-3b-two-skill.ipynb")
if ACC5:
    assert "abrarmohammedtanzim/l2-hf-write-token" in meta["dataset_sources"], meta["dataset_sources"]
    meta["dataset_sources"] = [d.replace("abrarmohammedtanzim/l2-hf-write-token", "torshaalam/l2-hf-write-token")
                               for d in meta["dataset_sources"]] + ["torshaalam/l2-step1-teacher-files"]
    assert sorted(meta["kernel_sources"]) == ["abrar2222864642/l2-step1c-options-rerun",
                                              "abrarmohammedtanzim/l2-step1-new-teacher"], meta["kernel_sources"]
    meta["kernel_sources"] = []
(out / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {out} ({'smoke' if SMOKE else 'full'})")
