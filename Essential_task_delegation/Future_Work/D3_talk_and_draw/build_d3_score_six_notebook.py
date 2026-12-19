"""Builds d3_score_six/d3-score-six-tasks.ipynb: D3's rule 1, the six tasks (README.md, "Build", fixed before the run).

Copied from Champion_Task/l2-step4-winner-benchmark.ipynb (untouched), the notebook that scored today's 3B (c) at
43.74%, as B6's score was (build_b6_score_notebook.py, whose changes this repeats). D3 (`d3-talk-draw/final`, base
Qwen2.5-VL-3B with the adapter merged in; the drawing head beside it is not used for text answers) answers the
benchmark's 10,675 optical questions on one T4 while today's 3B (c) answers them again on the other, so both are scored
in the same session. Rule 1: D3's mean of six at most 1 point below 43.74%; the paired test against today's 3B rerun
here is reported beside it. Runs on acc2 (abrar2222864642), which trained D3.
Usage: python build_d3_score_six_notebook.py [--full]   (default: SMOKE_TEST = True)
"""
import ast
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CT = HERE.parents[1] / "Champion_Task"
FULL = "--full" in sys.argv
OUT = HERE / "d3_score_six"
OWNER = "abrar2222864642"


def src(cell):
    return "".join(cell["source"])


def set_src(cell, text):
    lines = text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    cell["source"] = lines


def swap(text, old, new):
    assert text.count(old) == 1, f"expected one {old[:60]!r}, found {text.count(old)}"
    return text.replace(old, new)


nb = copy.deepcopy(json.loads((CT / "l2-step4-winner-benchmark.ipynb").read_text(encoding="utf-8")))
for cell in nb["cells"]:
    if cell["cell_type"] == "code":
        cell["outputs"], cell["execution_count"] = [], None
cells = nb["cells"]

set_src(cells[0], """# Future Work D3 (score, part 1): the 3B that answers and draws, on the benchmark's six tasks (GPU T4 x2)

Copied from `Champion_Task/l2-step4-winner-benchmark.ipynb` (original untouched), the notebook that scored today's 3B (c) at 43.74%. Built by `Future_Work/D3_talk_and_draw/build_d3_score_six_notebook.py`, with B6's score notebook's changes.

**What it does**
- D3 (`d3-talk-draw/final`, base `Qwen/Qwen2.5-VL-3B-Instruct` with the adapter merged in) answers the 10,675 optical questions of the six tasks with the benchmark's prompts and scorer, greedy, on one T4. Its drawing head isn't used for text answers.
- Today's 3B (`c/final`) answers the same questions on the other T4, so the comparison is paired and both use this session's library versions.

**Rule 1 (fixed 17 Dec, before D3's training; `Future_Work/D3_talk_and_draw/README.md`):** D3's mean of the six tasks is at most 1 point below 43.74%. Reported beside it: the exact McNemar test against today's 3B rerun here, over all questions pooled.

**How to run** (acc2): GPU T4 x2, internet on; inputs `redwannewaz/disasterm3-bench-mirror-v2`, `abrarmohammedtanzim/disasterm3-mirror`, `abrar2222864642/l2-hf-write-token`. `SMOKE_TEST = True` first, then `False` (about 4 to 6 h). Outputs in `/kaggle/working/D3-score-six/`.
""")

c2 = src(cells[2])
c2 = swap(c2, "SMOKE_TEST = False             # True = 5 questions per task",
          f"SMOKE_TEST = {not FULL}             # True = 5 questions per task")
c2 = swap(c2, 'OUT_DIR = Path("/kaggle/working/L2S4")', 'OUT_DIR = Path("/kaggle/working/D3-score-six")')
c2 = swap(c2, 'def hf_token():\n    try:',
          'def hf_token():\n    for _tf in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):\n'
          '        return Path(_tf).read_text(encoding="utf-8").strip()\n    try:')
c2 = swap(c2, 'selection = json.loads(one("L2S3/selection.json", "attach Your Work -> l2-step3-heldout-select").read_text(encoding="utf-8"))\n'
              'WINNER = selection["winner"]\n'
              'assert WINNER in ("b", "c"), "step 3\'s output holds no winner: was it a smoke test?"',
          'selection = {"winner": "d3-talk-draw", "reason": "D3\'s rule 1 (17 Dec): the 3B that answers and draws, beside today\'s 3B (c)"}\n'
          'WINNER = "d3-talk-draw"')
c2 = swap(c2, 'print(f"✓ L2 step 4{', 'print(f"✓ D3 score, six tasks{')
set_src(cells[2], c2)

c3 = src(cells[3])
c3 = swap(c3, 'RUNNER_UP = "b" if WINNER == "c" else "c"', 'RUNNER_UP = "c"                 # today\'s 3B, rerun here for a paired comparison')
set_src(cells[3], c3)

c5 = src(cells[5])
c5 = swap(c5, '"/kaggle/input/**/L2S4/answers.jsonl"', '"/kaggle/input/**/D3-score-six/answers.jsonl"')
set_src(cells[5], c5)

c6 = src(cells[6])
c6 = swap(c6, '"task": "L2 step 4: the winning 3B (and since 23 Nov the runner-up) on the benchmark"',
          '"task": "D3 score, rule 1: the 3B that answers and draws beside today\'s 3B (c), rerun in the same session"')
c6 = swap(c6, 'names = {WINNER: "the winner", RUNNER_UP: "the runner-up"}',
          'names = {WINNER: "D3, answers and draws", RUNNER_UP: "today\'s 3B"}')
c6 = swap(c6, 'f"# L2 step 4: the winning 3B, option ({WINNER})" + (f", and the runner-up ({RUNNER_UP})" if ALSO_RUNNER_UP else "")\n'
              '    + ", on the benchmark"',
          'f"# D3: the 3B that answers and draws ({WINNER}) and today\'s 3B ({RUNNER_UP}) on the benchmark"')
set_src(cells[6], c6)

verdict = '''# ── Cell 6 (D3): rule 1, the mean of six at most 1 point below 43.74%; the paired test beside it ──
from scipy.stats import binomtest

means = {m: round(float(results[f"3B_{m}_%"].mean()), 2) for m in MODELS}
answered = Q[~Q["image_missing"]]
only_d3 = int((answered[f"correct_{WINNER}"] & ~answered[f"correct_{RUNNER_UP}"]).sum())
only_c = int((~answered[f"correct_{WINNER}"] & answered[f"correct_{RUNNER_UP}"]).sum())
p = float(binomtest(only_d3, only_d3 + only_c, 0.5).pvalue) if only_d3 + only_c else 1.0
rule1 = {
    "six_task_mean_%": means, "stored_3b_c_%": 43.74, "bar_%": 42.74,
    "passes": bool(means[WINNER] >= 42.74),
    "pooled_correct": {m: int(answered[f"correct_{m}"].sum()) for m in MODELS}, "questions": len(answered),
    "only_d3_right": only_d3, "only_c_right": only_c, "mcnemar_p": p,
}
print(json.dumps(rule1, indent=1))
(OUT_DIR / "d3_rule1.json").write_text(json.dumps({"smoke_test": SMOKE_TEST, "rule1": rule1}, indent=1), encoding="utf-8")
'''
cell = {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": []}
set_src(cell, verdict)
cells.append(cell)

for i, c in enumerate(cells):
    if c["cell_type"] == "code":
        body = "\n".join("" if ln.lstrip().startswith(("!", "%")) else ln for ln in src(c).splitlines())
        ast.parse(body)

OUT.mkdir(exist_ok=True)
(OUT / "d3-score-six-tasks.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
(OUT / "kernel-metadata.json").write_text(json.dumps({
    "id": f"{OWNER}/d3-score-six-tasks", "title": "d3-score-six-tasks", "code_file": "d3-score-six-tasks.ipynb",
    "language": "python", "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_tpu": False,
    "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "keywords": [],
    "dataset_sources": ["redwannewaz/disasterm3-bench-mirror-v2", "abrarmohammedtanzim/disasterm3-mirror",
                        f"{OWNER}/l2-hf-write-token"],
    "kernel_sources": [], "competition_sources": [], "model_sources": []}, indent=2) + "\n", encoding="utf-8")
print(f"✓ Wrote {OUT / 'd3-score-six-tasks.ipynb'} (SMOKE_TEST = {not FULL}) and kernel-metadata.json")
