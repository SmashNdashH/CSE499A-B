"""B3b's counts with no options against B3 and today's 3B (seed 42), paired on the 2,002 fair questions.

The same tests as cs7_eval/full_out/comparison_seed7_vs_seed42.txt: exact and snapped by exact McNemar, the error by a
Wilcoxon signed-rank test, a table by the true count, and the most common answers (B3b's aim was fewer "1"s).
Writes b3b_eval/full_out/comparison_b3b.txt.
"""
from pathlib import Path

import pandas as pd
from scipy.stats import binomtest, wilcoxon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNS = {"b3b": HERE / "b3b_eval/full_out/B3b-eval-no-options/per_question.csv",
        "b3": HERE / "b3_eval/full_out/B3-eval-no-options/per_question.csv",
        "seed42": ROOT / "Champion_Task/L2-step4-results/full/L2S4D/per_question.csv"}
OUT = HERE / "b3b_eval/full_out/comparison_b3b.txt"


def compare(a, b, A, B):
    m = A.merge(B, on="id", suffixes=("_a", "_b"))
    assert (m["truth_value_a"] == m["truth_value_b"]).all()
    lines = [f"== {a} against {b}: {len(m)} paired questions"]
    for col, label in (("exact", "exact"), ("nearest_right", "snapped")):
        x, y = m[f"{col}_a"].astype(bool), m[f"{col}_b"].astype(bool)
        oa, ob = int((x & ~y).sum()), int((~x & y).sum())
        p = binomtest(oa, oa + ob, 0.5).pvalue if oa + ob else 1.0
        lines.append(f"{label}: {a} {100 * x.mean():.2f}  {b} {100 * y.mean():.2f}  only {a} {oa}  only {b} {ob}  p = {p:.3g}")
    both = m[m["abs_error_a"].notna() & m["abs_error_b"].notna()]
    d = both["abs_error_a"] - both["abs_error_b"]
    p = wilcoxon(both["abs_error_a"], both["abs_error_b"]).pvalue if (d != 0).any() else 1.0
    lines.append(f"mean error: {a} {both['abs_error_a'].mean():.3f}  {b} {both['abs_error_b'].mean():.3f}  Wilcoxon p = {p:.3g}  "
                 f"{a} closer {int((d < 0).sum())}  {b} closer {int((d > 0).sum())}  tie {int((d == 0).sum())}")
    return lines


R = {k: pd.read_csv(v) for k, v in RUNS.items()}
for k, d in R.items():
    assert len(d) == 2002 and d["id"].is_unique, (k, len(d))
out = compare("b3b", "b3", R["b3b"], R["b3"]) + [""] + compare("b3b", "seed42", R["b3b"], R["seed42"]) + [""]
rows = []
for k, d in R.items():
    d = d.copy()
    d["band"] = pd.cut(d["truth_value"], [0, 5, 10, 20], labels=["1-5", "6-10", "11-20"])
    for band, g in d.groupby("band", observed=True):
        rows.append({"model": k, "band": band, "n": len(g), "exact": round(g["exact"].mean(), 3),
                     "snapped": round(g["nearest_right"].mean(), 3), "mae": round(g["abs_error"].mean(), 2)})
out += ["By true count:", pd.DataFrame(rows).pivot(index="band", columns="model", values=["exact", "snapped", "mae"]).to_string(), ""]
for k, d in R.items():
    sig = (d["number"] - d["truth_value"]).dropna()
    out.append(f"{k}: answers '1' {int((d['number'] == 1).sum())}; signed error mean {sig.mean():+.2f}, under {int((sig < 0).sum())}, "
               f"over {int((sig > 0).sum())}; most common {d['number'].value_counts().head(6).to_dict()}")
OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
