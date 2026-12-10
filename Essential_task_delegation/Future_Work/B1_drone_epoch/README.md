# B1: Drone map steady epoch rule and three-seed repeatability (GPU package ready to run)

Future-work item B1 of [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md). CPU epoch-rule derivation completed on Abrar's PC; all four Kaggle notebooks are copied, syntax-checked, and ready to push on Abrar's go (nothing pushed or launched yet).

## What

Replaces the noisy validation epoch selection rule in the RescueNet area-split drone fine-tune (Plan 4 Task A3, fine-tuning our after-only satellite U-Net R9 on straight-down drone imagery) with a fixed steady epoch rule, and packages three independent training seeds (42, 7, and 123) plus one held-out test notebook scoring all three seeds on the exact same 436 unseen north-west Mexico Beach photos.

## Why

In Plan 4 Task A3, seed 42 cleared both pre-registered bars on unseen ground (building IoU 0.5343 >= 0.47, destroyed IoU 0.4115 >= 0.23), while seed 7 missed the building bar (0.3851) because the old selection rule (`max min(building IoU / 0.47, destroyed IoU / 0.23)`) picked **epoch 1 of 40** on the 425-photo south-east validation zone (which contains only 44 photos with destroyed buildings). A model claim is only reliable when seeds agree.

## CPU epoch-rule analysis (`analyze_epoch_rule.py`, `epoch_rule_analysis.csv`)

Derived purely from saved validation logs (`Tamanna_task_2/Plan_4/results/TaskA3-finetune/val_per_epoch.csv` and `TaskA3s7-finetune/val_per_epoch.csv`), without touching any test file:

- **Why the old rule broke:** Validation destroyed IoU stayed between 0.05 and 0.09 on all 40 epochs for both seeds, so `destroyed IoU / 0.23` was strictly smaller than `building IoU / 0.47` on **40 of 40 epochs** on both seed 42 and seed 7. Building IoU never influenced epoch selection at all, letting a noisy 0.0007 spike at epoch 1 win seed 7 despite poor 0.3577 building IoU.
- **Post-Lovasz plateau (epochs 33 to 40, cosine LR tapering to 1.5e-7):**
  - Seed 42: building IoU mean `0.6661 +/- 0.0021`, destroyed IoU mean `0.0677 +/- 0.0020`, mIoU mean `0.4681 +/- 0.0030`.
  - Seed 7: building IoU mean `0.6549 +/- 0.0030`, destroyed IoU mean `0.0650 +/- 0.0016`, mIoU mean `0.4669 +/- 0.0027`.
- **Chosen steady rule (fixed before any B1 GPU run):** **Fixed final epoch (`FIXED_EPOCH = 40`)**, matching the project's D4 E-protocol rule used across all satellite segmentation runs (R1 to R12). At epoch 40, seed 42 (`0.6630 / 0.0670 / 0.4649`) and seed 7 (`0.6545 / 0.0669 / 0.4662`) agree to three decimals on destroyed IoU and mIoU, with zero dependence on single-epoch validation noise.

## Pre-registered pass rule & expectation (fixed 9 Dec 2026)

- **Evaluation set:** 436 held-out north-west Mexico Beach photos (0 overlap with training or validation, 0.5 m per pixel, 8-view TTA).
- **Pass rule:**
  - **Per seed (42, 7, 123):** building IoU >= **0.47** AND destroyed IoU >= **0.23**.
  - **3-seed mean:** building IoU >= **0.47** AND destroyed IoU >= **0.23**.
- **Expected before the run:** all three seeds pass both bars (building IoU 0.50 to 0.58, destroyed IoU 0.35 to 0.45), closing the seed-7 epoch-1 failure.
- **RescueNet privacy rule:** all trained weights stay strictly private (private Kaggle outputs + the private HF repo `AbrarAlam/disasterm3-qwen25vl3b-l2`, folder `b1-drone-private/`, as the run logs show; this README first named a separate repo, `aftermap-b1-drone-private`, that the runs never used; corrected 10 Dec); only numbers are ever shared.

## Account assignment & GPU budget

- **Account:** `acc4` (`tamannamou123`, **26.59 GPU h remaining** of 30.00 h as of 9 Dec 2026; already owns private `tamannamou123/rescuenet-area` and `tamannamou123/taska-a2-1-finetune-r9`, so zero RescueNet data transfer is needed).
- **Estimated compute:** ~0.73 GPU h per full seed x 3 seeds = **~2.2 GPU h total** (+ ~2 min per smoke test); test notebook runs on **CPU** (~25 min, 0 GPU h).

## Numbered run steps (after Abrar's go)

1. **Smoke test seed 42 first (`SMOKE_TEST = True`, ~2 min on T4):**
   Push `b1_s42/` on `acc4` (`tamannamou123`). Confirm all 5 checks pass, 1 epoch runs in ~1 min, and `B1-finetune-s42/choice.json` writes cleanly.
2. **Full 40-epoch runs for seeds 42, 7, and 123 (~0.73 GPU h each):**
   Set `SMOKE_TEST = False` in `b1_s42/b1-s42-finetune-r9-area.ipynb`, `b1_s7/b1-s7-finetune-r9-area.ipynb`, and `b1_s123/b1-s123-finetune-r9-area.ipynb`, and push each on `acc4`.
   Each notebook saves `b1_s{seed}_epoch40.pth` and backs up weights + logs to the private Hugging Face repo `AbrarAlam/disasterm3-qwen25vl3b-l2`, folder `b1-drone-private/` (when `HF_TOKEN` is attached), BEFORE any test scoring.
3. **Held-out 3-seed test (CPU, once, ~25 min):**
   Once all three training kernels succeed, push `b1_test/` (`b1-test-area-3seeds.ipynb`, `enable_gpu: false`) on `acc4`.
4. **Verify outputs:**
   Check `B1-RescueNet-area-3seeds/scores.csv`, `three_seed_summary.csv`, `config.json`, and `checks.json`. Confirm zero RescueNet images were exported.

## Files in this folder

- `analyze_epoch_rule.py`: CPU analysis script comparing candidate epoch rules on saved seed-42 / seed-7 validation curves.
- `epoch_rule_analysis.csv` & `epoch_rule_summary.json`: saved CPU analysis outputs.
- `build_b1_notebooks.py`: reproducible builder that copies Plan 4's original notebooks unchanged except for seed, fixed-epoch rule, `SMOKE_TEST`, and private HF push.
- `b1_s42/b1-s42-finetune-r9-area.ipynb` + `kernel-metadata.json`
- `b1_s7/b1-s7-finetune-r9-area.ipynb` + `kernel-metadata.json`
- `b1_s123/b1-s123-finetune-r9-area.ipynb` + `kernel-metadata.json`
- `b1_test/b1-test-area-3seeds.ipynb` + `kernel-metadata.json`
