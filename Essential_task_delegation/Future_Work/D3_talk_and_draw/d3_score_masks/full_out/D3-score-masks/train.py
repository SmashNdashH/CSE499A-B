# ── Cell 3 (written to train.py): L2 step 2's training, one process per T4, launched by Cell 4 ──
import os
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import json
import math
import random
import re
import time
from collections import Counter
from importlib.metadata import version
from pathlib import Path

import numpy as np
import torch
from huggingface_hub import HfApi
from peft import LoraConfig, get_peft_model
from PIL import Image
from transformers import (AutoProcessor, BitsAndBytesConfig, Qwen2_5_VLForConditionalGeneration, Trainer, TrainerCallback,
                          TrainingArguments)

WORK = Path(__file__).parent
CFG = json.loads((WORK / "config.json").read_text(encoding="utf-8"))
SMOKE, MODE = CFG["smoke_test"], CFG["mode"]
RANK, WORLD = int(os.environ.get("LOCAL_RANK", "0")), int(os.environ.get("WORLD_SIZE", "1"))
MAIN = RANK == 0
CUDA = torch.cuda.is_available()
if CUDA:
    torch.cuda.set_device(RANK)
api = HfApi(token=os.environ.get("HF_TOKEN"))
DATA_ROOT = Path(CFG["data_root"])
TRAIN_ENTRIES = 53032          # the 55,764 eligible entries minus the 2,732 on held-out after-photos (counted 8 Nov)

def log(msg):
    if MAIN:
        print(msg, flush=True)

# 19 Nov (step 2b): each image folder is listed once, and the rules below read the listing (13 s instead of 33 min).
# Step 2's own counts, asserted in the data step, show that it finds the same images.
from functools import lru_cache


@lru_cache(maxsize=None)
def _names_in(folder):
    try:
        return frozenset(os.listdir(folder))
    except OSError:
        return frozenset()


_real_exists = Path.exists
Path.exists = lambda self, *a, **k: self.name in _names_in(str(self.parent))

# ── The rules all L2 step 2 notebooks share (the same text in each) ─────────
import hashlib

PATH_SUFFIXES = (".png", ".jpg", ".jpeg", ".tif", ".tiff")
CHECKABLE = {"Building Damage Counting", "Road Damage Counting", "Disaster Type Recognition",
             "Disaster Bearing Bodies Recognition", "Disaster Scene Recognition", "relational reasoning"}
MAX_PIXELS = 768 * 28 * 28       # the 3B's image cap: a 1024 px image reaches it at 756 px (729 tokens); also the soft labels'
HELD_OUT_EVERY = 20              # 1 after-photo in 20 is held out to choose between the two 3Bs (fixed 8 Nov)
ELIGIBLE, CHECKABLE_TRAIN, CHECKABLE_HELD_OUT = 55764, 38271, 1962   # counted on the PC from train_release.json, 8 Nov

def name_of(path):
    return Path(str(path).replace("\\", "/")).name

def scene(e):
    """The after-photo a question is about. A relational question's boxed picture, '<after-photo>_<k>.png',
    counts as its after-photo, so the same scene never sits on both sides of the split."""
    if e.get("post_image_path"):
        return name_of(e["post_image_path"])
    return re.sub(r"_\d+(\.png)$", r"\1", name_of(e.get("image_path", "")))

def held_out(e):
    return int(hashlib.md5(scene(e).encode()).hexdigest(), 16) % HELD_OUT_EVERY == 0

def resolve_image_path(rel_path):
    """L2 step 1's rule: a manifest path -> its file in the mirror (None if missing)."""
    if not rel_path:
        return None
    rel_path = rel_path.replace("\\", "/")
    filename = Path(rel_path).name
    for candidate in (DATA_ROOT / rel_path, DATA_ROOT / "train_images" / rel_path, DATA_ROOT / "box_train_images" / rel_path,
                      DATA_ROOT / "masks" / rel_path, DATA_ROOT / "train_images" / "train_images" / filename,
                      DATA_ROOT / "box_train_images" / "box_train_images" / filename, DATA_ROOT / "masks" / "masks" / filename,
                      Path("/tmp") / rel_path):
        if candidate.exists():
            return str(candidate)
    return None

def answer_text(entry):
    ans = entry.get("training_answer", "")
    if isinstance(ans, list):
        ans = ans[0] if ans else ""
    return str(ans).strip()

def eligible(entry):
    """L2 step 1's rule (the 7B's training rule): no segmentation, a text answer, and every image found."""
    if entry.get("task") == "Referring Expression Segmentation":
        return False
    ans = answer_text(entry)
    if not ans or ans.lower().endswith(PATH_SUFFIXES):
        return False
    if "image_path" in entry:
        return resolve_image_path(entry["image_path"]) is not None
    return (resolve_image_path(entry.get("pre_image_path", "")) is not None
            and resolve_image_path(entry.get("post_image_path", "")) is not None)

def smart_resize(height, width, min_pixels, max_pixels, factor=28):
    """Qwen2.5-VL's rule for the size an image reaches the model at (its image processor's smart_resize)."""
    h, w = round(height / factor) * factor, round(width / factor) * factor
    if h * w > max_pixels:
        beta = math.sqrt(height * width / max_pixels)
        h, w = math.floor(height / beta / factor) * factor, math.floor(width / beta / factor) * factor
    elif h * w < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h, w = math.ceil(height * beta / factor) * factor, math.ceil(width * beta / factor) * factor
    return h, w

def sized(img, max_pixels=MAX_PIXELS):
    """The image at the 3B's cap: only an image above it is scaled down (as L0 did at full size)."""
    if img.width * img.height <= max_pixels:
        return img
    h, w = smart_resize(img.height, img.width, 56 * 56, max_pixels)
    return img.resize((w, h), Image.BICUBIC)

assert smart_resize(1024, 1024, 56 * 56, MAX_PIXELS) == (756, 756)
assert held_out({"image_path": "x\\box_train_images\\a_post_7_3.png"}) == held_out({"post_image_path": "a_post_7.png"})

# ── Data: the same 53,032 training entries for both options; each option's answers and extras ──
raw = json.load(open(DATA_ROOT / "train_release.json", encoding="utf-8"))
eligible_entries = [e for e in raw if eligible(e)]
res_entries = [e for e in raw if e.get("task") == "Referring Expression Segmentation"]   # D3: the drawing requests
del raw
assert len(eligible_entries) == ELIGIBLE, f"{len(eligible_entries):,} eligible entries, not {ELIGIBLE:,}"
train_idx = [i for i, e in enumerate(eligible_entries) if not held_out(e)]
assert len(train_idx) == TRAIN_ENTRIES, f"{len(train_idx):,} training entries, not {TRAIN_ENTRIES:,}"

def prompt_of(e):
    p = e.get("prompts", "")
    return str(p[0] if isinstance(p, list) else p)

def images_of(e):
    keys = ["image_path"] if "image_path" in e else ["pre_image_path", "post_image_path"]
    return [resolve_image_path(e[k]) for k in keys]

SOFT, teacher_answers = {}, 0
if MODE == "b":
    answers = {i: answer_text(eligible_entries[i]) for i in train_idx}
    for p in sorted(Path(CFG["soft_labels_dir"]).glob("*.npz")):
        with np.load(p) as z:
            ent, off = z["entry_idx"], z["offsets"]
            tgt, ids, lp = z["target_ids"], z["topk_ids"], z["topk_logp"]
            for j, i in enumerate(ent.tolist()):
                s, t = off[j], off[j + 1]
                SOFT[i] = (tgt[s:t].astype(np.int64), ids[s:t, :CFG["kd_topk"]].astype(np.int64), lp[s:t, :CFG["kd_topk"]])
    leaked = [i for i in SOFT if held_out(eligible_entries[i])]
    assert not leaked, f"{len(leaked)} soft labels belong to held-out entries"
    assert SMOKE or len(SOFT) == CHECKABLE_TRAIN, f"{len(SOFT):,} soft labels, not {CHECKABLE_TRAIN:,}: is step 1b complete?"
    extras = []
else:
    l2s1 = json.load(open(CFG["l2s1_manifest"], encoding="utf-8"))
    assert len(l2s1) == ELIGIBLE and all(l2s1[i]["prompts"] == eligible_entries[i]["prompts"] for i in train_idx[::97]), \
        "L2 step 1's manifest isn't in the eligible entries' order"
    answers = {i: (l2s1[i].get("teacher_rationale") or answer_text(eligible_entries[i])) for i in train_idx}
    teacher_answers = sum(1 for i in train_idx if l2s1[i].get("teacher_rationale"))    # L2 step 1's kept answers
    del l2s1
    with open(CFG["options_kept"], encoding="utf-8") as f:
        extras = [json.loads(line) for line in f if line.strip()]
    assert not [x for x in extras if held_out(eligible_entries[x["entry_idx"]])], "an options example is on a held-out photo"

examples = [{"eidx": i, "images": images_of(eligible_entries[i]), "marked": None, "prompt": prompt_of(eligible_entries[i]),
             "answer": answers[i], "task": eligible_entries[i]["task"], "kind": "train"} for i in train_idx]
examples += [{"eidx": x["entry_idx"], "images": [resolve_image_path(p) for p in x["images"]], "marked": x["prompt"], "prompt": None,
              "answer": x["answer"], "task": x["task"], "kind": "options"} for x in extras]

# --- B3 addition: exact number-answer count questions (no options) from non-held-out training entries ---
B3_NUMBER_PROMPT = """Analyze both the pre-disaster and post-disaster images to answer the following question.

pre-disaster image:
<image>

post-disaster image:
<image>

Question: {prompt}

Your task is to respond with ONLY the number (e.g., 7). Do not include any explanation or other text."""

if CFG.get("add_exact_counts", True):
    exact_max = CFG.get("exact_count_max", 20)
    b3_exact = []
    for i in train_idx:
        e = eligible_entries[i]
        if e.get("task") != "Building Damage Counting":
            continue
        if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
            continue
        gt = e.get("ground_truth")
        try:
            cnt = int(round(float(gt)))
        except (TypeError, ValueError):
            continue
        if not (0 <= cnt <= exact_max):
            continue
        imgs = images_of(e)
        if None in imgs or len(imgs) != 2:
            continue
        b3_exact.append({
            "eidx": i,
            "images": imgs,
            "marked": B3_NUMBER_PROMPT.format(prompt=prompt_of(e).strip()),
            "prompt": None,
            "answer": str(cnt),
            "task": "Building Damage Counting (no options)",
            "kind": "exact_count",
        })
    assert len(b3_exact) > 0, "Expected non-empty exact-count training examples for B3"
    examples += b3_exact
    log(f"B3 exact-count no-options examples added: {len(b3_exact):,} (0..{exact_max}, 0 held-out leaks)")

# ── D3: the building-mask requests and a replay of the 3B's own examples ──
D3C = CFG["d3"]
rng_d3 = random.Random(CFG["seed"])
seg_examples, skipped = [], Counter()
for e in res_entries:
    if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
        skipped["not optical"] += 1
        continue
    if held_out(e):
        skipped["held out"] += 1
        continue
    gt = str(e.get("ground_truth", "")).replace("\\", "/")
    if gt.split("/")[1] not in D3C["mask_folders"]:
        skipped["not a building mask"] += 1
        continue
    imgs, mask = images_of(e), resolve_image_path(gt)
    if None in imgs or len(imgs) != 2 or mask is None:
        skipped["file missing"] += 1
        continue
    seg_examples.append({"eidx": -1, "images": imgs, "marked": None, "prompt": prompt_of(e).strip(),
                         "answer": D3C["seg_token"], "task": "Referring Expression Segmentation", "kind": "seg", "mask": mask})
replay = rng_d3.sample(examples, min(D3C["replay"], len(examples)))
examples = replay + seg_examples
log(f"D3: {len(seg_examples):,} building-mask requests (skipped: {dict(skipped)}) + a replay of {len(replay):,} of the 3B's examples")
assert len(seg_examples) > 9000, f"only {len(seg_examples)} drawing requests: are the masks attached?"
by_kind = dict(Counter(x["kind"] for x in examples))
by_task = dict(Counter(x["task"] for x in examples))
teacher_reworded = sum(1 for i in train_idx if answers[i] != answer_text(eligible_entries[i]))   # of those, worded unlike the label
longest =max(examples, key=lambda x: (len(x["images"]), len(x["answer"])))
if SMOKE:        # the longest (peak memory), 8 with soft labels or options examples, and others
    rng = random.Random(CFG["seed"])
    special = [x for x in examples if x["kind"] in ("options", "exact_count", "seg")]
    plain = [x for x in examples if x not in special and x is not longest]
    pick = rng.sample(special, min(48, len(special)))
    examples = [longest] + pick + rng.sample(plain, CFG["smoke_examples"] - 1 - len(pick))
log(f"✓ Data, option ({MODE}): {sum(by_kind.values()):,} examples {by_kind}; by task {by_task}"
    + (f"; soft labels for {len(SOFT):,}" if MODE == "b" else
       f"; the new 7B's checked answers in {teacher_answers:,} ({teacher_reworded:,} worded unlike the label)")
    + (f"; SMOKE TEST: {len(examples)} of them" if SMOKE else ""))

Path.exists = _real_exists          # 19 Nov: the normal file check again after the data step

# ── Model: the 3B held in 4-bit, a new LoRA adapter on the language model only ──
dtype = torch.float16 if CFG["fp16"] else torch.float32
quant = (BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16,
                            bnb_4bit_use_double_quant=True) if CFG["quantize"] else None)
model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
    CFG["base_model"], dtype=dtype, device_map={"": RANK} if CUDA else None, attn_implementation="sdpa", quantization_config=quant)
PROJECTIONS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
modules = dict(model.named_modules())
targets = [n for n in modules if n.rsplit(".", 1)[-1] in PROJECTIONS and "visual" not in n]
n_layers = model.config.text_config.num_hidden_layers
assert len(targets) == 7 * n_layers, f"expected {7 * n_layers} language-model projections, found {len(targets)}"
expected = sum(CFG["lora"]["r"] * (modules[n].in_features + modules[n].out_features) for n in targets)
model.enable_input_require_grads()      # gradient checkpointing needs a gradient path from the inputs
from peft import PeftModel
model = PeftModel.from_pretrained(model, CFG["d3_lora_dir"], is_trainable=True)    # D3: today's 3B (c) as the start
trainable = [p for p in model.parameters() if p.requires_grad]
assert sum(p.numel() for p in trainable) == expected, f"{sum(p.numel() for p in trainable):,} LoRA parameters, not {expected:,}"
assert all(p.dtype == torch.float32 for p in trainable), "LoRA weights must be fp32 under fp16 mixed precision"
log(f"✓ Model: {'4-bit' if quant else dtype} on {WORLD} process(es); LoRA on {len(targets)} projections ({n_layers} layers), "
    f"{expected:,} parameters; vision tower untouched")

# ── D3: the head (D2a's decoder + FiLM from the SEG token + a 1-channel head) and the hooks (d3_head.py) ──
import sys
import torch.nn.functional as F
sys.path.insert(0, str(Path(__file__).resolve().parent))
from d3_head import D3Head, Capture, fuse, x6_of, mask_loss, SEG_TOKEN
CAPTURE = Capture(model)
assert CAPTURE.depths == (7, 15, 23, 31), CAPTURE.depths
D3_DEVICE = torch.device(f"cuda:{RANK}" if CUDA else "cpu")
_bcfg = model.get_base_model().config
d3_head = D3Head(c_vis=_bcfg.vision_config.hidden_size, d_lm=_bcfg.text_config.hidden_size)
_fresh = d3_head.load_d2a(torch.load(CFG["d3_decoder_file"], map_location="cpu", weights_only=False))
model.d3_head = d3_head.to(D3_DEVICE)     # a submodule: in the optimizer, and in every backward (see compute_loss)
log(f"✓ D3 head: D2a's decoder loaded; {len(_fresh)} new tensors (FiLM, 1-channel head); "
    f"{sum(p.numel() for p in d3_head.parameters()) / 1e6:.1f} M parameters, trained in fp32")

# 19 Nov: step 2b's fix. Every example that overflowed half precision did so at this one layer, the last block of the
# vision part; it runs in fp32, as step 2b tested, and the 4-bit layers keep the compute dtype they were given.
FP32_LAYER = "visual.blocks.31.mlp.down_proj"

def fp32_islands(model, names):
    """These modules run in fp32 with autocast off: their inputs, their fp16 weights and their 4-bit layers' compute
    (step 2b's function). Returns an undo."""
    undo, mods = [], dict(model.named_modules())
    for n in names:
        m = mods[n]

        def forward(*args, __orig=m.forward, **kwargs):
            with torch.autocast("cuda", enabled=False):
                args = tuple(a.float() if torch.is_tensor(a) and a.is_floating_point() else a for a in args)
                kwargs = {k: v.float() if torch.is_tensor(v) and v.is_floating_point() else v for k, v in kwargs.items()}
                return __orig(*args, **kwargs)

        m.forward = forward
        undo.append(lambda m=m: m.__dict__.pop("forward", None))
        for sub in m.modules():
            if hasattr(sub, "compute_dtype"):
                undo.append(lambda sub=sub, old=sub.compute_dtype: setattr(sub, "compute_dtype", old))
                sub.compute_dtype = torch.float32
            for p in sub.parameters(recurse=False):
                if p.is_floating_point() and p.dtype != torch.float32:
                    undo.append(lambda p=p, old=p.data: setattr(p, "data", old))
                    p.data = p.data.float()
    return lambda: [u() for u in reversed(undo)]

for mod in model.modules():           # as step 2b loaded it: no 4-bit layer switches its compute dtype to its input's
    if hasattr(mod, "compute_type_is_set"):
        mod.compute_type_is_set = True
islands = [n for n, _ in model.named_modules() if n.endswith(FP32_LAYER)]
assert len(islands) == 1, f"step 2b's layer {FP32_LAYER} was found {len(islands)} times"
fp32_islands(model, islands)
log(f"✓ Step 2b's fix: {islands[0]} runs in fp32")

# ── Batches: the chat template, the answer-only loss, and (b) the 7B's soft labels lined up with the answer tokens ──
processor = AutoProcessor.from_pretrained(CFG["base_model"])
tok = processor.tokenizer
MARKER = tok("<|im_start|>assistant\n", add_special_tokens=False)["input_ids"]
VISION_IDS = torch.tensor([tok.convert_tokens_to_ids(t) for t in ("<|image_pad|>", "<|vision_start|>", "<|vision_end|>")])
SEG_ID = tok.convert_tokens_to_ids(SEG_TOKEN)
assert SEG_ID is not None and SEG_ID != tok.unk_token_id and len(tok(SEG_TOKEN, add_special_tokens=False)["input_ids"]) == 1, SEG_ID
K = CFG["kd_topk"]

def mask_prompt(row):
    """No loss up to and including the last assistant header: the loss is on the answer only, as in the 7B's training."""
    ids = row.tolist()
    for start in range(len(ids) - len(MARKER), -1, -1):
        if ids[start:start + len(MARKER)] == MARKER:
            row[:start + len(MARKER)] = -100
            return row
    raise ValueError("no assistant turn in the sequence")

def content_of(x, n_images):
    if x["marked"]:                     # (c)'s options examples: the benchmark prompt, a picture in each '<image>' gap
        parts, content = x["marked"].split("<image>"), []
        for n, part in enumerate(parts):
            if part:
                content.append({"type": "text", "text": part})
            if n < len(parts) - 1:
                content.append({"type": "image"})
        return content
    return [{"type": "image"} for _ in range(n_images)] + [{"type": "text", "text": x["prompt"]}]

def collate(batch):
    texts, images = [], []
    for x in batch:
        imgs = [sized(Image.open(p).convert("RGB")) for p in x["images"]]
        messages = [{"role": "user", "content": content_of(x, len(imgs))},
                    {"role": "assistant", "content": [{"type": "text", "text": x["answer"]}]}]
        texts.append(processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=False))
        images += imgs
    out = processor(text=texts, images=images, padding=True, return_tensors="pt")
    labels = out["input_ids"].clone()
    labels[out["attention_mask"] == 0] = -100
    for row in labels:
        mask_prompt(row)
    assert not torch.isin(labels, VISION_IDS).any(), "image tokens in the loss"
    # The output layer (152k tokens) runs only from the token before the first answer token to the end (L0's saving)
    keep = labels.shape[1] - int((labels != -100).int().argmax(1).min()) + 1
    out["labels"], out["logits_to_keep"] = labels[:, -keep:], keep
    if batch[0]["kind"] == "seg":        # D3: the detail branch's input and the mask, at the size the 3B saw the photos
        assert len(batch) == 1, "D3 assumes one example per micro-batch"
        b_img, a_img = [sized(Image.open(p).convert("RGB")) for p in batch[0]["images"]]
        size = (a_img.height, a_img.width)
        out["d3_x6"] = x6_of(b_img, a_img, size)
        m = Image.open(batch[0]["mask"]).convert("L").resize((size[1], size[0]), Image.NEAREST)
        out["d3_mask"] = torch.from_numpy((np.asarray(m) > 0).astype(np.float32))[None, None]
        assert (out["input_ids"] == SEG_ID).any(), "the SEG token is missing from a drawing request"
    if MODE == "b":                     # the 7B's top-k per answer token; -1 where a row has none
        soft = [SOFT.get(x["eidx"]) if x["kind"] == "train" else None for x in batch]
        T = max([len(s[0]) for s in soft if s is not None], default=1)
        kd_target = torch.full((len(batch), T), -1, dtype=torch.long)
        kd_ids = torch.zeros((len(batch), T, K), dtype=torch.long)
        kd_logp = torch.zeros((len(batch), T, K), dtype=torch.float32)
        for b, s in enumerate(soft):
            if s is not None:
                n = len(s[0])
                kd_target[b, :n] = torch.from_numpy(s[0])
                kd_ids[b, :n] = torch.from_numpy(s[1])
                kd_logp[b, :n] = torch.from_numpy(s[2].astype(np.float32))
        out["kd_target"], out["kd_ids"], out["kd_logp"] = kd_target, kd_ids, kd_logp
    return out

def losses(logits, labels, kd=None, alpha=CFG["kd_alpha"]):
    """(loss, label loss, soft loss or None, soft tokens, misaligned tokens). logits[:, t] predicts labels[:, t + 1]."""
    logits, targets = logits[:, :-1].float(), labels[:, 1:]
    valid = targets != -100
    logp = torch.log_softmax(logits[valid], -1)
    tgt = targets[valid]
    ce = -logp.gather(1, tgt[:, None]).mean()
    if not kd:
        return ce, ce, None, 0, 0
    rows = valid.nonzero()[:, 0]
    pos = (valid.long().cumsum(1) - 1)[valid]          # each answer token's place in its row's answer
    kt = kd["kd_target"].to(tgt.device)
    inside = pos < kt.shape[1]
    has = torch.zeros_like(inside)
    has[inside] = kt[rows[inside], pos[inside]] >= 0
    r, p = rows[has], pos[has]
    aligned = kt[r, p] == tgt[has]
    misaligned = int((~aligned).sum())
    use = has.clone()
    use[has] = aligned
    if not use.any():
        return ce, ce, None, 0, misaligned
    r, p = rows[use], pos[use]
    p_t = torch.softmax(kd["kd_logp"].to(logp.device)[r, p], -1)         # the 7B's top-k, renormalised (temperature 1)
    s_lp = logp[use].gather(1, kd["kd_ids"].to(logp.device)[r, p])       # the 3B's log-probabilities of those tokens
    soft = -(p_t * s_lp).sum(-1).mean()
    return (1 - alpha) * ce + alpha * soft, ce, soft, int(use.sum()), misaligned

# Self-checks of the loss on hand-made numbers: a perfect student, the alignment guard, the weighting
_V = 6
_lab = torch.tensor([[-100, -100, 2, 3, 4]])
_lg = torch.full((1, 5, _V), -20.0)
for _t, _c in ((1, 2), (2, 3), (3, 4)):
    _lg[0, _t, _c] = 20.0
_kd = {"kd_target": torch.tensor([[2, 3, 4]]), "kd_ids": torch.tensor([[[2, 0], [3, 0], [4, 0]]]),
       "kd_logp": torch.tensor([[[0.0, -50.0]] * 3])}
_l, _ce, _soft, _n, _bad = losses(_lg, _lab, _kd)
assert _ce < 1e-6 and _soft < 1e-6 and _n == 3 and _bad == 0
_kd_bad = dict(_kd, kd_target=torch.tensor([[2, 5, 4]]))
assert losses(_lg, _lab, _kd_bad)[3:] == (2, 1)                 # the mismatched token gets no soft loss and is counted
_lg2 = torch.zeros((1, 5, _V))
_l2, _ce2, _soft2, _, _ = losses(_lg2, _lab, _kd)
assert abs(_l2 - (0.5 * _ce2 + 0.5 * _soft2)) < 1e-6 and abs(_ce2 - math.log(_V)) < 1e-5

probe = collate([longest])
log(f"✓ Longest example: {probe['input_ids'].shape[1]:,} tokens, {int(probe['image_grid_thw'].prod(1).sum()) // 4:,} of them "
    f"image tokens; the loss covers its last {probe['logits_to_keep'] - 1}; loss self-checks passed")

# ── Training: the 7B's recipe; every checkpoint goes to Hugging Face; a clean stop before Kaggle's limit ──
class Clock(TrainerCallback):
    """Times every optimizer step; past the time limit it saves (and so pushes) and stops."""
    def __init__(self):
        self.start = self.last = time.time()
        self.step_seconds = []
    def on_step_end(self, args, state, control, **kwargs):
        now = time.time()
        self.step_seconds.append(round(now - self.last, 1))
        self.last = now
        stop_flag = torch.tensor([1 if (now - self.start > CFG["time_limit_h"] * 3600 and state.global_step < state.max_steps) else 0], device=f"cuda:{RANK}" if CUDA else "cpu")
        if WORLD > 1 and torch.distributed.is_initialized():
            torch.distributed.broadcast(stop_flag, src=0)
        if int(stop_flag.item()) == 1:
            log(f"Time limit after step {state.global_step}: saving, pushing and stopping")
            control.should_save, control.should_training_stop = True, True
        return control

class PushToHub(TrainerCallback):
    """Each saved checkpoint goes to the adapter repo; Cell 2 restores the latest one in a new session."""
    def on_save(self, args, state, control, **kwargs):
        if MAIN:
            name = f"checkpoint-{state.global_step}"
            torch.save(model.d3_head.state_dict(), Path(args.output_dir) / name / "d3_head.pt")   # D3: the head with the adapter
            api.upload_folder(folder_path=str(Path(args.output_dir) / name), repo_id=CFG["adapter_repo"],
                              path_in_repo=f"{CFG['hub_dir']}/{name}", commit_message=f"L2 step 2 ({MODE}): {name}")
            log(f"✓ Pushed {name} to {CFG['adapter_repo']}/{CFG['hub_dir']}")

class StepOnCpu(Trainer):
    """As in L0 step 2: the batches waiting for a step stay on the CPU; training_step moves each to the GPU in turn."""
    def get_batch_samples(self, epoch_iterator, *args, **kwargs):
        to_cpu = ({k: (v.to("cpu", dtype) if k == "pixel_values" else v.cpu()) if torch.is_tensor(v) else v
                   for k, v in b.items()} for b in epoch_iterator)
        return super().get_batch_samples(to_cpu, *args, **kwargs)

class DistillTrainer(StepOnCpu):
    """The loss of `losses` (label loss, and in (b) the soft loss), averaged per micro-batch and over the accumulation."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.model_accepts_loss_kwargs = False       # so the Trainer averages our per-micro-batch loss over the accumulation
        self.parts, self.soft_tokens, self.misaligned = [], 0, 0
        self.d3_parts = []

    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
        labels = inputs.pop("labels")
        kd = {k: inputs.pop(k) for k in ("kd_target", "kd_ids", "kd_logp") if k in inputs}
        d3_x6, d3_mask = inputs.pop("d3_x6", None), inputs.pop("d3_mask", None)
        CAPTURE.clear()
        outputs = model(**inputs)
        loss, ce, soft, n_soft, bad = losses(outputs.logits, labels, kd or None)
        head = getattr(model, "module", model).d3_head
        if d3_x6 is not None:            # D3: draw the requested mask from this forward's vision features
            grid = inputs["image_grid_thw"]
            patch = CAPTURE.visual.patch_size
            H, W = int(grid[1, 1]) * patch, int(grid[1, 2]) * patch
            x6, tgt = d3_x6.to(D3_DEVICE), d3_mask.to(D3_DEVICE)
            if x6.shape[-2:] != (H, W):
                x6 = F.interpolate(x6, size=(H, W), mode="bilinear", align_corners=False)
                tgt = F.interpolate(tgt, size=(H, W), mode="nearest")
            maps = CAPTURE.maps(grid)
            seg = CAPTURE.seg_hidden(inputs["input_ids"], SEG_ID)
            logits_m = head([fuse(m[0], m[1]) for m in maps], x6, seg)
            ml, bce, dice = mask_loss(logits_m, tgt, D3C["w_bce"], D3C["w_dice"])
            loss = loss + ml
            self.d3_parts.append((bce, dice))
        else:                            # every head weight takes part in each backward (DDP), with a zero gradient
            loss = loss + 0.0 * sum(p.sum() for p in head.parameters())
        self.parts.append((float(ce.detach()), None if soft is None else float(soft.detach())))
        self.soft_tokens += n_soft
        self.misaligned += bad
        if self.misaligned > max(50, 0.01 * self.soft_tokens):
            raise RuntimeError(f"{self.misaligned} answer tokens don't match the 7B's: the soft labels are misaligned")
        return (loss, outputs) if return_outputs else loss

    def log(self, logs, *args, **kwargs):
        if self.parts:
            if self.d3_parts:
                logs["mask_bce"] = round(float(np.mean([b for b, _ in self.d3_parts])), 4)
                logs["mask_dice"] = round(float(np.mean([d for _, d in self.d3_parts])), 4)
                self.d3_parts = []
            logs["label_loss"] = round(float(np.mean([c for c, _ in self.parts])), 4)
            soft = [s for _, s in self.parts if s is not None]
            if soft:
                logs["soft_loss"] = round(float(np.mean(soft)), 4)
            self.parts = []
        super().log(logs, *args, **kwargs)

GLOBAL = WORLD * CFG["per_device_batch"] * CFG["grad_accum"]
steps = math.ceil(len(examples) / GLOBAL)
args = TrainingArguments(
    output_dir=CFG["output_dir"], num_train_epochs=1, per_device_train_batch_size=CFG["per_device_batch"],
    gradient_accumulation_steps=CFG["grad_accum"], learning_rate=CFG["lr"], adam_beta1=CFG["betas"][0], adam_beta2=CFG["betas"][1],
    weight_decay=CFG["weight_decay"], lr_scheduler_type="cosine", warmup_steps=math.ceil(CFG["warmup_ratio"] * steps), max_grad_norm=1.0,
    fp16=CFG["fp16"], gradient_checkpointing=True, gradient_checkpointing_kwargs={"use_reentrant": False}, logging_steps=1,
    save_strategy="steps", save_steps=CFG["save_steps"], save_total_limit=2, report_to="none", optim=CFG["optim"],
    dataloader_num_workers=CFG["workers"], remove_unused_columns=False, ddp_find_unused_parameters=False, seed=CFG["seed"])

clock = Clock()

# ── D3 score (19 Dec): rules 2 and 3 from drawn masks, instead of training; split across the processes ──
if CFG.get("d3_eval"):
    import ast as _ast
    import glob as _glob
    from scipy import ndimage as _ndi
    head = model.d3_head
    head.load_state_dict(torch.load(CFG["d3_head_file"], map_location=D3_DEVICE))
    head.eval()
    model.eval()
    PROMPTS = {"intact": "Segment the buildings that are unaffected by the disaster.",          # training's most common
               "damaged": "Classify and separate the partially affected buildings.",             # wording per class
               "destroyed": "Classify and separate the completely destroyed buildings."}

    def bdc_class(p):
        p = p.lower()
        if re.search(r"intact|undamaged|unharmed|survived|remain(?:ed)? (?:standing|intact)|no damage|not damaged", p):
            return "intact"
        if re.search(r"partial|moderate|incomplete|compromised|harmed|minor|major damage|some damage|slight", p):
            return "damaged"
        if re.search(r"destroy|demolish|collaps|obliterat|ruin|levell?ed|razed|devastat|total(?:ly)? (?:lost|wrecked)", p):
            return "destroyed"
        raise ValueError(f"no class in the question: {p!r}")

    def option_values(e):                 # as in l2-step4d
        o = e["options_list"]
        o = _ast.literal_eval(o) if isinstance(o, str) else o
        return [float(str(x).rstrip("%")) for x in o]

    def name_of(path):
        return Path(str(path).replace("\\", "/")).name

    def letters(text):
        t = str(text).upper().replace("THE ANSWER IS", "").replace("OPTION", "")
        return set(re.findall(r"[A-Z]", t))

    items = []
    for k, e in enumerate(res_entries):   # rule 3: the held-out scenes' building-mask requests, with their own wording
        if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical" or not held_out(e):
            continue
        gt = str(e.get("ground_truth", "")).replace("\\", "/")
        if gt.split("/")[1] not in D3C["mask_folders"]:
            continue
        imgs, mpath = images_of(e), resolve_image_path(gt)
        if None in imgs or len(imgs) != 2 or mpath is None:
            continue
        items.append({"set": "res", "id": f"res_{k}", "images": imgs, "prompt": prompt_of(e).strip(), "mask": mpath,
                      "class": gt.split("/")[1]})
    bench = json.load(open(next(iter(_glob.glob("/kaggle/input/**/benchmark_release.json", recursive=True))), encoding="utf-8"))
    bench_index = {}
    for p in _glob.glob("/kaggle/input/**/test_images/**/*.png", recursive=True):
        bench_index.setdefault(Path(p).name, p)
    n_fair = 0
    for i, e in enumerate(x for x in bench if x.get("task") == "Building Damage Counting"):   # rule 2, ids as in step 4d
        if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":
            continue
        values = option_values(e)
        if max(values) > 20:
            continue
        q = e.get("prompts", "")
        q = q[0] if isinstance(q, list) else q
        right = sorted(letters(e["ground_truth_option"]))[0]
        cls = bdc_class(q)
        n_fair += 1
        items.append({"set": "count", "id": f"building_damage_counting_{i}", "question": q, "class": cls,
                      "images": [bench_index.get(name_of(e[kk])) for kk in ("pre_image_path", "post_image_path")],
                      "prompt": PROMPTS[cls], "mask": None, "values": values, "truth_letter": right,
                      "truth_value": values["ABCDE".index(right)]})
    assert n_fair == 2002, f"{n_fair} fair questions, expected step 4d's 2,002"
    log(f"D3 score: {sum(x['set'] == 'res' for x in items):,} held-out drawing requests, {n_fair:,} counting questions")
    if SMOKE:
        items = [x for x in items if x["set"] == "res"][:12] + [x for x in items if x["set"] == "count"][:12]
    mine = items[RANK::WORLD]
    rows_out, t_eval = [], time.time()
    # Each item is written and flushed as soon as it is scored, so a crash keeps the work done (20 Dec: the first full run
    # lost 27 min to one unreadable photo, with nothing saved).
    fh = open(WORK / f"d3_score_rank{RANK}.jsonl", "w", encoding="utf-8")
    def keep(row):
        rows_out.append(row)
        fh.write(json.dumps(row) + "\n")
        fh.flush()
    for n, x in enumerate(mine):
        row = {k: v for k, v in x.items() if k not in ("images", "mask")}
        if None in x["images"]:
            row["missing"] = True
            keep(row)
            continue
        try:
            b_img, a_img = [sized(Image.open(p).convert("RGB")) for p in x["images"]]
        except OSError as err:   # an unreadable photo (tuscaloosa_tornado_00000278_pre, 20 Dec): no answer, counted wrong,
            row.update(missing=True, unreadable=str(err)[:160])   # as B3's and B6's scoring counted it
            keep(row)
            continue
        size = (a_img.height, a_img.width)
        ex = {"marked": None, "prompt": x["prompt"]}
        messages = [{"role": "user", "content": content_of(ex, 2)},
                    {"role": "assistant", "content": [{"type": "text", "text": SEG_TOKEN}]}]
        text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
        inputs = processor(text=[text], images=[b_img, a_img], padding=True, return_tensors="pt").to(D3_DEVICE)
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16, enabled=CUDA):
            CAPTURE.clear()
            model(**inputs)
            grid = inputs["image_grid_thw"]
            patch = CAPTURE.visual.patch_size
            H, W = int(grid[1, 1]) * patch, int(grid[1, 2]) * patch
            x6 = x6_of(b_img, a_img, size).to(D3_DEVICE)
            if x6.shape[-2:] != (H, W):
                x6 = F.interpolate(x6, size=(H, W), mode="bilinear", align_corners=False)
            maps = CAPTURE.maps(grid)
            seg = CAPTURE.seg_hidden(inputs["input_ids"], SEG_ID)
            logits = head([fuse(m[0], m[1]) for m in maps], x6, seg)
        pred = (logits[0, 0].float() > 0).cpu().numpy()
        lab, ncomp = _ndi.label(pred, structure=np.ones((3, 3)))
        parts = np.bincount(lab.ravel())[1:] if ncomp else np.zeros(0, int)
        row.update(pred_px=int(pred.sum()), number=int(ncomp), number_parts_50px=int((parts >= 50).sum()), H=H, W=W)
        if x["mask"] is not None:
            try:
                gt = np.asarray(Image.open(x["mask"]).convert("L").resize((W, H), Image.NEAREST)) > 0
                inter, union = int((pred & gt).sum()), int((pred | gt).sum())
                row.update(inter=inter, union=union, gt_px=int(gt.sum()), iou=(inter / union if union else 1.0))
            except OSError as err:   # an unreadable true mask: the request counts as missing for rule 3
                row.update(missing=True, unreadable=str(err)[:160])
        keep(row)
        if MAIN and n % 100 == 0:
            log(f"D3 score: {n:,}/{len(mine):,} on process 0, {(time.time() - t_eval) / 60:.1f} min")
    fh.close()
    print(f"[process {RANK}] D3 score: {len(rows_out):,} items in {(time.time() - t_eval) / 60:.1f} min, "
          f"{sum('unreadable' in r for r in rows_out)} unreadable", flush=True)
    raise SystemExit(0)

trainer = DistillTrainer(model=model, args=args, train_dataset=examples, data_collator=collate,
                         callbacks=[clock] + ([] if SMOKE else [PushToHub()]))
saved = sorted(Path(CFG["output_dir"]).glob("checkpoint-*"), key=lambda p: int(p.name.split("-")[1]))
resume = str(saved[-1]) if saved and not SMOKE else None
if resume:                               # D3: the head of that checkpoint (the adapter is the Trainer's to restore)
    model.d3_head.load_state_dict(torch.load(Path(resume) / "d3_head.pt", map_location=D3_DEVICE))
    log(f"✓ D3 head restored from {resume}")
log(f"⏳ Training {len(examples):,} examples in about {steps} optimizer steps of {GLOBAL}" + (f", continuing from {resume}" if resume else ""))
trainer.train(resume_from_checkpoint=resume)

# ── What the run did, for Cell 5; the finished adapter to {mode}/final ──
peak = torch.cuda.max_memory_allocated() / 1e9 if CUDA else 0.0
print(f"[process {RANK}] peak GPU memory {peak:.1f} GB", flush=True)
if MAIN:
    state = trainer.state
    complete = state.global_step >= state.max_steps
    if complete and not SMOKE:
        final = WORK / "final_adapter"
        trainer.model.save_pretrained(final)
        torch.save(model.d3_head.state_dict(), final / "d3_head.pt")
        api.upload_folder(folder_path=str(final), repo_id=CFG["adapter_repo"], path_in_repo=CFG["final_dir"],
                          commit_message=f"L2 step 2 ({MODE}): the finished adapter")
        log(f"✓ Pushed the finished adapter to {CFG['adapter_repo']}/{CFG['final_dir']}")
    per_example = clock.step_seconds[-1] / GLOBAL if clock.step_seconds else None
    summary = {
        "mode": MODE, "smoke_test": SMOKE, "examples": len(examples), "full_examples": sum(by_kind.values()), "by_kind": by_kind,
        "by_task": by_task, "soft_labels": len(SOFT), "teacher_answers": teacher_answers if MODE == "c" else None,
        "teacher_answers_worded_unlike_label": teacher_reworded if MODE == "c" else None,
        "soft_tokens_this_session": trainer.soft_tokens, "misaligned_tokens_this_session": trainer.misaligned,
        "global_step": state.global_step, "max_steps": state.max_steps, "complete": complete, "resumed_from": resume,
        "longest_tokens": int(probe["input_ids"].shape[1]), "peak_gpu_memory_gb_process0": round(peak, 2),
        "step_seconds": clock.step_seconds, "seconds_per_example": per_example and round(per_example, 2),
        "projected_full_hours": per_example and round(per_example * sum(by_kind.values()) / 3600, 1),
        "log_history": state.log_history,
        "versions": {p: version(p) for p in ("torch", "transformers", "peft", "accelerate")}}
    (WORK / f"train_summary{'_smoke' if SMOKE else ''}.json").write_text(json.dumps(summary, indent=1))
    log(f"✓ Step {state.global_step} of {state.max_steps}{' (complete)' if complete else ''}; "
        f"{per_example and round(per_example, 2)} s per example on the last step")
