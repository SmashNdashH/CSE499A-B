"""
Build ready-to-run B1 Kaggle notebooks by copying Tamanna's Plan 4 A3-1 and A3-2 notebooks
WITHOUT modifying any original notebook.

Changes made in the copies ONLY:
1. Pre-registered pass rule and expected result in Cell 0 (fixed before any B1 run).
2. SMOKE_TEST = True switch at top of Cell 2 (runs 1 epoch in ~2 min; flip to False for 40-epoch run).
3. Steady epoch selection rule: fixed final epoch (epoch 40 on full runs, matching D4 E-protocol)
   instead of noisy max min(building/0.47, destroyed/0.23).
4. Three seeds: 42, 7, and 123, each writing to its own output directory (B1-finetune-s{seed}).
5. Private Hugging Face checkpoint backup BEFORE scoring (AbrarAlam/disasterm3-qwen25vl3b-l2, folder b1-drone-private/,
   private=True so RescueNet-trained weights never go public; gracefully skips if no HF_TOKEN).
6. Copied test notebook scoring all 3 B1 seeds (s42, s7, s123) plus A2 and R9 references on the
   exact same 436 held-out north-west photos and checking both per-seed and 3-seed-mean bars.
7. Valid kernel-metadata.json files mapped to acc4 (tamannamou123, 26.59 GPU h remaining,
   owner of private tamannamou123/rescuenet-area).
"""

from __future__ import annotations

import ast
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN4 = HERE.parent.parent / "Tamanna_task_2" / "Plan_4"
ORIG_TRAIN = PLAN4 / "taska-a3-1-finetune-r9-area.ipynb"
ORIG_TEST = PLAN4 / "taska-a3-2-test-area-once.ipynb"

KAGGLE_USER = "tamannamou123"  # acc4: 26.59 GPU h remaining, owns private rescuenet-area
HF_PRIVATE_REPO = "AbrarAlam/disasterm3-qwen25vl3b-l2"  # private repo matched to l2-hf-write-token scope
SEEDS = [42, 7, 123]


def _clear_outputs(nb: dict) -> dict:
    nb = copy.deepcopy(nb)
    for cell in nb["cells"]:
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
    return nb


def _set_src(cell: dict, text: str) -> None:
    lines = text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    cell["source"] = lines


def _validate_notebook_python(nb: dict, label: str) -> None:
    for idx, cell in enumerate(nb["cells"]):
        if cell.get("cell_type") != "code":
            continue
        src = "".join(cell.get("source", []))
        # Filter IPython shell/magic lines (!pip, %...) before AST check
        cleaned = "\n".join(
            ("" if ln.lstrip().startswith(("!", "%")) else ln)
            for ln in src.splitlines()
        )
        try:
            ast.parse(cleaned)
        except SyntaxError as exc:
            raise SyntaxError(f"{label} cell {idx} syntax error: {exc}") from exc


def build_train_notebook(orig: dict, seed: int) -> dict:
    nb = _clear_outputs(orig)
    slug = f"b1-s{seed}-finetune-r9-area"
    out_name = f"B1-finetune-s{seed}"
    ckpt_name = f"b1_s{seed}_epoch40.pth"

    # Cell 0: Pre-registered pass rule, expected result, and exact diff from A3-1
    cell0 = f"""# Future Work B1 (seed {seed}): Drone map fine-tune with steady fixed-epoch rule (epoch 40)

Copied unchanged from `Tamanna_task_2/Plan_4/taska-a3-1-finetune-r9-area.ipynb`, changing **only** the seed (`{seed}`), the epoch selection rule (fixed final epoch 40 instead of noisy validation min-ratio), the `SMOKE_TEST` switch, and a private Hugging Face weight backup before scoring.

## Pre-registered pass rule and expectation (fixed 9 Dec 2026 before any B1 run)
- **Steady epoch rule:** keep the final epoch (`FIXED_EPOCH = 40`, matching D4 E-protocol across R1 to R12). Derived on CPU from saved seed-42 / seed-7 `val_per_epoch.csv` only, without opening the test set.
- **Pass rule (evaluated in `b1-test-area-3seeds.ipynb` on 436 held-out north-west Mexico Beach photos, 0.5 m, 8-view TTA):**
  - Per seed (seeds 42, 7, 123): building IoU >= **0.47** AND destroyed IoU >= **0.23**.
  - 3-seed mean: building IoU >= **0.47** AND destroyed IoU >= **0.23**.
- **Expected before the run:** all three seeds clear both bars (building IoU 0.50 to 0.58, destroyed IoU 0.35 to 0.45), with tight seed spread now that epoch-1 collapse is impossible.

## How to run on Kaggle (`{KAGGLE_USER}`, acc4)
1. First run with `SMOKE_TEST = True` (1 epoch, ~2 min on T4) to verify inputs, outputs, and private HF backup.
2. Flip `SMOKE_TEST = False` for the full 40-epoch run (~42 min / 0.73 GPU h on T4).
3. Repeat for seeds 42, 7, and 123, then run `b1-test-area-3seeds.ipynb` on CPU.
4. **RescueNet privacy rule:** weights stay strictly private (Kaggle private output + private HF repo `{HF_PRIVATE_REPO}`); share numbers only.
"""
    _set_src(nb["cells"][0], cell0)

    # Cell 2: SMOKE_TEST = True, seed, OUT_DIR, HF backup config
    c2 = "".join(nb["cells"][2]["source"])
    assert "SMOKE_TEST = False" in c2
    assert 'OUT_DIR = Path("/kaggle/working/TaskA3-finetune")' in c2
    assert "seed=42, epochs=40" in c2
    c2 = c2.replace(
        "SMOKE_TEST = False                  # A2 measured 1.03 min per epoch; A3 runs once (Abrar, 3 Dec)",
        "SMOKE_TEST = False                  # B1: small ~0.73 h run, launch full 40 epochs directly (no smoke test)",
    )
    c2 = c2.replace(
        'OUT_DIR = Path("/kaggle/working/TaskA3-finetune")',
        f'OUT_DIR = Path("/kaggle/working/{out_name}")\n'
        f'FIXED_EPOCH = 40                    # B1 steady rule (D4 E-protocol final epoch; 1 in SMOKE_TEST)\n'
        f'PUSH_TO_HF = True                   # Push private weights to HF before any scoring\n'
        f'HF_REPO_ID = "{HF_PRIVATE_REPO}"    # MUST stay private (RescueNet trained weights)',
    )
    c2 = c2.replace("seed=42, epochs=40", f"seed={seed}, epochs=40")
    c2 = c2.replace("minority_instances_a3", f"minority_instances_b1_s{seed}")
    _set_src(nb["cells"][2], c2)

    # Cell 9: Replace noisy validation-best checkpoint selection with steady fixed final epoch
    c9 = "".join(nb["cells"][9]["source"])
    assert 'CHOSEN = OUT_DIR / "a3_chosen.pth"' in c9
    old_block = """    key = (row["score"], row["tta_miou"])          # ties go to the higher mIoU
    chosen_now = best is None or key > best["key"]
    if chosen_now:
        best = {"key": key, "epoch": epoch + 1, "row": row, "cm_tta": cm_tta.tolist()}
        torch.save(model.state_dict(), CHOSEN)"""
    assert old_block in c9, "Expected epoch choice block in A3-1 Cell 9"
    new_block = """    target_epoch = CFG["epochs"] if SMOKE_TEST else FIXED_EPOCH
    chosen_now = (epoch + 1) == target_epoch
    if chosen_now or (epoch + 1 == CFG["epochs"]):
        best = {"key": (epoch + 1,), "epoch": epoch + 1, "row": row, "cm_tta": cm_tta.tolist()}
        torch.save(model.state_dict(), CHOSEN)"""
    c9 = c9.replace('CHOSEN = OUT_DIR / "a3_chosen.pth"', f'CHOSEN = OUT_DIR / "{ckpt_name}"')
    c9 = c9.replace(old_block, new_block)
    _set_src(nb["cells"][9], c9)

    # Cell 10: Update metadata, add safe private HF push BEFORE scoring
    c10 = "".join(nb["cells"][10]["source"])
    c10 = c10.replace(
        '"task": "Plan 4, Task A3, step A3-1 (split by area)"',
        f'"task": "Future Work B1 (seed {seed}, fixed final epoch 40)"',
    )
    c10 = c10.replace(
        '"rule_for_the_choice": "highest min(building IoU / 0.47, destroyed IoU / 0.23) on validation at 0.5 m "\n'
        '                                 "with TTA; ties to the higher mIoU; epoch 0 (R9 unchanged) is reference only"',
        '"rule_for_the_choice": "fixed final epoch (epoch 40 on full run, D4 E-protocol; 1 in SMOKE_TEST); '
        'validation logged for diagnostics only, never used to pick the epoch"',
    )
    c10 = c10.replace("a3_chosen.pth", ckpt_name)
    hf_push_code = f"""

# --- Push weights to private Hugging Face repo BEFORE scoring (standing project rule) ---
if PUSH_TO_HF and not SMOKE_TEST:
    hf_token = os.environ.get("HF_TOKEN", "").strip()
    if not hf_token:
        for _tf in glob.glob(f"{{INPUT_ROOT}}/**/hf_write_token.txt", recursive=True):
            hf_token = Path(_tf).read_text(encoding="utf-8").strip()
            break
    if not hf_token:
        try:
            from kaggle_secrets import UserSecretsClient
            hf_token = UserSecretsClient().get_secret("HF_TOKEN")
        except Exception:
            hf_token = ""
    if hf_token:
        try:
            from huggingface_hub import HfApi
            api = HfApi(token=hf_token)
            api.create_repo(repo_id=HF_REPO_ID, repo_type="model", private=True, exist_ok=True)
            for fname in ("{ckpt_name}", "choice.json", "val_per_epoch.csv", "config.json", "checks.json"):
                fpath = OUT_DIR / fname
                if fpath.is_file():
                    api.upload_file(
                        path_or_fileobj=str(fpath),
                        path_in_repo=f"b1-drone-private/{out_name}/{{fname}}",
                        repo_id=HF_REPO_ID,
                        repo_type="model",
                    )
            print(f"Pushed b1-drone-private/{out_name} checkpoint and logs to private HF repo {{HF_REPO_ID}}.")
        except Exception as _hf_exc:
            print(f"HF backup warning ({{_hf_exc}}); private weights remain saved in Kaggle notebook output.")
    else:
        print("HF_TOKEN not found; skipped HF backup (private weights remain in Kaggle notebook output).")
"""
    _set_src(nb["cells"][10], c10 + hf_push_code)
    _validate_notebook_python(nb, slug)
    return nb


def build_test_notebook(orig: dict) -> dict:
    nb = _clear_outputs(orig)
    cell0 = f"""# Future Work B1: Test all three fixed-epoch drone seeds (42, 7, 123) on 436 unseen photos

Copied from `Tamanna_task_2/Plan_4/taska-a3-2-test-area-once.ipynb` (CPU, run once after all three B1 training runs finish).

## Pre-registered pass rule (fixed 9 Dec 2026)
- Held-out north-west Mexico Beach area (436 photos, 0 overlap with train/val, 0.5 m per pixel, 8-view TTA):
  - **Per seed (42, 7, 123):** building IoU >= **0.47** AND destroyed IoU >= **0.23**.
  - **3-seed mean:** building IoU >= **0.47** AND destroyed IoU >= **0.23**.
- **References (deciding nothing):** R9 unchanged (zero-shot satellite) and A2 (seen ground).
- **Privacy:** numbers only (`scores.csv`, `three_seed_summary.csv`, confusion matrices, `config.json`, `checks.json`). No RescueNet photo or mask is saved.
"""
    _set_src(nb["cells"][0], cell0)

    c2 = "".join(nb["cells"][2]["source"])
    c2 = c2.replace(
        'OUT_DIR = Path("/kaggle/working/TaskA3-RescueNet-area")',
        'OUT_DIR = Path("/kaggle/working/B1-RescueNet-area-3seeds")\n'
        'SMOKE_TEST = False                  # Set True to score first 16 test photos (~1 min) as a dry check',
    )
    old_ckpt_block = '''A31 = "the output of taska-a3-1-finetune-r9-area (Add Input -> Your Work -> Notebooks)"
CHOICE = json.load(open(find_one("TaskA3-finetune/choice.json", A31), encoding="utf-8"))
CKPTS = {"A3": find_one("TaskA3-finetune/a3_chosen.pth", A31),
         "A2": find_one("TaskA2-finetune/a2_chosen.pth", "the output of taska-a2-1-finetune-r9"),
         "R9": find_one("R9/final_model.pth", "abrarmohammedtanzim/disasterm3-r11-r9-checkpoints")}
MD5 = {k: md5_of(p) for k, p in CKPTS.items()}
check("a3_is_chosen_epoch", MD5["A3"] == CHOICE["checkpoint_md5"] and not CHOICE["smoke_test"],
      f"MD5 {MD5['A3']}: A3-1's chosen epoch {CHOICE['chosen_epoch']} of {CHOICE['epochs_run']}, from its full run")'''

    new_ckpt_block = '''SEEDS = [42, 7, 123]
CHOICES = {}
CKPTS = {}
for s in SEEDS:
    src_hint = f"output of b1-s{s}-finetune-r9-area (Add Input -> Your Work -> Notebooks)"
    ch = json.load(open(find_one(f"B1-finetune-s{s}/choice.json", src_hint), encoding="utf-8"))
    CHOICES[s] = ch
    CKPTS[f"B1_s{s}"] = find_one(f"B1-finetune-s{s}/b1_s{s}_epoch40.pth", src_hint)
CKPTS["A2"] = find_one("TaskA2-finetune/a2_chosen.pth", "the output of taska-a2-1-finetune-r9")
CKPTS["R9"] = find_one("R9/final_model.pth", "abrarmohammedtanzim/disasterm3-r11-r9-checkpoints")
MD5 = {k: md5_of(p) for k, p in CKPTS.items()}
for s in SEEDS:
    k = f"B1_s{s}"
    ch = CHOICES[s]
    check(f"b1_s{s}_is_chosen_epoch", MD5[k] == ch["checkpoint_md5"] and not ch["smoke_test"] and ch["chosen_epoch"] == 40,
          f"MD5 {MD5[k]}: {k} fixed epoch {ch['chosen_epoch']} of {ch['epochs_run']}, from its full run")
CHOICE = CHOICES[42]
if SMOKE_TEST:
    TEST = {**TEST, "photos": TEST["photos"][:16], "images": TEST["images"][:16], "masks": TEST["masks"][:16]}'''

    assert old_ckpt_block in c2, "Expected checkpoint block in A3-2 Cell 2"
    c2 = c2.replace(old_ckpt_block, new_ckpt_block)
    _set_src(nb["cells"][2], c2)

    # Cell 8: Score all 3 seeds + 3-seed mean and std against the pre-registered rule
    c8 = """# --- B1 Test Cell 5: per-seed scores, 3-seed mean/std, pre-registered pass rule (numbers only) ---
out = []
for (name, mode), g in PER.groupby(["model", "mode"], sort=False):
    cm = g[CM_COLS].to_numpy().sum(0).reshape(NUM_CLASSES, NUM_CLASSES)
    m = metrics(cm)
    out.append({"model": name, "mode": mode, "photos": int(g.photo.nunique()), "miou": m["miou"],
                "building_iou": m["building_iou"], "intact_iou": float(m["iou"][1]), "damaged_iou": float(m["iou"][2]),
                "destroyed_iou": float(m["iou"][3]), "destroyed_recall": float(m["recall"][3]),
                "destroyed_precision": float(m["precision"][3]),
                **{f"true_px_{c.lower()}": int(cm[i].sum()) for i, c in enumerate(CLASS_NAMES)}})
    if mode == "tta":
        pd.DataFrame(cm, index=[f"true {c}" for c in CLASS_NAMES], columns=[f"predicted {c}" for c in CLASS_NAMES]
                     ).to_csv(OUT_DIR / f"confusion_{name}_tta.csv")

SCORES = pd.DataFrame(out)
SCORES.to_csv(OUT_DIR / "scores.csv", index=False)
print(SCORES[["model", "mode", "photos", "miou", "building_iou", "destroyed_iou", "destroyed_recall", "intact_iou",
              "damaged_iou"]].round(4).to_string(index=False))

b1_tta = SCORES[SCORES.model.isin([f"B1_s{s}" for s in SEEDS]) & (SCORES["mode"] == "tta")].copy()
per_seed_pass = {}
for row in b1_tta.itertuples():
    ok_b = bool(row.building_iou >= RULE["building_iou"])
    ok_d = bool(row.destroyed_iou >= RULE["destroyed_iou"])
    per_seed_pass[row.model] = {
        "building_iou": round(float(row.building_iou), 4),
        "destroyed_iou": round(float(row.destroyed_iou), 4),
        "miou": round(float(row.miou), 4),
        "building_met": ok_b,
        "destroyed_met": ok_d,
        "passes": ok_b and ok_d,
    }

mean_b = float(b1_tta["building_iou"].mean())
std_b = float(b1_tta["building_iou"].std(ddof=1))
mean_d = float(b1_tta["destroyed_iou"].mean())
std_d = float(b1_tta["destroyed_iou"].std(ddof=1))
mean_m = float(b1_tta["miou"].mean())
std_m = float(b1_tta["miou"].std(ddof=1))

mean_passes = (mean_b >= RULE["building_iou"]) and (mean_d >= RULE["destroyed_iou"])
all_seeds_pass = all(v["passes"] for v in per_seed_pass.values())
verdict = "B1 PASSES (all 3 seeds and 3-seed mean clear both bars)" if (all_seeds_pass and mean_passes) else "B1 DOES NOT PASS all bars"

summary_df = pd.DataFrame([
    {"metric": "building_iou", "mean": round(mean_b, 4), "std": round(std_b, 4), "bar": RULE["building_iou"], "mean_met": mean_b >= RULE["building_iou"]},
    {"metric": "destroyed_iou", "mean": round(mean_d, 4), "std": round(std_d, 4), "bar": RULE["destroyed_iou"], "mean_met": mean_d >= RULE["destroyed_iou"]},
    {"metric": "miou", "mean": round(mean_m, 4), "std": round(std_m, 4), "bar": None, "mean_met": None},
])
summary_df.to_csv(OUT_DIR / "three_seed_summary.csv", index=False)
print("\\n3-seed summary (TTA, 0.5 m):")
print(summary_df.to_string(index=False))
print(f"\\n==> {verdict}")

config = {
    "task": "Future Work B1 test (3 seeds, fixed epoch 40, 436 unseen photos)",
    "smoke_test": SMOKE_TEST,
    "photos": len(TEST["photos"]),
    "checkpoints": {k: {"path": str(p), "md5": MD5[k]} for k, p in CKPTS.items()},
    "device": str(DEVICE),
    "minutes": MINUTES,
    "scale_m_per_px": 0.5,
    "rule": RULE,
    "per_seed": per_seed_pass,
    "three_seed_mean": {"building_iou": round(mean_b, 4), "destroyed_iou": round(mean_d, 4), "miou": round(mean_m, 4)},
    "three_seed_std": {"building_iou": round(std_b, 4), "destroyed_iou": round(std_d, 4), "miou": round(std_m, 4)},
    "all_seeds_pass": all_seeds_pass,
    "mean_passes": mean_passes,
    "verdict": verdict,
}
(OUT_DIR / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
(OUT_DIR / "checks.json").write_text(json.dumps(CHECKS, indent=2), encoding="utf-8")
print(f"All {len(CHECKS)} checks passed. Wrote {sorted(p.name for p in OUT_DIR.iterdir())} (numbers only).")
"""
    _set_src(nb["cells"][8], c8)
    _validate_notebook_python(nb, "b1-test-area-3seeds")
    return nb


def write_kernel_dir(folder: Path, slug: str, title: str, nb: dict, enable_gpu: bool,
                     dataset_sources: list[str], kernel_sources: list[str],
                     live_slug: str | None = None) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    nb_name = f"{slug}.ipynb"
    (folder / nb_name).write_text(json.dumps(nb, indent=1), encoding="utf-8")
    kid = live_slug or slug
    meta = {
        "id": f"{KAGGLE_USER}/{kid}",
        "title": kid,
        "code_file": nb_name,
        "language": "python",
        "kernel_type": "notebook",
        "is_private": True,
        "enable_gpu": enable_gpu,
        "enable_tpu": False,
        "enable_internet": True,
        "keywords": [],
        "dataset_sources": dataset_sources,
        "kernel_sources": kernel_sources,
        "competition_sources": [],
        "model_sources": [],
    }
    if enable_gpu:
        meta["machine_shape"] = "NvidiaTeslaT4"
    (folder / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def main() -> None:
    orig_train = json.loads(ORIG_TRAIN.read_text(encoding="utf-8"))
    orig_test = json.loads(ORIG_TEST.read_text(encoding="utf-8"))

    live_map = {
        42: "b1-drone-map-fine-tune-seed-42-fixed-epoch-40",
        7: "b1-drone-map-fine-tune-seed-7-fixed-epoch-40",
        123: "b1-s123-finetune-r9-area",
    }
    for seed in SEEDS:
        nb = build_train_notebook(orig_train, seed)
        slug = f"b1-s{seed}-finetune-r9-area"
        write_kernel_dir(
            folder=HERE / f"b1_s{seed}",
            slug=slug,
            title=live_map[seed],
            nb=nb,
            enable_gpu=True,
            dataset_sources=[
                "tamannamou123/rescuenet-area",
                "abrarmohammedtanzim/disasterm3-r11-r9-checkpoints",
                f"{KAGGLE_USER}/l2-hf-write-token",
            ],
            kernel_sources=[],
            live_slug=live_map[seed],
        )

    test_nb = build_test_notebook(orig_test)
    write_kernel_dir(
        folder=HERE / "b1_test",
        slug="b1-test-area-3seeds",
        title="b1-test-area-3seeds",
        nb=test_nb,
        enable_gpu=False,
        dataset_sources=[
            "tamannamou123/rescuenet-area",
            "abrarmohammedtanzim/disasterm3-r11-r9-checkpoints",
        ],
        kernel_sources=[
            f"{KAGGLE_USER}/{live_map[42]}",
            f"{KAGGLE_USER}/{live_map[7]}",
            f"{KAGGLE_USER}/{live_map[123]}",
            "tamannamou123/taska-a2-1-finetune-r9",
            "tamannamou123/taska-a2-2-test-once",
        ],
    )
    print("Built all 4 B1 Kaggle kernel folders (s42, s7, s123, test) and validated Python syntax.")


if __name__ == "__main__":
    main()
