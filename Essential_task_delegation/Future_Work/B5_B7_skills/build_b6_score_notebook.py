"""Builds b6_score/b6-score-six-tasks.ipynb: B6's pre-registered score (fixed 9 Dec 2026).

Copied from Champion_Task/l2-step4-winner-benchmark.ipynb (original untouched), the notebook that gave today's 3B (c)
its 43.74%. B6 (`b6-two-skill/final`) answers the benchmark's 10,675 optical questions on one T4 while today's 3B (c)
answers them again on the other, so both are scored in the same session (same library versions). A last cell asks B6 for
explanations on 50 held-out training questions (10 per task, never in B6's training) and runs the code fact-checker.

Usage: python build_b6_score_notebook.py [--full]   (default: SMOKE_TEST = True)
"""
from __future__ import annotations

import ast
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CT = HERE.parent.parent / "Champion_Task"
sys.path.insert(0, str(HERE))
import b6_why_prompts_and_factcheck as fc  # noqa: E402

FULL = "--full" in sys.argv
OUT = HERE / "b6_score"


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


def review_prompts():
    """50 held-out training questions (10 per task): the script's own builder with its held-out filter inverted."""
    keep = fc.held_out
    fc.held_out = lambda e: not keep(e)
    try:
        rows = fc.build_prompt_dataset(fc.LOCAL_TRAIN_JSON, max_prompts=50)
    finally:
        fc.held_out = keep
    assert len(rows) == 50 and all(keep({"post_image_path": r["scene"]}) for r in rows), "not 50 held-out rows"
    return [{k: r[k] for k in ("raw_idx", "scene", "task", "images", "question", "correct_answer", "mask_facts")} for r in rows]


def checker_source():
    """The fact-checker exactly as in b6_why_prompts_and_factcheck.py (its constants, function and self-test)."""
    text = (HERE / "b6_why_prompts_and_factcheck.py").read_text(encoding="utf-8")
    tree = ast.parse(text)
    want = {"HAZARD_GROUPS", "COUNT_NUM_RE", "fact_check_explanation", "run_selftest"}
    parts = []
    for node in tree.body:
        names = {t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)} | {getattr(node, "name", None)}
        if names & want:
            parts.append(ast.get_source_segment(text, node))
    assert len(parts) == 4, f"found {len(parts)} of the checker's 4 parts"
    return "\n\n".join(parts)


nb = copy.deepcopy(json.loads((CT / "l2-step4-winner-benchmark.ipynb").read_text(encoding="utf-8")))
for cell in nb["cells"]:
    if cell["cell_type"] == "code":
        cell["outputs"], cell["execution_count"] = [], None
cells = nb["cells"]

set_src(cells[0], """# Future Work B6 (score): the two-skill 3B on the benchmark's six tasks, and its explanations (GPU T4 x2)

Copied from `Champion_Task/l2-step4-winner-benchmark.ipynb` (original untouched), the notebook that scored today's 3B (c) at 43.74%. Built by `build_b6_score_notebook.py`.

**What it does**
- B6 (`b6-two-skill/final`, base `Qwen/Qwen2.5-VL-3B-Instruct` with the adapter merged in) answers the 10,675 optical questions of the six tasks with the benchmark's prompts and scorer, greedy, on one T4.
- Today's 3B (`c/final`) answers the same questions on the other T4, so the comparison is paired and both use this session's library versions.
- The last cell asks B6 to explain its answer on 50 held-out training questions (10 per task, never in its training), runs the code fact-checker on each, and writes them out for the 50-sample human check.

**Pre-registered pass rule (fixed 9 Dec 2026)**
1. Six-task accuracy with the normal prompt stays within noise of today's 3B (43.74%).
2. Explanations pass the code fact-checker (verified counts, the answer named, no wrong hazard) and a 50-sample human faithfulness check.

How "within noise" is read (written before the run, 14 Dec): over all questions pooled, B6 is not worse than today's 3B rerun here by an exact McNemar test at p < 0.05. The six-task means are reported beside it.

**How to run on Kaggle** (acc1)
1. Settings: GPU **T4 x2**, internet ON.
2. Inputs: `redwannewaz/disasterm3-bench-mirror-v2`, `abrarmohammedtanzim/disasterm3-mirror`, `abrarmohammedtanzim/l2-hf-write-token`.
3. `SMOKE_TEST = True` first (5 questions per task plus 12 that once overflowed, and 5 explanations). Then `False`: about 4 to 6 h. It stops cleanly at 11 h; attach that output and run again to continue.
4. Outputs in `/kaggle/working/B6-score/`.
""")

c2 = src(cells[2])
c2 = swap(c2, "SMOKE_TEST = False             # True = 5 questions per task",
          f"SMOKE_TEST = {not FULL}             # True = 5 questions per task (and 5 explanations)")
c2 = swap(c2, 'OUT_DIR = Path("/kaggle/working/L2S4")', 'OUT_DIR = Path("/kaggle/working/B6-score")')
c2 = swap(c2, 'def hf_token():\n    try:',
          'def hf_token():\n    for _tf in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):\n'
          '        return Path(_tf).read_text(encoding="utf-8").strip()\n    try:')
c2 = swap(c2, 'selection = json.loads(one("L2S3/selection.json", "attach Your Work -> l2-step3-heldout-select").read_text(encoding="utf-8"))\n'
              'WINNER = selection["winner"]\n'
              'assert WINNER in ("b", "c"), "step 3\'s output holds no winner: was it a smoke test?"',
          'selection = {"winner": "b6-two-skill", "reason": "B6\'s pre-registered score (9 Dec): the two-skill 3B beside today\'s 3B (c)"}\n'
          'WINNER = "b6-two-skill"')
c2 = swap(c2, 'print(f"✓ L2 step 4{', 'print(f"✓ B6 score{')
set_src(cells[2], c2)

c3 = src(cells[3])
c3 = swap(c3, 'RUNNER_UP = "b" if WINNER == "c" else "c"', 'RUNNER_UP = "c"                 # today\'s 3B, rerun here for a paired comparison')
set_src(cells[3], c3)

c5 = src(cells[5])
c5 = swap(c5, '"/kaggle/input/**/L2S4/answers.jsonl"', '"/kaggle/input/**/B6-score/answers.jsonl"')
set_src(cells[5], c5)

c6 = src(cells[6])
c6 = swap(c6, '"task": "L2 step 4: the winning 3B (and since 23 Nov the runner-up) on the benchmark"',
          '"task": "B6 score: the two-skill 3B beside today\'s 3B (c), rerun in the same session"')
c6 = swap(c6, 'names = {WINNER: "the winner", RUNNER_UP: "the runner-up"}',
          'names = {WINNER: "B6, two skills", RUNNER_UP: "today\'s 3B"}')
c6 = swap(c6, 'f"# L2 step 4: the winning 3B, option ({WINNER})" + (f", and the runner-up ({RUNNER_UP})" if ALSO_RUNNER_UP else "")\n'
              '    + ", on the benchmark"',
          'f"# B6: the two-skill 3B ({WINNER}) and today\'s 3B ({RUNNER_UP}) on the benchmark"')
set_src(cells[6], c6)

verdict = '''# ── Cell 6 (B6): rule part 1, accuracy within noise of today's 3B; and normal answers stay short ──
from scipy.stats import binomtest

means = {m: round(float(results[f"3B_{m}_%"].mean()), 2) for m in MODELS}
answered = Q[~Q["image_missing"]]
only_b6 = int((answered[f"correct_{WINNER}"] & ~answered[f"correct_{RUNNER_UP}"]).sum())
only_c = int((~answered[f"correct_{WINNER}"] & answered[f"correct_{RUNNER_UP}"]).sum())
p = float(binomtest(only_b6, only_b6 + only_c, 0.5).pvalue) if only_b6 + only_c else 1.0
words = {m: [len(str(done[m].get(i, "")).split()) for i in answered["id"]] for m in MODELS}
part1 = {
    "six_task_mean_%": means, "stored_3b_c_%": 43.74,
    "pooled_correct": {m: int(answered[f"correct_{m}"].sum()) for m in MODELS}, "questions": len(answered),
    "only_b6_right": only_b6, "only_c_right": only_c, "mcnemar_p": p,
    "passes": bool(only_b6 >= only_c or p >= 0.05),
    "mean_answer_words": {m: round(float(np.mean(words[m])), 2) for m in MODELS},
    "answers_over_5_words": {m: int(sum(w > 5 for w in words[m])) for m in MODELS},
}
print(json.dumps(part1, indent=1))
'''
explain = '''# ── Cell 7 (B6): rule part 2, explanations on 50 held-out training questions, with the code fact-checker ──
import re

__CHECKER__

run_selftest()                      # the planted-error cases from the PC script must still behave
REVIEW = json.loads(r"""__REVIEW__""")      # 10 per task, held out of B6's training (built on the PC)
DATA_ROOT = one("disasterm3-mirror/**/train_release.json", "attach abrarmohammedtanzim/disasterm3-mirror").parent
if SMOKE_TEST:
    REVIEW = REVIEW[::10]
MAX_NEW_TOKENS = 200                # answer_batch reads it: explanations are 2 to 3 sentences
rows_x = []
for r in REVIEW:
    paths = [resolve_image_path(p) for p in r["images"]]
    if None in paths:
        rows_x.append({**r, "explanation": None, "passed": False, "reasons": ["image missing"], "words": 0})
        continue
    text = answer_safe(models[WINNER], [(f"{r['question']}\\nExplain your answer.", paths)], procs[WINNER])[0]
    rows_x.append({**r, "explanation": text, **fact_check_explanation(text, r["correct_answer"], r["mask_facts"], task=r["task"])})
X = pd.DataFrame(rows_x)
X["human_faithful"] = ""            # filled in by the 50-sample human check
X.to_csv(OUT_DIR / "explanations_review.csv", index=False)
part2 = {"explanations": len(X), "image_missing": int(X["explanation"].isna().sum()),
         "fact_check_passed": int(X["passed"].sum()),
         "by_task": {t: f"{int(g['passed'].sum())} of {len(g)}" for t, g in X.groupby("task")},
         "teacher_7b_pass_rate_%": round(100 * 1724 / 2000, 1)}
print(json.dumps(part2, indent=1))
(OUT_DIR / "b6_verdict.json").write_text(json.dumps({"smoke_test": SMOKE_TEST, "part1_accuracy": part1,
                                                    "part2_explanations": part2}, indent=1), encoding="utf-8")
with open(OUT_DIR / "README.md", "a", encoding="utf-8") as f:
    f.write("\\n## B6 rule\\n\\n```json\\n" + json.dumps({"part1": part1, "part2": part2}, indent=1) + "\\n```\\n"
            "\\nPart 2's human check: read `explanations_review.csv` and fill `human_faithful`.\\n")
print(f"✓ Wrote {OUT_DIR}/explanations_review.csv and b6_verdict.json")
'''
explain = explain.replace("__CHECKER__", checker_source()).replace("__REVIEW__", json.dumps(review_prompts(), ensure_ascii=False))
new_cells = []
for text in (verdict, explain):
    cell = {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": []}
    set_src(cell, text)
    new_cells.append(cell)
cells.extend(new_cells)

for i, cell in enumerate(cells):
    if cell["cell_type"] == "code":
        body = "\n".join("" if ln.lstrip().startswith(("!", "%")) else ln for ln in src(cell).splitlines())
        ast.parse(body)

OUT.mkdir(exist_ok=True)
(OUT / "b6-score-six-tasks.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
(OUT / "kernel-metadata.json").write_text(json.dumps({
    "id": "abrarmohammedtanzim/b6-score-six-tasks", "title": "b6-score-six-tasks", "code_file": "b6-score-six-tasks.ipynb",
    "language": "python", "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_tpu": False,
    "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "keywords": [],
    "dataset_sources": ["redwannewaz/disasterm3-bench-mirror-v2", "abrarmohammedtanzim/disasterm3-mirror",
                        "abrarmohammedtanzim/l2-hf-write-token"],
    "kernel_sources": [], "competition_sources": [], "model_sources": []}, indent=2) + "\n", encoding="utf-8")
print(f"✓ Wrote {OUT / 'b6-score-six-tasks.ipynb'} (SMOKE_TEST = {not FULL}) and kernel-metadata.json")
