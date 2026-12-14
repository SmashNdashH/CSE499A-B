"""Builds d8b/d8b-footprint-after-grader.ipynb: D8 (b), footprint outlines + an after-only grader against the after-only
U-Net (R9 with TTA). From Champion_Task/r16c-step9-grader-sees-more.ipynb (left unchanged): its environment cell and
its data cell are copied verbatim; the split, crops, grader and scoring cells are rewritten for the after-photo only.
Rule and expectation: README, (b). Run: python build_d8b_notebook.py [--smoke]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = json.loads((ROOT / "Essential_task_delegation" / "Champion_Task" / "r16c-step9-grader-sees-more.ipynb").read_text(encoding="utf-8"))
code = [("".join(c["source"])) for c in SRC["cells"]]
ENV, DATA = code[1], code[4]
assert ENV.startswith("# ── Cell 1: Environment Setup") and DATA.startswith("# ── Cell 3: Load manifest")
SMOKE = "--smoke" in sys.argv
OWNER, SLUG = "abrarmohammedtanzim", "d8b-footprint-after-grader"

INTRO = """# D8 (b) · Footprints and an after-only grader, when no before-photo exists (GPU T4)

**Question:** with no before-photo, can open building footprints (Microsoft's, shifted onto each after-photo) plus a grader
that sees only the after-crop beat today's fallback, the after-only U-Net (R9 with TTA)?

**What it is:** step 9's grader (ResNet-50, 160 px crops with 96 px of surroundings, labels intact / damaged / destroyed /
none, per-label offsets chosen on held-out training tiles, three seeds averaged) with the before-crop removed. Its
outlines are the footprints of each tile, one outline per footprint, drawn and shifted on the PC
(`Future_Work/D8_open_footprints/d8b_instances.py`, ±10 px onto the after-photo's edges; no before-photo, no model, no
truth). Trained on the 4,566 xBD training tiles with coordinates (10% held out). Built 12 Dec 2026 at Abrar's go.

**The rule, fixed before the run (README, (b)):** on the 375 clean validation pairs with coordinates, the footprint map's
destroyed IoU beats R9 with TTA by more than 0.013, and its mIoU is at most 0.005 lower. Only if it passes, the 978 test
pairs once. **Self-check first:** R9 with TTA must reproduce its published clean-validation score (mIoU 0.5402, destroyed
IoU 0.2874 on the 605 pairs) within 0.002.

**Expectation:** likely fails on mIoU (footprints find buildings less well than R9: building IoU 0.49 against 0.59);
destroyed IoU about 0.25 to 0.32 against R9's 0.29.

**Inputs:** `abrarmohammedtanzim/disasterm3-mirror` (training and validation photos), `abrarmohammedtanzim/d8b-footprint-outlines`
(the outlines, E6's test list and test masks, E5's 40 leaked pairs), `abrarmohammedtanzim/disasterm3-r11-r9-checkpoints` (R9),
`redwannewaz/disasterm3-bench-mirror-v2` (test photos), `abrarmohammedtanzim/l2-hf-write-token`. GPU T4, internet on."""

CONFIG = f"""# ── Cell 2: Configuration and inputs ──────────────────────────────────────
import glob
import io
import json
import os
import random
import re
import time
import zipfile
from pathlib import Path

import numpy as np
import torch

DATA_ROOT = Path("/kaggle/input/datasets/abrarmohammedtanzim/disasterm3-mirror/DisasterM3_Instruct")
MANIFEST_PATH = DATA_ROOT / "train_release.json"
NUM_CLASSES = 4                     # 0=Background, 1=Intact, 2=Damaged, 3=Destroyed
CLASS_NAMES = ["Background", "Intact", "Damaged", "Destroyed"]
GRADES = CLASS_NAMES[1:]
LABELS = GRADES + ["None"]          # "None": an outline that is mostly background (a footprint with no building now)
SMOKE_TEST = {SMOKE}                  # True = 20 training tiles (4 held out), 8 validation pairs, 2 epochs, one seed
OUT_DIR = Path("/kaggle/working/d8b")
CACHE_DIR = Path("/kaggle/temp/d8b_crops")

CROP, MARGIN, MIN_AREA = 160, 96, 20                # step 9's
MAX_PER_IMAGE = {{"Intact": 12, "None": 4}}           # step 9's caps (training tiles only)
EPOCHS, BATCH, LR, WEIGHT_DECAY = 10, 128, 3e-4, 1e-4
SEEDS = (42, 43, 44)
HOLD_OUT = 0.1
BIAS_GRID = np.round(np.arange(-4, 4.001, 0.25), 2)
NUM_WORKERS = 4
RULE = {{"min_destroyed_gain": 0.013, "max_miou_drop": 0.005}}
R9_PUBLISHED = (0.5402, 0.2874)     # R9 alone with TTA on the 605 clean validation pairs (E7 step 2c): mIoU, destroyed IoU
if SMOKE_TEST:
    EPOCHS, BATCH, SEEDS = 2, 32, SEEDS[:1]

for _f in glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):
    os.environ["HF_TOKEN"] = Path(_f).read_text(encoding="utf-8").strip()

def hf_token():
    return os.environ.get("HF_TOKEN")

def found_file(name, why):
    hits = sorted(glob.glob(f"/kaggle/input/**/{{name}}", recursive=True))
    if not hits:
        raise FileNotFoundError(f"No {{name}} under /kaggle/input: {{why}}")
    return Path(hits[0])

def key(name):
    \"\"\"'hurricane-harvey_00000472_post_disaster.png' / 'hurricane_harvey_00000472.png' -> 'hurricane_harvey_00000472'.\"\"\"
    return re.sub(r"(_post_disaster)?\\.png$", "", Path(name).name).replace("-", "_")

class PngSet:
    \"\"\"PNGs uploaded as <name>.zip: Kaggle keeps the zip, or unpacks it into a folder <name>/ (as step 9 found).\"\"\"
    def __init__(self, name, keyed=True):
        zips = sorted(glob.glob(f"/kaggle/input/**/{{name}}.zip", recursive=True))
        if zips:
            self.zf = zipfile.ZipFile(zips[0])
            files = [n for n in self.zf.namelist() if n.endswith(".png")]
        else:
            self.zf = None
            files = sorted(glob.glob(f"/kaggle/input/**/{{name}}/**/*.png", recursive=True))
        assert files, f"No {{name}} (zip or folder) under /kaggle/input: attach abrarmohammedtanzim/d8b-footprint-outlines"
        self.names = {{(key(f) if keyed else Path(f).name): f for f in files}}
    def __contains__(self, k):
        return k in self.names
    def raw(self, k):
        return self.zf.read(self.names[k]) if self.zf else Path(self.names[k]).read_bytes()

class Outlines(PngSet):
    \"\"\"The PC's footprint outline maps (16-bit PNG, 0 = nothing, 1..N = one footprint each).\"\"\"
    def read(self, k, shape):
        m = cv2.imdecode(np.frombuffer(self.raw(k), np.uint8), cv2.IMREAD_UNCHANGED).astype(np.int32)
        return m if m.shape == shape else cv2.resize(m, (shape[1], shape[0]), interpolation=cv2.INTER_NEAREST)

import cv2
FP = {{s: Outlines(f"d8b_instances_{{s}}") for s in ("train", "val", "test")}}
TEST_PAIRS_CSV = found_file("test_pairs.csv", "attach abrarmohammedtanzim/d8b-footprint-outlines")
TEST_MASKS = PngSet("test_masks_4class", keyed=False)          # E7's 4-class test masks, by the pair's after-photo name
LEAKED = {{key(n) for n in __import__("pandas").read_csv(found_file("leaked_pairs_40.csv", "attach abrarmohammedtanzim/d8b-footprint-outlines")).iloc[:, 0]}}
R9_CKPT = found_file("R9/final_model.pth", "attach abrarmohammedtanzim/disasterm3-r11-r9-checkpoints")
BENCH_INDEX = {{}}
for _p in glob.glob("/kaggle/input/**/test_images/**/*.png", recursive=True):
    BENCH_INDEX.setdefault(Path(_p).name, _p)
assert len(BENCH_INDEX) > 2000, f"{{len(BENCH_INDEX)}} test photos: attach redwannewaz/disasterm3-bench-mirror-v2"
assert hf_token(), "attach the private dataset l2-hf-write-token (each grader is pushed as soon as it is trained)"
assert len(LEAKED) == 40, len(LEAKED)
OUT_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"✓ D8 (b){{'  [SMOKE TEST]' if SMOKE_TEST else ''}}: outlines train {{len(FP['train'].names):,}}, val {{len(FP['val'].names)}}, "
      f"test {{len(FP['test'].names)}}; R9 {{R9_CKPT}}; {{torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}}")"""

SPLIT = """# ── Cell 4: The D4 split (identical to every D4 run), then only the tiles with footprint outlines ──
from sklearn.model_selection import train_test_split

train_pairs, val_pairs = train_test_split(pairs, test_size=0.1, random_state=42)
fit_pairs, hold_pairs = train_test_split(train_pairs, test_size=HOLD_OUT, random_state=7)   # step 9's held-out images
clean_val = [p for p in val_pairs if key(p["image_path"]) not in LEAKED]
fit_pairs = [p for p in fit_pairs if key(p["image_path"]) in FP["train"]]
hold_pairs = [p for p in hold_pairs if key(p["image_path"]) in FP["train"]]
fp_val = [p for p in clean_val if key(p["image_path"]) in FP["val"]]
if SMOKE_TEST:
    fit_pairs, hold_pairs, fp_val, clean_val = fit_pairs[:20], hold_pairs[:4], fp_val[:8], clean_val[:8]
print(f"✓ Grader training tiles {len(fit_pairs):,}, held out {len(hold_pairs):,}; clean validation pairs {len(clean_val)} "
      f"(R9's self-check), of them with outlines {len(fp_val)}. Expected about 4,100 + 450 tiles, 605 and 375.")
assert SMOKE_TEST or (len(clean_val) == 605 and len(fp_val) == 375), (len(clean_val), len(fp_val))"""

CROPS = """# ── Cell 5: After-only crops of each outline, and the outlines of a tile (step 9's helpers, the before-crop removed) ──
from scipy import ndimage
from torch.utils.data import DataLoader, Dataset
from tqdm.auto import tqdm

def read_post_gt(pair):
    post = cv2.imread(pair["image_path"])
    gt = cv2.imread(pair["mask_path"], cv2.IMREAD_GRAYSCALE)
    if post is None or gt is None:
        return None
    post = cv2.cvtColor(post, cv2.COLOR_BGR2RGB)
    if gt.shape != post.shape[:2]:
        gt = cv2.resize(gt, (post.shape[1], post.shape[0]), interpolation=cv2.INTER_NEAREST)
    return post, gt

def square_box(sl, h, w):                     # step 9's
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    side = min(max(y1 - y0, x1 - x0) + 2 * MARGIN, h, w)
    cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
    top = int(round(min(max(cy - side / 2, 0), h - side)))
    left = int(round(min(max(cx - side / 2, 0), w - side)))
    return top, left, side

def building_crops(post, labels, ids):
    \"\"\"uint8 (len(ids), 4, CROP, CROP): after RGB, and 255 where the pixel belongs to that outline.\"\"\"
    h, w = labels.shape
    slices = ndimage.find_objects(labels)
    out = np.empty((len(ids), 4, CROP, CROP), np.uint8)
    for n, lid in enumerate(ids):
        top, left, side = square_box(slices[lid - 1], h, w)
        win = (slice(top, top + side), slice(left, left + side))
        out[n, 0:3] = cv2.resize(post[win], (CROP, CROP), interpolation=cv2.INTER_LINEAR).transpose(2, 0, 1)
        out[n, 3] = cv2.resize((labels[win] == lid).astype(np.uint8) * 255, (CROP, CROP), interpolation=cv2.INTER_NEAREST)
    return out

def label_of(cls):
    return cls - 1 if cls else LABELS.index("None")

def pieces(gt, inst):
    \"\"\"Step 9's rule for SAM 3's outlines, for the footprints: outlines of at least MIN_AREA px, each labelled by the
    true class most of its pixels have (mostly background -> "None").\"\"\"
    out, size = [], int(inst.max()) + 1
    px_all = np.bincount(inst.ravel().astype(np.int64) * 4 + gt.ravel(), minlength=size * 4).reshape(size, 4)
    main, big = px_all.argmax(1), px_all.sum(1) >= MIN_AREA
    for cls in (1, 2, 3, 0):
        ids = [int(i) for i in np.flatnonzero(big & (main == cls)) if i > 0]
        if ids:
            out.append((label_of(cls), inst, ids, px_all[ids]))
    return out

_gt = np.zeros((200, 300), np.uint8)
_gt[0:10, 0:20], _gt[100:150, 200:260] = 3, 1
_in = np.zeros((200, 300), np.int32)
_in[0:10, 0:20], _in[100:150, 200:260], _in[160:180, 0:30] = 1, 2, 3
assert [(LABELS[l], i) for l, _, i, _ in pieces(_gt, _in)] == [("Intact", [2]), ("Destroyed", [1]), ("None", [3])]
_c = building_crops(np.zeros((200, 300, 3), np.uint8), _in, [1, 2])
assert _c.shape == (2, 4, CROP, CROP) and _c[1, 3].max() == 255
assert square_box(ndimage.find_objects(_in)[0], 200, 300) == (0, 0, min(20 + 2 * MARGIN, 200))

class ImageCrops(Dataset):
    def __init__(self, pairs_subset, caps=None):
        self.pairs, self.caps = pairs_subset, caps or {}
    def __len__(self):
        return len(self.pairs)
    def __getitem__(self, idx):
        crops, labels, px = [np.zeros((0, 4, CROP, CROP), np.uint8)], [], [np.zeros((0, 4), np.int64)]
        pair, data = self.pairs[idx], read_post_gt(self.pairs[idx])
        if data is not None:
            post, gt = data
            inst = FP["train"].read(key(pair["image_path"]), gt.shape)
            rng = np.random.default_rng(42 + idx)
            for label, id_map, ids, pix in pieces(gt, inst):
                cap = self.caps.get(LABELS[label])
                if cap and len(ids) > cap:
                    keep = np.sort(rng.choice(len(ids), cap, replace=False))
                    ids, pix = [ids[k] for k in keep], pix[keep]
                crops.append(building_crops(post, id_map, ids))
                labels += [label] * len(ids)
                px.append(pix)
        return np.concatenate(crops), np.array(labels, np.int64), np.concatenate(px)

def build_cache(pairs_subset, name, caps=None):
    path, labels, px = CACHE_DIR / f"{name}.u8", [], []
    with open(path, "wb") as f:
        for crops, lab, pix in tqdm(DataLoader(ImageCrops(pairs_subset, caps), batch_size=None, num_workers=NUM_WORKERS), desc=name):
            f.write(np.asarray(crops, np.uint8).tobytes())
            labels.append(np.asarray(lab, np.int64))
            px.append(np.asarray(pix, np.int64))
    labels, px = np.concatenate(labels), np.concatenate(px)
    assert path.stat().st_size == len(labels) * 4 * CROP * CROP
    return path, labels, px

t0 = time.time()
FIT_CACHE, fit_labels, _ = build_cache(fit_pairs, "fit", MAX_PER_IMAGE)
HOLD_CACHE, hold_labels, hold_px = build_cache(hold_pairs, "hold")
fit_counts = np.bincount(fit_labels, minlength=len(LABELS))
hold_counts = np.bincount(hold_labels, minlength=len(LABELS))
print(f"✓ {len(fit_labels):,} training outlines and {len(hold_labels):,} held-out ones in {(time.time() - t0) / 60:.1f} min")
print("  training (capped): " + ", ".join(f"{l} {c:,}" for l, c in zip(LABELS, fit_counts)))
print("  held out (all):    " + ", ".join(f"{l} {c:,}" for l, c in zip(LABELS, hold_counts)))
assert fit_counts.min() > 0, "a label has no training outlines\""""

TRAIN = """# ── Cell 6: The after-only grader, one per seed; the epoch and the label biases picked on held-out tiles (step 9's loop) ──
import torch.nn as nn
import torch.nn.functional as F
import torchvision
from torch.utils.data import WeightedRandomSampler

class CropSet(Dataset):
    def __init__(self, path, labels, augment):
        self.path, self.labels, self.augment, self.data = path, labels, augment, None
    def __len__(self):
        return len(self.labels)
    def __getitem__(self, i):
        if self.data is None:
            self.data = np.memmap(self.path, np.uint8, "r", shape=(len(self.labels), 4, CROP, CROP))
        x = np.array(self.data[i])
        if self.augment:
            x = np.rot90(x, random.randrange(4), axes=(1, 2))
            if random.random() < 0.5:
                x = x[:, :, ::-1]
        return torch.from_numpy(np.ascontiguousarray(x)), int(self.labels[i])

class AfterGrader(nn.Module):
    \"\"\"Step 9's ResNet-50 (ImageNet) on the after crop (RGB + outline mask); its features -> one score per label.\"\"\"
    def __init__(self):
        super().__init__()
        net = torchvision.models.resnet50(weights=torchvision.models.ResNet50_Weights.IMAGENET1K_V2)
        rgb = net.conv1.weight.data
        net.conv1 = nn.Conv2d(4, 64, kernel_size=7, stride=2, padding=3, bias=False)
        net.conv1.weight.data = torch.cat([rgb, rgb.mean(1, keepdim=True)], 1)
        net.fc = nn.Identity()
        self.encoder = net
        self.head = nn.Sequential(nn.Linear(2048, 256), nn.ReLU(inplace=True), nn.Dropout(0.2), nn.Linear(256, len(LABELS)))
    def forward(self, after):
        return self.head(self.encoder(after))

MEAN = torch.tensor([0.485, 0.456, 0.406], device=DEVICE).view(1, 3, 1, 1) * 255
STD = torch.tensor([0.229, 0.224, 0.225], device=DEVICE).view(1, 3, 1, 1) * 255

def to_inputs(x):
    x = x.to(DEVICE, non_blocking=True).float()
    return torch.cat([(x[:, 0:3] - MEAN) / STD, x[:, 3:4] / 127.5 - 1], 1)

@torch.no_grad()
def log_probs(model, crops):
    model.eval()
    out = []
    for i in range(0, len(crops), 512):
        with torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
            out.append(torch.log_softmax(model(to_inputs(torch.from_numpy(np.ascontiguousarray(crops[i:i + 512])))).float(), 1).cpu())
    return torch.cat(out).numpy() if out else np.zeros((0, len(LABELS)), np.float32)

def to_class(labels):
    return np.where(labels < 3, labels + 1, 0)

def grade_ious(labels, px):                   # step 9's
    cls = to_class(labels)
    cm = np.zeros((4, 4))
    for k in range(4):
        cm[:, k] = px[cls == k].sum(0)
    tp = np.diag(cm)
    return tp / (cm.sum(0) + cm.sum(1) - tp + 1e-8)

def best_bias(logp, px, rounds=3):            # step 9's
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

fit_set = CropSet(FIT_CACHE, fit_labels, augment=True)
hold_mm = np.memmap(HOLD_CACHE, np.uint8, "r", shape=(len(hold_labels), 4, CROP, CROP))
weights = torch.tensor(1.0 / fit_counts[fit_labels], dtype=torch.double)
graders, BIASES, CHOSEN, histories = {}, {}, {}, {}
t_train = time.time()
for seed in SEEDS:
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    sampler = WeightedRandomSampler(weights, num_samples=len(fit_set), replacement=True, generator=torch.Generator().manual_seed(seed))
    loader = DataLoader(fit_set, batch_size=BATCH, sampler=sampler, num_workers=NUM_WORKERS, pin_memory=True, drop_last=True,
                        persistent_workers=True)
    grader = AfterGrader().to(DEVICE)
    optimizer = torch.optim.AdamW(grader.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS * len(loader))
    scaler = torch.amp.GradScaler("cuda", enabled=DEVICE.type == "cuda")
    best, history, t0 = {"score": -1.0}, [], time.time()
    for epoch in range(EPOCHS):
        grader.train()
        total, seen = 0.0, 0
        for x, y in tqdm(loader, desc=f"Seed {seed}, epoch {epoch + 1}/{EPOCHS}", leave=False):
            y = y.to(DEVICE)
            with torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
                logits = grader(to_inputs(x))
            loss = F.cross_entropy(logits.float(), y)
            optimizer.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.step(optimizer); scaler.update(); scheduler.step()
            total += loss.item() * len(y); seen += len(y)
        logp = log_probs(grader, hold_mm)
        score, bias = best_bias(logp, hold_px)
        history.append({"epoch": epoch + 1, "loss": total / max(seen, 1), "held_out_grade_iou": round(score, 4), "bias": bias.round(2).tolist()})
        print(f"Seed {seed} | ep {epoch + 1:>2}/{EPOCHS} | loss {history[-1]['loss']:.4f} | held-out mean grade IoU {score:.4f} | "
              f"{(time.time() - t0) / 60:.1f} min")
        if score > best["score"]:
            best = {"score": score, "epoch": epoch + 1, "bias": bias, "state": {k: v.detach().cpu().clone() for k, v in grader.state_dict().items()}}
    del loader
    grader.load_state_dict(best["state"]); grader.eval()
    torch.save(best["state"], OUT_DIR / f"grader_seed{seed}.pth")
    if not SMOKE_TEST:   # the trained grader goes to Hugging Face before any scoring (protects the GPU hours)
        try:
            from huggingface_hub import HfApi
            HfApi(token=hf_token()).upload_file(path_or_fileobj=str(OUT_DIR / f"grader_seed{seed}.pth"),
                path_in_repo=f"d8b/grader_seed{seed}.pth", repo_id="AbrarAlam/disasterm3-qwen25vl3b-l2", commit_message=f"D8 (b): grader seed {seed}")
            print(f"  pushed grader_seed{seed}.pth to Hugging Face")
        except Exception as e:
            print(f"⚠ the grader's upload failed ({e!r}); it stays in {OUT_DIR}")
    graders[seed], BIASES[seed], histories[seed] = grader, best["bias"], history
    CHOSEN[seed] = {"epoch": best["epoch"], "held_out_grade_iou": round(best["score"], 4), "bias": dict(zip(LABELS, best["bias"].round(2).tolist()))}
    print(f"✓ Seed {seed}: kept epoch {best['epoch']} (held-out mean grade IoU {best['score']:.4f}), biases {CHOSEN[seed]['bias']}")
GRADER_MIN = (time.time() - t_train) / 60"""

SCORE = """# ── Cell 7: R9 with TTA (self-check on the 605 clean pairs), then the two maps on the 375 pairs with outlines ──
import pandas as pd
import segmentation_models_pytorch as smp

def load_r9(path):
    \"\"\"D4 checkpoint: U-Net + ResNet-50, 3 input channels (the after-photo), 4 classes (E5's load_unet, in_channels=3).\"\"\"
    state = torch.load(path, map_location=DEVICE, weights_only=False)
    if isinstance(state, dict) and "model_state_dict" in state:
        state = state["model_state_dict"]
    model = smp.Unet(encoder_name="resnet50", encoder_weights=None, in_channels=3, classes=NUM_CLASSES)
    model.load_state_dict(state)
    return model.to(DEVICE).eval()

IMNET_MEAN = np.array([0.485, 0.456, 0.406], np.float32) * 255
IMNET_STD = np.array([0.229, 0.224, 0.225], np.float32) * 255
TTA_VIEWS = [(k, flip) for flip in (False, True) for k in range(4)]

@torch.no_grad()
def r9_tta(model, post):
    \"\"\"E7 step 2's TTA (8 views, softmax averaged), on the after-photo only.\"\"\"
    x = torch.from_numpy(((post.astype(np.float32) - IMNET_MEAN) / IMNET_STD).transpose(2, 0, 1).copy()).unsqueeze(0).to(DEVICE)
    h, w = x.shape[-2:]
    ph, pw = (32 - h % 32) % 32, (32 - w % 32) % 32
    prob = 0
    with torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
        for k, flip in TTA_VIEWS:
            v = torch.rot90(x, k, dims=(2, 3))
            v = torch.flip(v, dims=(3,)) if flip else v
            vh, vw = v.shape[-2:]
            p_h, p_w = (32 - vh % 32) % 32, (32 - vw % 32) % 32
            y = model(F.pad(v, (0, p_w, 0, p_h), mode="reflect") if (p_h or p_w) else v)[..., :vh, :vw].float()
            y = torch.flip(y, dims=(3,)) if flip else y
            prob = prob + torch.softmax(torch.rot90(y, -k, dims=(2, 3)), 1)
    return prob.argmax(1)[0].cpu().numpy().astype(np.uint8)

def cm_add(cm, pred, gt):
    cm += np.bincount(gt.ravel().astype(np.int64) * 4 + pred.ravel(), minlength=16).reshape(4, 4)

def ious(cm):
    tp = np.diag(cm)
    iou = tp / np.maximum(cm.sum(0) + cm.sum(1) - tp, 1)
    b = cm[1:, 1:].sum()
    building = b / max(cm[1:, :].sum() + cm[:, 1:].sum() - b, 1)
    return {"miou": float(iou.mean()), "intact": float(iou[1]), "damaged": float(iou[2]), "destroyed": float(iou[3]), "building": float(building)}

def footprint_map(post, inst):
    \"\"\"Each outline graded by the three graders (calibrated probabilities averaged, as the hybrid map does), painted.\"\"\"
    present = np.unique(inst)
    present = present[present > 0]
    cls_of = np.zeros(int(inst.max()) + 1, np.uint8)
    if len(present):
        crops = building_crops(post, inst, present)
        prob = 0
        for s, g in graders.items():
            z = log_probs(g, crops) + BIASES[s]
            z = np.exp(z - z.max(1, keepdims=True))
            prob = prob + z / z.sum(1, keepdims=True) / len(graders)
        cls_of[present] = to_class(prob.argmax(1))
    return cls_of[inst]

r9 = load_r9(R9_CKPT)
cm_r9_all, cm_r9, cm_fp, cm_find, per_pair = np.zeros((4, 4)), np.zeros((4, 4)), np.zeros((4, 4)), np.zeros((4, 4)), []
fp_keys = {key(p["image_path"]) for p in fp_val}
t0 = time.time()
for pair in tqdm(clean_val, desc="Validation"):
    post, gt = read_post_gt(pair)
    pred_r9 = r9_tta(r9, post)
    cm_add(cm_r9_all, pred_r9, gt)
    k = key(pair["image_path"])
    if k in fp_keys:
        inst = FP["val"].read(k, gt.shape)
        pred_fp = footprint_map(post, inst)
        cm_add(cm_r9, pred_r9, gt); cm_add(cm_fp, pred_fp, gt); cm_add(cm_find, (inst > 0).astype(np.uint8), (gt > 0).astype(np.uint8))
        per_pair.append({"pair": k, "event": re.sub(r"_\\d{8}$", "", k),
                         "fp_destroyed_tp": int(((pred_fp == 3) & (gt == 3)).sum()), "fp_destroyed_union": int(((pred_fp == 3) | (gt == 3)).sum()),
                         "r9_destroyed_tp": int(((pred_r9 == 3) & (gt == 3)).sum()), "r9_destroyed_union": int(((pred_r9 == 3) | (gt == 3)).sum())})
R9_ALL, R9_FP, FPMAP = ious(cm_r9_all), ious(cm_r9), ious(cm_fp)
FIND = cm_find[1, 1] / max(cm_find[1, :].sum() + cm_find[:, 1].sum() - cm_find[1, 1], 1)
print(f"R9 with TTA, {len(clean_val)} clean pairs: mIoU {R9_ALL['miou']:.4f}, destroyed {R9_ALL['destroyed']:.4f} "
      f"(published {R9_PUBLISHED}); {(time.time() - t0) / 60:.1f} min")
SELF_CHECK = SMOKE_TEST or (abs(R9_ALL["miou"] - R9_PUBLISHED[0]) <= 0.002 and abs(R9_ALL["destroyed"] - R9_PUBLISHED[1]) <= 0.002)
assert SELF_CHECK, "R9 does not reproduce its published score: the after-only U-Net is not loaded or fed as in E7 step 2c"
GAIN, DROP = FPMAP["destroyed"] - R9_FP["destroyed"], R9_FP["miou"] - FPMAP["miou"]
PASSES = GAIN > RULE["min_destroyed_gain"] and DROP <= RULE["max_miou_drop"]
print(f"On the {len(per_pair)} pairs with outlines: footprint map mIoU {FPMAP['miou']:.4f}, destroyed {FPMAP['destroyed']:.4f}, "
      f"building {FPMAP['building']:.4f}; R9 mIoU {R9_FP['miou']:.4f}, destroyed {R9_FP['destroyed']:.4f}, building {R9_FP['building']:.4f}; "
      f"footprints' finding alone, building IoU {FIND:.4f}")
print(f"{'PASSES' if PASSES else 'FAILS'}: destroyed {GAIN:+.4f} (needs > +{RULE['min_destroyed_gain']}), mIoU {-DROP:+.4f} (at most -{RULE['max_miou_drop']})")
pd.DataFrame(per_pair).to_csv(OUT_DIR / "val_per_pair.csv", index=False)"""

TEST = """# ── Cell 8: The 978 test pairs, once, only if validation passed ──
TEST = None
if PASSES and not SMOKE_TEST:
    tp = pd.read_csv(TEST_PAIRS_CSV)
    tp = tp[(tp["clean"].astype(str) == "True") & tp["after_image"].map(lambda n: key(n) in FP["test"])]
    cm_t_fp, cm_t_r9, rows = np.zeros((4, 4)), np.zeros((4, 4)), []
    for r in tqdm(list(tp.itertuples()), desc="Test"):
        post = cv2.imread(BENCH_INDEX[r.after_image])
        gt = cv2.imdecode(np.frombuffer(TEST_MASKS.raw(r.after_image), np.uint8), cv2.IMREAD_GRAYSCALE) if r.after_image in TEST_MASKS else None
        if post is None or gt is None:
            continue
        post = cv2.cvtColor(post, cv2.COLOR_BGR2RGB)
        gt = gt if gt.shape == post.shape[:2] else cv2.resize(gt, (post.shape[1], post.shape[0]), interpolation=cv2.INTER_NEAREST)
        pf, pr = footprint_map(post, FP["test"].read(key(r.after_image), gt.shape)), r9_tta(r9, post)
        cm_add(cm_t_fp, pf, gt); cm_add(cm_t_r9, pr, gt)
        rows.append({"pair": key(r.after_image), "fp_tp": int(((pf == 3) & (gt == 3)).sum()), "fp_union": int(((pf == 3) | (gt == 3)).sum()),
                     "r9_tp": int(((pr == 3) & (gt == 3)).sum()), "r9_union": int(((pr == 3) | (gt == 3)).sum())})
    T = pd.DataFrame(rows)
    rng = np.random.default_rng(0)
    diffs = []
    for _ in range(10000):              # paired resampling of the test pairs, as E7
        s = T.iloc[rng.integers(0, len(T), len(T))]
        diffs.append(s.fp_tp.sum() / s.fp_union.sum() - s.r9_tp.sum() / s.r9_union.sum())
    TEST = {"pairs": len(T), "footprint_map": ious(cm_t_fp), "r9_tta": ious(cm_t_r9),
            "destroyed_gain_ci95": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]}
    T.to_csv(OUT_DIR / "test_per_pair.csv", index=False)
    print(json.dumps(TEST, indent=1))
else:
    print("Validation did not pass (or smoke test): the test pairs are not used.")"""

OUTPUT = """# ── Cell 9: The output files ──
summary = {"task": "D8 (b): footprints + after-only grader vs R9 with TTA", "smoke_test": SMOKE_TEST, "rule": RULE,
           "r9_self_check": {"pairs": len(clean_val), **R9_ALL, "published": R9_PUBLISHED, "passed": bool(SELF_CHECK)},
           "validation": {"pairs": len(per_pair), "footprint_map": FPMAP, "r9_tta": R9_FP, "footprint_finding_building_iou": float(FIND),
                          "destroyed_gain": float(GAIN), "miou_drop": float(DROP), "passes": bool(PASSES)},
           "test": TEST, "graders": {str(s): c for s, c in CHOSEN.items()}, "grader_minutes": round(GRADER_MIN, 1),
           "fit_tiles": len(fit_pairs), "held_out_tiles": len(hold_pairs),
           "fit_outlines": dict(zip(LABELS, map(int, fit_counts))), "held_out_outlines": dict(zip(LABELS, map(int, hold_counts)))}
(OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
(OUT_DIR / "history.json").write_text(json.dumps({str(s): h for s, h in histories.items()}, indent=1), encoding="utf-8")
v = summary["validation"]
(OUT_DIR / "README.md").write_text("\\n".join([
    f"# D8 (b): footprints + an after-only grader{' (SMOKE TEST)' if SMOKE_TEST else ''}", "",
    f"R9 self-check on {len(clean_val)} clean validation pairs: mIoU {R9_ALL['miou']:.4f}, destroyed {R9_ALL['destroyed']:.4f} (published {R9_PUBLISHED}).", "",
    "| Map, 375 clean validation pairs | mIoU | Destroyed IoU | Building IoU |", "|---|---|---|---|",
    f"| Footprints + after-only grader | {FPMAP['miou']:.4f} | {FPMAP['destroyed']:.4f} | {FPMAP['building']:.4f} |",
    f"| R9 with TTA | {R9_FP['miou']:.4f} | {R9_FP['destroyed']:.4f} | {R9_FP['building']:.4f} |", "",
    f"**{'Passes' if PASSES else 'Fails'}:** destroyed {GAIN:+.4f} (rule > +0.013), mIoU {-DROP:+.4f} (rule at most -0.005). "
    f"Test: {'scored once, see summary.json' if TEST else 'not used'}.", "",
    "Graders: " + "; ".join(f"seed {s}: epoch {c['epoch']}, held-out grade IoU {c['held_out_grade_iou']}" for s, c in CHOSEN.items()),
]) + "\\n", encoding="utf-8")
print(f"✓ Wrote {OUT_DIR}")"""

cells = [("markdown", INTRO), ("code", ENV), ("code", CONFIG), ("code", DATA), ("code", SPLIT), ("code", CROPS),
         ("code", TRAIN), ("code", SCORE), ("code", TEST), ("code", OUTPUT)]
nb = {"cells": [{"cell_type": k, "metadata": {}, "source": t.splitlines(keepends=True), **({"outputs": [], "execution_count": None} if k == "code" else {})}
                for k, t in cells],
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
out = HERE / "d8b"
out.mkdir(exist_ok=True)
(out / f"{SLUG}.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
(out / "kernel-metadata.json").write_text(json.dumps({
    "id": f"{OWNER}/{SLUG}", "title": SLUG, "code_file": f"{SLUG}.ipynb", "language": "python", "kernel_type": "notebook",
    "is_private": True, "enable_gpu": True, "enable_tpu": False, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "keywords": [],
    "dataset_sources": ["abrarmohammedtanzim/disasterm3-mirror", f"{OWNER}/d8b-footprint-outlines", "abrarmohammedtanzim/disasterm3-r11-r9-checkpoints",
                        "redwannewaz/disasterm3-bench-mirror-v2", "abrarmohammedtanzim/l2-hf-write-token"],
    "kernel_sources": [], "competition_sources": [], "model_sources": []}, indent=2), encoding="utf-8")
print(f"✓ {out / (SLUG + '.ipynb')} ({'smoke test' if SMOKE else 'full run'})")
