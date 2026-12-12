"""Builds D2a's notebook (future-work D2, first stage): Qwen2.5-VL-3B's vision encoder, frozen, as the encoder of a
before-and-after damage map, trained with R11's recipe. Built from Champion_Task/d4-champion-model-R11.ipynb (read,
never changed): every data, sampler, loss, training and evaluation cell is reused; build_model gains the "VLM" model,
the evaluation pads to a multiple of 28 for it, and checkpoints go to Hugging Face at every validation epoch.
Run: python build_d2a_notebook.py --seed 42 --owner torshaalam --hours 11.3 [--full]
     (writes d2a/seed<N>/ with the notebook and its kernel-metadata.json)
"""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R11 = HERE.parents[1] / "Champion_Task" / "d4-champion-model-R11.ipynb"
ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=42)
ap.add_argument("--owner", default="torshaalam")
ap.add_argument("--hours", type=float, default=11.3, help="the session's time limit: below the account's GPU hours left")
ap.add_argument("--full", action="store_true")
args = ap.parse_args()
EXP = "D2a" if args.seed == 42 else f"D2as{args.seed}"         # run naming: same recipe, another seed = name + s<seed>
cells = json.loads(R11.read_text(encoding="utf-8"))["cells"]


def src(i, starts):
    s = "".join(cells[i]["source"])
    assert s.startswith(starts), f"R11 cell {i} changed: {s[:80]!r}"
    return s


def swap(text, old, new):
    assert old in text, f"not found in R11: {old[:80]!r}"
    return text.replace(old, new)


MD = f"""# Future work D2a · The VLM's eyes as the damage map's encoder, frozen (GPU T4), seed {args.seed} ({EXP})

**What:** R11's damage map (before + after photo in, a 4-class mask out) with its ResNet-50 U-Net replaced by **Qwen2.5-VL-3B's vision encoder** (the encoder inside our 3B), frozen. The encoder reads the before- and after-photo with shared weights; its four full-attention blocks (7, 15, 23, 31) give feature maps at 1/14 of the photo; at each depth they are fused as [before, after, |after - before|] and reduced by a 1x1 convolution; a DPT-style decoder (Ranftl et al., 2021) refines them deepest first; a small CNN branch (ResNet-18's first layers, ImageNet weights, on the six raw channels) adds the fine detail that 14 px patches lose at 1/2 and 1/4. Only the decoder and the CNN branch train.

**Everything else is R11's, unchanged:** the 6,443 pairs and the split, the damage-favouring sampler, the focal Tversky loss (0.3 / 0.7 / 2) with Lovász (0.4) for the last 20% of epochs, AdamW lr 1e-4, the E-protocol evaluation on the 645 validation images (full resolution, single view and 8-view TTA).

**What changes, for the encoder (D2's README):** 784 px crops (28 tokens a side; R11: 768); batch 4 with 2-step accumulation (R11: 8); **15 epochs** (the time budget; R11: 40); full-resolution photos padded to a multiple of 28 (1036 px) at evaluation; the encoder's last block MLP in full precision (our 3B's T4 fix); checkpoints pushed to Hugging Face at every validation epoch, and a session limit of {args.hours} h (the account's GPU hours left).

**The rule (D2's README, fixed before the run):** against R11 with TTA on the 605 clean validation pairs (0.2692 destroyed IoU, 0.5805 mIoU), destroyed IoU must rise by more than 0.013, on both seeds or their mean, with mIoU at most 0.005 lower. Then, in the hybrid map, D2 in the U-Net's place on xBD photos must beat E9's 0.3905 by at least 0.005, then the test pairs once. Scored on the PC from this notebook's output (the 605 clean pairs are a subset of the 645).

**Expectation (D2's README, fixed before the run):** below R11 on xBD photos (14 px patches blur small buildings), roughly 0.20 to 0.27 destroyed IoU on the clean validation pairs; Turkey above R11's 0.087.

**Run:** `SMOKE_TEST = True` first (16 pairs, 1 epoch at 280 px; prints the self-checks and the projected epoch time), then the full run; it resumes from Hugging Face across sessions.
"""

CONFIG = src(2, "# ── Cell 2: Configuration")
CONFIG = swap(CONFIG, 'EXPERIMENT = "R11"            # E0 | R1 | R2 | R3 | R4 | R5 | R6 | R8 | R7 | R9 | R10 | R9s7 | R11',
              f'EXPERIMENT = "{EXP}"            # D2a: the frozen VLM encoder (seed 42); D2as7: seed 7')
CONFIG = swap(CONFIG, "SMOKE_TEST = False            # True = tiny 1-epoch run to check the notebook end-to-end",
              f"SMOKE_TEST = {'False' if args.full else 'True'}            # True = tiny 1-epoch run to check the notebook end-to-end")
CONFIG = swap(CONFIG, '    "E0": dict(eval_only=True),',
              '    "E0": dict(eval_only=True),\n'
              '    # D2a (future work, 11 Dec): R11 with the frozen Qwen2.5-VL-3B encoder; 784 px = 28 tokens a side; 15 epochs\n'
              '    "D2a": dict(use_sampler=True, in_channels=6, arch="VLM", encoder="qwen2.5-vl-3b-frozen", crop=784, batch=4, accum=2, epochs=15),\n'
              '    "D2as7": dict(use_sampler=True, in_channels=6, arch="VLM", encoder="qwen2.5-vl-3b-frozen", crop=784, batch=4, accum=2, epochs=15, seed=7),\n'
              + (f'    "{EXP}": dict(use_sampler=True, in_channels=6, arch="VLM", encoder="qwen2.5-vl-3b-frozen", crop=784, batch=4, accum=2, epochs=15, seed={args.seed}),   # an extra seed, reported beside the rule\'s two\n'
                 if args.seed not in (42, 7) else ''))
CONFIG = swap(CONFIG, '    CFG.update(epochs=1, crop=256, batch=2, accum=1)', '    CFG.update(epochs=1, crop=280, batch=2, accum=1)   # 280 = 10 tokens of 28 px')
CONFIG = swap(CONFIG, 'TIME_LIMIT_HOURS = 11.3       # stop + push before Kaggle\'s 12 h cap',
              f'TIME_LIMIT_HOURS = {args.hours}       # stop + push before Kaggle\'s 12 h cap or the account\'s GPU hours run out')
CONFIG = swap(CONFIG, 'HF_REPO_ID = f"AbrarAlam/disasterm3-d4-{EXPERIMENT}"   # one repo per experiment (no overwrites)',
              'HF_REPO_ID = "AbrarAlam/disasterm3-qwen25vl3b-l2"   # D2a: the repo the accounts\' write tokens are limited to\n'
              'HF_PREFIX = f"d2a/{EXPERIMENT}/"                    # D2a: its own folder there (no overwrites)')
CONFIG += '''
# D2a: the HF token from the account's private dataset (Kaggle gives no secrets to runs started from the command line)
import glob as _glob
for _f in _glob.glob("/kaggle/input/**/hf_write_token.txt", recursive=True):
    os.environ["HF_TOKEN"] = Path(_f).read_text(encoding="utf-8").strip()
'''

VLM = r'''# ── Cell 7b (D2a): Qwen2.5-VL-3B's vision encoder, frozen, and the change network on its features ──
import gc

import torch.nn as nn
import torch.nn.functional as F
import torchvision
from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

VLM_ID = "Qwen/Qwen2.5-VL-3B-Instruct"
DEPTHS = (7, 15, 23, 31)                     # the encoder's four full-attention blocks
_full = Qwen2_5_VLForConditionalGeneration.from_pretrained(VLM_ID, dtype=torch.float16, attn_implementation="sdpa")
VIS = (_full.model.visual if hasattr(_full, "model") and hasattr(_full.model, "visual") else _full.visual).to(DEVICE).eval()
del _full
gc.collect()
for _p in VIS.parameters():
    _p.requires_grad_(False)
IMG_PROC = AutoProcessor.from_pretrained(VLM_ID).image_processor
PATCH, MERGE, TPS = VIS.patch_size, VIS.spatial_merge_size, IMG_PROC.temporal_patch_size
UNIT = PATCH * MERGE                         # 28 px: crops and padded photos are multiples of it
assert list(VIS.fullatt_block_indexes) == list(DEPTHS), VIS.fullatt_block_indexes
assert CFG["crop"] % UNIT == 0, CFG["crop"]
Q_MEAN = torch.tensor(IMG_PROC.image_mean, device=DEVICE).view(1, 3, 1, 1)
Q_STD = torch.tensor(IMG_PROC.image_std, device=DEVICE).view(1, 3, 1, 1)
IN_MEAN = torch.tensor((0.485, 0.456, 0.406), device=DEVICE).view(1, 3, 1, 1)    # R11's ImageNet normalisation
IN_STD = torch.tensor((0.229, 0.224, 0.225), device=DEVICE).view(1, 3, 1, 1)

# Our 3B's T4 fix (D1a): the last block's MLP output overflows half precision on some photos, so it runs in full precision.
_last = [n for n, _ in VIS.named_modules() if n.endswith(f"blocks.{len(VIS.blocks) - 1}.mlp.down_proj")]
assert len(_last) == 1, _last
_m = dict(VIS.named_modules())[_last[0]]
_m.float()
def _fp32_forward(*a, __orig=_m.forward, **k):
    with torch.autocast("cuda", enabled=False):
        a = tuple(t.float() if torch.is_tensor(t) and t.is_floating_point() else t for t in a)
        k = {n: v.float() if torch.is_tensor(v) and v.is_floating_point() else v for n, v in k.items()}
        return __orig(*a, **k)
_m.forward = _fp32_forward


def patchify(x):
    # (N, 3, H, W) normalised -> (N * H/14 * W/14, 3 * 2 * 14 * 14) in the order Qwen2.5-VL's image processor uses (D1a's)
    n, c, h, w = x.shape
    gh, gw = h // PATCH, w // PATCH
    x = x.unsqueeze(1).expand(n, TPS, c, h, w)
    x = x.reshape(n, 1, TPS, c, gh // MERGE, MERGE, PATCH, gw // MERGE, MERGE, PATCH)
    x = x.permute(0, 1, 4, 7, 5, 8, 3, 2, 6, 9)
    return x.reshape(n * gh * gw, c * TPS * PATCH * PATCH)


def window_index(grid):
    # The encoder's window order (by 2x2 merge unit): transformers 5 computes it in vision_utils; older versions on the model
    try:
        from transformers.vision_utils import get_vision_window_index
        return get_vision_window_index(grid, spatial_merge_size=VIS.spatial_merge_size, window_size=VIS.window_size,
                                       patch_size=VIS.patch_size)[0]
    except ImportError:
        return VIS.get_window_index(grid)[0]


_CAPTURED = {}
for _d in DEPTHS:
    VIS.blocks[_d].register_forward_hook(lambda mod, inp, out, d=_d: _CAPTURED.__setitem__(d, out if torch.is_tensor(out) else out[0]))


def to_image_order(t, n, gh, gw, rev):
    # The encoder keeps its tokens in window order, by 2x2 merge unit; put them back in image order as (n, C, gh, gw).
    t = t.reshape(-1, MERGE * MERGE, t.shape[-1])[rev.to(t.device)]
    return t.reshape(n, gh // MERGE, gw // MERGE, MERGE, MERGE, -1).permute(0, 5, 1, 3, 2, 4).reshape(n, -1, gh, gw)


@torch.no_grad()
def vlm_features(x6):
    # R11's ImageNet-normalised input (B, 6, H, W): channels 0-2 after, 3-5 before. Returns 4 maps (B, 3C, H/14, W/14).
    b, _, h, w = x6.shape
    gh, gw = h // PATCH, w // PATCH
    raw = torch.cat([x6[:, 0:3], x6[:, 3:6]]).float() * IN_STD + IN_MEAN
    grid = torch.tensor([[1, gh, gw]] * (2 * b), device=DEVICE)
    with torch.autocast("cuda", dtype=torch.float16):
        VIS(patchify((raw - Q_MEAN) / Q_STD).half(), grid_thw=grid)
    rev = torch.argsort(window_index(grid))
    maps = []
    for d in DEPTHS:
        t = to_image_order(_CAPTURED.pop(d), 2 * b, gh, gw, rev).float()
        after, before = t[:b], t[b:]
        t = torch.cat([before, after, (after - before).abs()], 1)
        maps.append(torch.nan_to_num(t, nan=0.0, posinf=0.0, neginf=0.0))
    return maps


class ConvGN(nn.Sequential):
    def __init__(self, cin, cout, k=3):
        super().__init__(nn.Conv2d(cin, cout, k, padding=k // 2, bias=False), nn.GroupNorm(16, cout), nn.GELU())


class Residual(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.body = nn.Sequential(ConvGN(c, c), ConvGN(c, c))

    def forward(self, x):
        return x + self.body(x)


class VLMChangeNet(nn.Module):
    # The frozen encoder's four depths -> 1x1 reduce -> DPT-style refine (deepest first) -> + ResNet-18 detail at 1/4 and 1/2.
    # The encoder is not a submodule: it isn't trained and stays out of the checkpoints.

    def __init__(self, dim=256):
        super().__init__()
        c = VIS.config.hidden_size
        self.reduce = nn.ModuleList([ConvGN(3 * c, dim, 1) for _ in DEPTHS])
        self.refine = nn.ModuleList([Residual(dim) for _ in DEPTHS])
        r18 = torchvision.models.resnet18(weights=torchvision.models.ResNet18_Weights.IMAGENET1K_V1)
        conv = nn.Conv2d(6, 64, 7, 2, 3, bias=False)
        conv.weight.data = torch.cat([r18.conv1.weight.data] * 2, 1) / 2     # six channels from the RGB weights, rescaled
        self.stem = nn.Sequential(conv, r18.bn1, r18.relu)                     # 1/2
        self.layer1 = nn.Sequential(r18.maxpool, r18.layer1)                   # 1/4
        self.up4 = ConvGN(dim + 64, 128)
        self.up2 = ConvGN(128 + 64, 64)
        self.head = nn.Conv2d(64, NUM_CLASSES, 1)

    def forward(self, x):
        f = None
        for d, m in reversed(list(enumerate(vlm_features(x)))):
            with torch.autocast("cuda", enabled=False):   # 3 x 1280 channels summed in half precision can overflow
                g = self.reduce[d](m.float())
            f = self.refine[d](g if f is None else f + g)
        s2 = self.stem(x)
        s4 = self.layer1(s2)
        f = self.up4(torch.cat([F.interpolate(f, size=s4.shape[-2:], mode="bilinear", align_corners=False), s4], 1))
        f = self.up2(torch.cat([F.interpolate(f, size=s2.shape[-2:], mode="bilinear", align_corners=False), s2], 1))
        return F.interpolate(self.head(f), size=x.shape[-2:], mode="bilinear", align_corners=False)


# Self-check 1, the window-order restore: the first block's input (patch embeddings in window order) put back in image
# order must equal the patch embeddings computed directly. A non-square image catches a swapped height and width.
_seen = {}
_h0 = VIS.blocks[0].register_forward_pre_hook(
    lambda mod, inp, kw: _seen.__setitem__("x", inp[0] if inp else kw["hidden_states"]), with_kwargs=True)
_x = torch.randn(1, 6, 8 * UNIT, 10 * UNIT, device=DEVICE)
_ = vlm_features(_x)
_h0.remove()
_gh, _gw = 8 * UNIT // PATCH, 10 * UNIT // PATCH
_raw = torch.cat([_x[:, 0:3], _x[:, 3:6]]) * IN_STD + IN_MEAN
with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):
    _direct = VIS.patch_embed(patchify((_raw - Q_MEAN) / Q_STD).half())
_grid = torch.tensor([[1, _gh, _gw]] * 2, device=DEVICE)
_restored = to_image_order(_seen["x"], 2, _gh, _gw, torch.argsort(window_index(_grid)))
_direct_map = _direct.reshape(2, _gh // MERGE, _gw // MERGE, MERGE, MERGE, -1).permute(0, 5, 1, 3, 2, 4).reshape(2, -1, _gh, _gw)
assert torch.allclose(_restored.float(), _direct_map.float(), atol=1e-2), "the window-order restore is wrong"
print(f"✓ Encoder {VLM_ID}: {sum(p.numel() for p in VIS.parameters()) / 1e6:.0f} M parameters, frozen; depths {DEPTHS}; "
      f"window-order restore checked on a {8 * UNIT} x {10 * UNIT} photo")
'''

MODEL = src(13, "# ── Cell 8: Model")
MODEL = swap(MODEL, 'def build_model(arch, encoder, pretrained=True, in_channels=3, **kwargs):',
             'def build_model(arch, encoder, pretrained=True, in_channels=3, **kwargs):\n'
             '    if arch == "VLM":                       # D2a: the frozen encoder + decoder (Cell 7b)\n'
             '        assert in_channels == 6, "D2a reads the before- and the after-photo"\n'
             '        return VLMChangeNet()')
MODEL = swap(MODEL, '    ph, pw = (32 - h % 32) % 32, (32 - w % 32) % 32',
             '    pad = UNIT if CFG["arch"] == "VLM" else 32     # D2a: a multiple of the encoder\'s 28 px\n'
             '    ph, pw = (pad - h % pad) % pad, (pad - w % pad) % pad')
MODEL = swap(MODEL, 'path_in_repo=Path(p).name,', 'path_in_repo=HF_PREFIX + Path(p).name,')
MODEL = swap(MODEL, 'hf_hub_download(HF_REPO_ID, "last.pth", token=hf_token())', 'hf_hub_download(HF_REPO_ID, HF_PREFIX + "last.pth", token=hf_token())')
MODEL = swap(MODEL, 'hf_hub_download(HF_REPO_ID, extra, token=hf_token())', 'hf_hub_download(HF_REPO_ID, HF_PREFIX + extra, token=hf_token())')
MODEL = swap(MODEL, 'print(f"✓ Pushed {[Path(p).name for p in paths]} to {HF_REPO_ID}")', 'print(f"✓ Pushed {[Path(p).name for p in paths]} to {HF_REPO_ID}/{HF_PREFIX}")')
MODEL += r'''
# D2a self-checks 2 to 4: the output's shape, finite values, and one training step's memory on the T4.
if not CFG["eval_only"]:
    _xb = torch.randn(2, 6, CFG["crop"], CFG["crop"], device=DEVICE)
    model.train()
    with torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
        _out = model(_xb)
    assert _out.shape == (2, NUM_CLASSES, CFG["crop"], CFG["crop"]) and torch.isfinite(_out).all(), _out.shape
    _out.float().mean().backward()
    optimizer.zero_grad(set_to_none=True)
    # Self-check 5 (after the first smoke test's NaN validation loss): a full-size photo, padded as the evaluation pads it
    model.eval()
    with torch.no_grad(), torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
        _full = _forward_once(model, torch.randn(1, 6, 1024, 1024, device=DEVICE) * 2)
    assert torch.isfinite(_full).all(), f"non-finite logits on a full-size photo: {(~torch.isfinite(_full)).sum().item()} values"
    model.train()
    del _full
    print(f"✓ D2a: output {tuple(_out.shape)}, finite; peak GPU memory after one step at batch 2: "
          f"{torch.cuda.max_memory_allocated() / 1e9:.1f} GB; {sum(p.numel() for p in model.parameters()) / 1e6:.1f} M trainable parameters")
    del _xb, _out
'''

TRAIN = src(15, "# ── Cell 9: Training loop")
TRAIN = swap(TRAIN, "        save_checkpoint(epoch)\n",
             "        save_checkpoint(epoch)\n"
             "        if val_miou is not None:   # D2a: push at every validation epoch, so an account running out of hours loses little\n"
             "            push_to_hf([LAST_CKPT, BEST_CKPT, HISTORY_PATH], f\"{EXPERIMENT}: after epoch {epoch + 1}\")\n")
TRAIN = swap(TRAIN, "    for epoch in range(start_epoch, CFG[\"epochs\"]):\n",
             "    for epoch in range(start_epoch, CFG[\"epochs\"]):\n"
             "        if SMOKE_TEST and epoch == start_epoch:\n"
             "            print(f\"  D2a smoke: one full epoch would be {len(train_pairs):,} pairs; this one is {len(train_loader) * CFG['batch']}\")\n")


FINAL = src(17, "# ── Cell 10: Final E-protocol evaluation")
FINAL = swap(FINAL, '''        m_std = evaluate(model, val_loader, tta=False, desc="Final eval")
        print_metrics(m_std, f"{EXPERIMENT} — last epoch, full native image")
        m_tta = evaluate(model, val_loader, tta=True, desc="Final eval + TTA")''',
'''        m_std, m_tta, PER_IMAGE = evaluate_per_image(model, val_loader, val_pairs)   # D2a: one pass, both modes, per photo
        PER_IMAGE.to_csv(RUN_DIR / "per_image_counts.csv", index=False)
        print_metrics(m_std, f"{EXPERIMENT} — last epoch, full native image")''')
FINAL = swap(FINAL, 'push_to_hf([out_csv, RUN_DIR / "config.json", RUN_DIR / "final_model.pth"], f"{EXPERIMENT}: final eval")',
             'push_to_hf([out_csv, RUN_DIR / "config.json", RUN_DIR / "final_model.pth", RUN_DIR / "per_image_counts.csv"],\n'
             '                   f"{EXPERIMENT}: final eval")')
FINAL = r'''# D2a (12 Dec): the final evaluation keeps each validation photo's 4x4 counts, single view and 8-view TTA, in E5 step 2's
# format (per_image_counts.csv), so the PC can score the 605 clean pairs and the hybrid map. One pass gives both modes:
# the identity view of the TTA loop is the single-view prediction.
@torch.no_grad()
def evaluate_per_image(model, loader, pairs):
    import pandas as pd
    model.eval()
    cms = {m: torch.zeros(NUM_CLASSES, NUM_CLASSES, dtype=torch.long, device=DEVICE) for m in ("std", "tta")}
    rows = []
    for i, (images, masks) in enumerate(tqdm(loader, desc="Final eval, per photo", leave=False)):
        images, masks = images.to(DEVICE), masks.to(DEVICE)
        prob_sum, pred_std = 0, None
        with torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
            for k, flip in TTA_VIEWS:
                logits = _forward_once(model, _tta_fwd(images, k, flip))
                if k == 0 and not flip:
                    pred_std = logits.argmax(1)
                prob_sum = prob_sum + torch.softmax(_tta_inv(logits, k, flip), dim=1)
        name = Path(pairs[i]["image_path"]).name
        for mode, pred in (("std", pred_std), ("tta", prob_sum.argmax(1))):
            cm = torch.bincount(masks.view(-1) * NUM_CLASSES + pred.view(-1), minlength=NUM_CLASSES ** 2).view(NUM_CLASSES, NUM_CLASSES)
            cms[mode] += cm
            rows.append({"model": EXPERIMENT, "mode": mode, "image": name,
                         **{f"t{t}_p{p}": int(cm[t, p]) for t in range(NUM_CLASSES) for p in range(NUM_CLASSES)}})
    out = {}
    for mode, cm in cms.items():
        m = metrics_from_confusion(cm)
        m["miou"] = float(m["iou"].mean())
        out[mode] = m
    assert len(rows) == 2 * len(pairs), (len(rows), len(pairs))
    return out["std"], out["tta"], pd.DataFrame(rows)


''' + FINAL


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


out_cells = []
for i, c in enumerate(cells):
    text = "".join(c["source"])
    if i == 0:
        out_cells.append(cell("markdown", MD))
    elif i == 2:
        out_cells.append(cell("code", CONFIG))
    elif i == 13:
        out_cells.append(cell("code", VLM))
        out_cells.append(cell("code", MODEL))
    elif i == 15:
        out_cells.append(cell("code", TRAIN))
    elif i == 17:
        out_cells.append(cell("code", FINAL))
    else:
        out_cells.append(cell(c["cell_type"], text))
# One folder per seed and account: a run continues on another account from Hugging Face (d2a/<run>/), so each account
# needs its own kernel-metadata.json. The first two (seed42 on acc4, seed7 on acc3, 11 Dec) keep their original folders.
folder = HERE / "d2a" / (f"seed{args.seed}" if (args.seed, args.owner) in ((42, "tamannamou123"), (7, "redwannewaz")) else f"seed{args.seed}_{args.owner}")
folder.mkdir(parents=True, exist_ok=True)
name = f"d2a-vlm-backbone-frozen-seed{args.seed}"
nb = {"cells": out_cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                       "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
(folder / f"{name}.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = {"id": f"{args.owner}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python", "kernel_type": "notebook",
        "is_private": True, "enable_gpu": True, "enable_tpu": False, "enable_internet": True, "keywords": ["gpu"],
        "dataset_sources": ["abrarmohammedtanzim/disasterm3-mirror", f"{args.owner}/l2-hf-write-token"],
        "kernel_sources": [], "competition_sources": [], "model_sources": [], "machine_shape": "NvidiaTeslaT4"}
(folder / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {folder / (name + '.ipynb')} ({EXP}, SMOKE_TEST = {not args.full}, {args.hours} h) for {args.owner}")
