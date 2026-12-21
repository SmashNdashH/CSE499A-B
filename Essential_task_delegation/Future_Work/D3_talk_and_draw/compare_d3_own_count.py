"""D3's own counting with no options, against today's 3B (seed 42) and its seed 7, paired on the 2,002 fair questions.

The same tests as B3_B4_counting/cs7_eval/full_out/comparison_seed7_vs_seed42.txt:
- exact and snapped: exact McNemar (two-sided binomial on the discordant pairs);
- the error: Wilcoxon signed-rank on the absolute errors;
- a table by the true count (1 to 5, 6 to 10, 11 to 20), the signed error, and the most common answers.
Writes d3_own_count/full_out/comparison_d3_vs_seeds.txt.
"""
from pathlib import Path

import pandas as pd
from scipy.stats import binomtest, wilcoxon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNS = {"d3": HERE / "d3_own_count/full_out/D3-eval-no-options/per_question.csv",
        "seed42": ROOT / "Champion_Task/L2-step4-results/full/L2S4D/per_question.csv",
        "seed7": ROOT / "Future_Work/B3_B4_counting/cs7_eval/full_out/CS7-eval-no-options/per_question.csv"}
OUT = HERE / "d3_own_count/full_out/comparison_d3_vs_seeds.txt"


def mcnemar(a, b):
    only_a, only_b = int((a & ~b).sum()), int((~a & b).sum())
    p = binomtest(only_a, only_a + only_b, 0.5).pvalue if only_a + only_b else 1.0
    return only_a, only_b, p


def compare(name_a, name_b, A, B):
    m = A.merge(B, on="id", suffixes=("_a", "_b"))
    assert (m["truth_value_a"] == m["truth_value_b"]).all(), "the two runs disagree on a truth"
    both = m[m["number_a"].notna() & m["number_b"].notna()]
    lines = [f"== {name_a} against {name_b}: {len(m)} paired questions, {len(both)} with a number from both"]
    for col, label in (("exact", "exact"), ("nearest_right", "snapped")):
        a, b = m[f"{col}_a"].astype(bool), m[f"{col}_b"].astype(bool)
        oa, ob, p = mcnemar(a, b)
        lines.append(f"{label}: {name_a} {100 * a.mean():.2f}  {name_b} {100 * b.mean():.2f}  "
                     f"only {name_a} {oa}  only {name_b} {ob}  exact McNemar p = {p:.4g}")
    ea, eb = both["abs_error_a"], both["abs_error_b"]
    d = ea - eb
    p = wilcoxon(ea, eb).pvalue if (d != 0).any() else 1.0
    lines.append(f"mean error: {name_a} {ea.mean():.3f}  {name_b} {eb.mean():.3f}  Wilcoxon p = {p:.4g}  "
                 f"{name_a} closer {int((d < 0).sum())}  {name_b} closer {int((d > 0).sum())}  tie {int((d == 0).sum())}")
    return lines


R = {k: pd.read_csv(v) for k, v in RUNS.items()}
for k, d in R.items():
    assert len(d) == 2002 and d["id"].is_unique, (k, len(d))
out = [f"Files: {', '.join(f'{k} = {v.relative_to(ROOT)}' for k, v in RUNS.items())}", ""]
out += compare("d3", "seed42", R["d3"], R["seed42"]) + [""]
out += compare("d3", "seed7", R["d3"], R["seed7"]) + [""]

d3 = R["d3"].copy()
d3["band"] = pd.cut(d3["truth_value"], [0, 5, 10, 20], labels=["1-5", "6-10", "11-20"])
s42 = R["seed42"].set_index("id")
d3["exact_seed42"] = d3["id"].map(s42["exact"]).astype(bool)
d3["snap_seed42"] = d3["id"].map(s42["nearest_right"]).astype(bool)
t = d3.groupby("band", observed=True).agg(n=("id", "size"), d3_exact=("exact", "mean"), seed42_exact=("exact_seed42", "mean"),
                                          d3_snap=("nearest_right", "mean"), seed42_snap=("snap_seed42", "mean"),
                                          d3_mae=("abs_error", "mean"))
out += ["By true count:", t.round(3).to_string(), ""]
sig = (d3["number"] - d3["truth_value"]).dropna()
out.append(f"D3 signed error: mean {sig.mean():+.2f}  under {int((sig < 0).sum())}  over {int((sig > 0).sum())}  exact {int((sig == 0).sum())}")
out.append(f"D3's most common answers: {d3['number'].value_counts().head(10).to_dict()}")
out.append(f"seed 42's most common answers: {R['seed42']['number'].value_counts().head(10).to_dict()}")
OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
