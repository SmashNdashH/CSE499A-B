"""Builds D1b's notebooks (future-work D1, second stage): the 3B's vision encoder fine-tuned with LoRA, with the head.

One notebook per seed (one Kaggle account each), written to d1b/seed<N>/ with its kernel-metadata.json. Built from the
D1a notebook (read, never changed): its environment, configuration, data, crop, encoder and grading cells are reused;
D1a's frozen-feature and head cells are replaced by a cached balanced training sample and LoRA training.
Run: python build_d1b_notebooks.py [--full]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL = "--full" in sys.argv
D1A = json.loads((HERE / "d1a-vlm-encoder-grader-probe.ipynb").read_text(encoding="utf-8"))["cells"]
ACCOUNTS = {42: "torshaalam", 43: "tamannamou123", 44: "redwannewaz"}     # acc5, acc4, acc3


def code_of(i, starts):
    s = "".join(D1A[i]["source"])
    assert s.startswith(starts), f"D1a cell {i} changed: {s[:80]!r}"
    return s


def swap(text, old, new):
    assert old in text, f"not found: {old[:70]!r}"
    return text.replace(old, new)


ENV = code_of(1, "# ── Cell 1: Environment")
MANIFEST = code_of(4, "# ── Cell 3: Load manifest")
SPLIT = code_of(5, "# ── Cell 4: Validation split")
CROPS = code_of(7, "# ── Cell 5: Crop helpers")
ENCODER = code_of(9, "# ── Cell 6: The frozen encoder")
GRADE = code_of(13, "# ── Cell 9: Every SAM 3 outline")

CONFIG = code_of(2, "# ── Cell 2: Configuration")
CONFIG = swap(CONFIG, "SMOKE_TEST = False              # True = 20 training images (4 held out), 8 validation images, 8 test pairs, 2 epochs, one seed",
              "SMOKE_TEST = __SMOKE__              # True = 20 training images (4 held out), 8 validation images, 8 test pairs, 1 short epoch")
CONFIG = swap(CONFIG, 'OUT_DIR = Path("/kaggle/working/d1a")', 'OUT_DIR = Path("/kaggle/working/d1b_s__SEED__")')
CONFIG = swap(CONFIG, "SEEDS = (42, 43, 44)", "SEEDS = (__SEED__,)                  # D1b: one seed per account")
CONFIG = swap(CONFIG, "# D1a: the frozen encoder and the head", "# D1b: the encoder with LoRA, trained with the head (D1's README, How step 4)")
CONFIG = swap(CONFIG, "HEAD_EPOCHS, HEAD_BATCH, HEAD_LR, WEIGHT_DECAY = 30, 1024, 1e-4, 1e-4   # lr 1e-4 (smoke test 11 Dec: 1e-3 overshot on 12,288 inputs)",
              "EPOCHS, BATCH, ENC_LR, HEAD_LR, WEIGHT_DECAY = 3, 32, 1e-4, 1e-4, 1e-4   # README: 3 epochs, batch 32, encoder 1e-4; head 1e-4, not the README's 1e-3 (D1b's smoke test 11 Dec: loss 4.05, D1a's 1e-3 overshoot again)\n"
              "LORA_R, LORA_ALPHA = 16, 16           # rank 16 on qkv, proj and the MLP of every block\n"
              "N_PER_LABEL = 6000                    # the cached training sample: up to 6,000 buildings per label (fixed 11 Dec)\n"
              "TRAIN_HOURS = 4.5                     # training stops here, so the run fits one session with its grading\n"
              "FIT_COUNTS_D1A = {\"Intact\": 35259, \"Damaged\": 32847, \"Destroyed\": 11725, \"None\": 9286}   # D1a's capped counts")
CONFIG = swap(CONFIG, "    HEAD_EPOCHS, SEEDS = 2, SEEDS[:1]", "    EPOCHS, N_PER_LABEL, TRAIN_HOURS = 1, 10 ** 9, 0.25     # the smoke test keeps every building")
CONFIG = swap(CONFIG, """print(f"✓ D1a{'  [SMOKE TEST]' if SMOKE_TEST else ''}: encoder {VLM_ID} (frozen); {CROP} px crops, {MARGIN} px margin; "
      f"head {HEAD_EPOCHS} epochs; seeds {SEEDS}")""",
              """print(f"✓ D1b{'  [SMOKE TEST]' if SMOKE_TEST else ''}: encoder {VLM_ID} + LoRA rank {LORA_R}; {CROP} px crops, {MARGIN} px margin; "
      f"{EPOCHS} epochs of batch {BATCH} (at most {TRAIN_HOURS} h); seed {SEEDS[0]}")""")

GRADE = GRADE.replace("instances_val_d1a.csv", "instances_val_d1b.csv").replace("instances_test_d1a.csv", "instances_test_d1b.csv")

MD = r"""# Future work D1b · The VLM's eyes as the building grader, second stage: the encoder fine-tuned with LoRA (GPU T4), seed __SEED__

**What:** D1a with its encoder no longer frozen. Qwen2.5-VL-3B's vision encoder (the one inside our 3B) gets low-rank adapters (LoRA, rank 16) on the attention (`qkv`, `proj`) and MLP layers of all 32 blocks, and they train together with the head on each building's before and after crops. Everything else is D1a's: the crops (224 px, 96 px of surroundings), the features (building-weighted and whole-crop token means), the head shape, the label biases and epoch picked on step 9's 580 held-out images, the grading of every validation and test outline, the output format. One seed per account (42, 43, 44); the three are averaged on the PC.

**Why:** D1a (frozen) lost clearly (11 Dec: 0.3015 destroyed IoU alone, 0.3685 with E9, against E9's 0.3905; on the sharper photos 0.150 against 0.345). Its first cell fixed that D1b "runs next either way": a frozen encoder trained on web photos may simply never have learnt rubble, and fine-tuning tests that.

**Training, fixed before the run (D1's README, How step 4, with two settings fixed 11 Dec for one session's time):**
- the head and the adapters train together: 3 epochs, batch 32 buildings, AdamW (encoder adapters lr 1e-4, head 1e-4, weight decay 1e-4), 3% warm-up then cosine, gradient clipping at 1, half precision with the same full-precision layer as our 3B (that layer gets no adapter);
- **the head's learning rate is 1e-4, not the README's 1e-3** (fixed after the smoke test, 11 Dec): the smoke test's loss rose to 4.05, the overshoot D1a's smoke test showed at 1e-3, which D1a fixed with 1e-4;
- **the training sample (fixed 11 Dec):** each capped training building is kept with probability min(1, 6,000 / its label's count in D1a), so about 6,000 per label (about 24,000 buildings), the same sample for every seed, cached on disk;
- **a time cap (fixed 11 Dec):** training stops after 4.5 h even mid-epoch, then the held-out images are graded once more; the epoch and biases are picked among the completed checks;
- the adapters and the head go to Hugging Face (`d1-vlm-grader/d1b_s<seed>.pt`) before any grading.

**The rule (D1's README, the same as D1a's; applied on the PC with `build_d1_compare.py`):** on the 605 clean validation pairs, the candidates **D1b** (three seeds averaged) and **E9 + D1b** (six graders) must beat E9's 0.3905 destroyed IoU by at least 0.005 with mIoU at most 0.01 below 0.6008; within 0.002, fewer graders. Then the 2,007 test pairs once: above E9's 0.4477 with the middle 95% of 10,000 paired redraws above 0, mIoU at most 0.01 below 0.5657, the interval over the 28 events beside it.

**Expectation, fixed before the run:** each seed's held-out mean grade IoU 0.58 to 0.64 (D1a 0.572 to 0.576; step 9's ResNet-50s 0.626 to 0.631); D1b alone on validation 0.32 to 0.38, still below E9 (D1a's gap was 0.089, more than fine-tuning on 24,000 buildings for under 5 h is likely to close); E9 + D1b 0.375 to 0.395; about a 1 in 8 chance of passing.

**Run:** `SMOKE_TEST = True` first (20 training images, 1 short epoch; prints the step time and the projected training time), then the full run, about 10 h on one T4.
"""

CACHE = r"""# ── Cell 7: The training sample (balanced, fixed) cached on disk; the held-out buildings' labels ──
import shutil

from torch.utils.data import DataLoader, Dataset
from tqdm.auto import tqdm

SEED_DATA = 42
CACHE_DIR = Path("/tmp/d1b_cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)
KEEP = {l: min(1.0, N_PER_LABEL / c) for l, c in FIT_COUNTS_D1A.items()}


class ImageCrops(Dataset):
    # D1a's class (step 9's): all building crops of one image, their labels and true pixels; caps limit some labels per image.

    def __init__(self, pairs_subset, caps=None):
        self.pairs, self.caps = pairs_subset, caps or {}

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, idx):
        crops, labels, px = [np.zeros((0, 7, CROP, CROP), np.uint8)], [], [np.zeros((0, 4), np.int64)]
        pair = self.pairs[idx]
        data = read_triplet(pair)
        if data is not None:
            post, pre, gt = data
            sam = read_sam(sam_train_path(pair), gt.shape)
            rng = np.random.default_rng(SEED_DATA + idx)
            for label, id_map, ids, pix in pieces(gt, sam):
                cap = self.caps.get(LABELS[label])
                if cap and len(ids) > cap:
                    keep = np.sort(rng.choice(len(ids), cap, replace=False))
                    ids, pix = [ids[k] for k in keep], pix[keep]
                crops.append(building_crops(pre, post, id_map, ids))
                labels += [label] * len(ids)
                px.append(pix)
        return np.concatenate(crops), np.array(labels, np.int64), np.concatenate(px)


def loader(pairs_subset, caps=None):
    return DataLoader(ImageCrops(pairs_subset, caps), batch_size=None, num_workers=NUM_WORKERS)


rows = 5000 if SMOKE_TEST else int(1.3 * sum(KEEP[l] * c for l, c in FIT_COUNTS_D1A.items())) + 1000
free = shutil.disk_usage(CACHE_DIR).free
assert free > rows * 7 * CROP * CROP * 1.1, f"{free / 1e9:.0f} GB free in {CACHE_DIR}, the cache needs {rows * 7 * CROP * CROP / 1e9:.0f} GB"
t0 = time.time()
mm = np.memmap(CACHE_DIR / "fit.u8", np.uint8, "w+", shape=(rows, 7, CROP, CROP))
fit_labels, n = [], 0
for idx, (crops, lab, pix) in enumerate(tqdm(loader(fit_pairs, MAX_PER_IMAGE), desc="Training sample")):
    crops, lab = np.asarray(crops), np.asarray(lab, np.int64)
    if not len(lab):
        continue
    keep = np.random.default_rng(SEED_DATA * 7 + idx).random(len(lab)) < np.array([KEEP[LABELS[l]] for l in lab])
    k = int(keep.sum())
    assert n + k <= rows, "the cache is too small"
    mm[n:n + k] = crops[keep]
    fit_labels.append(lab[keep])
    n += k
mm.flush()
del mm
FIT_MM = np.memmap(CACHE_DIR / "fit.u8", np.uint8, "r", shape=(n, 7, CROP, CROP))
FIT_LABELS = np.concatenate(fit_labels)
N_FIT = len(FIT_LABELS)
fit_counts = np.bincount(FIT_LABELS, minlength=len(LABELS))
CACHE_MIN = (time.time() - t0) / 60
print(f"✓ Training sample: {N_FIT:,} buildings ({', '.join(f'{l} {c:,}' for l, c in zip(LABELS, fit_counts))}) cached in "
      f"{CACHE_MIN:.1f} min ({N_FIT * 7 * CROP * CROP / 1e9:.1f} GB); keep probabilities {dict((l, round(p, 3)) for l, p in KEEP.items())}")
assert fit_counts.min() > 0, "a label has no training buildings"
"""

TRAIN = r"""# ── Cell 8: LoRA on the encoder, trained with the head; the epoch and biases picked on the held-out images (step 9's way) ──
import math

import torch.nn as nn
import torch.utils.checkpoint as checkpoint


class SiameseHead(nn.Module):
    # D1a's head: [f_before, f_after, f_after - f_before] -> one score per label

    def __init__(self, d):
        super().__init__()
        self.net = nn.Sequential(nn.LayerNorm(3 * d), nn.Linear(3 * d, 512), nn.ReLU(inplace=True), nn.Dropout(0.2),
                                 nn.Linear(512, len(LABELS)))

    def forward(self, fb, fa):
        return self.net(torch.cat([fb, fa, fa - fb], 1))


class LoRALinear(nn.Module):
    # A frozen linear layer plus a trainable low-rank update B @ A (B starts at zero, so the layer starts unchanged).

    def __init__(self, base, r, alpha):
        super().__init__()
        self.base = base
        self.A = nn.Parameter(torch.empty(r, base.in_features, device=base.weight.device, dtype=torch.float32))
        self.B = nn.Parameter(torch.zeros(base.out_features, r, device=base.weight.device, dtype=torch.float32))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))
        self.scale = alpha / r

    def forward(self, x):
        return self.base(x) + F.linear(F.linear(x, self.A), self.B) * self.scale


def to_class(labels):
    return np.where(labels < 3, labels + 1, 0)


def grade_ious(labels, px):                  # step 9's
    cls = to_class(labels)
    cm = np.zeros((4, 4))
    for k in range(4):
        cm[:, k] = px[cls == k].sum(0)
    tp = np.diag(cm)
    return tp / (cm.sum(0) + cm.sum(1) - tp + 1e-8)


def best_bias(logp, px, rounds=3):           # step 9's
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
def head_log_probs(head, fb, fa):
    head.eval()
    out = [torch.log_softmax(head(fb[i:i + 8192].to(DEVICE).float(), fa[i:i + 8192].to(DEVICE).float()), 1).cpu()
           for i in range(0, len(fb), 8192)]
    return torch.cat(out).numpy() if out else np.zeros((0, len(LABELS)), np.float32)


def feats_grad(t):
    # D1a's crop_features with gradients: uint8 crops (n, 7, S, S) -> before and after features (n, 2D) each
    n = len(t)
    x = (torch.cat([t[:, 0:3], t[:, 3:6]]).to(DEVICE).float() / 255 - MEAN) / STD
    grid = torch.tensor([[1, CROP // PATCH, CROP // PATCH]] * len(x), device=DEVICE)
    with torch.autocast("cuda", dtype=torch.float16):
        out = VIS(patchify(x).half(), grid_thw=grid)
    tok = (out if torch.is_tensor(out) else out.pooler_output).float().reshape(len(x), TOK * TOK, -1)
    w = F.adaptive_avg_pool2d(t[:, 6:7].to(DEVICE).float() / 255, TOK).reshape(n, TOK * TOK)
    w = torch.where(w.sum(1, keepdim=True) > 0, w, torch.ones_like(w))
    w = (w / w.sum(1, keepdim=True)).repeat(2, 1)
    f = torch.cat([(tok * w.unsqueeze(-1)).sum(1), tok.mean(1)], 1)
    return f[:n], f[n:]


def held_out_features():
    fb, fa, labels, px = [], [], [], []
    for crops, lab, pix in loader(hold_pairs):
        if len(lab):
            b, a = features_in_chunks(np.asarray(crops))
            fb.append(b)
            fa.append(a)
            labels.append(np.asarray(lab, np.int64))
            px.append(np.asarray(pix, np.int64))
    return torch.cat(fb), torch.cat(fa), np.concatenate(labels), np.concatenate(px)


# The adapters: every block's qkv, proj and MLP layers, but not the full-precision layer
_ref = np.random.default_rng(1).integers(0, 256, (4, 7, CROP, CROP), dtype=np.uint8)
REF_FB, _ = crop_features(_ref)
TARGETS = [n for n, m in VIS.named_modules() if isinstance(m, nn.Linear) and n not in FP32_LAYERS
           and re.search(r"blocks\.\d+\.(attn\.(qkv|proj)|mlp\.(gate_proj|up_proj|down_proj))$", n)]
assert len(TARGETS) == 5 * len(VIS.blocks) - 1, len(TARGETS)
for _n in TARGETS:
    _parent, _child = _n.rsplit(".", 1)
    _mod = VIS.get_submodule(_parent)
    setattr(_mod, _child, LoRALinear(getattr(_mod, _child), LORA_R, LORA_ALPHA))
LORA = {n: p for n, p in VIS.named_parameters() if n.endswith((".A", ".B"))}
assert all(p.requires_grad for p in LORA.values()) and not any(p.requires_grad for n, p in VIS.named_parameters() if n not in LORA)
for _blk in VIS.blocks:          # gradient checkpointing per block (memory), only while gradients are on
    def _ck(*a, __f=_blk.forward, **k):
        return checkpoint.checkpoint(__f, *a, use_reentrant=False, **k) if torch.is_grad_enabled() else __f(*a, **k)
    _blk.forward = _ck
_fb, _ = crop_features(_ref)
assert torch.allclose(_fb.float(), REF_FB.float(), atol=2e-2), "with B = 0 the adapters must leave the features unchanged"
print(f"✓ LoRA on {len(TARGETS)} layers: {sum(p.numel() for p in LORA.values()) / 1e6:.1f} M trainable parameters; features unchanged at the start")

SEED = SEEDS[0]
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)
head = SiameseHead(D_FEAT).to(DEVICE)
params = list(LORA.values()) + list(head.parameters())
opt = torch.optim.AdamW([{"params": list(LORA.values()), "lr": ENC_LR}, {"params": head.parameters(), "lr": HEAD_LR}],
                        weight_decay=WEIGHT_DECAY)
steps_per_epoch = max(N_FIT // BATCH, 1)
total_steps = EPOCHS * steps_per_epoch
warm = max(1, int(0.03 * total_steps))
sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: (s + 1) / warm if s < warm else
                                          0.5 * (1 + math.cos(math.pi * (s - warm) / max(1, total_steps - warm))))
scaler = torch.amp.GradScaler("cuda")
fit_y = torch.from_numpy(FIT_LABELS)
best, history, HOLD_LABELS, HOLD_PX, skipped, stopped = {"score": -1.0}, [], None, None, 0, False
t_train = time.time()
for epoch in range(EPOCHS):
    VIS.train()
    head.train()
    order = torch.randperm(N_FIT, generator=torch.Generator().manual_seed(SEED * 1000 + epoch))
    total, done, t_ep = 0.0, 0, time.time()
    for k in tqdm(range(steps_per_epoch), desc=f"Epoch {epoch + 1}"):
        b = order[k * BATCH:(k + 1) * BATCH].sort().values
        fb, fa = feats_grad(torch.from_numpy(np.ascontiguousarray(FIT_MM[b.numpy()])))
        loss = F.cross_entropy(head(fb, fa), fit_y[b].to(DEVICE))
        opt.zero_grad(set_to_none=True)
        if not torch.isfinite(loss):
            skipped += 1
            continue
        scaler.scale(loss).backward()
        scaler.unscale_(opt)
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        scaler.step(opt)
        scaler.update()
        sched.step()
        total += loss.item()
        done += 1
        if time.time() - t_train > TRAIN_HOURS * 3600:
            stopped = True
            break
    step_s = (time.time() - t_ep) / max(done, 1)
    full_steps = sum(int(min(1.0, 6000 / c) * c) for c in FIT_COUNTS_D1A.values()) // BATCH
    print(f"  {step_s:.2f} s per step of {BATCH}; the full run's epoch ({full_steps:,} steps) about {step_s * full_steps / 3600:.2f} h, "
          f"3 epochs {3 * step_s * full_steps / 3600:.2f} h (cap 4.5 h)")
    VIS.eval()
    hb, ha, lab, px = held_out_features()
    HOLD_LABELS, HOLD_PX = lab, px
    score, bias = best_bias(head_log_probs(head, hb, ha), px)
    history.append({"epoch": epoch + 1, "steps": done, "loss": round(total / max(done, 1), 4), "held_out_grade_iou": round(score, 4),
                    "bias": bias.round(2).tolist(), "minutes": round((time.time() - t_ep) / 60, 1), "stopped_by_cap": stopped})
    print(f"Seed {SEED} | epoch {epoch + 1} | {done} steps | loss {history[-1]['loss']:.4f} | held-out mean grade IoU {score:.4f}"
          f"{' (time cap)' if stopped else ''}")
    if score > best["score"]:
        best = {"score": score, "epoch": epoch + 1, "bias": bias, "lora": {n: p.detach().cpu().clone() for n, p in LORA.items()},
                "head": {n: v.detach().cpu().clone() for n, v in head.state_dict().items()}}
    if stopped:
        break
with torch.no_grad():
    for n, p in LORA.items():
        p.copy_(best["lora"][n].to(DEVICE))
head.load_state_dict(best["head"])
head.eval()
VIS.eval()
HEAD_MIN = (time.time() - t_train) / 60
hold_counts = np.bincount(HOLD_LABELS, minlength=len(LABELS))
torch.save({"lora": best["lora"], "head": best["head"], "targets": TARGETS, "r": LORA_R, "alpha": LORA_ALPHA},
           OUT_DIR / f"d1b_s{SEED}.pt")
if not SMOKE_TEST:   # the adapters and the head go to Hugging Face before any grading (protects the GPU hours)
    try:
        from huggingface_hub import HfApi
        HfApi(token=hf_token()).upload_file(path_or_fileobj=str(OUT_DIR / f"d1b_s{SEED}.pt"), path_in_repo=f"d1-vlm-grader/d1b_s{SEED}.pt",
                                            repo_id="AbrarAlam/disasterm3-qwen25vl3b-l2", commit_message=f"D1b: seed {SEED}")
        print(f"  pushed d1b_s{SEED}.pt to Hugging Face")
    except Exception as e:
        print(f"⚠ the upload failed ({e!r}); it stays in {OUT_DIR}")
heads, BIASES, histories = {SEED: head}, {SEED: best["bias"]}, {SEED: history}
CHOSEN = {SEED: {"epoch": best["epoch"], "held_out_grade_iou": round(best["score"], 4), "bias": dict(zip(LABELS, best["bias"].round(2).tolist()))}}
print(f"✓ Seed {SEED}: kept epoch {best['epoch']} (held-out mean grade IoU {best['score']:.4f}; D1a 0.572 to 0.576; step 9 0.626 to 0.631), "
      f"biases {CHOSEN[SEED]['bias']}; {skipped} non-finite steps skipped; {HEAD_MIN:.0f} min")
"""

OUT = r"""# ── Cell 10: The choice, the settings, the timings, and the output files ──
(OUT_DIR / "calibration.json").write_text(json.dumps({str(s): c for s, c in CHOSEN.items()}, indent=1), encoding="utf-8")
(OUT_DIR / "history.json").write_text(json.dumps({str(s): h for s, h in histories.items()}, indent=1), encoding="utf-8")
config = {"task": "Future work D1b: the VLM's encoder fine-tuned with LoRA as the building grader", "smoke_test": SMOKE_TEST,
          "encoder": f"{VLM_ID} vision encoder + LoRA rank {LORA_R} (alpha {LORA_ALPHA}) on {len(TARGETS)} layers; {FP32_LAYERS[0]} in fp32",
          "labels": LABELS, "crop": CROP, "margin": MARGIN, "epochs": EPOCHS, "batch": BATCH, "encoder_lr": ENC_LR, "head_lr": HEAD_LR,
          "weight_decay": WEIGHT_DECAY, "n_per_label": N_PER_LABEL, "keep": KEEP, "train_hours_cap": TRAIN_HOURS, "seed": SEED,
          "fit_images": len(fit_pairs), "held_out_images": len(hold_pairs), "val_images": len(val_pairs),
          "fit_sample": dict(zip(LABELS, map(int, fit_counts))), "held_out_buildings": dict(zip(LABELS, map(int, hold_counts))),
          "chosen": {str(s): c for s, c in CHOSEN.items()}, "nonfinite_steps_skipped": skipped,
          "minutes": {"cache": round(CACHE_MIN, 1), "training": round(HEAD_MIN, 1), "validation": round(VAL_MIN, 1), "test": round(TEST_MIN, 1)},
          "nonfinite_feature_rows": NONFINITE, "e9_reference": E9_REF, "val_outlines": int(len(VAL_INST)), "test_outlines": int(len(TEST_INST)),
          "val_images_skipped": val_missing, "test_pairs_skipped": test_missing, "versions": VERSIONS}
(OUT_DIR / "config.json").write_text(json.dumps(config, indent=1, default=str), encoding="utf-8")
h = history
(OUT_DIR / "README.md").write_text("\n".join([
    f"# Future work D1b, seed {SEED}: the VLM's encoder fine-tuned with LoRA as the building grader{' (SMOKE TEST)' if SMOKE_TEST else ''}", "",
    f"{VLM_ID}'s vision encoder with LoRA (rank {LORA_R}) on {len(TARGETS)} layers, trained with the head on {N_FIT:,} cached buildings "
    f"(about {N_PER_LABEL:,} per label). Cache {CACHE_MIN:.0f} min, training {HEAD_MIN:.0f} min, grading {VAL_MIN + TEST_MIN:.0f} min.", "",
    "| Epoch | Steps | Loss | Held-out mean grade IoU | Time cap |", "|---|---|---|---|---|",
    *[f"| {e['epoch']} | {e['steps']} | {e['loss']} | {e['held_out_grade_iou']} | {e['stopped_by_cap']} |" for e in h], "",
    f"Kept epoch {CHOSEN[SEED]['epoch']}, biases {CHOSEN[SEED]['bias']}. D1a reached 0.572 to 0.576 and step 9's ResNet-50s 0.626 to 0.631 "
    "on the same held-out measure.", "",
    f"Graded: {len(VAL_INST):,} validation outlines and {len(TEST_INST):,} test outlines; scored on the PC with `build_d1_compare.py`.", "",
    f"Files: `instances_val_d1b.csv`, `instances_test_d1b.csv`, `calibration.json`, `history.json`, `config.json`, `d1b_s{SEED}.pt` "
    "(also on Hugging Face under `d1-vlm-grader/`).",
]) + "\n", encoding="utf-8")
print(f"✓ Wrote {OUT_DIR}")
"""


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


for seed, owner in ACCOUNTS.items():
    fill = lambda t: t.replace("__SEED__", str(seed)).replace("__SMOKE__", "False" if FULL else "True")
    nb = {"cells": [cell("markdown", fill(MD)), cell("code", ENV), cell("code", fill(CONFIG)),
                    cell("markdown", "## 1. Data: the same pairs, split and held-out images as step 9\n"),
                    cell("code", MANIFEST), cell("code", SPLIT),
                    cell("markdown", "## 2. One crop per building (step 9's helpers, at 224 px)\n"), cell("code", CROPS),
                    cell("markdown", "## 3. The encoder, its adapters and the head\n"), cell("code", ENCODER), cell("code", CACHE),
                    cell("code", TRAIN),
                    cell("markdown", "## 4. Grading every outline of the validation and test images, for the PC\n"),
                    cell("code", GRADE), cell("code", OUT)],
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    folder = HERE / "d1b" / f"seed{seed}"
    folder.mkdir(parents=True, exist_ok=True)
    name = f"d1b-vlm-lora-grader-seed{seed}"
    (folder / f"{name}.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    meta = {"id": f"{owner}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python", "kernel_type": "notebook",
            "is_private": True, "enable_gpu": True, "enable_tpu": False, "enable_internet": True, "keywords": ["gpu"],
            "dataset_sources": ["redwannewaz/disasterm3-bench-mirror-v2", "abrarmohammedtanzim/disasterm3-mirror",
                                f"{owner}/l2-hf-write-token", f"{owner}/r16c-step9-test-outlines"],
            "kernel_sources": ["abrarmohammedtanzim/e3-sam3-building-finding", "abrarmohammedtanzim/r16c-step4-sam3-training-images"],
            "competition_sources": [], "model_sources": [], "machine_shape": "NvidiaTeslaT4"}
    (folder / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"wrote {folder / (name + '.ipynb')} (SMOKE_TEST = {not FULL}) for {owner}")
