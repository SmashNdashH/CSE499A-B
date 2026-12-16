"""D2b: D2a's notebook with the encoder fine-tuned by LoRA, warm-started from D2a's trained decoder (15 Dec).

Run: python build_d2b_notebook.py --seed 42 --owner tamannamou123 --hours 10.5 --epochs 3 [--full]
     (writes d2b/seed<N>_<owner>/ with the notebook and its kernel-metadata.json; default is the smoke test)

Copies d2a/seed42/d2a-vlm-backbone-frozen-seed42.ipynb (untouched) and changes only:
  - the config: run name D2b / D2bs7, LoRA rank 16, the epoch budget, two learning rates, the warm start, its own
    Hugging Face folder d2b/<run>/, a checkpoint push after every epoch;
  - the encoder cell: LoRA on every block's attention (qkv, proj), gradient checkpointing, features with gradients;
  - the model cell: two learning rates (decoder, LoRA), the warm start from d2a/<run>/final_model.pth, and a
    self-check of one training step at the full 4 x 784 px batch (memory and projected epoch time).
Data, sampler, loss, training loop and the E-protocol evaluation are D2a's (= R11's), unchanged.
"""
import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=42)
ap.add_argument("--owner", default="tamannamou123")
ap.add_argument("--hours", type=float, default=10.5)
ap.add_argument("--epochs", type=int, default=3)
ap.add_argument("--full", action="store_true")
args = ap.parse_args()
assert args.seed in (42, 7), "D2a's trained decoders exist for seeds 42 and 7 (and 123, reported only)"

HERE = Path(__file__).parent
EXP = "D2b" if args.seed == 42 else f"D2bs{args.seed}"
D2A_RUN = "D2a" if args.seed == 42 else f"D2as{args.seed}"
nb = json.loads((HERE / "d2a" / "seed42" / "d2a-vlm-backbone-frozen-seed42.ipynb").read_text(encoding="utf-8"))
cells = nb["cells"]


def src(i):
    return "".join(cells[i]["source"])


def put(i, text):
    cells[i]["source"] = text.splitlines(keepends=True)
    if cells[i]["cell_type"] == "code":           # a markdown cell must not get an "outputs" key (papermill fails on it)
        cells[i]["outputs"] = []
        cells[i]["execution_count"] = None


def swap(text, old, new):
    assert text.count(old) == 1, f"expected once: {old[:80]!r} ({text.count(old)})"
    return text.replace(old, new)


# ── Cell 0: what this run is ──
put(0, f"""# Future work D2b · The VLM's eyes as the damage map's encoder, fine-tuned with LoRA (GPU T4), seed {args.seed} ({EXP})

**What:** D2a's network (Qwen2.5-VL-3B's vision encoder reading the before- and after-photo, four depths fused as [before, after, |after - before|], a DPT-style decoder and a ResNet-18 detail branch), with the encoder **fine-tuned by LoRA** (rank 16, alpha 32, on every one of the 32 blocks' attention: `qkv` and `proj`). The encoder's own weights stay frozen; only the LoRA weights, the decoder and the detail branch train.

**Warm start (changed from D2's README, 15 Dec):** the README planned D2b as D2a's notebook with LoRA, trained from scratch for 15 epochs. Back-propagating through the encoder makes an epoch several times D2a's 90 minutes, so 15 epochs would take about 70 GPU hours per seed, more than the five accounts have before the 19 Dec reset. Instead D2b starts from **D2a's trained decoder** (`d2a/{D2A_RUN}/final_model.pth`, same seed), with the LoRA weights at zero, so its first step is exactly D2a's model, and fine-tunes for **{args.epochs} epochs** (the budget, stated). This is the two-stage recipe of LP-FT (Kumar et al., ICLR 2022: train the head on frozen features first, then fine-tune), which keeps the pretrained features from being distorted early. It also makes D2b against D2a a clean ablation: the only addition is the encoder's fine-tuning.

**Learning rates:** LoRA 1e-4 (D2a's rate, for the new weights); decoder and detail branch 2e-5 (already trained). Cosine over the {args.epochs} epochs, AdamW, as D2a.

**Everything else is D2a's (= R11's), unchanged:** the 6,443 pairs and the split, the damage-favouring sampler, the focal Tversky loss (0.3 / 0.7 / 2) with Lovász (0.4) for the last 20% of epochs, 784 px crops, batch 4 with 2-step accumulation, the E-protocol evaluation (645 validation images, full resolution, single view and 8-view TTA), the last block's MLP in full precision. New: gradient checkpointing in the encoder (memory), a checkpoint push to Hugging Face (`d2b/{EXP}/`) after every epoch, as an epoch is long.

**The rule (D2's README, fixed before D2a's run, unchanged):** against R11 with TTA on the 605 clean validation pairs (0.2692 destroyed IoU, 0.5805 mIoU), destroyed IoU must rise by more than 0.013, on both seeds or their mean, with mIoU at most 0.005 lower. Then, in the hybrid map, D2b in the U-Net's place on xBD photos must beat E9's 0.3905 by at least 0.005, then the test pairs once. D2b against D2a (same seed, same measure) is reported beside it.

**Expectation (written 15 Dec, before the smoke test):** D2a scored 0.3628 / 0.3538 destroyed IoU (seeds 42 / 7) on the 605 clean pairs with TTA, its whole gain on the sharper photos; on xBD photos it was level with R11 (0.429 to 0.434 against 0.436). Fine-tuning should help most where 14 px patches blur small buildings, the xBD photos. I expect D2b at 0.35 to 0.39 (step 1 passes again), xBD photos 0.43 to 0.45, and the hybrid at 0.388 to 0.396, so step 2 (0.3955 needed) passes only at the top of that range. A drop below D2a would mean three epochs overfit or distort the features.

**Run:** `SMOKE_TEST = True` first (one tiny epoch at 280 px, plus one training step at the full 4 x 784 px batch: memory and projected epoch time), then the full run; it resumes from Hugging Face across sessions.
""")

# ── Cell 1: remove torchao before anything imports it ──
c = src(1)
c = swap(c, "import os, sys, subprocess\n",
         "import os, sys, subprocess\nimport importlib.util\n\n"
         "# D2b: peft refuses Kaggle's torchao 0.10 (\"incompatible version of torchao\": the first smoke test, 15 Dec; L0's merge,\n"
         "# 26 Oct). Nothing here uses torchao, so it is removed before anything imports it, as in the 3B's notebooks.\n"
         "subprocess.run([sys.executable, \"-m\", \"pip\", \"uninstall\", \"-y\", \"-q\", \"torchao\"], check=False)\n")
put(1, c)

# ── Cell 2: configuration ──
c = src(2)
c = swap(c, 'EXPERIMENT = "D2a"            # D2a: the frozen VLM encoder (seed 42); D2as7: seed 7',
         f'EXPERIMENT = "{EXP}"            # D2b: D2a fine-tuned with LoRA (seed 42); D2bs7: seed 7')
c = swap(c, "SMOKE_TEST = False", f"SMOKE_TEST = {not args.full}")
_d2b = ('use_sampler=True, in_channels=6, arch="VLM", encoder="qwen2.5-vl-3b-lora16", crop=784, batch=4, accum=2, '
        f'epochs={args.epochs}, lr=1e-4, lr_decoder=2e-5, lora_r=16')
c = swap(c, '    "D2as7": dict(use_sampler=True, in_channels=6, arch="VLM", encoder="qwen2.5-vl-3b-frozen", crop=784, batch=4, accum=2, epochs=15, seed=7),\n',
         '    "D2as7": dict(use_sampler=True, in_channels=6, arch="VLM", encoder="qwen2.5-vl-3b-frozen", crop=784, batch=4, accum=2, epochs=15, seed=7),\n'
         f'    # D2b (15 Dec): D2a with the encoder fine-tuned by LoRA, warm-started from D2a\'s trained decoder (same seed)\n'
         f'    "D2b": dict({_d2b}, warm_start="d2a/D2a/final_model.pth"),\n'
         f'    "D2bs7": dict({_d2b}, warm_start="d2a/D2as7/final_model.pth", seed=7),\n')
c = swap(c, "VAL_EVERY_N_EPOCHS = 2 ", "VAL_EVERY_N_EPOCHS = 1 ")
c = swap(c, "TIME_LIMIT_HOURS = 10.5", f"TIME_LIMIT_HOURS = {args.hours}")
c = swap(c, 'HF_PREFIX = f"d2a/{EXPERIMENT}/"', 'HF_PREFIX = f"d2b/{EXPERIMENT}/"')
put(2, c)

# ── Cell 7b: the encoder with LoRA ──
c = src(13)
c = swap(c, "# ── Cell 7b (D2a): Qwen2.5-VL-3B's vision encoder, frozen, and the change network on its features ──",
         "# ── Cell 7b (D2b): Qwen2.5-VL-3B's vision encoder with LoRA, and the change network on its features ──")
c = swap(c, "_m.forward = _fp32_forward\n",
         "_m.forward = _fp32_forward\n\n"
         "# D2b: LoRA on every block's attention (qkv and proj); the encoder's own weights stay frozen. LoRA's B starts at zero,\n"
         "# so before training the encoder computes exactly what D2a's frozen encoder did.\n"
         "assert importlib.util.find_spec(\"torchao\") is None, \"torchao is still installed (Cell 1 removes it): peft would refuse it\"\n"
         "from peft import LoraConfig, inject_adapter_in_model\n"
         "from peft.tuners.lora import LoraLayer\n"
         "VIS = inject_adapter_in_model(LoraConfig(r=CFG[\"lora_r\"], lora_alpha=2 * CFG[\"lora_r\"], lora_dropout=0.0,\n"
         "                                         target_modules=r\".*blocks\\.\\d+\\.attn\\.(qkv|proj)\"), VIS)\n"
         "LORA = [m for m in VIS.modules() if isinstance(m, LoraLayer)]\n"
         "assert len(LORA) == 2 * len(VIS.blocks), f\"{len(LORA)} LoRA layers for {len(VIS.blocks)} blocks\"\n"
         "for _n, _p in VIS.named_parameters():\n"
         "    if \"lora_\" in _n:\n"
         "        _p.data = _p.data.float()          # the trained weights in full precision; autocast computes in half\n"
         "        _p.requires_grad_(True)\n"
         "VIS.gradient_checkpointing_enable(gradient_checkpointing_kwargs={\"use_reentrant\": False})   # memory: recompute each block\n")
c = swap(c, "@torch.no_grad()\ndef vlm_features(x6):\n", "def vlm_features(x6):                 # D2b: with gradients (to the LoRA weights)\n")
c = swap(c, "    b, _, h, w = x6.shape\n    gh, gw = h // PATCH, w // PATCH\n    raw = ",
         "    _CAPTURED.clear()                   # D2b: checkpointing re-runs blocks in the backward pass, which refills it\n"
         "    b, _, h, w = x6.shape\n    gh, gw = h // PATCH, w // PATCH\n    raw = ")
c = swap(c, "    # The encoder is not a submodule: it isn't trained and stays out of the checkpoints.\n",
         "    # The encoder is not a submodule (its 670 M frozen weights stay out of the checkpoints); D2b registers only its\n"
         "    # LoRA weights here, so they train, are saved, and resume with the rest.\n")
c = swap(c, "        self.head = nn.Conv2d(64, NUM_CLASSES, 1)\n",
         "        self.head = nn.Conv2d(64, NUM_CLASSES, 1)\n"
         "        self.lora = nn.ModuleList([nn.ModuleList([m.lora_A, m.lora_B]) for m in LORA])\n\n"
         "    def train(self, mode=True):\n"
         "        super().train(mode)\n"
         "        VIS.train(mode)                 # gradient checkpointing runs only in training mode (the encoder has no dropout)\n"
         "        return self\n")
c = swap(c, "_ = vlm_features(_x)\n", "with torch.no_grad():\n    _ = vlm_features(_x)\n")
c = swap(c, "M parameters, frozen; depths {DEPTHS}; \"\n",
         "M parameters, frozen, + LoRA on {len(LORA)} layers \"\n"
         "      f\"({sum(p.numel() for m in LORA for p in list(m.lora_A.parameters()) + list(m.lora_B.parameters())) / 1e6:.2f} M); depths {DEPTHS}; \"\n")
put(13, c)

# ── Cell 8: two learning rates, the warm start, the full-batch self-check ──
c = src(14)
c = swap(c, '    optimizer = torch.optim.AdamW(model.parameters(), lr=CFG["lr"], weight_decay=CFG["weight_decay"])\n',
         '    _lora_p = [p for n, p in model.named_parameters() if n.startswith("lora.")]\n'
         '    _rest_p = [p for n, p in model.named_parameters() if not n.startswith("lora.")]\n'
         '    optimizer = torch.optim.AdamW([{"params": _rest_p, "lr": CFG["lr_decoder"]}, {"params": _lora_p, "lr": CFG["lr"]}],\n'
         '                                  weight_decay=CFG["weight_decay"])   # D2b: the trained decoder slower, the new LoRA at D2a\'s rate\n')
c = swap(c, '''    else:
        print(f"✓ Fresh start: {CFG['arch']}({CFG['encoder']}), {CFG['in_channels']} input channels, "
              f"{sum(p.numel() for p in model.parameters())/1e6:.1f}M params")
''', '''    else:
        # D2b: warm start from D2a's trained decoder and detail branch (same seed); LoRA stays at zero
        _sd = torch.load(hf_hub_download(HF_REPO_ID, CFG["warm_start"], token=hf_token()), map_location=DEVICE, weights_only=False)
        _res = model.load_state_dict(_sd, strict=False)
        assert not _res.unexpected_keys and _res.missing_keys and all(k.startswith("lora.") for k in _res.missing_keys), _res
        print(f"✓ Warm start from {HF_REPO_ID}/{CFG['warm_start']}: {len(_sd)} tensors loaded; "
              f"{len(_res.missing_keys)} LoRA tensors start at their initial values (B = 0)")
''')
c = swap(c, '''    _xb = torch.randn(2, 6, CFG["crop"], CFG["crop"], device=DEVICE)
    model.train()
    with torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
        _out = model(_xb)
    assert _out.shape == (2, NUM_CLASSES, CFG["crop"], CFG["crop"]) and torch.isfinite(_out).all(), _out.shape
    _out.float().mean().backward()
    optimizer.zero_grad(set_to_none=True)
''', '''    # D2b: one training step at the full run's batch (4 x 784 px, even in the smoke test): memory, LoRA gradients, and
    # the projected epoch time from 3 timed steps
    model.train()
    torch.cuda.reset_peak_memory_stats()
    _xb = torch.randn(4, 6, 784, 784, device=DEVICE)
    _times = []
    for _i in range(4):
        torch.cuda.synchronize()
        _t = time.time()
        with torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
            _out = model(_xb)
        assert _out.shape == (4, NUM_CLASSES, 784, 784) and torch.isfinite(_out).all(), _out.shape
        _out.float().mean().backward()
        torch.cuda.synchronize()
        _times.append(time.time() - _t)
        if _i == 0:
            assert all(m.lora_B["default"].weight.grad is not None for m in LORA), "LoRA weights got no gradient"
        optimizer.zero_grad(set_to_none=True)
    _step = sum(_times[1:]) / 3
    _full_pairs = 5798 if SMOKE_TEST else len(train_pairs)   # 6,443 pairs less the 645 for validation
    print(f"✓ D2b full-batch step: {_step:.1f} s for 4 pairs; peak GPU memory {torch.cuda.max_memory_allocated() / 1e9:.1f} GB; "
          f"projected epoch ({_full_pairs:,} pairs): {_full_pairs / 4 * _step / 3600:.2f} h")
    _xb = torch.randn(2, 6, CFG["crop"], CFG["crop"], device=DEVICE)
    with torch.amp.autocast("cuda", enabled=DEVICE.type == "cuda"):
        _out = model(_xb)
''')
c = swap(c, 'print(f"✓ D2a: output {tuple(_out.shape)}, finite;', 'print(f"✓ D2b: output {tuple(_out.shape)}, finite;')
c = swap(c, 'peak GPU memory after one step at batch 2: ', 'peak GPU memory so far: ')
put(14, c)

# ── Kernel folder ──
nb["cells"] = cells
folder = HERE / "d2b" / f"seed{args.seed}_{args.owner}"
folder.mkdir(parents=True, exist_ok=True)
name = f"d2b-vlm-backbone-lora-seed{args.seed}"
(folder / f"{name}.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
(folder / "kernel-metadata.json").write_text(json.dumps({
    "id": f"{args.owner}/{name}", "title": name, "code_file": f"{name}.ipynb", "language": "python",
    "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_tpu": False, "enable_internet": True,
    "keywords": ["gpu"], "dataset_sources": ["abrarmohammedtanzim/disasterm3-mirror", f"{args.owner}/l2-hf-write-token"],
    "kernel_sources": [], "competition_sources": [], "model_sources": [], "machine_shape": "NvidiaTeslaT4"}, indent=2),
    encoding="utf-8")
print(f"wrote {folder / (name + '.ipynb')} ({EXP}, {'full' if args.full else 'smoke'}, {args.epochs} epochs, {args.hours} h)")
