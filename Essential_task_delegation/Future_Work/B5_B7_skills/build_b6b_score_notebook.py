"""Builds b6b_score/b6b-score-six-tasks.ipynb: B6b's pre-registered score (rule fixed 17 Dec, README.md, "B6b").

A copy of b6_score/b6-score-six-tasks.ipynb (built by build_b6_score_notebook.py; left unchanged) with these changes:
- the model: `b6b-two-skill/final` (B6b, trained 19 to 21 Dec on step 1's explanations) in place of `b6-two-skill/final`;
- the output folder: B6b-score;
- rule part 2 adds B6b's extra test: at most 2 of the 50 held-out explanations name a hidden source. "Names a hidden
  source" uses the same pattern B6b's step 1 used to reject teacher explanations (build_b6b_gen_notebook.py,
  HIDDEN_SOURCE_RE): mask(s), verif..., fact(s), ground truth, metadata. The matched words are kept per row, so the
  human check can see them;
- the account: acc2 (abrar2222864642, about 20 GPU h left on 21 Dec; acc1 has about 2).
Everything else is B6's: the 10,675 questions answered by B6b and today's 3B (c) side by side, the paired McNemar test,
the same 50 held-out training questions for the explanations, and the same code fact-checker.
Run: python build_b6b_score_notebook.py [--full]   (default: SMOKE_TEST = True)
"""
import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL = "--full" in sys.argv
OUT = HERE / "b6b_score"
nb = json.loads((HERE / "b6_score" / "b6-score-six-tasks.ipynb").read_text(encoding="utf-8"))
cells = nb["cells"]
HIDDEN = r'HIDDEN_SOURCE_RE = re.compile(r"(?i)\bmasks?\b|\bverif\w*|\bfacts?\b|ground[- ]truth|\bmetadata\b")'


def src(i):
    return "".join(cells[i]["source"])


def put(i, text):
    lines = text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    cells[i]["source"] = lines


def swap(text, old, new, count=1):
    assert text.count(old) == count, f"expected {count}x {old[:60]!r}, found {text.count(old)}"
    return text.replace(old, new)


put(0, f"""# Future Work B6b (score): the retrained two-skill 3B on the six tasks, and its explanations (GPU T4 x2)

Built by `Future_Work/B5_B7_skills/build_b6b_score_notebook.py` as a copy of B6's score notebook (`b6_score/`, unchanged), with B6b's adapter (`b6b-two-skill/final`, trained 19 to 21 Dec on 1,593 teacher explanations that name no hidden source).

**Rule (fixed 17 Dec, before B6b's step 1 ran):** B6's rule (six-task accuracy not worse than today's 3B by the paired test; explanations through the code fact-check and a 50-sample human check), plus **at most 2 of the 50 held-out explanations name a hidden source** (B6: 23).

**Run on Kaggle (acc2):** GPU T4 x2, internet on. `SMOKE_TEST = {not FULL}`. Outputs in `/kaggle/working/B6b-score/`.
""")

c = src(2)
smoke_line = next(l for l in c.splitlines() if l.startswith("SMOKE_TEST = "))
c = swap(c, smoke_line, f"SMOKE_TEST = {not FULL}             # True = 5 questions per task (and 5 explanations)")
c = swap(c, 'OUT_DIR = Path("/kaggle/working/B6-score")', 'OUT_DIR = Path("/kaggle/working/B6b-score")')
c = swap(c, "b6-two-skill", "b6b-two-skill", count=2)
c = swap(c, "B6's pre-registered score (9 Dec)", "B6b's pre-registered score (17 Dec)")
c = swap(c, 'print(f"✓ B6 score{', 'print(f"✓ B6b score{')
put(2, c)

c = src(5)
c = swap(c, '"/kaggle/input/**/B6-score/answers.jsonl"', '"/kaggle/input/**/B6b-score/answers.jsonl"')
put(5, c)

c = src(6)
c = swap(c, "B6 score: the two-skill 3B", "B6b score: the retrained two-skill 3B")
put(6, c)

c = src(8)
c = swap(c, '"teacher_7b_pass_rate_%": round(100 * 1724 / 2000, 1)}',
         '"teacher_7b_pass_rate_%": round(100 * 1593 / 2000, 1)}   # B6b\'s teacher (step 1) kept 1,593 of 2,000\n'
         + HIDDEN + "   # B6b step 1's pattern\n"
         'X["hidden_source_words"] = [sorted({m.group(0).lower() for m in HIDDEN_SOURCE_RE.finditer(str(t))}) if t else []\n'
         '                            for t in X["explanation"]]\n'
         'part2["names_hidden_source"] = int(sum(bool(w) for w in X["hidden_source_words"]))\n'
         'part2["rule_hidden_source_at_most_2"] = bool(part2["names_hidden_source"] <= 2)\n'
         'part2["b6_named_hidden_source"] = 23\n'
         'X.to_csv(OUT_DIR / "explanations_review.csv", index=False)   # again, with the matched words beside each row')
c = swap(c, "b6_verdict.json", "b6b_verdict.json", count=2)
c = swap(c, '"\\n## B6 rule\\n', '"\\n## B6b rule\\n')
put(8, c)

for i, cell in enumerate(cells):
    if cell["cell_type"] == "code":
        cell["outputs"], cell["execution_count"] = [], None
        body = "\n".join("" if ln.lstrip().startswith(("!", "%")) else ln for ln in src(i).splitlines())
        ast.parse(body)
whole = "".join(src(i) for i in range(len(cells)))
assert "b6-two-skill/" not in whole.replace("b6b-two-skill/", ""), "still points at B6's adapter"

OUT.mkdir(exist_ok=True)
(OUT / "b6b-score-six-tasks.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
meta = json.loads((HERE / "b6_score" / "kernel-metadata.json").read_text(encoding="utf-8"))
meta.update(id="abrar2222864642/b6b-score-six-tasks", title="b6b-score-six-tasks", code_file="b6b-score-six-tasks.ipynb")
meta["dataset_sources"] = [d.replace("abrarmohammedtanzim/l2-hf-write-token", "abrar2222864642/l2-hf-write-token")
                           for d in meta["dataset_sources"]]
(OUT / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
print(f"wrote {OUT} (SMOKE_TEST = {not FULL})")
