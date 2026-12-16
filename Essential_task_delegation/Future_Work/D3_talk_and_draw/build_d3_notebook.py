"""D3 (17 Dec): build the training notebook. The 3B answers a drawing request with its SEG token, whose hidden state steers
D2a's decoder over the 3B's own vision features (d3_head.py, checked on a tiny random Qwen2.5-VL on the PC first).

Copies B3_B4_counting/b3_train/b3-train-3b-exact-counts.ipynb (acc1's copy of the 3B's training, untouched) and changes:
  - the start: today's 3B adapter (c/final) instead of a new LoRA; D2a's trained decoder for the head;
  - the data: the 10,160 building-mask requests of DisasterM3 (held-out scenes excluded) + a replay of 10,000 of the 3B's
    own examples, so it keeps answering; B3's exact counts off;
  - the loss: the 3B's answer loss + LISA's mask loss (2 x BCE + 0.5 x Dice) on the drawing requests;
  - learning rate 1e-4 (continuing from a trained adapter); Hugging Face folders d3-talk-draw/; the head saved with every
    checkpoint and restored on resume.
Run: python build_d3_notebook.py [--full] [--owner abrarmohammedtanzim]
"""
import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--full", action="store_true")
ap.add_argument("--owner", default="abrarmohammedtanzim")
args = ap.parse_args()
HERE = Path(__file__).resolve().parent
SOURCES = {"abrarmohammedtanzim": "b3_train", "abrar2222864642": "b3_train_acc2"}    # acc1, acc2: B3's copies with each account's inputs
assert args.owner in SOURCES, f"no B3 copy with {args.owner}'s inputs (token, the 7B's answers)"
SRC = HERE.parent / "B3_B4_counting" / SOURCES[args.owner]
nb = json.loads((SRC / "b3-train-3b-exact-counts.ipynb").read_text(encoding="utf-8"))
cells = nb["cells"]
HEAD = (HERE / "d3_head.py").read_text(encoding="utf-8")


def src(i):
    return "".join(cells[i]["source"])


def put(i, text):
    cells[i]["source"] = text.splitlines(keepends=True)
    if cells[i]["cell_type"] == "code":
        cells[i]["outputs"], cells[i]["execution_count"] = [], None


def swap(text, old, new):
    assert text.count(old) == 1, f"expected once: {old[:70]!r} ({text.count(old)})"
    return text.replace(old, new)


D3CFG = ('"d3": {"seg_token": "<|quad_start|>", "replay": 10000, "w_bce": 2.0, "w_dice": 0.5,\n'
         '           "mask_folders": ["train_building_intact_mask", "train_building_damaged_mask", "train_building_destroyed_mask"]},\n')

# ── Cell 0: what this run is ──
put(0, """# Future work D3 · One model that answers and draws (GPU T4 x2)

**What:** our 3B (today's adapter, option (c)) learns to answer a drawing request ("segment the destroyed buildings") with a single grounding token, `<|quad_start|>`, already in Qwen2.5-VL's vocabulary. The last hidden state at that token steers a damage-map decoder through a FiLM scale-and-shift per depth (zero at the start); the decoder draws the mask from the 3B's **own** vision features of the before- and after-photo (blocks 7, 15, 23, 31, caught by hooks in the same forward pass). The decoder starts from D2a's trained one (`d2a/D2a/final_model.pth`) with a new 1-channel head. LISA-style (Lai et al., CVPR 2024). Code: `Future_Work/D3_talk_and_draw/d3_head.py`, checked on a tiny random Qwen2.5-VL first (features restored in image order for two photos, gradients to the head, FiLM and the language model).

**Data:** DisasterM3's 10,160 building-mask requests (intact, damaged, destroyed; optical; the 1-in-20 held-out scenes excluded) + a replay of 10,000 of the 3B's own training examples, so it keeps answering. Everything else is option (c)'s recipe: 4-bit 3B, LoRA r 64 on the language model (continued from `c/final`), the fp32 vision-layer fix, global batch 256, about 79 optimizer steps; learning rate 1e-4.

**Loss:** the 3B's answer loss on every example + LISA's mask loss (2 x binary cross-entropy + 0.5 x Dice) on the drawing requests. Fixed before the run.

**The rule (D3's README, fixed before the run):** (1) the six tasks: the mean of six at most 1 point below 43.74%; (2) counting with no options, from the drawn mask (8-connected parts), beats the blind rule's 40.9% beyond chance (exact McNemar, p < 0.05) on the 2,002 fair questions; (3) referring segmentation gIoU and cIoU reported. Scored by a separate notebook after training.

**Expectation (17 Dec, before the smoke test):** in D3's README.

`SMOKE_TEST = True` first (96 examples, 12 steps), then the full run; it resumes from Hugging Face (`d3-talk-draw/`) across sessions.
""")

# ── Cell 2: configuration, and the two starting points downloaded before the training processes start ──
c = src(2)
_smoke_line = next(l for l in c.splitlines() if l.startswith("SMOKE_TEST = "))
c = swap(c, _smoke_line, f"SMOKE_TEST = {not args.full}             # D3: smoke first; then the full run (auto-resumes from HF)")
c = swap(c, "ADD_EXACT_COUNTS = True        # B3 change: append exact number-answer count questions (no options)",
         "ADD_EXACT_COUNTS = False       # D3: B3's exact counts off")
c = swap(c, 'WORK = Path("/kaggle/working/B3-train-exact-counts")', 'WORK = Path("/kaggle/working/D3-talk-draw")')
c = swap(c, '"task": f"L2 step 2: train the 3B, option ({MODE})", "mode": MODE, "smoke_test": SMOKE_TEST,',
         '"task": "D3: the 3B answers and draws (from option c)", "mode": MODE, "smoke_test": SMOKE_TEST,')
c = swap(c, '"hub_dir": "b3-exact-count/checkpoints", "final_dir": "b3-exact-count/final",',
         '"hub_dir": "d3-talk-draw/checkpoints", "final_dir": "d3-talk-draw/final",\n    ' + D3CFG)
c = swap(c, '"lr": 2e-4,', '"lr": 1e-4,')
c = swap(c, 'path_in_repo="b3-exact-count/config.json"', 'path_in_repo="d3-talk-draw/config.json"')
c = swap(c, 'base = snapshot_download(CFG["base_model"], token=os.environ["HF_TOKEN"])    # both processes load from this cache\n',
         'base = snapshot_download(CFG["base_model"], token=os.environ["HF_TOKEN"])    # both processes load from this cache\n'
         '# D3: the two starting points, downloaded once here; train.py reads their paths from config.json\n'
         'from huggingface_hub import hf_hub_download\n'
         'CFG["d3_lora_dir"] = str(Path(snapshot_download(CFG["adapter_repo"], allow_patterns=["c/final/*"], token=os.environ["HF_TOKEN"])) / "c" / "final")\n'
         'CFG["d3_decoder_file"] = hf_hub_download(CFG["adapter_repo"], "d2a/D2a/final_model.pth", token=os.environ["HF_TOKEN"])\n'
         '(WORK / "config.json").write_text(json.dumps(CFG, indent=1), encoding="utf-8")\n'
         'assert (Path(CFG["d3_lora_dir"]) / "adapter_config.json").exists(), CFG["d3_lora_dir"]\n')
# Smoke 3 (17 Dec): 96 examples = 12 optimizer steps. Smokes 1 and 2 had 2 steps, both skipped by fp16's loss scaler
# (grad norm nan, learning rate still 0), too few to see whether the scale settles.
c = swap(c, '"smoke_examples": 16,', '"smoke_examples": 96,')
put(2, c)

# ── Cell 3: the training script ──
c = src(3)
c = swap(c, "pick = rng.sample(special, min(8, len(special)))", "pick = rng.sample(special, min(48, len(special)))")
c = swap(c, "eligible_entries = [e for e in raw if eligible(e)]",
         "eligible_entries = [e for e in raw if eligible(e)]\n"
         "res_entries = [e for e in raw if e.get(\"task\") == \"Referring Expression Segmentation\"]   # D3: the drawing requests")
c = swap(c, 'by_kind = dict(Counter(x["kind"] for x in examples))',
         '# ── D3: the building-mask requests and a replay of the 3B\'s own examples ──\n'
         'D3C = CFG["d3"]\n'
         'rng_d3 = random.Random(CFG["seed"])\n'
         'seg_examples, skipped = [], Counter()\n'
         'for e in res_entries:\n'
         '    if (e.get("post_image_type") or e.get("image_type") or "Optical") != "Optical":\n'
         '        skipped["not optical"] += 1\n'
         '        continue\n'
         '    if held_out(e):\n'
         '        skipped["held out"] += 1\n'
         '        continue\n'
         '    gt = str(e.get("ground_truth", "")).replace("\\\\", "/")\n'
         '    if gt.split("/")[1] not in D3C["mask_folders"]:\n'
         '        skipped["not a building mask"] += 1\n'
         '        continue\n'
         '    imgs, mask = images_of(e), resolve_image_path(gt)\n'
         '    if None in imgs or len(imgs) != 2 or mask is None:\n'
         '        skipped["file missing"] += 1\n'
         '        continue\n'
         '    seg_examples.append({"eidx": -1, "images": imgs, "marked": None, "prompt": prompt_of(e).strip(),\n'
         '                         "answer": D3C["seg_token"], "task": "Referring Expression Segmentation", "kind": "seg", "mask": mask})\n'
         'replay = rng_d3.sample(examples, min(D3C["replay"], len(examples)))\n'
         'examples = replay + seg_examples\n'
         'log(f"D3: {len(seg_examples):,} building-mask requests (skipped: {dict(skipped)}) + a replay of {len(replay):,} of the 3B\'s examples")\n'
         'assert len(seg_examples) > 9000, f"only {len(seg_examples)} drawing requests: are the masks attached?"\n'
         'by_kind = dict(Counter(x["kind"] for x in examples))')
c = swap(c, 'special = [x for x in examples if x["kind"] in ("options", "exact_count")]',
         'special = [x for x in examples if x["kind"] in ("options", "exact_count", "seg")]')
c = swap(c, 'model = get_peft_model(model, LoraConfig(r=CFG["lora"]["r"], lora_alpha=CFG["lora"]["alpha"], lora_dropout=CFG["lora"]["dropout"],\n'
            '                                         target_modules=targets, bias="none", task_type="CAUSAL_LM"))',
         'from peft import PeftModel\n'
         'model = PeftModel.from_pretrained(model, CFG["d3_lora_dir"], is_trainable=True)    # D3: today\'s 3B (c) as the start')
c = swap(c, '    f"{expected:,} parameters; vision tower untouched")\n',
         '    f"{expected:,} parameters; vision tower untouched")\n\n'
         '# ── D3: the head (D2a\'s decoder + FiLM from the SEG token + a 1-channel head) and the hooks (d3_head.py) ──\n'
         'import sys\n'
         'import torch.nn.functional as F\n'
         'sys.path.insert(0, str(Path(__file__).resolve().parent))\n'
         'from d3_head import D3Head, Capture, fuse, x6_of, mask_loss, SEG_TOKEN\n'
         'CAPTURE = Capture(model)\n'
         'assert CAPTURE.depths == (7, 15, 23, 31), CAPTURE.depths\n'
         'D3_DEVICE = torch.device(f"cuda:{RANK}" if CUDA else "cpu")\n'
         '_bcfg = model.get_base_model().config\n'
         'd3_head = D3Head(c_vis=_bcfg.vision_config.hidden_size, d_lm=_bcfg.text_config.hidden_size)\n'
         '_fresh = d3_head.load_d2a(torch.load(CFG["d3_decoder_file"], map_location="cpu", weights_only=False))\n'
         'model.d3_head = d3_head.to(D3_DEVICE)     # a submodule: in the optimizer, and in every backward (see compute_loss)\n'
         'log(f"✓ D3 head: D2a\'s decoder loaded; {len(_fresh)} new tensors (FiLM, 1-channel head); "\n'
         '    f"{sum(p.numel() for p in d3_head.parameters()) / 1e6:.1f} M parameters, trained in fp32")\n')
c = swap(c, 'VISION_IDS = torch.tensor([tok.convert_tokens_to_ids(t) for t in ("<|image_pad|>", "<|vision_start|>", "<|vision_end|>")])',
         'VISION_IDS = torch.tensor([tok.convert_tokens_to_ids(t) for t in ("<|image_pad|>", "<|vision_start|>", "<|vision_end|>")])\n'
         'SEG_ID = tok.convert_tokens_to_ids(SEG_TOKEN)\n'
         'assert SEG_ID is not None and SEG_ID != tok.unk_token_id and len(tok(SEG_TOKEN, add_special_tokens=False)["input_ids"]) == 1, SEG_ID')
c = swap(c, '    out["labels"], out["logits_to_keep"] = labels[:, -keep:], keep\n',
         '    out["labels"], out["logits_to_keep"] = labels[:, -keep:], keep\n'
         '    if batch[0]["kind"] == "seg":        # D3: the detail branch\'s input and the mask, at the size the 3B saw the photos\n'
         '        assert len(batch) == 1, "D3 assumes one example per micro-batch"\n'
         '        b_img, a_img = [sized(Image.open(p).convert("RGB")) for p in batch[0]["images"]]\n'
         '        size = (a_img.height, a_img.width)\n'
         '        out["d3_x6"] = x6_of(b_img, a_img, size)\n'
         '        m = Image.open(batch[0]["mask"]).convert("L").resize((size[1], size[0]), Image.NEAREST)\n'
         '        out["d3_mask"] = torch.from_numpy((np.asarray(m) > 0).astype(np.float32))[None, None]\n'
         '        assert (out["input_ids"] == SEG_ID).any(), "the SEG token is missing from a drawing request"\n')
c = swap(c, '        self.parts, self.soft_tokens, self.misaligned = [], 0, 0\n',
         '        self.parts, self.soft_tokens, self.misaligned = [], 0, 0\n'
         '        self.d3_parts = []\n')
c = swap(c, '        outputs = model(**inputs)\n        loss, ce, soft, n_soft, bad = losses(outputs.logits, labels, kd or None)\n',
         '        d3_x6, d3_mask = inputs.pop("d3_x6", None), inputs.pop("d3_mask", None)\n'
         '        CAPTURE.clear()\n'
         '        outputs = model(**inputs)\n'
         '        loss, ce, soft, n_soft, bad = losses(outputs.logits, labels, kd or None)\n'
         '        head = getattr(model, "module", model).d3_head\n'
         '        if d3_x6 is not None:            # D3: draw the requested mask from this forward\'s vision features\n'
         '            grid = inputs["image_grid_thw"]\n'
         '            patch = CAPTURE.visual.patch_size\n'
         '            H, W = int(grid[1, 1]) * patch, int(grid[1, 2]) * patch\n'
         '            x6, tgt = d3_x6.to(D3_DEVICE), d3_mask.to(D3_DEVICE)\n'
         '            if x6.shape[-2:] != (H, W):\n'
         '                x6 = F.interpolate(x6, size=(H, W), mode="bilinear", align_corners=False)\n'
         '                tgt = F.interpolate(tgt, size=(H, W), mode="nearest")\n'
         '            maps = CAPTURE.maps(grid)\n'
         '            seg = CAPTURE.seg_hidden(inputs["input_ids"], SEG_ID)\n'
         '            logits_m = head([fuse(m[0], m[1]) for m in maps], x6, seg)\n'
         '            ml, bce, dice = mask_loss(logits_m, tgt, D3C["w_bce"], D3C["w_dice"])\n'
         '            loss = loss + ml\n'
         '            self.d3_parts.append((bce, dice))\n'
         '        else:                            # every head weight takes part in each backward (DDP), with a zero gradient\n'
         '            loss = loss + 0.0 * sum(p.sum() for p in head.parameters())\n')
c = swap(c, '            logs["label_loss"]', '            if self.d3_parts:\n'
         '                logs["mask_bce"] = round(float(np.mean([b for b, _ in self.d3_parts])), 4)\n'
         '                logs["mask_dice"] = round(float(np.mean([d for _, d in self.d3_parts])), 4)\n'
         '                self.d3_parts = []\n'
         '            logs["label_loss"]')
c = swap(c, '            name = f"checkpoint-{state.global_step}"\n',
         '            name = f"checkpoint-{state.global_step}"\n'
         '            torch.save(model.d3_head.state_dict(), Path(args.output_dir) / name / "d3_head.pt")   # D3: the head with the adapter\n')
c = swap(c, 'resume = str(saved[-1]) if saved and not SMOKE else None\n',
         'resume = str(saved[-1]) if saved and not SMOKE else None\n'
         'if resume:                               # D3: the head of that checkpoint (the adapter is the Trainer\'s to restore)\n'
         '    model.d3_head.load_state_dict(torch.load(Path(resume) / "d3_head.pt", map_location=D3_DEVICE))\n'
         '    log(f"✓ D3 head restored from {resume}")\n')
c = swap(c, '        trainer.model.save_pretrained(final)\n',
         '        trainer.model.save_pretrained(final)\n'
         '        torch.save(model.d3_head.state_dict(), final / "d3_head.pt")\n')
put(3, c)

# ── Cell 4: d3_head.py beside train.py ──
c = src(4)
c = swap(c, 'shutil.copy("/kaggle/working/B3-train.py", WORK / "train.py")      # train.py reads config.json from its own folder',
         'shutil.copy("/kaggle/working/B3-train.py", WORK / "train.py")      # train.py reads config.json from its own folder\n'
         '(WORK / "d3_head.py").write_text(D3_HEAD_SOURCE, encoding="utf-8")      # D3: imported by train.py')
put(4, c)
head_cell = {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
             "source": ["# ── Cell 3b (D3): the head's code, written beside train.py by Cell 4 (Future_Work/D3_talk_and_draw/d3_head.py) ──\n",
                        f"D3_HEAD_SOURCE = {HEAD!r}\n", "print(f'✓ d3_head.py: {len(D3_HEAD_SOURCE):,} characters')\n"]}
cells.insert(4, head_cell)

nb["cells"] = cells
out = HERE / f"d3_train_{args.owner}"
out.mkdir(exist_ok=True)
(out / "d3-train-talk-draw.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
meta = json.loads((SRC / "kernel-metadata.json").read_text(encoding="utf-8"))
meta.update(id=f"{args.owner}/d3-train-talk-draw", title="d3-train-talk-draw", code_file="d3-train-talk-draw.ipynb")
(out / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"wrote {out} ({'full' if args.full else 'smoke'})")
