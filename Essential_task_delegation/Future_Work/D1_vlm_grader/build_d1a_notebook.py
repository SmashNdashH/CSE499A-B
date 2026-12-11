"""Builds d1a-vlm-encoder-grader-probe.ipynb (future-work D1, first stage) from R16c step 9's grader notebook.

Step 9's notebook is read, never changed. Its data cells (the manifest and masks, the split, the crop helpers) are
copied verbatim; the ResNet-50 grader is replaced by the frozen vision encoder of Qwen2.5-VL-3B and a small head.
Run: python build_d1a_notebook.py   (writes the notebook beside this file; SMOKE_TEST is set by the --full flag)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP9 = HERE.parents[1] / "Champion_Task" / "r16c-step9-grader-sees-more.ipynb"
FULL = "--full" in sys.argv
VLM7B = "--vlm7b" in sys.argv          # D1c: the same notebook with Qwen2.5-VL-7B's encoder (written to d1c_7b/)
TAG = "d1c" if VLM7B else "d1a"

src = json.loads(STEP9.read_text(encoding="utf-8"))
cells = src["cells"]


def code_of(i, starts):
    s = "".join(cells[i]["source"])
    assert s.startswith(starts), f"step 9 cell {i} changed: {s[:80]!r}"
    return s


MANIFEST = code_of(4, "# ── Cell 3: Load manifest and build the 4-class masks")
SPLIT = code_of(5, "# ── Cell 4: Validation split")
CROPS = code_of(7, "# ── Cell 5: Crop helpers")

MD = r"""# Future work D1a · The VLM's eyes as the building grader, first stage: frozen features and a small head (GPU T4)

**What:** the hybrid map's find-then-grade path grades each SAM 3 building outline with three Siamese ResNet-50 graders (R16c step 9, "E9"). This notebook swaps the ResNet-50 for the **vision encoder of Qwen2.5-VL-3B**, the encoder inside our 3B (our 3B's training changed only its language part, so its encoder is this one). Stage D1a keeps the encoder **frozen**: each building's before and after crops go through it once, and a small head learns the grade from the features. Stage D1b (a later notebook) fine-tunes the encoder itself.

**Why:** grading, not finding, limits the map. A perfect grader on SAM 3's outlines would lift the hybrid map to 0.544 destroyed IoU on the test pairs (0.703 on the Turkey earthquake), against our 0.448 (0.376). Our earlier tries to make the language model grade in words failed (176 of 300 buildings against 212 for a 45 MB grader; facts given as text cost up to 9.9 points), so this test feeds the VLM's *features*, not its words, to the grader: deep fusion instead of shallow.

**What changes against step 9, and nothing else:**
1. **Encoder:** Qwen2.5-VL-3B's vision encoder (32 blocks), frozen, in half precision with its last block and merger in full precision (the overflow fix our 3B needs on T4 GPUs). Step 9: ResNet-50, trained.
2. **Crops:** the same window (the building's square box plus 96 px each side), resized to **224 px** (step 9: 160) so it divides into the encoder's 28 px tokens (8 x 8 tokens).
3. **Features per photo:** the mean of the encoder's tokens weighted by how much of each token the building covers, and the mean over the whole crop (the surroundings); 2 x 2,048 numbers. The before and after features go into the same head shape as step 9's: [before, after, after - before] -> 4 scores (intact, damaged, destroyed, none).
4. **Head training:** 30 epochs over the cached features (cheap), the same balanced sampler, and the same choice of epoch and label biases on the 580 held-out training images; seeds 42, 43, 44 (heads only; the features are shared).
5. **Outputs for the PC:** every SAM 3 outline of the 645 validation images and of the 2,007 clean test pairs, graded by each head, in step 9's file format (`instances_val_d1a.csv`, `instances_test_d1a.csv`, `calibration.json`). The maps are built and scored on the PC with a copy of `r16c-step9-compare.ipynb`.

**The rule, fixed before the run** (applied on the PC, step 9's way):
1. **Pick on validation** (the 605 clean pairs, the hybrid map): the candidates are **D1a** (the three heads averaged) and **E9 + D1a** (all six graders averaged). One is picked only if it beats E9's 0.3905 destroyed IoU by at least 0.005 with mIoU at most 0.01 below E9's 0.6008; within 0.002 of each other, the one with fewer graders.
2. **Then the test pairs, once:** the pick must beat E9's 0.4477 with the middle 95% of 10,000 paired redraws above 0 and mIoU at most 0.01 below 0.5657; the interval over the 28 events is reported beside it. This is one more labelled use of the test pairs.

**Expectation, fixed before the run:** each head's held-out mean grade IoU 0.55 to 0.62 (step 9's ResNet-50s: 0.626 to 0.631); D1a alone on validation 0.33 to 0.38, below E9, because a frozen encoder trained on web photos sees a small building through few 28 px tokens; E9 + D1a 0.385 to 0.400; about a 1 in 4 chance of passing. If D1a alone comes within 0.02 of E9, stage D1b (fine-tuning the encoder) is likely to pass and runs next either way. About 3 to 4 h on one T4.

**Inputs** (as step 9): `abrarmohammedtanzim/disasterm3-mirror`, `redwannewaz/disasterm3-bench-mirror-v2`, the private `r16c-step9-test-outlines` and `l2-hf-write-token` of the running account, and the outputs of `e3-sam3-building-finding` and `r16c-step4-sam3-training-images`. GPU T4, internet on (the encoder is downloaded from Hugging Face). `SMOKE_TEST = True` first (about 10 minutes).
"""

ENV = r"""# ── Cell 1: Environment: Kaggle's own torch and transformers, nothing installed ──
import importlib.metadata as _md
import sys

import torch

VERSIONS = {p: _md.version(p) for p in ("torch", "transformers")}
assert int(VERSIONS["transformers"].split(".")[0]) >= 5, "written for transformers 5 (Kaggle's 5.x)"
print(f"✓ {VERSIONS}, python {sys.version.split()[0]}; GPUs: "
      f"{[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]}")
"""

CONFIG = r"""# ── Cell 2: Configuration and inputs (step 9's, without its U-Net; the encoder and head settings added) ──
import glob
import json
import os
import random
import re
import time
import zipfile as _zipfile
from pathlib import Path

import cv2
import numpy as np
import torch

DATA_ROOT = Path("/kaggle/input/datasets/abrarmohammedtanzim/disasterm3-mirror/DisasterM3_Instruct")
MANIFEST_PATH = DATA_ROOT / "train_release.json"

NUM_CLASSES = 4                     # 0=Background, 1=Intact, 2=Damaged, 3=Destroyed
CLASS_NAMES = ["Background", "Intact", "Damaged", "Destroyed"]
GRADES = CLASS_NAMES[1:]
SMOKE_TEST = __SMOKE__              # True = 20 training images (4 held out), 8 validation images, 8 test pairs, 2 epochs, one seed

TRAIN_OUTLINES = "sam3"             # as step 9: the grader learns on SAM 3's outlines of the training images
LABELS = GRADES + ["None"]
OUT_DIR = Path("/kaggle/working/d1a")

CROP = 224                          # D1a (step 9: 160): 8 x 8 of the encoder's 28 px tokens
MARGIN = 96                         # as step 9: the building's surroundings in view
MIN_AREA = 20
MAX_PER_IMAGE = {"Intact": 12, "None": 4}
SEEDS = (42, 43, 44)
HOLD_OUT = 0.1
BIAS_GRID = np.round(np.arange(-4, 4.001, 0.25), 2)
NUM_WORKERS = 4

# D1a: the frozen encoder and the head
VLM_ID = "Qwen/Qwen2.5-VL-3B-Instruct"   # our 3B's encoder: its LoRA training touched only the language model
FEAT_BATCH = 48                     # buildings per encoder call (x 2 photos)
HEAD_EPOCHS, HEAD_BATCH, HEAD_LR, WEIGHT_DECAY = 30, 1024, 1e-4, 1e-4   # lr 1e-4 (smoke test 11 Dec: 1e-3 overshot on 12,288 inputs)
E9_REF = {"val_destroyed_iou": 0.3905, "val_miou": 0.6008, "test_destroyed_iou": 0.4477, "test_miou": 0.5657,
          "held_out_grade_iou": {"42": 0.6312, "43": 0.6258}}   # step 9's files (R16c-results/step9/)

if SMOKE_TEST:
    HEAD_EPOCHS, SEEDS = 2, SEEDS[:1]

for _f in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):
    os.environ["HF_TOKEN"] = Path(_f).read_text(encoding="utf-8").strip()


def hf_token():
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret("HF_TOKEN")
    except Exception:
        return os.environ.get("HF_TOKEN")


def find_dir(name, why):
    hits = sorted(glob.glob(f"/kaggle/input/**/{name}", recursive=True))
    if not hits:
        raise FileNotFoundError(f"No '{name}' folder under /kaggle/input: {why}")
    return Path(hits[0])


def found_file(name, why):
    hits = sorted(glob.glob(f"/kaggle/input/**/{name}", recursive=True))
    if not hits:
        raise FileNotFoundError(f"No {name} under /kaggle/input: {why}")
    return Path(hits[0])


SAM3_DIR = find_dir("pre_grid2", "add E3's output (e3-sam3-building-finding)")
SAM3_TRAIN_DIR = find_dir("pre_grid2_train", "add step 4's output (r16c-step4-sam3-training-images)")
TEST_PAIRS_CSV = found_file("test_pairs.csv", "attach the private dataset r16c-step9-test-outlines")
_zips = sorted(glob.glob("/kaggle/input/**/sam3_pre_grid2.zip", recursive=True))
if _zips:
    _ZF = _zipfile.ZipFile(_zips[0])
    TEST_MAPS = {n: n for n in _ZF.namelist() if n.endswith(".png")}
else:
    _ZF = None
    TEST_MAPS = {Path(p).name: p for p in glob.glob("/kaggle/input/**/r16c-step9-test-outlines/**/*.png", recursive=True)}
assert len(TEST_MAPS) >= 2000, f"{len(TEST_MAPS)} test outline maps: attach the private dataset r16c-step9-test-outlines"


def read_test_map(name):
    raw = _ZF.read(TEST_MAPS[name]) if _ZF else Path(TEST_MAPS[name]).read_bytes()
    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_UNCHANGED)


BENCH_INDEX = {}
for _p in glob.glob("/kaggle/input/**/test_images/**/*.png", recursive=True):
    BENCH_INDEX.setdefault(Path(_p).name, _p)
assert len(BENCH_INDEX) > 2000, f"{len(BENCH_INDEX)} test photos: attach redwannewaz/disasterm3-bench-mirror-v2"
assert hf_token(), "attach the private dataset l2-hf-write-token (the heads are pushed before any grading)"

OUT_DIR.mkdir(parents=True, exist_ok=True)
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
assert DEVICE.type == "cuda", "pick GPU T4"
print(f"✓ D1a{'  [SMOKE TEST]' if SMOKE_TEST else ''}: encoder {VLM_ID} (frozen); {CROP} px crops, {MARGIN} px margin; "
      f"head {HEAD_EPOCHS} epochs; seeds {SEEDS}")
print(f"  SAM 3 maps: validation {len(list(SAM3_DIR.glob('*.png')))}, training {len(list(SAM3_TRAIN_DIR.glob('*.png'))):,}; "
      f"test outline maps {len(TEST_MAPS):,}; test photos {len(BENCH_INDEX):,}")
"""

ENCODER = r"""# ── Cell 6: The frozen encoder: Qwen2.5-VL-3B's vision part, and the features of one building's crops ──
import gc

import torch.nn.functional as F
from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

_full = Qwen2_5_VLForConditionalGeneration.from_pretrained(VLM_ID, dtype=torch.float16, attn_implementation="sdpa",
                                                           token=hf_token())
VIS = (_full.model.visual if hasattr(_full, "model") and hasattr(_full.model, "visual") else _full.visual)
VIS = VIS.to(DEVICE).eval()
del _full
gc.collect()
for _p in VIS.parameters():
    _p.requires_grad_(False)
IMG_PROC = AutoProcessor.from_pretrained(VLM_ID, token=hf_token()).image_processor
PATCH, MERGE = VIS.patch_size, VIS.spatial_merge_size
TPS = IMG_PROC.temporal_patch_size
TOK = CROP // (PATCH * MERGE)                       # 8 merged tokens a side
MEAN = torch.tensor(IMG_PROC.image_mean, device=DEVICE).view(1, 3, 1, 1)
STD = torch.tensor(IMG_PROC.image_std, device=DEVICE).view(1, 3, 1, 1)
assert CROP % (PATCH * MERGE) == 0

# Our 3B's T4 fix: the last block's MLP output overflows half precision on some photos, so that layer runs in full
# precision (L2 step 2b); the merger's own norm brings the values back into range.
FP32_LAYERS = [n for n, _ in VIS.named_modules() if n.endswith(f"blocks.{len(VIS.blocks) - 1}.mlp.down_proj")]
assert len(FP32_LAYERS) == 1, FP32_LAYERS
_mods = dict(VIS.named_modules())
for _n in FP32_LAYERS:
    _m = _mods[_n]
    _m.float()

    def _forward(*args, __orig=_m.forward, **kwargs):
        with torch.autocast("cuda", enabled=False):
            args = tuple(a.float() if torch.is_tensor(a) and a.is_floating_point() else a for a in args)
            kwargs = {k: v.float() if torch.is_tensor(v) and v.is_floating_point() else v for k, v in kwargs.items()}
            return __orig(*args, **kwargs)
    _m.forward = _forward


def patchify(x):
    # (N, 3, S, S) normalised -> (N * S/14 * S/14, 3 * 2 * 14 * 14) in the order Qwen2.5-VL's image processor uses
    n, c, h, w = x.shape
    gh, gw = h // PATCH, w // PATCH
    x = x.unsqueeze(1).expand(n, TPS, c, h, w)                       # a photo is a 2-frame clip of itself
    x = x.reshape(n, 1, TPS, c, gh // MERGE, MERGE, PATCH, gw // MERGE, MERGE, PATCH)
    x = x.permute(0, 1, 4, 7, 5, 8, 3, 2, 6, 9)
    return x.reshape(n * gh * gw, c * TPS * PATCH * PATCH)


NONFINITE = {"batches": 0, "rows": 0}


@torch.no_grad()
def encode(rgb_u8):
    # uint8 (N, 3, S, S) -> merged tokens (N, TOK*TOK, D), float32
    x = (rgb_u8.to(DEVICE, non_blocking=True).float() / 255 - MEAN) / STD
    grid = torch.tensor([[1, CROP // PATCH, CROP // PATCH]] * len(x), device=DEVICE)
    with torch.autocast("cuda", dtype=torch.float16):
        out = VIS(patchify(x).half(), grid_thw=grid)
    tok = out if torch.is_tensor(out) else out.pooler_output
    tok = tok.float().reshape(len(x), TOK * TOK, -1)
    bad = ~torch.isfinite(tok).all(-1).all(-1)
    if bad.any():                                                    # counted and reported; zeroed so the run goes on
        NONFINITE["batches"] += 1
        NONFINITE["rows"] += int(bad.sum())
        tok[bad] = 0
    return tok


@torch.no_grad()
def crop_features(crops_u8):
    # uint8 crops (n, 7, S, S): before RGB, after RGB, building mask -> before and after features (n, 2D) each:
    # the building-weighted token mean and the whole-crop token mean.
    t = torch.from_numpy(np.ascontiguousarray(crops_u8))
    tok = encode(torch.cat([t[:, 0:3], t[:, 3:6]]))
    n = len(t)
    w = F.adaptive_avg_pool2d(t[:, 6:7].to(DEVICE).float() / 255, TOK).reshape(n, TOK * TOK)
    w = torch.where(w.sum(1, keepdim=True) > 0, w, torch.ones_like(w))     # a building under one token's share
    w = (w / w.sum(1, keepdim=True)).repeat(2, 1)
    inside = (tok * w.unsqueeze(-1)).sum(1)
    around = tok.mean(1)
    f = torch.cat([inside, around], 1)
    return f[:n].half().cpu(), f[n:].half().cpu()


def features_in_chunks(crops):
    fb, fa = [], []
    for i in range(0, len(crops), FEAT_BATCH):
        b, a = crop_features(crops[i:i + FEAT_BATCH])
        fb.append(b)
        fa.append(a)
    return (torch.cat(fb), torch.cat(fa)) if fb else (torch.zeros(0, 1), torch.zeros(0, 1))


# Self-checks: patchify matches the image processor; the merged tokens have the size the head expects; finite.
_rng = np.random.default_rng(0)
_imgs = [_rng.integers(0, 256, (CROP, CROP, 3), dtype=np.uint8) for _ in range(2)]
_ref = IMG_PROC(images=_imgs, return_tensors="pt")
assert _ref["image_grid_thw"].tolist() == [[1, CROP // PATCH, CROP // PATCH]] * 2, _ref["image_grid_thw"]
_mine = patchify((torch.from_numpy(np.stack(_imgs)).permute(0, 3, 1, 2).to(DEVICE).float() / 255 - MEAN) / STD)
assert torch.allclose(_mine.cpu(), _ref["pixel_values"].float(), atol=2e-2), "patchify differs from the processor"
_crops = np.zeros((3, 7, CROP, CROP), np.uint8)
_crops[:, :6] = _rng.integers(0, 256, (3, 6, CROP, CROP), dtype=np.uint8)
_crops[:, 6, 90:130, 90:130] = 255
_fb, _fa = crop_features(_crops)
D_FEAT = _fb.shape[1]
assert _fb.shape == (3, D_FEAT) and torch.isfinite(_fb.float()).all() and torch.isfinite(_fa.float()).all()
print(f"✓ Encoder {VLM_ID}: {sum(p.numel() for p in VIS.parameters()) / 1e6:.0f} M parameters, frozen; {TOK} x {TOK} tokens "
      f"per {CROP} px crop; {D_FEAT} features per photo; full-precision layer {FP32_LAYERS[0]}; self-checks passed")
"""

FEATS = r"""# ── Cell 7: Features of every training building (capped as step 9) and every held-out one ──
from torch.utils.data import DataLoader, Dataset
from tqdm.auto import tqdm

SEED_DATA = 42


class ImageCrops(Dataset):
    # All building crops of one image, their labels and true pixels; caps limit some labels per image (step 9's class).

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


def features_of(pairs_subset, name, caps=None):
    fb, fa, labels, px = [], [], [], []
    loader = DataLoader(ImageCrops(pairs_subset, caps), batch_size=None, num_workers=NUM_WORKERS)
    for crops, lab, pix in tqdm(loader, desc=f"Features ({name})"):
        if len(lab):
            b, a = features_in_chunks(np.asarray(crops))
            fb.append(b)
            fa.append(a)
            labels.append(np.asarray(lab, np.int64))
            px.append(np.asarray(pix, np.int64))
    return torch.cat(fb), torch.cat(fa), np.concatenate(labels), np.concatenate(px)


t0 = time.time()
FIT_B, FIT_A, fit_labels, _ = features_of(fit_pairs, "fit", MAX_PER_IMAGE)
HOLD_B, HOLD_A, hold_labels, hold_px = features_of(hold_pairs, "held out")
FEAT_MIN = (time.time() - t0) / 60
fit_counts = np.bincount(fit_labels, minlength=len(LABELS))
hold_counts = np.bincount(hold_labels, minlength=len(LABELS))
RATE = (len(fit_labels) + len(hold_labels)) / max(FEAT_MIN * 60, 1e-9)
print(f"✓ Features of {len(fit_labels):,} training and {len(hold_labels):,} held-out buildings in {FEAT_MIN:.1f} min "
      f"({RATE:.1f} buildings/s); non-finite rows {NONFINITE['rows']}")
print("  training (capped): " + ", ".join(f"{l} {c:,}" for l, c in zip(LABELS, fit_counts)))
print("  held out (all):    " + ", ".join(f"{l} {c:,}" for l, c in zip(LABELS, hold_counts)))
assert fit_counts.min() > 0, "a label has no training buildings"
if SMOKE_TEST:   # the full run's time, from this rate: training + held out + validation + test buildings
    print(f"  projected full run: about {(89117 + 23159 + 26834 + 137760) / RATE / 3600:.1f} h of feature time")
"""

HEADS = r"""# ── Cell 8: The heads, one per seed; the epoch and the label biases picked on the held-out images (step 9's way) ──
import torch.nn as nn
from torch.utils.data import WeightedRandomSampler


class SiameseHead(nn.Module):
    # [f_before, f_after, f_after - f_before] -> one score per label (step 9's head shape, on frozen features)

    def __init__(self, d):
        super().__init__()
        self.net = nn.Sequential(nn.LayerNorm(3 * d), nn.Linear(3 * d, 512), nn.ReLU(inplace=True), nn.Dropout(0.2),
                                 nn.Linear(512, len(LABELS)))

    def forward(self, fb, fa):
        return self.net(torch.cat([fb, fa, fa - fb], 1))


def to_class(labels):
    return np.where(labels < 3, labels + 1, 0)


def grade_ious(labels, px):
    cls = to_class(labels)
    cm = np.zeros((4, 4))
    for k in range(4):
        cm[:, k] = px[cls == k].sum(0)
    tp = np.diag(cm)
    return tp / (cm.sum(0) + cm.sum(1) - tp + 1e-8)


def best_bias(logp, px, rounds=3):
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


_lp = np.full((2, len(LABELS)), -9.0)
_lp[0, 0], _lp[1, 1], _lp[1, 2] = -0.1, -0.5, -1.0
_px = np.zeros((2, 4), np.int64)
_px[0, 1], _px[1, 3] = 100, 50
assert (_lp + best_bias(_lp, _px)[1]).argmax(1).tolist() == [0, 2]

fit_y = torch.from_numpy(fit_labels)
weights = torch.tensor(1.0 / fit_counts[fit_labels], dtype=torch.double)
heads, BIASES, CHOSEN, histories = {}, {}, {}, {}
t_train = time.time()
for seed in SEEDS:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    head = SiameseHead(D_FEAT).to(DEVICE)
    opt = torch.optim.AdamW(head.parameters(), lr=HEAD_LR, weight_decay=WEIGHT_DECAY)
    steps_per_epoch = max(len(fit_y) // HEAD_BATCH, 1)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=HEAD_EPOCHS * steps_per_epoch)
    best, history = {"score": -1.0}, []
    for epoch in range(HEAD_EPOCHS):
        head.train()
        idx = torch.multinomial(weights, steps_per_epoch * HEAD_BATCH, replacement=True,
                                generator=torch.Generator().manual_seed(seed * 1000 + epoch))
        total = 0.0
        for k in range(steps_per_epoch):
            b = idx[k * HEAD_BATCH:(k + 1) * HEAD_BATCH]
            logits = head(FIT_B[b].to(DEVICE).float(), FIT_A[b].to(DEVICE).float())
            loss = F.cross_entropy(logits, fit_y[b].to(DEVICE))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            sched.step()
            total += loss.item()
        logp = head_log_probs(head, HOLD_B, HOLD_A)
        score, bias = best_bias(logp, hold_px)
        history.append({"epoch": epoch + 1, "loss": total / steps_per_epoch, "held_out_grade_iou": round(score, 4),
                        "bias": bias.round(2).tolist()})
        print(f"Seed {seed} | ep {epoch + 1:>2}/{HEAD_EPOCHS} | loss {history[-1]['loss']:.4f} | held-out mean grade IoU {score:.4f}")
        if score > best["score"]:
            best = {"score": score, "epoch": epoch + 1, "bias": bias,
                    "state": {k: v.detach().cpu().clone() for k, v in head.state_dict().items()}}
    head.load_state_dict(best["state"])
    head.eval()
    torch.save(best["state"], OUT_DIR / f"d1a_head_seed{seed}.pt")
    if not SMOKE_TEST:   # the head goes to Hugging Face before any grading (protects the GPU hours)
        try:
            from huggingface_hub import HfApi
            HfApi(token=hf_token()).upload_file(path_or_fileobj=str(OUT_DIR / f"d1a_head_seed{seed}.pt"),
                path_in_repo=f"d1-vlm-grader/d1a_head_seed{seed}.pt", repo_id="AbrarAlam/disasterm3-qwen25vl3b-l2",
                commit_message=f"D1a: head seed {seed}")
            print(f"  pushed d1a_head_seed{seed}.pt to Hugging Face")
        except Exception as e:
            print(f"⚠ the head's upload failed ({e!r}); it stays in {OUT_DIR}")
    heads[seed], BIASES[seed], histories[seed] = head, best["bias"], history
    CHOSEN[seed] = {"epoch": best["epoch"], "held_out_grade_iou": round(best["score"], 4),
                    "bias": dict(zip(LABELS, best["bias"].round(2).tolist()))}
    print(f"✓ Seed {seed}: kept epoch {best['epoch']} (held-out mean grade IoU {best['score']:.4f}; step 9's ResNet-50s 0.626 to 0.631), "
          f"biases {CHOSEN[seed]['bias']}")
HEAD_MIN = (time.time() - t_train) / 60
print(f"✓ {len(SEEDS)} head(s) trained in {HEAD_MIN:.1f} min")
"""

GRADE = r"""# ── Cell 9: Every SAM 3 outline of the validation images, then of the 2,007 clean test pairs, graded by each head ──
import pandas as pd


def grade_outlines(name, pre, post, sam):
    present = np.unique(sam)
    present = present[present > 0]
    if not len(present):
        return None
    fb, fa = features_in_chunks(building_crops(pre, post, sam, present))
    frame = {"image": name, "id": present, "area_px": np.bincount(sam.ravel(), minlength=int(sam.max()) + 1)[present]}
    for seed, h in heads.items():
        lp = head_log_probs(h, fb, fa)
        for j, l in enumerate(LABELS):
            frame[f"logp_{l.lower()}_s{seed}"] = np.round(lp[:, j], 6)
    return pd.DataFrame(frame)


t_grade, rows, val_missing = time.time(), [], []
for pair in tqdm(val_pairs, desc="Validation outlines"):
    data = read_triplet(pair)
    stem = Path(pair["image_path"]).stem
    if data is None or not (SAM3_DIR / f"{stem}.png").exists():
        val_missing.append(Path(pair["image_path"]).name)
        continue
    post, pre, gt = data
    f = grade_outlines(Path(pair["image_path"]).name, pre, post, read_sam(SAM3_DIR / f"{stem}.png", gt.shape))
    if f is not None:
        rows.append(f)
VAL_INST = pd.concat(rows, ignore_index=True)
VAL_INST.to_csv(OUT_DIR / "instances_val_d1a.csv", index=False)
assert SMOKE_TEST or len(val_missing) <= 5, f"{len(val_missing)} validation images couldn't be graded: {val_missing[:5]}"
VAL_MIN = (time.time() - t_grade) / 60
print(f"✓ Validation: {len(VAL_INST):,} outlines on {VAL_INST['image'].nunique()} images in {VAL_MIN:.1f} min; "
      f"{len(val_missing)} skipped")

tp = pd.read_csv(TEST_PAIRS_CSV)
tp = tp[tp["clean"].astype(str) == "True"]
if SMOKE_TEST:
    tp = tp.head(8)
t_grade, rows, test_missing = time.time(), [], []
for r in tqdm(list(tp.itertuples()), desc="Test outlines"):
    if r.after_image not in BENCH_INDEX or r.before_image not in BENCH_INDEX or r.after_image not in TEST_MAPS:
        test_missing.append(r.after_image)
        continue
    post, pre = cv2.imread(BENCH_INDEX[r.after_image]), cv2.imread(BENCH_INDEX[r.before_image])
    if post is None or pre is None:
        test_missing.append(r.after_image)
        continue
    post, pre = cv2.cvtColor(post, cv2.COLOR_BGR2RGB), cv2.cvtColor(pre, cv2.COLOR_BGR2RGB)
    h, w = post.shape[:2]
    if pre.shape != post.shape:
        pre = cv2.resize(pre, (w, h), interpolation=cv2.INTER_LINEAR)
    sam = read_test_map(r.after_image)
    if sam.shape != (h, w):
        sam = cv2.resize(sam, (w, h), interpolation=cv2.INTER_NEAREST)
    f = grade_outlines(r.after_image, pre, post, sam.astype(np.int32))
    if f is not None:
        rows.append(f)
TEST_INST = pd.concat(rows, ignore_index=True)
TEST_INST.to_csv(OUT_DIR / "instances_test_d1a.csv", index=False)
assert SMOKE_TEST or len(test_missing) <= 0.01 * len(tp), f"{len(test_missing)} test pairs couldn't be graded"
TEST_MIN = (time.time() - t_grade) / 60
print(f"✓ Test: {len(TEST_INST):,} outlines on {TEST_INST['image'].nunique():,} pairs in {TEST_MIN:.1f} min; "
      f"{len(test_missing)} skipped; non-finite rows overall {NONFINITE['rows']}")
"""

OUT = r"""# ── Cell 10: The heads' choices, the settings, the timings, and the output files ──
(OUT_DIR / "calibration.json").write_text(json.dumps({str(s): c for s, c in CHOSEN.items()}, indent=1), encoding="utf-8")
(OUT_DIR / "history.json").write_text(json.dumps({str(s): h for s, h in histories.items()}, indent=1), encoding="utf-8")
config = {"task": "Future work D1a: the VLM's frozen encoder as the building grader", "smoke_test": SMOKE_TEST,
          "encoder": f"{VLM_ID} vision encoder, frozen (fp16, {FP32_LAYERS[0]} in fp32)", "labels": LABELS, "crop": CROP,
          "margin": MARGIN, "features_per_photo": int(D_FEAT), "head_epochs": HEAD_EPOCHS, "head_batch": HEAD_BATCH,
          "head_lr": HEAD_LR, "seeds": list(SEEDS), "max_per_image": MAX_PER_IMAGE, "min_area": MIN_AREA,
          "fit_images": len(fit_pairs), "held_out_images": len(hold_pairs), "val_images": len(val_pairs),
          "fit_buildings": dict(zip(LABELS, map(int, fit_counts))), "held_out_buildings": dict(zip(LABELS, map(int, hold_counts))),
          "chosen": {str(s): c for s, c in CHOSEN.items()}, "minutes": {"features": round(FEAT_MIN, 1), "heads": round(HEAD_MIN, 1),
          "validation": round(VAL_MIN, 1), "test": round(TEST_MIN, 1)}, "nonfinite": NONFINITE, "e9_reference": E9_REF,
          "val_outlines": int(len(VAL_INST)), "test_outlines": int(len(TEST_INST)),
          "val_images_skipped": val_missing, "test_pairs_skipped": test_missing, "versions": VERSIONS}
(OUT_DIR / "config.json").write_text(json.dumps(config, indent=1, default=str), encoding="utf-8")
rows = [f"| {s} | {c['epoch']} | {c['held_out_grade_iou']} | {c['bias']} |" for s, c in CHOSEN.items()]
(OUT_DIR / "README.md").write_text("\n".join([
    f"# Future work D1a: the VLM's frozen encoder as the building grader{' (SMOKE TEST)' if SMOKE_TEST else ''}", "",
    f"{VLM_ID}'s vision encoder, frozen, reads each building's before and after crop ({CROP} px, {MARGIN} px of surroundings); "
    f"a small head learns the grade from the building-weighted and whole-crop token means. Features {FEAT_MIN:.0f} min, "
    f"heads {HEAD_MIN:.0f} min, grading {VAL_MIN + TEST_MIN:.0f} min.", "",
    "| Seed | Kept epoch | Held-out mean grade IoU | Label biases |", "|---|---|---|---|", *rows, "",
    "Step 9's ResNet-50 graders reached 0.6312 (seed 42) and 0.6258 (seed 43) on the same held-out measure.", "",
    f"Graded: {len(VAL_INST):,} validation outlines and {len(TEST_INST):,} test outlines. The maps are scored on the PC "
    "(the rule is in the notebook's first cell). Non-finite feature rows: " + str(NONFINITE["rows"]) + ".", "",
    "Files: `instances_val_d1a.csv`, `instances_test_d1a.csv`, `calibration.json`, `history.json`, `config.json`, "
    "`d1a_head_seed*.pt` (also on Hugging Face under `d1-vlm-grader/`).",
]) + "\n", encoding="utf-8")
print(f"✓ Wrote {OUT_DIR}")
"""


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


nb = {
    "cells": [
        cell("markdown", MD),
        cell("code", ENV),
        cell("code", CONFIG.replace("__SMOKE__", "False" if FULL else "True")),
        cell("markdown", "## 1. Data: the same pairs, split and held-out images as step 9\n"),
        cell("code", MANIFEST),
        cell("code", SPLIT),
        cell("markdown", "## 2. One crop per building (step 9's helpers, at 224 px)\n"),
        cell("code", CROPS),
        cell("markdown", "## 3. The frozen encoder and the heads\n"),
        cell("code", ENCODER),
        cell("code", FEATS),
        cell("code", HEADS),
        cell("markdown", "## 4. Grading every outline of the validation and test images, for the PC\n"),
        cell("code", GRADE),
        cell("code", OUT),
    ],
    "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                 "language_info": {"name": "python"}},
    "nbformat": 4, "nbformat_minor": 5,
}
if VLM7B:   # D1c: the encoder of Qwen2.5-VL-7B (our 7B's; its training left the vision part frozen), own file names
    D1C_NOTE = ("> **This is D1c:** the notebook below is D1a with one change, the encoder of **Qwen2.5-VL-7B** (the encoder "
                "inside our 7B, whose fine-tuning left the vision part frozen) in place of the 3B's. Same crops, head, rule and "
                "inputs; outputs `instances_*_d1c.csv`. Expectation, fixed before the run: within 0.01 of D1a's held-out grade IoU "
                "(the two encoders share one design), so the 7B's language size doesn't help the grader.\n\n")
    for c in nb["cells"]:
        s = "".join(c["source"])
        if c["cell_type"] == "markdown" and s.startswith("# Future work D1a"):
            s = D1C_NOTE + s
        elif c["cell_type"] == "code":
            s = (s.replace('VLM_ID = "Qwen/Qwen2.5-VL-3B-Instruct"', 'VLM_ID = "Qwen/Qwen2.5-VL-7B-Instruct"')
                  .replace("d1a", "d1c").replace("D1a", "D1c"))
        c["source"] = s.splitlines(keepends=True)
    folder = HERE / "d1c_7b"
    folder.mkdir(exist_ok=True)
    out = folder / "d1c-vlm7b-encoder-grader-probe.ipynb"
else:
    out = HERE / "d1a-vlm-encoder-grader-probe.ipynb"
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"wrote {out} (SMOKE_TEST = {not FULL})")
