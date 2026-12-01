"""Layer 3 · Step 3b: FLUX 3 Image Klein Base, fine-tuned (LoRA) to turn an after-photo into a before-photo.

One script for a GPU rented on CraftX: an RTX A6000 or A40 (48 GB), about 50-53 taka an hour. CraftX gives only a
terminal in the browser, bills per minute from a prepaid taka wallet, and deletes everything when the machine is
terminated (Abrar's notes of 1 Dec 2026). So the script pushes its checkpoints, logs and the 645 generated pictures
to Ridita's PRIVATE Hugging Face repo as it goes, and continues from there if it is started again on a new machine.
Built 30 Nov - 1 Dec 2026 under Essential_task_delegation/Layer3_Task/plan-picture-scores-and-step3.md, section 6
(Abrar's decisions of 30 Nov and 1 Dec). Every generated picture is GENERATED, NOT A PHOTO.

═══ THE CHOICE, THE REASONS, THE BUDGET AND THE STOP RULE, FIXED BEFORE ANY RUN ═══

The model: black-forest-labs/flux-3-image-klein-base at revision 617a4602 (19 Nov 2026).
  - Released 15 Oct 2026: a 5.6B image model (FLUX 3 Image Klein, the Base checkpoint its maker releases for
    fine-tuning) with a 4B text encoder (Qwen3-VL-4B-Instruct, Apache-2.0).
  - Licence: FLUX Kommunity License v1.0. Non-commercial use, which includes "research, experimentation, and testing
    for the benefit of public knowledge", and fine-tuning for it, are allowed. The LoRA stays in a private repo:
    sharing it would be "Distribution", with its own conditions. Outputs are never used to train another model.
  - Memory: a LoRA at 512 px fits a 48 GB GPU with the base in bf16, with no 8- or 4-bit quantization: the image model
    takes 11.1 GB, and the text encoder (8.9 GB) runs only once, for the one fixed prompt. Generating at 1024 px takes
    about 19-24 GiB (Hugging Face's blog, on an H100).
  - Why this one (plan, section 6): the newest open image-editing model that fits 48 GB; diffusers 0.43.0 (step 3a's
    version) includes it, with an official image-edit LoRA training script whose recipe is followed here; and its
    compressor (the FLUX.2 VAE design, 32 latent channels) is the strongest of the candidates. The runner-up was
    Qwen-Image-2.1 (7B, Qwen Research License), which has no official training script.

The stop rule, the compressor check (step 3a's "3.0 check", for this model's own compressor):
  Essential_task_delegation/Layer3_Task/layer3-step3b-compressor-check.ipynb, on Kaggle. R11 with the real
  before-photos after one round trip through this model's VAE, on the 605 clean pairs with 8-view TTA: below 0.5604,
  step 3b stops before any rented training; at 0.5604 or above, it may train. It runs wholly on Kaggle, for free:
  the compressor has 84 million parameters, the same size as step 3a's, whose 645 pictures a Kaggle T4 made in 74
  minutes, so no rented time is needed for it. Its result goes into COMPRESSOR_CHECK_MIOU below before the first
  `full` run; the script refuses to train without it.

The budget (Abrar, 1 Dec: at most 20 GPU hours of training; all of step 3b capped at 1,500 taka):
  - training: at most 16 GPU hours (TRAIN_HOURS), as step 3a's;
  - all rented time: at most CAP_TAKA / TAKA_PER_HOUR = 1,500 / 53, about 28 hours, counting the access test, the
    smoke test, a new machine's set-up and downloads, the training and the 645 pictures. The smoke test measures the
    time per training pair and per picture and proposes the number of training pairs so that everything fits the
    cap with an hour to spare: the training gets less than 16 hours if the pictures need more time;
  - expected: about 1.5 hours for the smoke test, 16 for the training and 6-8 for the 645 pictures, about 25 hours
    or 1,250-1,350 taka in all. The pictures take longer than a plain 1024 px picture would: the after-photo goes in
    as a second stream of 4,096 tokens, which doubles the work in each of the 28 steps.

═══ WHAT IT DOES ═══

- Data: step 0's pairs.csv, fetched from the team's GitHub repo at commit 36894c0e (its SHA-256 is checked), and only
  the 12,886 photos of the 6,443 pairs (19.5 GB). They are read straight out of DisasterM3's own Hugging Face copy
  (Kingdrone-Junjue/DisasterM3, CC BY-NC-SA 4.0, revision 1da6da73, the 29.7 GB train_images.zip) in byte ranges, so
  the rest of the zip is never downloaded. Each photo is checked by the zip's CRC-32 and by step 0's pixel MD5. If
  ranged reading fails, the script falls back to downloading the whole zip, when the disk has room for it. The photos
  are never uploaded anywhere.
- The prompt: encoded once by the text encoder (in the smoke test), kept in the private repo and reused, so a later
  machine never downloads the 8.9 GB text encoder again.
- Training, on the 5,798 training pairs only, following diffusers' train_dreambooth_lora_flux3_klein_img2img.py
  (v0.43.0, Apache-2.0; its helpers are copied below and marked):
  - the after-photo goes in as the reference image (a separate, clean stream), the before-photo is the target;
  - one fixed prompt, the same as step 3a's: "turn it into the same place before the disaster";
  - flow matching with a velocity target, timesteps drawn evenly over the model's schedule (fixed shift 6.93), loss
    on the generated tokens only;
  - LoRA, rank 32 and alpha 32 (BFL's example settings), on to_q, to_k, to_v, to_out.0, ff.linear_in and
    ff.linear_out of every block (the script's default); the LoRA weights in fp32, the rest frozen in bf16;
  - 8-bit AdamW, learning rate 1e-4 constant, betas (0.9, 0.999), weight decay 1e-4, eps 1e-8, gradient clipping at
    1.0 (the script's example and defaults); bf16 autocast and gradient checkpointing;
  - as step 3a: 512 px crops with the same random crop, rotation and flip on both photos (step 2a's PairCrops, word
    for word), one pair per pass, 4 passes per optimizer step, seed 42, the same order of pairs;
  - a checkpoint every hour (the LoRA, the optimizer, the random states and the place in the data), pushed to the
    private repo; a new run continues from it exactly.
- Generation: the 645 validation before-photos at full size (1024 x 1024), from the after-photo only, with the
  fine-tuned LoRA: 28 Euler steps (the official script's validation setting), no classifier-free guidance, seed
  42 + the pair's index. Pushed to the private repo 20 at a time, each named like its after-photo. At the end all 645
  go into generated_before_photos.zip (with a README.txt: generated, not photos), pushed for step 3c. A sample sheet
  of step 2a's 12 sample pairs is labelled "generated, not a photo".
- Step 3c judges them on Kaggle: the rule and its bar of 0.5604 through R11, with step 2d's scores beside it.

═══ THE CHECKS (each stage prints them and stops with an error if one fails) ═══

1. pairs.csv is step 0's (its SHA-256): 6,443 pairs, 5,798 training and 645 validation, 605 clean.
2. Every one of the 12,886 photos is found and has step 0's pixel MD5.
3. The model's files have the sizes in Hugging Face's list (30 Nov); their SHA-256 are recorded.
4. Training trained what it planned, in order, with every loss finite; in the smoke test, a checkpoint saved and
   loaded again gives the same LoRA, optimizer, history and random states.
5. The pictures: one per pair asked for, 1024 x 1024, reading back exactly; on the private repo, byte for byte; in the
   full run, all 645 in the zip.
6. The sample sheet: step 2a's 12 clean sample pairs, labelled "generated, not a photo".
7. The smoke test only: the full run it proposes fits the 1,500 taka cap with at least 1,000 training pairs.

═══ THE EXPECTATION, FIXED BEFORE ANY RUN ═══

- All checks pass. On an A6000 or A40 the smoke test trains its 120 pairs at about 1-2 s each and makes a 1024 px
  picture in about 35-50 s. Peak GPU memory under 40 GB.
- Training: the loss falls in the first few thousand pairs and then stays roughly flat, as flow-matching losses do.
- The pictures look like satellite photos, with less invented texture than pix2pix's. Step 3c, guessed now: R11
  with them about 0.49, between copy (0.4046) and R9 (0.5402), so below the bar and failing the rule; anything from
  0.43 to 0.56 would not surprise us. A pass would need it to draw convincing intact buildings at the damaged and
  destroyed spots AND leave everything else almost as the real before-photo, which step 2c showed is hard.
- Turkey: no gain (R11's destroyed IoU there is 0 even with the real before-photo).

═══ HOW TO RUN (in the CraftX browser terminal) ═══

Once, before renting: on huggingface.co with Ridita's account, accept the licences of
black-forest-labs/flux-3-image-klein-base and of the dataset Kingdrone-Junjue/DisasterM3 (both open at once), and
make an access token with WRITE permission (Settings -> Access Tokens). Never put the token in a file.

Deploy an RTX A6000 or A40 and open its terminal. Then:

    curl -fLO https://raw.githubusercontent.com/SmashNdashH/CSE499A-B/main/Essential_task_delegation/Layer3_Task/layer3_step3b_flux3_klein.py
    export HF_TOKEN=hf_...                           # typed in the terminal only
    python3 layer3_step3b_flux3_klein.py setup       # a few minutes: packages, GPU, disk, access, the private repo
    nohup python3 layer3_step3b_flux3_klein.py smoke > smoke.out 2>&1 &
    tail -f smoke.out                                # Ctrl+C stops only the watching, not the run

The smoke test ends with "All checks passed" and the full run's command. Then, in the same way:

    nohup python3 layer3_step3b_flux3_klein.py full --train-pairs <the number> > full.out 2>&1 &
    tail -f full.out

nohup keeps the run going when the browser tab closes. If the machine itself stops, deploy a new one and run the
same commands (curl, export, setup, then full): it continues from the last checkpoint and the pictures already
pushed. When the full run prints "All checks passed", terminate the machine. The private repo is
<your Hugging Face name>/layer3-step3b-flux3-klein.
"""
import argparse
import functools
import gc
import hashlib
import io
import json
import math
import os
import random
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

# ════════════════════════════════════ 1. Settings ════════════════════════════════════
STEP = "layer3-step3b"
HUB_NAME = "layer3-step3b-flux3-klein"         # the private Hugging Face repo, under the token's account
WORK = Path(os.environ.get("L3_WORK", str(Path.home() / "layer3-step3b")))   # the rented machine's disk

MODEL_REPO = "black-forest-labs/flux-3-image-klein-base"
REVISION = "617a460237d514f6affc64684ca4e7fb2edecd5c"           # 19 Nov 2026, pinned
MODEL_FILE_BYTES = {                                            # Hugging Face's file list, 30 Nov 2026
    "transformer/diffusion_pytorch_model-00001-of-00002.safetensors": 9_887_081_880,
    "transformer/diffusion_pytorch_model-00002-of-00002.safetensors": 1_189_878_064,
    "text_encoder/model-00001-of-00002.safetensors": 4_967_229_296,
    "text_encoder/model-00002-of-00002.safetensors": 3_908_490_048,
    "vae/diffusion_pytorch_model.safetensors": 336_213_556,
}
DATA_REPO = "Kingdrone-Junjue/DisasterM3"                       # CC BY-NC-SA 4.0
DATA_REVISION = "1da6da73fad6bd100454c099edd0cee972823810"
DATA_ZIP, DATA_ZIP_BYTES = "DisasterM3_Instruct/train_images.zip", 29_695_414_238
PAIRS_URL = ("https://raw.githubusercontent.com/SmashNdashH/CSE499A-B/36894c0e20bfb8dd1fecaa84a7ac1d7a8426a62a/"
             "Essential_task_delegation/Layer3_Task/results/step0/pairs.csv")
PAIRS_SHA256 = "3030c03ec16aff25bd60661065e4883140ff7b22ede00bf18b8049597111a907"

COMPRESSOR_CHECK_MIOU = None   # FILL IN from results/step3b-compressor/summary.json (stop_rule.vae_miou) before `full`
BAR = 0.5604

PROMPT = "turn it into the same place before the disaster"       # step 3a's, word for word
CROP, GRAD_ACCUM, SEED = 512, 4, 42
LR, BETAS, WEIGHT_DECAY, ADAM_EPS, MAX_GRAD_NORM = 1e-4, (0.9, 0.999), 1e-4, 1e-8, 1.0
LORA_RANK, LORA_ALPHA = 32, 32
LORA_TARGETS = ["to_q", "to_k", "to_v", "to_out.0", "ff.linear_in", "ff.linear_out"]
TEXT_LAYERS, MAX_SEQ = (4, 8, 12, 16, 20, 24, 28, 32), 512        # the official script's defaults
GEN_STEPS = 28

TRAIN_HOURS = 16.0
TRAIN_PAIRS_CAP = 57_980        # and at most 10 epochs of the 5,798 training pairs
CKPT_MINUTES = 60               # a checkpoint (and a push) at least this often
SMOKE_PAIRS, SMOKE_RELOAD_AFTER = 120, 60
PUSH_EVERY = 20                 # generated pictures per push

# ── Money and machine (Abrar, 1 Dec 2026): CraftX bills per minute from a prepaid taka wallet ──
CAP_TAKA = 1500                 # all of step 3b's rented time
TAKA_PER_HOUR = 53              # an RTX A6000 or A40: the top of its 50-53 taka range
STEP0_HOURS = 0.2               # the access test (on an A5000; counted at the A6000's rate, to be safe)
NEW_MACHINE_HOURS = 1.0         # the full run's set-up, downloads and checks, if it starts on a new machine
SPARE_HOURS = 1.0               # kept unspent under the cap
MIN_GPU_GIB, DISK_NEEDED_GB = 44, 50   # a 48 GB GPU; the photos (19.5 GB), the model (20.4 GB), the outputs
RANGE_THREADS = 16              # parallel ranged reads of the photos zip
TORCH_PIN = ("2.11.0", "0.26.0")   # torch and torchvision, installed only if the machine has no usable PyTorch
ZIP_NOTE = ("These pictures are GENERATED, NOT PHOTOS. Layer 3 step 3b: FLUX 3 Image Klein Base "
            "(black-forest-labs/flux-3-image-klein-base, FLUX Kommunity License v1.0, non-commercial use only) "
            "fine-tuned with a LoRA on DisasterM3's training pairs (CC BY-NC-SA 4.0) to turn an after-photo into a "
            "before-photo. Each PNG is named like the validation after-photo it was made from. For research only.\n")

SAMPLE_IMAGES = [               # step 2a's 12 sample pairs (its summary.json)
    "turkey_earthquake4_post_727.png", "turkey_earthquake4_post_764.png", "beriut_explosion_post_32.png",
    "hawaii_wildfire_post_995.png", "hurricane_harvey_00000298_post_disaster.png", "kalehe_flooding_post_1008.png",
    "midwest_flooding_00000287_post_disaster.png", "moore_tornado_00000129_post_disaster.png",
    "palu_tsunami_00000059_post_disaster.png", "portugal_wildfire_00001782_post_disaster.png",
    "santa_rosa_wildfire_00000361_post_disaster.png", "socal_fire_00000912_post_disaster.png",
]

PINS = {"diffusers": "0.43.0", "transformers": "5.14.1", "peft": "0.22.0", "accelerate": "1.16.0",
        "bitsandbytes": "0.50.2", "huggingface_hub": "1.33.0", "safetensors": "0.8.0",
        "opencv-python-headless": "5.0.0.93", "pandas": "2.3.3", "matplotlib": "3.10.0"}

PHOTOS = WORK / "photos"
OUT = WORK / "out"
MODEL_DIR = WORK / "model"
os.environ.setdefault("HF_HOME", str(WORK / "hf_home"))
os.environ.setdefault("HF_HUB_ENABLE_HF_TRANSFER", "0")


# ════════════════════════════════════ 2. Small helpers ════════════════════════════════════
class Tee:
    """Everything printed also goes to OUT/<stage>_log.txt, which is pushed with each checkpoint."""
    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.f, self.out = open(path, "a", encoding="utf-8"), sys.stdout

    def write(self, s):
        self.out.write(s)
        self.f.write(s)
        self.f.flush()

    def flush(self):
        self.out.flush()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def hours_since(t0):
    return (time.time() - t0) / 3600


def token():
    t = os.environ.get("HF_TOKEN", "").strip()
    if not t:
        raise SystemExit("No Hugging Face token: run  export HF_TOKEN=hf_...  in this terminal first (never in a file).")
    return t


def get_device():
    import torch
    if not torch.cuda.is_available():
        raise SystemExit("No GPU visible to PyTorch.")
    return torch.device("cuda")


def reset_peak(device):
    import torch
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats()


def peak_gb(device):
    import torch
    return round(torch.cuda.max_memory_allocated() / 2 ** 30, 2) if device.type == "cuda" else None


def git_blob_id(path):
    """The id git (and so Hugging Face) gives a file stored without LFS: sha1 of 'blob <size>\\0' + its bytes."""
    data = Path(path).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def file_id(path, kind):
    return sha256(path) if kind == "lfs" else git_blob_id(path)


# ════════════════════════════════════ 3. The private Hugging Face repo ════════════════════════════════════
class Hub:
    """Ridita's private model repo: pushes with retries (a failed push never stops training), lists and fetches."""
    def __init__(self):
        from huggingface_hub import HfApi
        self.api = HfApi(token=token())
        self.repo = f"{self.api.whoami()['name']}/{HUB_NAME}"
        self.api.create_repo(self.repo, private=True, exist_ok=True)
        if not self.api.repo_info(self.repo).private:
            raise SystemExit(f"{self.repo} is PUBLIC: make it private on huggingface.co before running (licences).")

    def push(self, pairs, message):
        """pairs: [(local file, path in the repo)]. True if pushed."""
        from huggingface_hub import CommitOperationAdd
        missing = [str(l) for l, _ in pairs if not Path(l).exists()]
        if missing:
            raise FileNotFoundError(f"Nothing pushed: files missing on this machine: {missing}")
        ops = [CommitOperationAdd(path_in_repo=r, path_or_fileobj=str(l)) for l, r in pairs]
        for attempt in range(6):
            try:
                self.api.create_commit(self.repo, operations=ops, commit_message=message)
                return True
            except Exception as e:      # network trouble: wait and try again; never lose the training
                print(f"  ! push failed ({type(e).__name__}: {str(e)[:120]}); retry {attempt + 1} of 6")
                time.sleep(min(600, 30 * 2 ** attempt))
        print(f"  ! PUSH GAVE UP: {message}. The files stay on this machine and go with the next push.")
        return False

    def files(self, prefix=""):
        """{path: ("lfs", sha256) or ("git", blob id)} of the repo's files under prefix ({} if there are none)."""
        out = {}
        try:
            entries = list(self.api.list_repo_tree(self.repo, path_in_repo=prefix or None, recursive=True, expand=True))
        except Exception as e:                      # the folder doesn't exist yet
            if "404" in str(e) or "not found" in str(e).lower() or "does not exist" in str(e).lower():
                return {}
            raise
        for e in entries:
            if getattr(e, "size", None) is None:     # a folder
                continue
            lfs = getattr(e, "lfs", None)
            sha = getattr(lfs, "sha256", None) if lfs is not None and not isinstance(lfs, dict) else (
                lfs.get("sha256") if isinstance(lfs, dict) else None)
            out[e.path] = ("lfs", sha) if sha else ("git", e.blob_id)
        return out

    def fetch(self, path_in_repo, local_dir):
        from huggingface_hub import hf_hub_download
        return Path(hf_hub_download(self.repo, path_in_repo, local_dir=str(local_dir), token=token()))

    def fetch_folder(self, prefix, local_dir):
        """Every file under prefix, into local_dir/prefix."""
        from huggingface_hub import snapshot_download
        snapshot_download(self.repo, allow_patterns=[f"{prefix}/*"], local_dir=str(local_dir), token=token())
        return Path(local_dir) / prefix


# ════════════════════════════════════ 4. Stage: setup ════════════════════════════════════
def nvidia_cuda():
    """The CUDA version the GPU driver supports, from nvidia-smi, as (major, minor); None if unknown."""
    import re
    try:
        out = subprocess.run(["nvidia-smi"], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = re.search(r"CUDA Version:\s*(\d+)\.(\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else None


def usable_torch():
    """The version of an installed PyTorch 2.6 or newer that sees the GPU (asked in a fresh process), else None."""
    r = subprocess.run([sys.executable, "-c", "import torch; print(torch.__version__, torch.cuda.is_available())"],
                       capture_output=True, text=True)
    if r.returncode != 0 or len(r.stdout.split()) < 2:
        return None
    ver, ok = r.stdout.split()[-2:]
    try:
        major, minor = (int(x) for x in ver.split("+")[0].split(".")[:2])
    except ValueError:
        return None
    return ver if ok == "True" and (major, minor) >= (2, 6) else None


def pip_install(args):
    """pip install, also on a Python that calls itself 'externally managed' (Debian and Ubuntu do)."""
    cmd = [sys.executable, "-m", "pip", "install", "-q", *args]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 and "externally-managed-environment" in (r.stderr + r.stdout):
        r = subprocess.run(cmd + ["--break-system-packages"], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
    return r.returncode == 0


def stage_setup(_args):
    import importlib.metadata as md
    print(f"Python {sys.version.split()[0]}; work folder {WORK}; {os.cpu_count()} CPU cores")
    cuda = nvidia_cuda()
    print(f"The GPU driver supports CUDA {'.'.join(map(str, cuda)) if cuda else '(unknown: no nvidia-smi?)'}")
    have = usable_torch()
    if have is None:
        wheels = [w for w, need in (("cu130", (13, 0)), ("cu128", (12, 8)), ("cu126", (12, 6))) if cuda and cuda >= need]
        if not wheels:
            raise SystemExit("No usable PyTorch, and the driver is too old for PyTorch's wheels (CUDA 12.6 or newer).")
        for w in wheels:
            print(f"Installing torch {TORCH_PIN[0]} and torchvision {TORCH_PIN[1]} for {w} ...", flush=True)
            if pip_install([f"torch=={TORCH_PIN[0]}", f"torchvision=={TORCH_PIN[1]}",
                            "--index-url", f"https://download.pytorch.org/whl/{w}"]) and usable_torch():
                break
        have = usable_torch()
        if have is None:
            raise SystemExit("Could not install a PyTorch that sees the GPU: send this output.")
    print(f"✓ PyTorch {have}, and it sees the GPU")

    def wrong():
        out = []
        for pkg, want in PINS.items():
            try:
                got = md.version(pkg)
            except md.PackageNotFoundError:
                got = "not installed"
            if got != want:
                out.append(f"{pkg} {got} -> {want}")
        return out

    if wrong():
        print("Installing pinned versions: " + "; ".join(wrong()), flush=True)
        if not pip_install([*(f"{k}=={v}" for k, v in PINS.items() if k != "huggingface_hub"),
                            f"huggingface_hub[hf_xet]=={PINS['huggingface_hub']}"]) or wrong():
            raise SystemExit(f"Pins still wrong after installing: {wrong()}")
    print("✓ Pinned packages: " + ", ".join(f"{k} {v}" for k, v in PINS.items()))
    import torch
    p = torch.cuda.get_device_properties(0)
    print(f"GPU: {p.name}, {p.total_memory / 2 ** 30:.1f} GiB; bf16 supported: {torch.cuda.is_bf16_supported()}")
    if p.total_memory / 2 ** 30 < MIN_GPU_GIB:
        raise SystemExit(f"This GPU has less than {MIN_GPU_GIB} GiB: step 3b needs a 48 GB GPU (A6000 or A40).")
    WORK.mkdir(parents=True, exist_ok=True)
    free_gb = shutil.disk_usage(WORK).free / 1e9
    print(f"Free disk at {WORK}: {free_gb:.0f} GB (needed: about {DISK_NEEDED_GB} GB)")
    if free_gb < DISK_NEEDED_GB:
        raise SystemExit(f"Not enough disk: {free_gb:.0f} GB free, about {DISK_NEEDED_GB} GB needed. Send this output.")
    from huggingface_hub import hf_hub_download
    for repo, kind, rev, f in ((MODEL_REPO, "model", REVISION, "vae/config.json"),
                               (DATA_REPO, "dataset", DATA_REVISION, ".gitattributes")):
        try:
            hf_hub_download(repo, f, repo_type=kind, revision=rev, token=token(), local_dir=str(WORK / "access_test"))
        except Exception as e:
            raise SystemExit(f"No access to {repo}: accept its licence on huggingface.co with this account ({e})")
        print(f"✓ Access to {repo}")
    hub = Hub()
    print(f"✓ Private repo ready: {hub.repo}")
    print("Setup done. Next:  nohup python3 layer3_step3b_flux3_klein.py smoke > smoke.out 2>&1 &   then   tail -f smoke.out")


# ════════════════════════════════════ 5. Data: step 0's pairs and the photos ════════════════════════════════════
def fetch_pairs():
    """Step 0's pairs.csv from the team's GitHub repo at its commit; its SHA-256 must be step 0's."""
    path = WORK / "pairs.csv"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(PAIRS_URL, path)
    found = sha256(path)
    if found != PAIRS_SHA256:
        raise RuntimeError(f"pairs.csv is not step 0's: SHA-256 {found}")
    return path


def pixel_md5(path):
    """Step 0's pixel MD5 (its fingerprint(), the counted rule): the decoded pixels and their size."""
    import cv2
    import numpy as np
    raw = Path(path).read_bytes()
    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR) if raw else None
    if img is None:
        return ""
    h, w = img.shape[:2]
    return hashlib.md5(f"{h}x{w}:".encode() + img.tobytes()).hexdigest()


def _check_one(item):
    folder, name, want = item
    return name, pixel_md5(Path(folder) / name) == want


ZIP_IN_HUB = f"datasets/{DATA_REPO}@{DATA_REVISION}/{DATA_ZIP}"


def open_remote_zip():
    """DisasterM3's train_images.zip on Hugging Face, opened for reading in byte ranges: only what is read is
    downloaded."""
    from huggingface_hub import HfFileSystem
    fs = HfFileSystem(token=token(), skip_instance_cache=True)
    return fs.open(ZIP_IN_HUB, "rb", block_size=1 << 20, cache_type="none")


def zip_members(open_file, names):
    """{name: ZipInfo} for the photos asked for (matched by file name), from the zip's central directory."""
    with open_file() as f:
        f.seek(0, 2)
        size = f.tell()
        if size != DATA_ZIP_BYTES:
            raise RuntimeError(f"{DATA_ZIP} has {size:,} bytes, not {DATA_ZIP_BYTES:,}")
        f.seek(0)
        with zipfile.ZipFile(f) as zf:
            infos = [i for i in zf.infolist() if not i.is_dir() and i.filename.rsplit("/", 1)[-1] in names]
    by_name = {}
    for i in infos:
        by_name.setdefault(i.filename.rsplit("/", 1)[-1], []).append(i)
    dup = [n for n, v in by_name.items() if len(v) > 1]
    if dup:
        raise RuntimeError(f"Photos found twice in the zip: {dup[:5]}")
    gone = sorted(set(names) - set(by_name))
    if gone:
        raise RuntimeError(f"{len(gone)} photos are not in {DATA_ZIP}, e.g. {gone[:5]}")
    return {n: v[0] for n, v in by_name.items()}


def read_member(f, info):
    """One member's bytes, from its local header on, in one ranged read (two if its header is unusually long), checked
    by its size and CRC-32."""
    import struct
    import zlib
    f.seek(info.header_offset)
    chunk = f.read(30 + 1024 + info.compress_size)
    if chunk[:4] != b"PK\x03\x04":
        raise RuntimeError(f"{info.filename}: no local header at {info.header_offset}")
    n, m = struct.unpack("<HH", chunk[26:30])
    data = chunk[30 + n + m:30 + n + m + info.compress_size]
    if len(data) < info.compress_size:
        f.seek(info.header_offset + 30 + n + m + len(data))
        data += f.read(info.compress_size - len(data))
    if info.compress_type == zipfile.ZIP_DEFLATED:
        data = zlib.decompress(data, -15)
    elif info.compress_type != zipfile.ZIP_STORED:
        raise RuntimeError(f"{info.filename}: compression type {info.compress_type} is not handled")
    if len(data) != info.file_size or zlib.crc32(data) != info.CRC:
        raise RuntimeError(f"{info.filename}: its size or CRC-32 differs from the zip's")
    return data


def fetch_ranged(open_file, members, dest):
    """The members, read in parallel (RANGE_THREADS) in the zip's order; each photo written whole or not at all."""
    import concurrent.futures as cf
    import threading
    local, opened = threading.local(), []

    def one(item):
        name, info = item
        for attempt in range(5):
            try:
                if not hasattr(local, "f"):
                    local.f = open_file()
                    opened.append(local.f)
                data = read_member(local.f, info)
                tmp = dest / (name + ".part")
                tmp.write_bytes(data)
                os.replace(tmp, dest / name)
                return len(data)
            except Exception as e:
                if attempt == 4:
                    raise
                print(f"  ! {name}: {type(e).__name__}: {str(e)[:100]}; retry {attempt + 1}", flush=True)
                local.__dict__.pop("f", None)
                time.sleep(5 * 2 ** attempt)

    t0, total = time.time(), 0
    items = sorted(members.items(), key=lambda kv: kv[1].header_offset)
    with cf.ThreadPoolExecutor(RANGE_THREADS) as ex:
        for k, nbytes in enumerate(ex.map(one, items), 1):
            total += nbytes
            if k % 1000 == 0 or k == len(items):
                print(f"  {k:,} of {len(items):,} photos, {total / 1e9:.1f} GB, "
                      f"{total / 1e6 / max(1e-9, time.time() - t0):.0f} MB/s", flush=True)
    for f in opened:
        try:
            f.close()
        except Exception:
            pass
    return total


def fetch_whole_zip(want):
    """The fallback: the whole zip (29.7 GB) downloaded, the photos still missing taken out, the zip deleted."""
    from huggingface_hub import hf_hub_download
    missing = [n for n in want if not (PHOTOS / n).exists()]
    WORK.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(WORK).free
    if free < DATA_ZIP_BYTES + 5e9:
        raise SystemExit(f"Not enough disk for the whole zip ({free / 1e9:.0f} GB free). Send this output.")
    print(f"  Downloading {DATA_ZIP} ({DATA_ZIP_BYTES / 1e9:.1f} GB) for {len(missing):,} photos ...", flush=True)
    z = Path(hf_hub_download(DATA_REPO, DATA_ZIP, repo_type="dataset", revision=DATA_REVISION, token=token(),
                             local_dir=str(WORK / "zip")))
    if z.stat().st_size != DATA_ZIP_BYTES:
        raise RuntimeError(f"{DATA_ZIP} has {z.stat().st_size:,} bytes, not {DATA_ZIP_BYTES:,}")
    members = zip_members(lambda: open(z, "rb"), set(missing))
    with open(z, "rb") as f:
        for n, info in members.items():
            tmp = PHOTOS / (n + ".part")
            tmp.write_bytes(read_member(f, info))
            os.replace(tmp, PHOTOS / n)
    shutil.rmtree(WORK / "zip", ignore_errors=True)       # 29.7 GB freed


def fetch_photos(P):
    """The 12,886 photos of the 6,443 pairs (19.5 GB), read out of DisasterM3's train_images.zip in byte ranges (the
    rest of the zip is never downloaded); each checked by the zip's CRC-32 and by step 0's pixel MD5."""
    import multiprocessing as mp
    want = {}
    for r in P.itertuples():
        want[r.after_image], want[r.before_image] = r.after_pixel_md5, r.before_pixel_md5
    marker = PHOTOS / "_checked.json"
    if marker.exists() and json.loads(marker.read_text())["pairs_sha256"] == PAIRS_SHA256:
        return want
    PHOTOS.mkdir(parents=True, exist_ok=True)
    missing = [n for n in sorted(want) if not (PHOTOS / n).exists()]
    if missing:
        print(f"  Reading {len(missing):,} photos out of {DATA_ZIP} in byte ranges ...", flush=True)
        try:
            fetch_ranged(open_remote_zip, zip_members(open_remote_zip, set(missing)), PHOTOS)
        except Exception as e:
            print(f"  ! Ranged reading failed ({type(e).__name__}: {str(e)[:200]}); trying the whole zip", flush=True)
            fetch_whole_zip(want)
    print(f"  Checking {len(want):,} photos against step 0's pixel MD5 ...", flush=True)
    with mp.Pool(max(1, min(16, (os.cpu_count() or 2) - 1))) as pool:
        bad = [n for n, ok in pool.imap_unordered(_check_one, [(str(PHOTOS), n, m) for n, m in sorted(want.items())],
                                                  chunksize=32) if not ok]
    if bad:
        raise RuntimeError(f"{len(bad)} photos differ from step 0's pixel MD5, e.g. {bad[:5]}")
    marker.write_text(json.dumps({"pairs_sha256": PAIRS_SHA256, "photos": len(want)}))
    return want


def load_pairs():
    """Check 1 and 2: step 0's pairs and the photos. Returns the training and validation rows."""
    import pandas as pd
    P = pd.read_csv(fetch_pairs())
    train = P[P["split"] == "train"].reset_index(drop=True)
    val = P[P["split"] == "val"].reset_index(drop=True)
    val["clean"] = val["clean"].eq(True)
    ok1 = (len(P), len(train), len(val), int(val["clean"].sum())) == (6443, 5798, 645, 605)
    if not ok1:
        raise RuntimeError(f"pairs.csv: {len(P)} pairs, {len(train)} / {len(val)}, {int(val['clean'].sum())} clean")
    want = fetch_photos(P)
    names_sha = hashlib.sha256("\n".join(f"{a}\t{b}" for a, b in zip(train["after_image"], train["before_image"]))
                               .encode()).hexdigest()
    return train, val, {"1. pairs.csv is step 0's: 6,443 pairs, 5,798 / 645, 605 clean": (True, PAIRS_SHA256[:16]),
                        "2. every photo found, with step 0's pixel MD5": (True, f"{len(want):,} photos")}, names_sha


# ════════════════════════════════════ 6. The model ════════════════════════════════════
def download_model(parts):
    """Check 3: the weight files of these parts ("transformer", "vae", "text_encoder") at the pinned revision, into
    MODEL_DIR, with their listed sizes; their SHA-256 recorded."""
    from huggingface_hub import snapshot_download
    snapshot_download(MODEL_REPO, revision=REVISION, token=token(), local_dir=str(MODEL_DIR),
                      allow_patterns=[f"{p}/*" for p in parts])
    files = [f for f in MODEL_FILE_BYTES if f.split("/")[0] in parts]
    sizes = {f: (MODEL_DIR / f).stat().st_size for f in files}
    if sizes != {f: MODEL_FILE_BYTES[f] for f in files}:
        raise RuntimeError(f"The model's files are not the listed ones: {sizes}")
    return MODEL_DIR, {f: sha256(MODEL_DIR / f) for f in files}


# ── FLUX.3 latent / text helpers: diffusers' train_dreambooth_lora_flux3_klein_img2img.py (v0.43.0, Apache-2.0),
#    word for word, except that `import math` is at the top of this file ──
FLOW_SHIFT = 6.93
IMAGE_ROPE_SCALE = 0.5
TEXT_PAD_MULTIPLE = 80


def patchify_latents(latents):
    """(B, C, H, W) -> (B, C*4, H//2, W//2)."""
    b, c, h, w = latents.shape
    latents = latents.view(b, c, h // 2, 2, w // 2, 2).permute(0, 1, 3, 5, 2, 4)
    return latents.reshape(b, c * 4, h // 2, w // 2)


def pack_latents(latents):
    """(B, C, H, W) -> (B, H*W, C)."""
    b, c, h, w = latents.shape
    return latents.reshape(b, c, h * w).permute(0, 2, 1)


def prepare_latent_ids(height, width, device, image_rope_scale=IMAGE_ROPE_SCALE):
    """(H*W, 4) position ids (t, h, w, l) for the generated image; H/W axes scaled by the image RoPE scale."""
    import torch
    ids = torch.cartesian_prod(torch.arange(1), torch.arange(height), torch.arange(width), torch.arange(1))
    ids = ids.to(dtype=torch.float32)
    ids[:, 1:3] = ids[:, 1:3] * image_rope_scale
    return ids.to(device)


def prepare_image_cond_ids(height, width, device, image_rope_scale=IMAGE_ROPE_SCALE):
    """(H*W, 4) position ids for the conditioning image: reference sits at the L axis position -1; H/W scaled."""
    import torch
    ids = torch.cartesian_prod(torch.arange(1), torch.arange(height), torch.arange(width), torch.tensor([-1]))
    ids = ids.to(dtype=torch.float32)
    ids[:, 1:3] = ids[:, 1:3] * image_rope_scale
    return ids.to(device)


def prepare_text_ids(seq_len, device):
    """(seq_len, 4) position ids for text tokens; text advances along the L axis."""
    import torch
    ids = torch.cartesian_prod(torch.arange(1), torch.arange(1), torch.arange(1), torch.arange(seq_len))
    return ids.to(dtype=torch.float32).to(device)


def get_qwen3vl_prompt_embeds(
    text_encoder, tokenizer, prompt, device, dtype, text_encoder_out_layers, max_sequence_length, pad_to_length=None
):
    """Stack the FLUX.3 Qwen3-VL hidden layers -> (B, seq, len(layers) * hidden_dim). (The official script's.)"""
    import torch
    with torch.no_grad():
        prompt = [prompt] if isinstance(prompt, str) else prompt
        texts = [
            tokenizer.apply_chat_template([{"role": "user", "content": p}], tokenize=False, add_generation_prompt=True)
            for p in prompt
        ]
        real_lengths = [
            tokenizer.tokenizer(t, return_tensors="pt", truncation=True, max_length=max_sequence_length)[
                "input_ids"
            ].shape[1]
            for t in texts
        ]
        padded_length = min(math.ceil(max(real_lengths) / TEXT_PAD_MULTIPLE) * TEXT_PAD_MULTIPLE, max_sequence_length)
        if pad_to_length is not None:
            padded_length = min(max(padded_length, pad_to_length), max_sequence_length)
        enc = tokenizer.tokenizer(
            texts,
            return_tensors="pt",
            padding="max_length",
            padding_side="right",
            truncation=True,
            max_length=padded_length,
        )
        input_ids, attn = enc["input_ids"].to(device), enc["attention_mask"].to(device)
        position_ids = torch.arange(padded_length, device=device)[None].masked_fill(attn == 0, 1)
        out = text_encoder(
            input_ids=input_ids,
            attention_mask=attn,
            position_ids=position_ids,
            output_hidden_states=True,
            use_cache=False,
        )
        stacked = torch.stack([out.hidden_states[k] for k in text_encoder_out_layers], dim=1).to(
            dtype=dtype, device=device
        )
        b, n, s, d = stacked.shape
        return stacked.permute(0, 2, 1, 3).reshape(b, s, n * d)


# ── The decoder side: the flux3 modular pipeline's (diffusers 0.43.0, decoders.py), word for word ──
def _unpatchify_latents(latents):
    """Convert patchified latents back to regular format."""
    batch_size, num_channels_latents, height, width = latents.shape
    latents = latents.reshape(batch_size, num_channels_latents // (2 * 2), 2, 2, height, width)
    latents = latents.permute(0, 1, 4, 2, 5, 3)
    latents = latents.reshape(batch_size, num_channels_latents // (2 * 2), height * 2, width * 2)
    return latents


def encode_prompt(root, device):
    """The fixed prompt, encoded once with the frozen Qwen3-VL text encoder, which is then freed."""
    import torch
    from transformers import AutoProcessor, Qwen3VLForConditionalGeneration
    sub = "tokenizer" if (root / "tokenizer").is_dir() else "text_encoder"      # this revision keeps it in text_encoder/
    tok = AutoProcessor.from_pretrained(str(root), subfolder=sub)
    te = Qwen3VLForConditionalGeneration.from_pretrained(str(root), subfolder="text_encoder",
                                                         torch_dtype=torch.bfloat16).to(device).eval()
    emb = get_qwen3vl_prompt_embeds(te, tok, PROMPT, device, torch.bfloat16, TEXT_LAYERS, MAX_SEQ)
    del te
    gc.collect()
    torch.cuda.empty_cache()
    return emb


PROMPT_META = {"model": MODEL_REPO, "revision": REVISION, "prompt": PROMPT, "text_layers": list(TEXT_LAYERS),
               "max_sequence_length": MAX_SEQ, "pad_multiple": TEXT_PAD_MULTIPLE}


def prompt_embedding(hub, device):
    """The fixed prompt's embedding: from the private repo if an earlier run made it with the same settings, else
    encoded here (the text encoder, 8.9 GB, is downloaded only then, and deleted after) and pushed.
    Returns (embedding, where it came from, the text encoder's SHA-256)."""
    import torch
    path = WORK / "prompt" / "prompt_embedding.pt"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() and "prompt/prompt_embedding.pt" in hub.files("prompt"):
        shutil.copy2(hub.fetch("prompt/prompt_embedding.pt", WORK / "from_hub"), path)
    if path.exists():
        d = torch.load(path, map_location="cpu", weights_only=False)
        if d["meta"] == PROMPT_META:
            return d["embedding"].to(device), "from the private repo (made by an earlier run)", d["text_encoder_sha256"]
    root, te_sha = download_model(("text_encoder",))
    emb = encode_prompt(root, device)
    torch.save({"meta": PROMPT_META, "embedding": emb.detach().cpu(), "text_encoder_sha256": te_sha}, path)
    hub.push([(path, "prompt/prompt_embedding.pt")], "the prompt's embedding")
    if root == MODEL_DIR:
        shutil.rmtree(MODEL_DIR / "text_encoder", ignore_errors=True)     # 8.9 GB freed; never needed again
    return emb, "encoded here with the text encoder", te_sha


def load_vae(root, device):
    """The VAE in fp32 (frozen), with its batch-norm statistics for the latents."""
    import torch
    from diffusers import AutoencoderKLFlux2
    vae = AutoencoderKLFlux2.from_pretrained(str(root), subfolder="vae", torch_dtype=torch.float32).to(device).eval()
    vae.requires_grad_(False)
    return vae


def load_transformer(root, device):
    """The transformer in bf16 (frozen), with gradient checkpointing; the LoRA is added by add_lora()."""
    import torch
    from diffusers import Flux3Transformer2DModel
    tr = Flux3Transformer2DModel.from_pretrained(str(root), subfolder="transformer", torch_dtype=torch.bfloat16)
    tr.requires_grad_(False)
    tr.enable_gradient_checkpointing()
    return tr.to(device)


def add_lora(tr):
    """LoRA on the official script's default layers, its weights in fp32 (the rest stays bf16)."""
    import torch
    from peft import LoraConfig
    torch.manual_seed(SEED)                       # the LoRA's starting weights depend only on the seed
    tr.add_adapter(LoraConfig(r=LORA_RANK, lora_alpha=LORA_ALPHA, lora_dropout=0.0, init_lora_weights="gaussian",
                              target_modules=LORA_TARGETS))
    for p in tr.parameters():
        if p.requires_grad:
            p.data = p.data.float()
    return tr


def make_optimizer(params):
    import bitsandbytes as bnb
    return bnb.optim.AdamW8bit(params, lr=LR, betas=BETAS, weight_decay=WEIGHT_DECAY, eps=ADAM_EPS)


class Model:
    """Everything the training and the generation need, loaded once."""
    def __init__(self, device, hub):
        import torch
        from diffusers import FlowMatchEulerDiscreteScheduler
        self.device = device
        self.prompt_emb, self.prompt_source, te_sha = prompt_embedding(hub, device)   # (1, seq, 20480), bf16
        self.root, self.model_sha = download_model(("transformer", "vae"))
        self.model_sha.update(te_sha)
        self.txt_ids = prepare_text_ids(self.prompt_emb.shape[1], device)
        self.vae = load_vae(self.root, device)
        self.bn_mean = self.vae.bn.running_mean.view(1, -1, 1, 1).to(device, torch.float32)
        self.bn_std = torch.sqrt(self.vae.bn.running_var.view(1, -1, 1, 1) + self.vae.config.batch_norm_eps).to(
            device, torch.float32)
        self.tr = add_lora(load_transformer(self.root, device))
        self.noise = FlowMatchEulerDiscreteScheduler(shift=FLOW_SHIFT, use_dynamic_shifting=False)
        self.lora_params = [p for p in self.tr.parameters() if p.requires_grad]

    def latents(self, x):
        """Pictures (B, 3, H, W) in -1..1 -> the normalized, patchified latents (B, 128, H/16, W/16), fp32."""
        import torch
        with torch.no_grad():
            z = self.vae.encode(x.float()).latent_dist.mode()
            return (patchify_latents(z) - self.bn_mean) / self.bn_std


# ════════════════════════════════════ 7. The training pairs (step 3a's, word for word where marked) ═════════════
class Data:
    """Step 3a's Cell 6 training crops and order, on the photos in PHOTOS."""
    def __init__(self, train):
        self.paths = [(PHOTOS / a, PHOTOS / b) for a, b in zip(train["after_image"], train["before_image"])]

    # ── read_rgb, PairCrops, epoch_order, position: step 3a's Cell 6 (step 2a's), word for word but for `self` ──
    @staticmethod
    def read_rgb(path):
        """A photo as RGB uint8, read as step 1 reads it: cv2, then BGR to RGB."""
        import cv2
        im = cv2.imread(str(path))
        if im is None:
            raise FileNotFoundError(f"Unreadable photo: {path}")
        return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)

    def pair_crops(self, epoch, i):
        """Item i of an epoch: training pair i, with the same random crop, rotation and flip on both photos.
        They depend only on the seed, the epoch and i, so a second session draws what an unbroken run would."""
        import numpy as np
        import torch
        after, before = (self.read_rgb(p) for p in self.paths[i])
        if after.shape != before.shape or min(after.shape[:2]) < CROP:
            raise ValueError(f"Pair {self.paths[i]}: sizes {after.shape} and {before.shape}")
        rng = np.random.default_rng([SEED, epoch, i])
        y = int(rng.integers(0, after.shape[0] - CROP + 1))
        x = int(rng.integers(0, after.shape[1] - CROP + 1))
        k, flip = int(rng.integers(4)), bool(rng.integers(2))

        def view(im):
            im = np.rot90(im[y:y + CROP, x:x + CROP], k)
            return torch.from_numpy(np.ascontiguousarray((im[:, ::-1] if flip else im).transpose(2, 0, 1)))
        return view(after), view(before), i

    @functools.lru_cache(maxsize=4)
    def epoch_order(self, epoch):
        """The training pairs of an epoch, in a random order from the seed and the epoch (as step 2a)."""
        import numpy as np
        return np.random.default_rng([SEED, epoch]).permutation(len(self.paths))

    def position(self, p):
        """Training position p (0, 1, 2, ...): epoch p // 5,798 + 1, and its pair in that epoch's order."""
        epoch = p // len(self.paths) + 1
        return epoch, int(self.epoch_order(epoch)[p % len(self.paths)])


def to_unit(x, device):
    """uint8 pictures, (N, 3, H, W) tensors or one (H, W, 3) array, to the range -1..1 on the GPU (step 3a's)."""
    import numpy as np
    import torch
    if isinstance(x, np.ndarray):
        x = torch.from_numpy(x.transpose(2, 0, 1).copy()).unsqueeze(0)
    return x.to(device, non_blocking=True).float() / 127.5 - 1


def to_uint8(y):
    """The decoder's output (1, 3, H, W), -1..1, to an RGB uint8 picture (H, W, 3) (step 3a's)."""
    return ((y[0].float().clamp(-1, 1) + 1) * 127.5).round().byte().permute(1, 2, 0).cpu().numpy()


# ════════════════════════════════════ 8. Training ════════════════════════════════════
def get_sigmas(noise_scheduler_copy, timesteps, device, n_dim=4, dtype=None):
    """The official script's get_sigmas, word for word but for its arguments."""
    import torch
    dtype = dtype or torch.float32
    sigmas = noise_scheduler_copy.sigmas.to(device=device, dtype=dtype)
    schedule_timesteps = noise_scheduler_copy.timesteps.to(device)
    timesteps = timesteps.to(device)
    step_indices = [(schedule_timesteps == t).nonzero().item() for t in timesteps]
    sigma = sigmas[step_indices].flatten()
    while len(sigma.shape) < n_dim:
        sigma = sigma.unsqueeze(-1)
    return sigma


def train_step(M, after, before):
    """One pair: the official script's loss (flow matching, velocity target, timesteps drawn evenly)."""
    import torch
    from diffusers.training_utils import compute_density_for_timestep_sampling
    dev = M.device
    model_input = M.latents(to_unit(before, dev))           # the target: the before-photo
    cond_model_input = M.latents(to_unit(after, dev))       # the reference: the after-photo
    _, _, lh, lw = model_input.shape
    _, _, ch, cw = cond_model_input.shape
    noise = torch.randn_like(model_input)
    bsz = model_input.shape[0]
    u = compute_density_for_timestep_sampling(weighting_scheme="none", batch_size=bsz, logit_mean=0.0, logit_std=1.0,
                                              mode_scale=1.29)
    indices = (u * M.noise.config.num_train_timesteps).long()
    timesteps = M.noise.timesteps[indices].to(device=dev)
    sigmas = get_sigmas(M.noise, timesteps, dev, n_dim=model_input.ndim, dtype=model_input.dtype)
    noisy_model_input = (1.0 - sigmas) * model_input + sigmas * noise
    with torch.autocast("cuda" if dev.type == "cuda" else "cpu", dtype=torch.bfloat16, enabled=dev.type == "cuda"):
        model_pred = M.tr(
            hidden_states=pack_latents(noisy_model_input).to(torch.bfloat16 if dev.type == "cuda" else torch.float32),
            img_ids=prepare_latent_ids(lh, lw, dev),
            timestep=sigmas.reshape(bsz),
            image_cond_hidden_states=pack_latents(cond_model_input).to(M.prompt_emb.dtype),
            image_cond_ids=prepare_image_cond_ids(ch, cw, dev),
            encoder_hidden_states=M.prompt_emb.expand(bsz, -1, -1),
            txt_ids=M.txt_ids,
            return_dict=False,
        )[0]
    target = pack_latents(noise) - pack_latents(model_input)
    return torch.mean(((model_pred.float() - target.float()) ** 2).reshape(target.shape[0], -1), 1).mean()


def lora_state(M):
    from peft.utils import get_peft_model_state_dict
    return {k: v.detach().cpu().clone() for k, v in get_peft_model_state_dict(M.tr).items()}


def set_lora_state(M, state):
    from peft import set_peft_model_state_dict
    res = set_peft_model_state_dict(M.tr, {k: v.to(M.device) for k, v in state.items()})
    if getattr(res, "unexpected_keys", None):
        raise RuntimeError(f"LoRA keys not used: {res.unexpected_keys[:5]}")
    for p in M.lora_params:
        p.data = p.data.float()


def _equal(a, b):
    """Step 2a's Cell 9, word for word."""
    import torch
    if isinstance(a, torch.Tensor):
        return isinstance(b, torch.Tensor) and a.shape == b.shape and torch.equal(a.cpu(), b.cpu())
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    return a == b


def _same_state(a, b):
    """Two Trainer.state() snapshots: the LoRA, the optimizer, the place, the history and every random state."""
    import numpy as np
    import torch
    ra, rb = a["rng"], b["rng"]
    rng_same = (torch.equal(ra["torch"], rb["torch"]) and len(ra["cuda"]) == len(rb["cuda"])
                and all(torch.equal(x, y) for x, y in zip(ra["cuda"], rb["cuda"]))
                and len(ra["numpy"]) == len(rb["numpy"])
                and all(np.array_equal(x, y) if isinstance(x, np.ndarray) else x == y
                        for x, y in zip(ra["numpy"], rb["numpy"]))
                and ra["python"] == rb["python"])
    return rng_same and all(_equal(a[k], b[k]) for k in ("config", "pairs_done", "history", "lora", "opt"))


class Trainer:
    def __init__(self, M, data, config, ckpt_path):
        self.M, self.data, self.config, self.ckpt = M, data, config, ckpt_path
        self.opt = make_optimizer(M.lora_params)
        self.done, self.history = 0, []
        self.save_minutes = 0.0           # the longest save so far; not in the history, which is saved

    def state(self):
        import numpy as np
        import torch
        return {"config": self.config, "pairs_done": self.done, "history": self.history, "lora": lora_state(self.M),
                "opt": self.opt.state_dict(),
                "rng": {"torch": torch.get_rng_state(),
                        "cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else [],
                        "numpy": np.random.get_state(), "python": random.getstate()}}

    def save(self):
        import torch
        tmp = self.ckpt.with_name(self.ckpt.name + ".tmp")
        torch.save(self.state(), tmp)
        os.replace(tmp, self.ckpt)

    def load(self, path):
        import numpy as np
        import torch
        ck = torch.load(path, map_location="cpu", weights_only=False)
        diff = {k: (ck["config"].get(k), v) for k, v in self.config.items() if ck["config"].get(k) != v}
        if diff:
            raise RuntimeError(f"{path} was made with other settings, (checkpoint, now): {diff}")
        set_lora_state(self.M, ck["lora"])
        self.opt = make_optimizer(self.M.lora_params)
        self.opt.load_state_dict(ck["opt"])
        torch.set_rng_state(ck["rng"]["torch"])
        for i, s in enumerate(ck["rng"]["cuda"][:torch.cuda.device_count()]):
            torch.cuda.set_rng_state(s, i)
        np.random.set_state(ck["rng"]["numpy"])
        random.setstate(ck["rng"]["python"])
        self.done, self.history = ck["pairs_done"], ck["history"]

    def train(self, end, minutes_per_ckpt, on_checkpoint):
        """Positions self.done .. end - 1, one pair per pass, GRAD_ACCUM passes per optimizer step; a checkpoint (and
        on_checkpoint) at the first optimizer step after every minutes_per_ckpt minutes, and at the end."""
        import torch
        self.M.tr.train()
        total, passes, nonfinite, start, t_chunk, seen = 0.0, 0, 0, self.done, time.time(), []
        while self.done < end:
            epoch, i = self.data.position(self.done)
            after, before, _ = self.data.pair_crops(epoch, i)
            loss = train_step(self.M, after[None], before[None])
            (loss / GRAD_ACCUM).backward()
            passes += 1
            seen.append(self.done)
            self.done += 1
            if passes % GRAD_ACCUM == 0:
                torch.nn.utils.clip_grad_norm_(self.M.lora_params, MAX_GRAD_NORM)
                self.opt.step()
                self.opt.zero_grad(set_to_none=True)
            lv = float(loss.detach())
            if math.isfinite(lv):
                total += lv
            else:
                nonfinite += 1
            boundary = passes % GRAD_ACCUM == 0 and (
                self.done == end or (time.time() - t_chunk) / 60 >= minutes_per_ckpt)
            if boundary:
                row = {"start": start, "end": self.done, "pairs": len(seen), "as_planned": seen == list(range(start, self.done)),
                       "epoch_at_end": self.data.position(self.done - 1)[0], "loss": round(total / max(passes, 1), 6),
                       "nonfinite_steps": nonfinite, "minutes": round((time.time() - t_chunk) / 60, 3)}
                self.history.append(row)
                t_save = time.time()
                self.save()
                self.save_minutes = max(self.save_minutes, (time.time() - t_save) / 60)
                print(f"  pairs {row['start']:,}-{row['end']:,} (epoch {row['epoch_at_end']}): loss {row['loss']:.5f}; "
                      f"{row['minutes']:.1f} min, {row['minutes'] * 60 / row['pairs']:.2f} s/pair"
                      + (f"; {nonfinite} losses NOT FINITE" if nonfinite else ""), flush=True)
                if nonfinite > 0.01 * row["pairs"]:
                    raise RuntimeError(f"STOP: training broke down: {nonfinite} losses not finite")
                on_checkpoint(row)
                total, passes, nonfinite, start, t_chunk, seen = 0.0, 0, 0, self.done, time.time(), []


# ════════════════════════════════════ 9. Generation ════════════════════════════════════
@functools.lru_cache(maxsize=2)
def _gen_sigmas(steps):
    import numpy as np
    return np.linspace(1.0, 1 / steps, steps)      # the flux3 pipeline's default schedule (before_denoise.py)


def generate(M, after_rgb, pair_index):
    """A before-photo (GENERATED, NOT A PHOTO) from one after-photo (H, W, 3 uint8), as the flux3 modular pipeline
    generates with one reference image and no guidance: noise drawn in fp32 from SEED + pair_index, GEN_STEPS Euler
    steps of the fixed-shift schedule, the latents un-normalized, un-patchified and decoded."""
    import torch
    from diffusers import FlowMatchEulerDiscreteScheduler
    dev = M.device
    was_training = M.tr.training
    M.tr.eval()
    dtype = torch.bfloat16 if dev.type == "cuda" else torch.float32
    with torch.no_grad():
        cond = M.latents(to_unit(after_rgb, dev))                     # (1, 128, H/16, W/16)
        _, c, h, w = cond.shape
        g = torch.Generator(device=dev).manual_seed(SEED + int(pair_index))
        lat = torch.randn((1, c, h, w), generator=g, device=dev, dtype=torch.float32).to(dtype)
        lat = lat.flatten(2).transpose(1, 2)                          # pack to tokens: (1, h*w, c)
        img_ids = prepare_latent_ids(h, w, dev)
        cond_tokens = cond.flatten(2).transpose(1, 2).to(dtype)
        cond_ids = prepare_image_cond_ids(h, w, dev)
        sched = FlowMatchEulerDiscreteScheduler(shift=FLOW_SHIFT, use_dynamic_shifting=False)
        sched.set_timesteps(sigmas=_gen_sigmas(GEN_STEPS), device=dev)
        sched.set_begin_index(0)
        for t in sched.timesteps:
            timestep = (t / 1000).expand(1).to(dtype)
            with torch.autocast("cuda" if dev.type == "cuda" else "cpu", dtype=torch.bfloat16, enabled=dev.type == "cuda"):
                pred = M.tr(hidden_states=lat, timestep=timestep, img_ids=img_ids, txt_ids=M.txt_ids,
                            encoder_hidden_states=M.prompt_emb, image_cond_hidden_states=cond_tokens,
                            image_cond_ids=cond_ids, return_dict=False)[0]
            lat = sched.step(pred.to(lat.dtype), t, lat, return_dict=False)[0]
        lat = lat.view(1, h, w, c).permute(0, 3, 1, 2).float()       # unpack: (1, c, h, w)
        lat = _unpatchify_latents(lat * M.bn_std + M.bn_mean)
        out = M.vae.decode(lat, return_dict=False)[0]
    M.tr.train(was_training)
    return to_uint8(out)


def write_picture(rgb, path):
    """PNG named like the after-photo; True if it reads back exactly and is 1024 x 1024."""
    import cv2
    import numpy as np
    if not cv2.imwrite(str(path), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)):
        raise RuntimeError(f"Could not write {path}")
    back = cv2.imread(str(path))
    return back is not None and back.shape == (1024, 1024, 3) and np.array_equal(cv2.cvtColor(back, cv2.COLOR_BGR2RGB), rgb)


def psnr_db(a, b):
    import numpy as np
    mse = np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2)
    return float("inf") if mse == 0 else float(10 * np.log10(255.0 ** 2 / mse))


def sample_sheet(M, val, path, title):
    """Step 2a's 12 sample pairs: after-photo, generated picture (red frame, GENERATED, NOT A PHOTO), real
    before-photo. Each tile is the picture's centre 256 x 256 px at full resolution. True if made as asked."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = val.set_index("after_image").loc[SAMPLE_IMAGES].reset_index()
    centre = slice(384, 640)
    fig, axes = plt.subplots(6, 6, figsize=(15.6, 18.6), dpi=100)
    for k, r in enumerate(rows.itertuples()):
        after, before = Data.read_rgb(PHOTOS / r.after_image), Data.read_rgb(PHOTOS / r.before_image)
        gen = generate(M, after, r.pair_index)
        tiles = [(after, f"{r.event}\nafter-photo", "black"),
                 (gen, f"GENERATED, NOT A PHOTO\n(PSNR {psnr_db(gen, before):.1f} dB against the real one)", "crimson"),
                 (before, "real before-photo\n", "black")]
        for j, (im, label, colour) in enumerate(tiles):
            ax = axes[k % 6, (k // 6) * 3 + j]
            ax.imshow(im[centre, centre])
            ax.set_title(label, fontsize=8, color=colour)
            ax.set_xticks([])
            ax.set_yticks([])
            if j == 1:
                for side in ax.spines.values():
                    side.set_edgecolor("crimson")
                    side.set_linewidth(2)
    fig.suptitle(title + "\nIn each group of three, the middle picture is GENERATED, NOT A PHOTO.", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(path, dpi=100, pil_kwargs={"quality": 90})
    plt.close(fig)
    return len(rows) == 12 and bool(rows["clean"].all()) and path.exists()


# ════════════════════════════════════ 10. Stages: smoke and full ════════════════════════════════════
def config_for(train_pairs, names_sha):
    return {"train_pairs": train_pairs, "model": MODEL_REPO, "revision": REVISION, "prompt": PROMPT, "crop": CROP,
            "grad_accum": GRAD_ACCUM, "lr": LR, "betas": list(BETAS), "weight_decay": WEIGHT_DECAY, "adam_eps": ADAM_EPS,
            "max_grad_norm": MAX_GRAD_NORM, "lora_rank": LORA_RANK, "lora_alpha": LORA_ALPHA, "lora_targets": LORA_TARGETS,
            "flow_shift": FLOW_SHIFT, "text_layers": list(TEXT_LAYERS), "seed": SEED, "train_names_sha256": names_sha}


def versions():
    import importlib.metadata as md
    import torch
    v = {"python": sys.version.split()[0], "torch": torch.__version__}
    for p in PINS:
        try:
            v[p] = md.version(p)
        except md.PackageNotFoundError:
            v[p] = "not installed"
    return v


def device_name(device):
    import torch
    return torch.cuda.get_device_name(0) if device.type == "cuda" else "CPU"


def finish(checks, summary, path):
    """Prints the checks, writes summary.json; raises if one failed."""
    checks = dict(sorted(checks.items()))
    summary["checks"] = {k: ("passed" if ok else "FAILED") for k, (ok, _) in checks.items()}
    path.write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    print("\nThe checks:")
    for k, (ok, found) in checks.items():
        print(f"  {'✓' if ok else '✗'} {k}: {'passed' if ok else 'FAILED'} ({found})")
    failed = [k for k, (ok, _) in checks.items() if not ok]
    if failed:
        raise RuntimeError("STOP: a check failed: " + "; ".join(failed))
    print("✓ All checks passed")


def stage_smoke(_args):
    import numpy as np
    import pandas as pd
    import torch
    t0 = time.time()
    out = OUT / "smoke"
    out.mkdir(parents=True, exist_ok=True)
    sys.stdout = Tee(out / "log.txt")
    print(f"=== Layer 3 step 3b SMOKE TEST, {time.strftime('%Y-%m-%d %H:%M:%S %Z')} ===")
    hub = Hub()
    device = get_device()
    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)
    train, val, checks, names_sha = load_pairs()
    print(f"✓ Data: 5,798 training and 645 validation pairs; {len(train) * 2 + len(val) * 2:,} photos checked "
          f"({hours_since(t0) * 60:.1f} min)")
    M = Model(device, hub)
    checks["3. the model's files have the listed sizes; SHA-256 recorded"] = (True, f"{len(M.model_sha)} files")
    n_lora = sum(p.numel() for p in M.lora_params)
    print(f"✓ Model ready on {device_name(device)}: LoRA {n_lora:,} parameters; prompt {tuple(M.prompt_emb.shape)}, "
          f"{M.prompt_source} ({hours_since(t0) * 60:.1f} min)")
    data = Data(train)
    T = Trainer(M, data, config_for(SMOKE_PAIRS, names_sha), out / "last.pt")
    reset_peak(device)
    T.train(SMOKE_RELOAD_AFTER, 1e9, lambda row: None)
    before_state = T.state()
    T.load(out / "last.pt")                       # what a restarted run does: load the checkpoint and go on
    after_state = T.state()
    reload_ok = _same_state(before_state, after_state)
    del before_state, after_state
    print(f"  {'✓' if reload_ok else '✗'} Checkpoint saved, loaded and compared: "
          f"{'the same LoRA, optimizer, history and random states' if reload_ok else 'NOT THE SAME'}")
    t_timed = time.time()
    T.train(SMOKE_PAIRS, 1e9, lambda row: None)
    sec_per_pair = (time.time() - t_timed) / (SMOKE_PAIRS - SMOKE_RELOAD_AFTER)
    peak_train = peak_gb(device)
    planned = T.done == SMOKE_PAIRS and all(h["as_planned"] for h in T.history) and \
        sum(h["nonfinite_steps"] for h in T.history) == 0
    checks["4. training trained what it planned, every loss finite; the reloaded checkpoint matched"] = (
        planned and reload_ok, f"{T.done} pairs; reload {'matched' if reload_ok else 'DID NOT MATCH'}")
    t_gen = time.time()
    sheet_ok = sample_sheet(M, val, out / "samples.jpg",
                            f"Layer 3 step 3b [SMOKE TEST: {SMOKE_PAIRS} training pairs]: FLUX 3 Image Klein Base + LoRA, "
                            f"{GEN_STEPS} steps, step 2a's 12 sample pairs, centre 256 x 256 px")
    sec_per_picture = (time.time() - t_gen) / 12
    checks["6. the sample sheet: step 2a's 12 clean sample pairs, labelled generated, not a photo"] = (sheet_ok, "12 pairs")

    # ── The full run's length: as many training pairs as fit both 16 hours and the 1,500 taka cap ──
    smoke_hours = hours_since(t0) + 0.05                             # and the pushes still to come
    gen_hours = 645 * sec_per_picture * 1.05 / 3600 + 0.25           # and the zip and the pushes
    ckpt_pairs = max(1.0, CKPT_MINUTES * 60 / sec_per_pair)
    per_pair_h = (sec_per_pair * 1.05 + T.save_minutes * 60 / ckpt_pairs) / 3600
    left = CAP_TAKA / TAKA_PER_HOUR - STEP0_HOURS - smoke_hours - NEW_MACHINE_HOURS - gen_hours - SPARE_HOURS
    train_hours = min(TRAIN_HOURS, left)
    proposed = min(TRAIN_PAIRS_CAP, int(train_hours / per_pair_h) // GRAD_ACCUM * GRAD_ACCUM) if train_hours > 0 else 0
    full_hours = NEW_MACHINE_HOURS + proposed * per_pair_h + gen_hours
    taka = (STEP0_HOURS + smoke_hours + full_hours) * TAKA_PER_HOUR
    checks["7. the full run fits the cap of 1,500 taka with at least 1,000 training pairs"] = (
        proposed >= 1000, f"{proposed:,} pairs; about {taka:,.0f} taka for all of step 3b")
    summary = {"task": "Layer 3 step 3b, smoke test", "versions": versions(), "device": device_name(device),
               "script_sha256": sha256(__file__),
               "model": {"repo": MODEL_REPO, "revision": REVISION, "sha256": M.model_sha}, "lora_parameters": n_lora,
               "prompt": PROMPT, "prompt_tokens": int(M.prompt_emb.shape[1]), "prompt_source": M.prompt_source,
               "config": T.config, "history": T.history, "sec_per_pair": round(sec_per_pair, 3),
               "save_minutes": round(T.save_minutes, 3), "peak_gb_training": peak_train,
               "sec_per_picture": round(sec_per_picture, 2), "peak_gb_all": peak_gb(device),
               "proposed_train_pairs": proposed, "proposed_training_hours": round(proposed * per_pair_h, 2),
               "generation_hours_estimate": round(gen_hours, 2), "full_run_hours_estimate": round(full_hours, 2),
               "taka_estimate_all_of_step_3b": round(taka), "cap_taka": CAP_TAKA, "taka_per_hour": TAKA_PER_HOUR,
               "smoke_hours": round(smoke_hours, 3)}
    pd.DataFrame(T.history).to_csv(out / "train_log.csv", index=False)
    pushed = hub.push([(out / f, f"smoke/{f}") for f in ("samples.jpg", "train_log.csv", "log.txt")], "smoke test")
    checks["5. the smoke test's files pushed to the private repo"] = (pushed, hub.repo)
    print(f"\nTime per training pair: {sec_per_pair:.2f} s; a 1024 px picture: {sec_per_picture:.1f} s; peak GPU memory "
          f"{peak_train} GiB in training, {peak_gb(device)} GiB in all.")
    print(f"➜ For the full run:  nohup python3 layer3_step3b_flux3_klein.py full --train-pairs {proposed} > full.out 2>&1 &")
    print(f"  That is about {proposed * per_pair_h:.1f} h of training ({proposed / len(train):.1f} epochs; at most "
          f"{TRAIN_HOURS:.0f} h and {TRAIN_PAIRS_CAP:,} pairs), {gen_hours:.1f} h for the 645 pictures and the zip, and "
          f"up to {NEW_MACHINE_HOURS:.0f} h of set-up on a new machine: {full_hours:.1f} h, and about {taka:,.0f} taka "
          f"for all of step 3b at {TAKA_PER_HOUR} taka an hour (the cap: {CAP_TAKA:,}).")
    finish(checks, summary, out / "summary.json")
    hub.push([(out / "summary.json", "smoke/summary.json"), (out / "log.txt", "smoke/log.txt")], "smoke test: summary")


def stage_full(args):
    import numpy as np
    import pandas as pd
    import torch
    t0 = time.time()
    if COMPRESSOR_CHECK_MIOU is None:
        raise SystemExit("COMPRESSOR_CHECK_MIOU is not filled in: run the compressor check on Kaggle first (plan, section 6).")
    if COMPRESSOR_CHECK_MIOU < BAR:
        raise SystemExit(f"The compressor check gave {COMPRESSOR_CHECK_MIOU} < {BAR}: by the stop rule, step 3b stops.")
    n = args.train_pairs
    if not (n and n >= 1000 and n % GRAD_ACCUM == 0 and n <= TRAIN_PAIRS_CAP):
        raise SystemExit(f"--train-pairs must be the number the smoke test printed (a multiple of {GRAD_ACCUM}, "
                         f"1,000 to {TRAIN_PAIRS_CAP:,}).")
    out = OUT / "full"
    (out / "generated").mkdir(parents=True, exist_ok=True)
    sys.stdout = Tee(out / "log.txt")
    print(f"=== Layer 3 step 3b FULL RUN, {time.strftime('%Y-%m-%d %H:%M:%S %Z')}: {n:,} training pairs ===")
    hub = Hub()
    device = get_device()
    train, val, checks, names_sha = load_pairs()
    M = Model(device, hub)
    checks["3. the model's files have the listed sizes; SHA-256 recorded"] = (True, f"{len(M.model_sha)} files")
    print(f"✓ Model ready: prompt {M.prompt_source} ({hours_since(t0) * 60:.1f} min)")
    data = Data(train)
    T = Trainer(M, data, config_for(n, names_sha), out / "last.pt")
    if "checkpoints/last.pt" in hub.files("checkpoints"):     # a restarted run continues from the private repo
        T.load(hub.fetch("checkpoints/last.pt", out / "from_hub"))
        print(f"✓ Continuing from the private repo's checkpoint: {T.done:,} of {n:,} pairs done")
    else:
        random.seed(SEED)
        np.random.seed(SEED)
        torch.manual_seed(SEED)
        T.opt = make_optimizer(M.lora_params)
        print(f"✓ Starting fresh: {n:,} training pairs")

    def write_log():
        pd.DataFrame(T.history).to_csv(out / "train_log.csv", index=False)

    def on_checkpoint(row):
        write_log()
        hub.push([(out / "last.pt", "checkpoints/last.pt"), (out / "train_log.csv", "train_log.csv"),
                  (out / "log.txt", "full_log.txt")], f"checkpoint: {T.done:,} of {n:,} pairs")

    reset_peak(device)
    if T.done < n:
        T.train(n, CKPT_MINUTES, on_checkpoint)
    write_log()
    trained_ok = T.done == n and all(h["as_planned"] for h in T.history) and \
        sum(h["nonfinite_steps"] for h in T.history) == 0
    checks["4. training trained what it planned, every loss finite"] = (
        trained_ok, f"{T.done:,} pairs, {len(T.history)} checkpoints")
    from safetensors.torch import save_file
    lora_path = out / "pytorch_lora_weights.safetensors"
    save_file(lora_state(M), str(lora_path), metadata={"model": MODEL_REPO, "revision": REVISION,
                                                         "note": "private; FLUX Kommunity License v1.0 applies"})
    hub.push([(lora_path, "lora_final/pytorch_lora_weights.safetensors")], "the fine-tuned LoRA")
    sheet_ok = sample_sheet(M, val, out / "samples.jpg",
                            f"Layer 3 step 3b: FLUX 3 Image Klein Base + LoRA ({n:,} training pairs), {GEN_STEPS} steps, "
                            "step 2a's 12 sample pairs, centre 256 x 256 px")
    checks["6. the sample sheet: step 2a's 12 clean sample pairs, labelled generated, not a photo"] = (sheet_ok, "12 pairs")
    hub.push([(out / "samples.jpg", "samples.jpg")], "the sample sheet")

    # ── the 645 pictures, pushed PUSH_EVERY at a time with a CSV of their rows; pictures already on the repo (from an
    #    earlier machine) are not made again ──
    done_on_hub = {p.rsplit("/", 1)[-1] for p in hub.files("generated_before_photos")}
    made, made_ok, batch, rows, t_gen = {}, [], [], [], time.time()

    def push_batch():
        part = out / "generated_csv" / f"part-{len(done_on_hub) + len(batch):04d}.csv"
        part.parent.mkdir(exist_ok=True)
        pd.DataFrame(rows).to_csv(part, index=False)
        if hub.push(batch + [(part, f"generated_csv/{part.name}")],
                    f"generated before-photos (generated, not photos): {len(done_on_hub) + len(batch)} of 645"):
            done_on_hub.update(Path(b[0]).name for b in batch)
            return True
        return False

    for r in val.sort_values("pair_index").itertuples():
        if r.after_image in done_on_hub:
            continue
        path = out / "generated" / r.after_image
        after, before = Data.read_rgb(PHOTOS / r.after_image), Data.read_rgb(PHOTOS / r.before_image)
        gen = generate(M, after, r.pair_index)
        ok = write_picture(gen, path)
        made[r.after_image] = path
        made_ok.append(ok)
        rows.append({"pair_index": r.pair_index, "image": r.after_image, "event": r.event, "clean": bool(r.clean),
                     "reads_back_exactly": ok, "psnr_vs_real_before": round(psnr_db(gen, before), 4),
                     "psnr_copy_vs_real_before": round(psnr_db(after, before), 4), "sha256": sha256(path)})
        batch.append((path, f"generated_before_photos/{r.after_image}"))
        if len(batch) >= PUSH_EVERY and push_batch():
            batch, rows = [], []
            print(f"  {len(done_on_hub)} of 645 pictures pushed; {(time.time() - t_gen) / max(1, len(made)):.1f} s each",
                  flush=True)
    if batch and push_batch():
        batch, rows = [], []

    # ── all 645 together: pictures made on another machine are fetched, every one compared with the repo's copy,
    #    then zipped with a README for step 3c; the CSV rows of every batch, from every machine, in one file ──
    names = sorted(val["after_image"])
    listing = hub.files("generated_before_photos")
    complete = {p.rsplit("/", 1)[-1] for p in listing} == set(names) and not batch
    same_all = zip_ok = pushed_zip = False
    zip_sha = None
    if complete:
        have = {p.name for p in (out / "generated").glob("*.png")}
        if set(names) - have:
            fetched = hub.fetch_folder("generated_before_photos", out / "from_hub")
            for k in set(names) - have:
                shutil.copy2(fetched / k, out / "generated" / k)
        same_all = all(listing[f"generated_before_photos/{k}"][1]
                       == file_id(out / "generated" / k, listing[f"generated_before_photos/{k}"][0]) for k in names)
        zpath = out / "generated_before_photos.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as zf:
            zf.writestr("README.txt", ZIP_NOTE)
            for k in names:
                zf.write(out / "generated" / k, k)
        with zipfile.ZipFile(zpath) as zf:
            zip_ok = sorted(zf.namelist()) == sorted(["README.txt", *names]) and zf.testzip() is None
        zip_sha = sha256(zpath)
        parts = hub.fetch_folder("generated_csv", out / "from_hub")
        G = pd.concat([pd.read_csv(f) for f in sorted(parts.glob("*.csv"))])
        G = G.drop_duplicates("image", keep="last").sort_values("pair_index")
        G.to_csv(out / "generated.csv", index=False)
        zip_ok = zip_ok and len(G) == 645 and set(G["image"]) == set(names) and bool(G["reads_back_exactly"].all())
        pushed_zip = hub.push([(zpath, "generated_before_photos.zip"), (out / "generated.csv", "generated.csv")],
                              "all 645 generated before-photos (generated, not photos), zipped, and their CSV")
    checks["5. the 645 pictures: 1024 x 1024, reading back exactly, on the private repo byte for byte, all in the zip"] = (
        complete and same_all and all(made_ok) and zip_ok and pushed_zip,
        f"{len(listing)} of 645 on the repo, {len(made)} made on this machine; the same as the repo's: {same_all}; "
        f"zip {zip_sha[:16] + '...' if zip_sha else 'not made'}")
    summary = {"task": "Layer 3 step 3b, full run", "versions": versions(), "device": device_name(device),
               "script_sha256": sha256(__file__),
               "model": {"repo": MODEL_REPO, "revision": REVISION, "sha256": M.model_sha},
               "compressor_check_miou": COMPRESSOR_CHECK_MIOU, "bar": BAR, "prompt": PROMPT,
               "prompt_source": M.prompt_source, "config": T.config, "history": T.history, "gen_steps": GEN_STEPS,
               "lora_sha256": sha256(lora_path), "zip_sha256": zip_sha,
               "label": "Every generated picture is generated, not a photo.",
               "peak_gb": peak_gb(device), "hours_this_machine": round(hours_since(t0), 3),
               "private_repo": hub.repo}
    finish(checks, summary, out / "summary.json")
    hub.push([(out / "summary.json", "summary.json"), (out / "log.txt", "full_log.txt"),
              (out / "train_log.csv", "train_log.csv")], "summary: all checks passed")
    print(f"Done. Everything is in the private repo {hub.repo}; this machine can now be terminated.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Layer 3 step 3b: FLUX 3 Image Klein Base + LoRA on a rented 48 GB GPU")
    ap.add_argument("stage", choices=["setup", "smoke", "full"])
    ap.add_argument("--train-pairs", type=int, default=None, help="full: the number the smoke test printed")
    args = ap.parse_args(argv)
    WORK.mkdir(parents=True, exist_ok=True)
    {"setup": stage_setup, "smoke": stage_smoke, "full": stage_full}[args.stage](args)


if __name__ == "__main__":
    main()
