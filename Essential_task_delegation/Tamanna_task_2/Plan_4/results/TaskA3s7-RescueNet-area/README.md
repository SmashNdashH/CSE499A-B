# Task A3s7: A3 again with seed 7, on the same held-out area (7 Dec 2026, account 4)

**Result: fails one of A3's two bars.** On the 436 held-out north-west Mexico Beach photos (0.5 m, 8-view TTA), building IoU **0.3851** (bar 0.47, **missed**) and destroyed IoU **0.3267** (bar 0.23, met), mIoU 0.4347. Seed 42 (A3) passed both: 0.5343 and 0.4115. So the drone result on unseen ground holds for one of two seeds, and the paper must say so.

**Why:** the epoch picked on validation was **epoch 1 of 40**, a barely trained model. The choice rule's own design let it win, as shown below. All 9 of the scoring run's checks passed, so the code and data ran as for A3.

## What, and why

- **What:** A3's two notebooks copied with only the seed changed to 7 ([taska-a3-1s7-finetune-r9-area.ipynb](../../taska-a3-1s7-finetune-r9-area.ipynb), [taska-a3-2s7-test-area-once.ipynb](../../taska-a3-2s7-test-area-once.ipynb); A3's own notebooks unchanged): R9 fine-tuned for 40 epochs on the area split's training zone (43.7 min on a T4), the epoch picked on the south-east validation zone, then scored once on the north-west test zone with A2 and R9 on the same photos.
- **Why:** one seed can be lucky. The paper needs to know whether A3's pass repeats.

## The rule and the expectation, fixed before the run (7 Dec, 03:20)

| Fixed before the run | Result | Met |
|---|---|---|
| **Rule:** building IoU at least 0.47 | 0.3851 | **no** |
| **Rule:** destroyed IoU at least 0.23 | 0.3267 | yes |
| Expected: building 0.50 to 0.57 | 0.3851 | no |
| Expected: destroyed 0.36 to 0.46 | 0.3267 | no |
| If it passes, the paper gives the two-seed mean | it fails | the paper gives both seeds |

## Both seeds on the same 436 photos (8-view TTA)

| Model | Kept epoch | Building IoU | Destroyed IoU | mIoU |
|---|---|---|---|---|
| A3, seed 42 | 31 of 40 | 0.5343 | 0.4115 | 0.5246 |
| **A3s7, seed 7** | **1 of 40** | **0.3851** | **0.3267** | **0.4347** |
| A2 (seen ground, for reference) | 38 | 0.6546 | 0.5400 | 0.6642 |
| R9 unchanged | none | 0.2401 | 0.1481 | 0.3500 |

Sources: [scores.csv](scores.csv) (A3s7, A2, R9), [../TaskA3-RescueNet-area/scores.csv](../TaskA3-RescueNet-area/scores.csv) (A3). A2's and R9's rows are identical in both runs.

## Why epoch 1 was kept

The rule picks the epoch with the highest **min(building IoU / 0.47, destroyed IoU / 0.23)** on the validation zone (TTA). That zone has little destruction, so destroyed IoU there stays near 0.06 to 0.09, and its ratio is always the smaller one: **building IoU never decides the choice.**

| Epoch (seed 7) | Validation building IoU | Validation destroyed IoU | Score |
|---|---|---|---|
| 1 (kept) | 0.3577 | 0.0905 | 0.3934 |
| 16 | 0.6510 | 0.0898 | 0.3904 |
| 14 | 0.6367 | 0.0891 | 0.3873 |

Epoch 1 won by 0.0007 of destroyed IoU while its building IoU was 0.36 against 0.65. Across the 40 epochs the score swings between 0.24 and 0.39 with no trend ([val_per_epoch.csv](../TaskA3s7-finetune/val_per_epoch.csv), [choice.json](../TaskA3s7-finetune/choice.json)). Seed 42's run had the same flat, noisy score and happened to keep epoch 31. Both seeds' training loss also jumps from about 0.045 to 0.147 at epoch 33 and stays there; it is in both runs, so it is not what separates them.

**What this means:** A3's pass on unseen ground is real for seed 42, but the recipe isn't reliable, because the epoch choice rests on a validation zone with too little destruction to measure. A fairer test would need a rule fixed before a new run, for example a validation zone with more destroyed buildings or the last epoch; the test zone must not be used to choose.

## Files

- Here: `scores.csv`, `per_photo.csv` (pixel counts per photo, no pictures), `confusion_*_tta.csv`, `checks.json` (9 of 9 passed), `config.json`, the executed notebook and Kaggle's log.
- [../TaskA3s7-finetune/](../TaskA3s7-finetune/): `choice.json`, `val_per_epoch.csv`, `checks.json`, `config.json`, the executed training notebook and log. The checkpoint (`a3s7_chosen.pth`, MD5 `46f31045c6b2ba8ed1e15eacbd8ce6ff`) stays in the Kaggle run's output only.
- No RescueNet photo or mask is in this folder or in git.
