import sys, pandas as pd
from scipy.stats import binomtest, wilcoxon
b = pd.read_csv(sys.argv[1]); c = pd.read_csv(sys.argv[2]).drop(columns=["answer_c"], errors="ignore")
m = b.merge(c, on="id", suffixes=("_b3", "_c"))
print("paired rows", len(m), "truth equal", (m.truth_value_b3 == m.truth_value_c).all())
def mc(col):
    x, y = m[f"{col}_b3"].astype(bool), m[f"{col}_c"].astype(bool)
    o1, o2 = int((x & ~y).sum()), int((~x & y).sum())
    p = binomtest(o1, o1 + o2, 0.5).pvalue if o1 + o2 else 1.0
    print(f"{col}: b3 {x.mean()*100:.2f}  c {y.mean()*100:.2f}  only_b3 {o1} only_c {o2} p={p:.4g}")
mc("exact"); mc("nearest_right")
e1, e2 = m.abs_error_b3.fillna(99), m.abs_error_c.fillna(99)
print(f"MAE b3 {m.abs_error_b3.mean():.3f} c {m.abs_error_c.mean():.3f}  wilcoxon p={wilcoxon(e1, e2).pvalue:.3g}  b3 closer {(e1<e2).sum()} c closer {(e2<e1).sum()} tie {(e1==e2).sum()}")
m["band"] = pd.cut(m.truth_value_b3, [0, 5, 10, 20], labels=["1-5", "6-10", "11-20"])
cols = dict(n=("id", "size"), b3_exact=("exact_b3", "mean"), c_exact=("exact_c", "mean"),
    b3_snap=("nearest_right_b3", "mean"), c_snap=("nearest_right_c", "mean"),
    b3_mae=("abs_error_b3", "mean"), c_mae=("abs_error_c", "mean"))
if "blind_right" in m:          # only today's 3B's file carries the blind rule's column
    cols["blind"] = ("blind_right", "mean")
g = m.groupby("band", observed=True).agg(**cols)
print(g.round(3).to_string())
d = (m.number_b3 - m.truth_value_b3)
print("signed error b3: mean", round(d.mean(), 2), "under", int((d < 0).sum()), "over", int((d > 0).sum()))
print("b3 answer top10:", m.number_b3.value_counts().head(10).to_dict())
print("no number rows:", m[m.number_b3.isna()][["id", "answer_b3"]].to_dict("records"))
