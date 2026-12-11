"""Builds D5b's two PC notebooks (future-work D5, the graph network over neighbouring buildings).

1. d5b-graph-grader.ipynb: trains the graph network on D5a's held-out graphs (3 seeds, plus a no-edges ablation), picks
   each seed's epoch and label biases on a fifth of those images, and writes the validation and test grades in step 9's format.
2. d5-compare.ipynb: a copy of Champion_Task/r16c-step9-compare.ipynb (cells 1 and 2 verbatim but for the output folder,
   so E8's published scores are rebuilt first) that scores "E9 + D5" against E9 by step 9's rule.
Run: python build_d5b_notebooks.py; then execute both notebooks in the cse499 venv, from this folder.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMPARE = HERE.parents[1] / "Champion_Task" / "r16c-step9-compare.ipynb"
cmp_cells = json.loads(COMPARE.read_text(encoding="utf-8"))["cells"]


def src(i, starts):
    s = "".join(cmp_cells[i]["source"])
    assert s.startswith(starts), f"compare cell {i} changed: {s[:80]!r}"
    return s


MD = r"""# Future work D5b · A grader that looks at its neighbours: a graph network over SAM 3's building outlines (PC, CPU)

**What:** each photo becomes a graph. **Nodes** are SAM 3's building outlines; a node's features are E9's three graders' calibrated log-probabilities and their average, the outline's size and shape, and the photo's average grade (context). **Edges** link each outline to its 8 nearest outlines and to every outline within 64 px (centroids), with the offset, the distance and the size ratio as edge features. A two-layer graph network (mean of neighbour messages, plain PyTorch) adds a **correction** to E9's averaged log-probabilities, so a building can borrow evidence from its neighbours. The correction starts at zero, so an untrained network is E9.

**Data (D5a, Kaggle, 11 Dec):** E9's grades of every SAM 3 outline on the 580 training images that step 9 held out (the graders never trained on them; 23,645 outlines on 521 images), with their true pixels per class; the same for the 645 validation images (they match step 9's file exactly: 26,834 of 26,834, largest difference 0.0); the test outlines' positions (137,760, joined to step 9's test grades).

**Training, as step 9's graders where it applies:**
- an outline's label is the true class most of its pixels have (background -> "none"); labels weighted to count equally;
- 20% of the held-out images (fixed split, seed 0) pick each seed's epoch and label biases by step 9's coordinate search (the mean IoU of the three grades); the network trains on the other 80%;
- three seeds (42, 43, 44), averaged like E9's three graders;
- **a change from the README, in the safer direction:** the README planned to pick the epoch and biases on the validation graphs; that would tune D5 on the pairs the rule compares on, while E9's biases came from held-out images. Picking on held-out images keeps validation a fair comparison.

**Reported only (an ablation):** the same network with no edges (each outline sees only itself and the photo's average grade), to show whether the neighbours matter.

**The rule (README, fixed before the run; applied in `d5-compare.ipynb`):** on the 605 clean validation pairs, in C4, "E9 + D5" must beat E9's destroyed IoU (0.3905) by at least 0.005 with mIoU at most 0.01 lower. Then the 2,007 test pairs once: the gain's middle 95% over 10,000 redraws of the pairs above 0, and mIoU at most 0.01 lower (E9 0.4477). The event breakdown and Turkey are reported.

**Expectation (README, fixed before the run):** a small gain, +0.003 to +0.015 on validation, mostly on Turkey and the wildfire photos; a risk of smoothing away isolated destroyed buildings (destroyed recall is reported).
"""

CONFIG = r"""# ── Cell 1: Configuration and inputs (run from Future_Work/D5_neighbour_graph_grader in the cse499 venv) ──
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = Path.cwd()
D5A = HERE / "d5a_full_out" / "d5a"
STEP9 = HERE.parents[1] / "Champion_Task" / "R16c-results" / "step9" / "step9"
OUT = HERE / "d5b_out"
OUT.mkdir(exist_ok=True)
LABELS = ["intact", "damaged", "destroyed", "none"]     # the graders' output order
E9_SEEDS = (42, 43, 44)
D5_SEEDS = (42, 43, 44)
PICK_SHARE, SPLIT_SEED = 0.2, 0
K_NEAREST, RADIUS_PX = 8, 64.0
HIDDEN, LAYERS, DROPOUT = 64, 2, 0.1
EPOCHS, LR, WEIGHT_DECAY, BATCH_IMAGES = 60, 1e-3, 1e-4, 16
BIAS_GRID = np.round(np.arange(-4, 4.001, 0.25), 2)       # step 9's grid
torch.set_num_threads(max(1, torch.get_num_threads()))

cal9 = json.loads((STEP9 / "calibration.json").read_text(encoding="utf-8"))
BIAS9 = {int(s): np.array([c["bias"][l.capitalize() if l != "none" else "None"] for l in LABELS]) for s, c in cal9.items()}
LOGP = {s: [f"logp_{l}_s{s}" for l in LABELS] for s in E9_SEEDS}
HOLD = pd.read_csv(D5A / "d5a_holdout.csv")
VAL = pd.read_csv(D5A / "d5a_val.csv")
geo = pd.read_csv(D5A / "d5a_test_geometry.csv")
step9_test = pd.read_csv(STEP9 / "instances_test_step9.csv")
TEST = geo.merge(step9_test[["image", "id"] + sum(LOGP.values(), [])], on=["image", "id"], validate="one_to_one")
assert len(TEST) == len(geo) == len(step9_test), (len(TEST), len(geo), len(step9_test))
step9_val = pd.read_csv(STEP9 / "instances_val_step9.csv")
_m = VAL.merge(step9_val, on=["image", "id"], suffixes=("", "_ref"), validate="one_to_one")
_cols = sum(LOGP.values(), [])
assert len(_m) == len(VAL) == len(step9_val) and np.abs(_m[_cols].to_numpy() - _m[[c + "_ref" for c in _cols]].to_numpy()).max() < 1e-9
assert set(HOLD.image).isdisjoint(VAL.image)
# The benchmark numbers each split's files from 0, so 4 held-out names also name test photos (11 Dec). By content they
# differ: E5 step 1's fingerprints (file MD5, pixel MD5, perceptual hash) of the training and the benchmark photos.
E5 = HERE.parents[1] / "Champion_Task" / "E5-results" / "step1"
fp_train = pd.read_csv(E5 / "fingerprints_instruct.csv").drop_duplicates("file").set_index("file")
fp_bench = pd.read_csv(E5 / "fingerprints_bench.csv").drop_duplicates("file").set_index("file")
SHARED = sorted(set(HOLD.image) & set(TEST.image))
assert all(n in fp_train.index and n in fp_bench.index for n in SHARED), SHARED
assert all(fp_train.loc[n, "pixel_md5"] != fp_bench.loc[n, "pixel_md5"] and fp_train.loc[n, "dhash"] != fp_bench.loc[n, "dhash"]
           for n in SHARED), "a held-out photo is also a test photo"
assert set(fp_train.loc[sorted(set(HOLD.image)), "pixel_md5"]).isdisjoint(fp_bench.loc[sorted(set(TEST.image) & set(fp_bench.index)), "pixel_md5"])
print(f"✓ Held-out {len(HOLD):,} outlines on {HOLD.image.nunique()} images; validation {len(VAL):,} (matches step 9's file); "
      f"test {len(TEST):,}; {len(SHARED)} held-out names also name test photos, all different by content; E9's biases {BIAS9}")
"""

GRAPHS = r"""# ── Cell 2: Node features, labels and each photo's graph ──
TRUE = ["true_px_background", "true_px_intact", "true_px_damaged", "true_px_destroyed"]


def calibrated_logp(df, s):
    z = df[LOGP[s]].to_numpy(np.float64) + BIAS9[s]
    return z - np.logaddexp.reduce(z, axis=1, keepdims=True)


def node_table(df):
    # Per outline: E9's 3 calibrated log-probabilities (12), their average as log-probabilities (4, also the base the
    # network corrects), log area, extent, elongation; then the photo's average grade (4) and log outline count (1).
    lps = [calibrated_logp(df, s) for s in E9_SEEDS]
    base = np.log(np.mean([np.exp(l) for l in lps], 0))
    w = np.maximum(df.x1 - df.x0, 1).to_numpy(np.float64)
    h = np.maximum(df.y1 - df.y0, 1).to_numpy(np.float64)
    shape = np.stack([np.log(df.area_px), df.area_px / (w * h), np.log(np.maximum(w, h) / np.minimum(w, h))], 1)
    feats = np.concatenate(lps + [base, shape], 1)
    p = pd.DataFrame(np.exp(base), columns=LABELS).assign(image=df.image.values)
    ctx = p.groupby("image")[LABELS].transform("mean").to_numpy()
    n = df.groupby("image").image.transform("size").to_numpy(np.float64)[:, None]
    return np.concatenate([feats, ctx, np.log(n)], 1).astype(np.float32), base.astype(np.float32)


def labels_of(df):
    # The true class most of the outline's pixels have: intact 0, damaged 1, destroyed 2, background -> none 3 (step 9's).
    main = df[TRUE].to_numpy().argmax(1)
    return np.where(main == 0, 3, main - 1)


def edges_of(cx, cy, area):
    # 8 nearest outlines and every outline within 64 px (centroids), both ways; edge features: offset, distance, size ratio.
    n = len(cx)
    if n < 2:
        return np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros((0, 4), np.float32)
    d = np.hypot(cx[:, None] - cx[None], cy[:, None] - cy[None])
    np.fill_diagonal(d, np.inf)
    k = min(K_NEAREST, n - 1)
    adj = np.zeros((n, n), bool)
    adj[np.arange(n)[:, None], np.argpartition(d, k - 1, axis=1)[:, :k]] = True
    adj |= d <= RADIUS_PX
    adj |= adj.T
    dst, src = np.nonzero(adj)                    # dst receives a message from src
    e = np.stack([(cx[src] - cx[dst]) / RADIUS_PX, (cy[src] - cy[dst]) / RADIUS_PX, np.minimum(d[dst, src] / RADIUS_PX, 16),
                  np.log(area[src] / area[dst])], 1)
    return src.astype(np.int64), dst.astype(np.int64), e.astype(np.float32)


def graphs(df, with_labels):
    feats, base = node_table(df)
    y = labels_of(df) if with_labels else None
    px = df[TRUE].to_numpy(np.int64) if with_labels else None
    out = []
    for img, idx in df.groupby("image", sort=True).indices.items():
        g = df.iloc[idx]
        src, dst, e = edges_of(g.cx.to_numpy(np.float64), g.cy.to_numpy(np.float64), g.area_px.to_numpy(np.float64))
        out.append({"image": img, "rows": idx, "x": feats[idx], "base": base[idx], "src": src, "dst": dst, "e": e,
                    "y": None if y is None else y[idx], "px": None if px is None else px[idx]})
    return out


# Self-check of the edges: 3 outlines in a row 50 px apart, k = 8 -> every pair linked both ways; a far one still gets its nearest
_s, _d, _e = edges_of(np.array([0., 50, 100, 1000]), np.zeros(4), np.ones(4))
assert len(_s) == 12 and {(0, 3), (3, 2)} <= set(zip(_d.tolist(), _s.tolist()))
assert labels_of(pd.DataFrame([[5, 1, 0, 9], [9, 1, 0, 0]], columns=TRUE)).tolist() == [2, 3]

images = sorted(HOLD.image.unique())
rng = np.random.default_rng(SPLIT_SEED)
PICK_IMAGES = set(rng.choice(images, size=round(PICK_SHARE * len(images)), replace=False).tolist())
G_HOLD = graphs(HOLD, True)
G_FIT = [g for g in G_HOLD if g["image"] not in PICK_IMAGES]
G_PICK = [g for g in G_HOLD if g["image"] in PICK_IMAGES]
G_VAL, G_TEST = graphs(VAL, False), graphs(TEST, False)
X_FIT = np.concatenate([g["x"] for g in G_FIT])
MU, SD = X_FIT.mean(0), X_FIT.std(0) + 1e-6            # standardised with the training part's statistics
for g in G_HOLD + G_VAL + G_TEST:
    g["x"] = (g["x"] - MU) / SD
y_fit = np.concatenate([g["y"] for g in G_FIT])
COUNTS = np.bincount(y_fit, minlength=4)
CLASS_W = torch.tensor(COUNTS.sum() / (4 * np.maximum(COUNTS, 1)), dtype=torch.float32)   # each label counts equally
print(f"✓ Graphs: train {len(G_FIT)} photos ({len(y_fit):,} outlines, labels {dict(zip(LABELS, COUNTS.tolist()))}); "
      f"pick {len(G_PICK)} photos ({sum(len(g['y']) for g in G_PICK):,} outlines); validation {len(G_VAL)}; test {len(G_TEST)}; "
      f"{X_FIT.shape[1]} node features; mean edges per outline {np.mean([len(g['src']) / len(g['x']) for g in G_FIT]):.1f}")
"""

MODEL = r"""# ── Cell 3: The graph network, step 9's bias search, and batching ──
class GraphGrader(nn.Module):
    # Two rounds of neighbour messages (mean), a residual update each, and a correction added to E9's log-probabilities.
    def __init__(self, f_in, f_edge=4, hidden=HIDDEN, layers=LAYERS, use_edges=True):
        super().__init__()
        self.use_edges = use_edges
        self.inp = nn.Sequential(nn.Linear(f_in, hidden), nn.ReLU(), nn.Dropout(DROPOUT))
        self.msg = nn.ModuleList([nn.Sequential(nn.Linear(hidden + f_edge, hidden), nn.ReLU()) for _ in range(layers)])
        self.upd = nn.ModuleList([nn.Linear(2 * hidden, hidden) for _ in range(layers)])
        self.norm = nn.ModuleList([nn.LayerNorm(hidden) for _ in range(layers)])
        self.out = nn.Linear(hidden, 4)
        nn.init.zeros_(self.out.weight)
        nn.init.zeros_(self.out.bias)                 # an untrained network returns E9's average

    def forward(self, x, base, src, dst, e):
        h = self.inp(x)
        deg = torch.zeros(len(h)).index_add_(0, dst, torch.ones(len(dst))).clamp(min=1)[:, None]
        for msg, upd, norm in zip(self.msg, self.upd, self.norm):
            if self.use_edges and len(src):
                agg = torch.zeros_like(h).index_add_(0, dst, msg(torch.cat([h[src], e], 1))) / deg
            else:
                agg = torch.zeros_like(h)
            h = h + torch.relu(norm(upd(torch.cat([h, agg], 1))))
        return base + self.out(h)


def batch(gs):
    off, xs, bs, ss, ds, es, ys = 0, [], [], [], [], [], []
    for g in gs:
        xs.append(g["x"]); bs.append(g["base"]); es.append(g["e"])
        ss.append(g["src"] + off); ds.append(g["dst"] + off)
        if g["y"] is not None:
            ys.append(g["y"])
        off += len(g["x"])
    t = lambda a, dt=torch.float32: torch.from_numpy(np.concatenate(a)).to(dt)
    return (t(xs), t(bs), t(ss, torch.long), t(ds, torch.long), t(es)), (t(ys, torch.long) if ys else None)


def to_class(labels):
    return np.where(labels < 3, labels + 1, 0)


def grade_ious(labels, px):                       # step 9's, unchanged
    cls = to_class(labels)
    cm = np.zeros((4, 4))
    for k in range(4):
        cm[:, k] = px[cls == k].sum(0)
    tp = np.diag(cm)
    return tp / (cm.sum(0) + cm.sum(1) - tp + 1e-8)


def best_bias(logp, px, rounds=3):                # step 9's, unchanged
    bias = np.zeros(len(LABELS))
    score = grade_ious((logp + bias).argmax(1), px)[1:].mean()
    for _ in range(rounds):
        for j in range(1, len(LABELS)):
            for b in BIAS_GRID:
                trial = bias.copy()
                trial[j] = b
                s = grade_ious((logp + trial).argmax(1), px)[1:].mean()
                if s > score + 1e-9:
                    score, bias = s, trial
    return float(score), bias


@torch.no_grad()
def predict(model, gs):
    model.eval()
    out = [F.log_softmax(model(*batch(gs[i:i + 64])[0]), 1).numpy() for i in range(0, len(gs), 64)]
    return np.concatenate(out)


_m = GraphGrader(G_FIT[0]["x"].shape[1])
_lp = predict(_m, G_PICK[:4])
_base = np.concatenate([g["base"] for g in G_PICK[:4]])
assert np.allclose(_lp, _base - np.logaddexp.reduce(_base, 1, keepdims=True), atol=1e-5), "an untrained network must return E9"
PICK_PX = np.concatenate([g["px"] for g in G_PICK])
PICK_BASE = np.concatenate([g["base"] for g in G_PICK])
E9_PICK = float(grade_ious(PICK_BASE.argmax(1), PICK_PX)[1:].mean())
print(f"✓ Model ready; an untrained network equals E9. E9 on the pick photos (its own biases): mean grade IoU {E9_PICK:.4f}")
"""

TRAIN = r"""# ── Cell 4: Train 3 seeds, with and without edges; each seed's epoch and biases picked on the pick photos ──
def train(seed, use_edges):
    torch.manual_seed(seed)
    order = np.random.default_rng(seed)
    model = GraphGrader(G_FIT[0]["x"].shape[1], use_edges=use_edges)
    opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    best, history = {"score": -1}, []
    for epoch in range(1, EPOCHS + 1):
        model.train()
        idx = order.permutation(len(G_FIT))
        total = 0.0
        for i in range(0, len(idx), BATCH_IMAGES):
            inputs, y = batch([G_FIT[j] for j in idx[i:i + BATCH_IMAGES]])
            loss = F.cross_entropy(model(*inputs), y, weight=CLASS_W)
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += float(loss) * len(y)
        score, bias = best_bias(predict(model, G_PICK), PICK_PX)
        history.append({"epoch": epoch, "train_loss": round(total / len(y_fit), 4), "pick_grade_iou": round(score, 4)})
        if score > best["score"]:
            best = {"score": score, "epoch": epoch, "bias": bias, "state": {k: v.clone() for k, v in model.state_dict().items()}}
    model.load_state_dict(best["state"])
    return model, best, history


t0 = time.time()
RUNS = {}
for variant, use_edges in (("d5", True), ("d5_noedges", False)):
    for seed in D5_SEEDS:
        model, best, history = train(seed, use_edges)
        RUNS[(variant, seed)] = (model, best, history)
        print(f"  {variant} seed {seed}: epoch {best['epoch']}, pick mean grade IoU {best['score']:.4f} (E9 {E9_PICK:.4f}), "
              f"biases {dict(zip(LABELS, best['bias'].round(2).tolist()))}")
MINUTES = round((time.time() - t0) / 60, 1)
print(f"✓ 6 networks trained in {MINUTES} min on the CPU")
"""

EXPORT = r"""# ── Cell 5: The validation and test grades in step 9's format, the biases, and the history ──
def export(gs, df, variant, name):
    out = df[["image", "id", "area_px"]].copy()
    order = np.concatenate([g["rows"] for g in gs])
    for seed in D5_SEEDS:
        lp = np.empty((len(df), 4), np.float32)
        lp[order] = predict(RUNS[(variant, seed)][0], gs)
        for k, l in enumerate(LABELS):
            out[f"logp_{l}_s{seed}"] = lp[:, k].round(6)
    out.to_csv(OUT / name, index=False)
    return out


for variant in ("d5", "d5_noedges"):
    export(G_VAL, VAL, variant, f"instances_val_{variant}.csv")
    export(G_TEST, TEST, variant, f"instances_test_{variant}.csv")
    cal = {str(s): {"epoch": RUNS[(variant, s)][1]["epoch"], "held_out_grade_iou": round(RUNS[(variant, s)][1]["score"], 4),
                    "bias": {(l.capitalize() if l != "none" else "None"): float(b) for l, b in zip(LABELS, RUNS[(variant, s)][1]["bias"])}}
           for s in D5_SEEDS}
    (OUT / f"calibration_{variant}.json").write_text(json.dumps(cal, indent=1), encoding="utf-8")
    pd.DataFrame([dict(seed=s, **h) for s in D5_SEEDS for h in RUNS[(variant, s)][2]]).to_csv(OUT / f"history_{variant}.csv", index=False)
config = {"task": "Future work D5b: graph network over neighbouring buildings", "e9_pick_grade_iou": round(E9_PICK, 4),
          "pick_share": PICK_SHARE, "split_seed": SPLIT_SEED, "pick_images": len(G_PICK), "train_images": len(G_FIT),
          "k_nearest": K_NEAREST, "radius_px": RADIUS_PX, "hidden": HIDDEN, "layers": LAYERS, "dropout": DROPOUT, "epochs": EPOCHS,
          "lr": LR, "weight_decay": WEIGHT_DECAY, "batch_images": BATCH_IMAGES, "train_label_counts": dict(zip(LABELS, COUNTS.tolist())),
          "minutes": MINUTES, "torch": torch.__version__}
(OUT / "config.json").write_text(json.dumps(config, indent=1), encoding="utf-8")
print(f"✓ Wrote {sorted(p.name for p in OUT.iterdir())}")
"""

# ── The comparison notebook ──
CMP_MD = r"""# Future work D5 · the comparison on the PC: does "E9 + D5" (the graph network) beat E9?

From saved files only. Cells 1 and 2 are step 9's comparison's (E8's), unchanged but for the output folder, so E8's published scores are rebuilt before anything new is scored. Then E9 (three step 9 graders averaged, today's grading in the hybrid map) is rebuilt (validation 0.3905, test 0.4477), and D5's grades from `d5b-graph-grader.ipynb` are scored the same way.

**The rule (README, fixed before the run):** on the 605 clean validation pairs, in C4 (the U-Net on xBD photos, find-then-grade on the others), "E9 + D5" must beat E9's destroyed IoU by at least 0.005 with mIoU at most 0.01 lower. Only then the 2,007 test pairs, once: the gain's middle 95% over 10,000 redraws of the pairs above 0, and mIoU at most 0.01 lower. "D5 without edges" is reported only.

**Expectation (fixed before the run):** +0.003 to +0.015 on validation, mostly on Turkey and the wildfire photos.
"""

CHDIR = r"""# ── Cell 0: step 9's comparison runs from Champion_Task ──
import os
from pathlib import Path
D5_DIR = Path.cwd().resolve()
os.chdir(D5_DIR.parents[1] / "Champion_Task")
print("Working folder:", Path.cwd())
"""

cell1 = src(1, "# ── Cell 1 (E8's, unchanged but for OUT)")
OLD_OUT = 'OUT = Path("R16c-results/step9/compare")'
assert OLD_OUT in cell1
cell1 = cell1.replace(OLD_OUT, 'OUT = D5_DIR / "d5_compare_out"      # D5: the only change')
cell2 = src(2, "# ── Cell 2 (E8's and E7 step 2c's, unchanged)")

CMP3 = r"""# ── Cell 3: E9's and D5's grades, joined to the same outlines, with their label biases ──
STEP9 = Path("R16c-results/step9/step9")
D5_OUT = D5_DIR / "d5b_out"
NEW = (42, 43, 44)


def biases(path):
    cal = json.loads(Path(path).read_text(encoding="utf-8"))
    return {int(s): np.array([c["bias"][l.capitalize() if l != "none" else "None"] for l in LABELS]) for s, c in cal.items()}


BIASES = {"n": biases(STEP9 / "calibration.json"), "g": biases(D5_OUT / "calibration_d5.json"),
          "m": biases(D5_OUT / "calibration_d5_noedges.json")}


def join(df, path, tag):
    new = pd.read_csv(path)
    cols = {f"logp_{l}_s{s}": f"logp_{l}_{tag}{s}" for l in LABELS for s in NEW}
    new = new[["image", "id"] + list(cols)].rename(columns=cols)
    out = df.merge(new, on=["image", "id"], how="left", validate="one_to_one")
    assert out[list(cols.values())].notna().all().all(), f"{path}: the grades don't cover every outline"
    return out


for tag, val_file, test_file in (("n", STEP9 / "instances_val_step9.csv", STEP9 / "instances_test_step9.csv"),
                                 ("g", D5_OUT / "instances_val_d5.csv", D5_OUT / "instances_test_d5.csv"),
                                 ("m", D5_OUT / "instances_val_d5_noedges.csv", D5_OUT / "instances_test_d5_noedges.csv")):
    IV, IT = join(IV, val_file, tag), join(IT, test_file, tag)


def probs(df, tag):
    ps = []
    for s in NEW:
        z = df[[f"logp_{l}_{tag}{s}" for l in LABELS]].to_numpy(np.float64) + BIASES[tag][s]
        z -= z.max(1, keepdims=True)
        p = np.exp(z)
        ps.append(p / p.sum(1, keepdims=True))
    return np.mean(ps, axis=0)


def classes(p):
    label = p.argmax(1)
    return np.where(label < 3, label + 1, 0)


def map_cms(df, cls, images, gt_totals, r11_cms):
    ftg = per_image_cms(df, cls, images, gt_totals)
    return {i: (r11_cms[i] if source_of(i) == "xBD" else ftg[i]) for i in images}


PROBS = {"E9": lambda df: probs(df, "n"), "E9 + D5": lambda df: probs(df, "g"),
         "D5 without edges (reported only)": lambda df: probs(df, "m")}
print(f"✓ E9's and D5's grades cover all {len(IV):,} validation and {len(IT):,} test outlines")
"""

CMP4 = r"""# ── Cell 4: On the 605 clean validation pairs: E9, E9 + D5, D5 without edges; the rule ──
SHARP_VAL = [i for i in VAL_IMAGES if source_of(i) == "other"]
TURKEY_VAL = [i for i in VAL_IMAGES if event_of(i).startswith("turkey_earthquake")]
rows = []
for name, fn in PROBS.items():
    cms = map_cms(IV, classes(fn(IV)), VAL_IMAGES, GT_VAL, R11_VAL)
    t = total(cms, VAL_IMAGES)
    sc, sh = scores(t), scores(total(cms, SHARP_VAL))
    rows.append({"map": name, "destroyed_iou": sc["destroyed_iou"], "miou": sc["miou"], "building_iou": sc["building_iou"],
                 "destroyed_recall": t[3, 3] / max(t[3, :].sum(), 1), "destroyed_precision": t[3, 3] / max(t[:, 3].sum(), 1),
                 "sharper_photos_destroyed_iou": sh["destroyed_iou"],
                 "turkey_destroyed_iou": scores(total(cms, TURKEY_VAL))["destroyed_iou"] if TURKEY_VAL else None})
VALD = pd.DataFrame(rows)
v = VALD.set_index("map")
assert abs(v.loc["E9", "destroyed_iou"] - 0.3905) < 0.0005, v.loc["E9", "destroyed_iou"]     # step 9's published value
VALD["gain_over_E9"] = VALD["destroyed_iou"] - v.loc["E9", "destroyed_iou"]
VALD.round(4).to_csv(OUT / "candidates_validation.csv", index=False)
print(VALD.round(4).to_string(index=False))
g = VALD.set_index("map").loc["E9 + D5"]
PICK = "E9 + D5" if g["gain_over_E9"] >= 0.005 and g["miou"] >= v.loc["E9", "miou"] - 0.01 else None
print(f"\n{'✓ The rule picks E9 + D5' if PICK else 'E9 + D5 does not beat E9 by 0.005 on validation: E9 stays, and the test pairs are not used'}")
"""

CMP5 = r"""# ── Cell 5: only if picked, once on the 2,007 clean test pairs, with 10,000 redraws (step 9's way) ──
BREAKDOWN, RES = pd.DataFrame(), pd.DataFrame()
if PICK is None:
    print("No pick: the test pairs are not used.")
else:
    turkey = [i for i in TEST_IMAGES if event_of(i).startswith("turkey_earthquake")]
    scopes = {"all": TEST_IMAGES, "Turkey": turkey, "without Turkey": [i for i in TEST_IMAGES if i not in set(turkey)],
              "xBD photos": [i for i in TEST_IMAGES if source_of(i) == "xBD"],
              "sharper photos": [i for i in TEST_IMAGES if source_of(i) == "other"]}
    maps = {m: map_cms(IT, classes(PROBS[m](IT)), TEST_IMAGES, GT_TEST, R11_TEST) for m in ("E9", PICK)}
    rows = []
    for m, cms in maps.items():
        for scope, images in scopes.items():
            t = total(cms, images)
            s = scores(t)
            rows.append({"map": m, "scope": scope, "pairs": len(images), "destroyed_iou": s["destroyed_iou"], "miou": s["miou"],
                         "building_iou": s["building_iou"], "destroyed_precision": t[3, 3] / max(t[:, 3].sum(), 1),
                         "destroyed_recall": t[3, 3] / max(t[3, :].sum(), 1)})
    BREAKDOWN = pd.DataFrame(rows)
    b = BREAKDOWN.set_index(["map", "scope"])
    assert abs(b.loc[("E9", "all"), "destroyed_iou"] - 0.4477) < 0.0005, b.loc[("E9", "all"), "destroyed_iou"]   # step 9's value
    BREAKDOWN.round(4).to_csv(OUT / "breakdown_test.csv", index=False)
    print(BREAKDOWN.round(4).to_string(index=False))

    def parts(cms):
        tp = np.array([cms[i][3, 3] for i in TEST_IMAGES], np.float64)
        union = np.array([cms[i][3, :].sum() + cms[i][:, 3].sum() - cms[i][3, 3] for i in TEST_IMAGES], np.float64)
        return tp, union

    rng = np.random.default_rng(RNG_SEED)
    idx = rng.integers(0, len(TEST_IMAGES), size=(N_RESAMPLES, len(TEST_IMAGES)))
    counts = np.stack([np.bincount(r, minlength=len(TEST_IMAGES)) for r in idx])
    (tp_e, un_e), (tp_p, un_p) = parts(maps["E9"]), parts(maps[PICK])
    diff = (counts @ tp_p) / (counts @ un_p) - (counts @ tp_e) / (counts @ un_e)
    RES = pd.DataFrame([{"comparison": f"{PICK} minus E9",
                         "observed": round(float(b.loc[(PICK, "all"), "destroyed_iou"] - b.loc[("E9", "all"), "destroyed_iou"]), 4),
                         "low_2.5%": round(float(np.percentile(diff, 2.5)), 4), "high_97.5%": round(float(np.percentile(diff, 97.5)), 4),
                         "share_above_0": round(float((diff > 0).mean()), 4)}])
    RES.to_csv(OUT / "test_redraws.csv", index=False)
    print(RES.to_string(index=False))
"""

CMP6 = r"""# ── Cell 6: the verdict, against the expectation, and the README ──
def md(df):
    try:
        return df.to_markdown(index=False)
    except ImportError:
        return "```\n" + df.to_string(index=False) + "\n```"


if PICK is None:
    VERDICT = "E9 stays: E9 + D5 does not beat it by 0.005 on validation"
else:
    b, r = BREAKDOWN.set_index(["map", "scope"]), RES.iloc[0]
    confirmed = r["low_2.5%"] > 0 and b.loc[("E9", "all"), "miou"] - b.loc[(PICK, "all"), "miou"] <= 0.01
    VERDICT = ("E9 + D5 replaces E9 in C4: confirmed on the test pairs" if confirmed
               else "E9 + D5 is picked on validation but not confirmed on the test pairs: E9 stays")
gain = VALD.set_index("map").loc["E9 + D5", "gain_over_E9"]
expect = pd.DataFrame([("a validation gain of +0.003 to +0.015", bool(0.003 <= gain <= 0.015), f"{gain:+.4f}")],
                      columns=["expectation (fixed before the run)", "met", "result"])
print(f"Verdict: {VERDICT}\n")
print(expect.to_string(index=False))
expect.to_csv(OUT / "expectation.csv", index=False)
(OUT / "README.md").write_text("\n".join([
    "# D5: does the graph network over neighbouring buildings beat E9?", "",
    "From `d5-compare.ipynb` on the PC (a copy of step 9's comparison), with D5's grades from `d5b-graph-grader.ipynb`. "
    "The rule and the expectation were fixed in D5's README before the run.", "",
    f"**Verdict: {VERDICT}.**", "",
    "## On the 605 clean validation pairs, in C4", "", md(VALD.round(4)), "",
    *(["## Once on the 2,007 clean test pairs", "", md(BREAKDOWN.round(4)), "", md(RES), ""] if PICK else []),
    "## Expectation", "", md(expect), ""]), encoding="utf-8")
print(f"\n✓ Wrote {sorted(p.name for p in OUT.iterdir())}")
"""


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


def write(name, cells):
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                       "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    (HERE / name).write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {HERE / name}")


write("d5b-graph-grader.ipynb", [cell("markdown", MD), cell("code", CONFIG), cell("code", GRAPHS), cell("code", MODEL),
                                 cell("code", TRAIN), cell("code", EXPORT)])
write("d5-compare.ipynb", [cell("markdown", CMP_MD), cell("code", CHDIR), cell("code", cell1), cell("code", cell2),
                           cell("code", CMP3), cell("code", CMP4), cell("code", CMP5), cell("code", CMP6)])
