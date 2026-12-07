# Task A3 results: R9 fine-tuned on RescueNet with a split by area ("unseen ground")

> **7 Dec, second seed:** the same recipe with seed 7 (A3s7) misses the building bar (0.3851 against 0.47; destroyed 0.3267 passes), because the epoch rule kept epoch 1 of 40. So the pass below holds for one of two seeds. See [A3s7 results](results/TaskA3s7-RescueNet-area/README.md).

**Owner:** Tamanna (A3-0 run by Tamanna on 3 Dec; A3-1 smoke test, A3-1 full run and A3-2 test run on 6 Dec on Kaggle account `tamannamou123` on her behalf after Abrar's approval). **Plan:** [TaskA3_AreaSplit_Plan.md](TaskA3_AreaSplit_Plan.md). **Why:** A2 passed both bars on RescueNet's official split, but A2-3 found that 449 of the 450 test photos overlap ground seen in training or validation ([A2 README](TaskA2_FineTune_README.md)). A3 holds out one physical end of Mexico Beach with a 10 m gap so 0 test photos overlap any training or validation photo.

- **A3-0 (area split, CPU):** [17.4 min][aconfig], all [19 checks passed][achecks].
- **A3-1 (smoke test, 1 epoch, T4):** [2.0 min][smoke], `1.01` min/epoch, all 5 checks passed.
- **A3-1 (full fine-tune, 40 epochs, T4):** [42.0 min][choice], `0.97` min/epoch, all [5 checks passed][ftchecks].
- **A3-2 (held-out area test, once, CPU):** [22.3 min][config], all [9 checks passed][checks].

## Result

**A3 passes both bars on unseen ground.** At 0.5 m per pixel with 8-view TTA, on all 436 held-out photos in the north-west end of Mexico Beach (0 overlap with train or validation):

| Model (same 436 held-out photos, 0.5 m TTA) | Building IoU | Destroyed IoU | mIoU | Intact IoU | Damaged IoU | Destroyed recall | Destroyed precision | Role |
|---|---|---|---|---|---|---|---|---|
| **A3 (unseen ground)** | **[0.5343][scores]** | **[0.4115][scores]** | **[0.5246][scores]** | 0.2925 | 0.4521 | 0.5742 | 0.5923 | **Decides (passes both bars)** |
| A3 (standard, no TTA) | [0.5064][scores] | [0.3923][scores] | [0.4975][scores] | 0.2501 | 0.4134 | 0.5904 | 0.5390 | Information |
| A2 (seen ground, RescueNet's own split) | [0.6546][scores] | [0.5400][scores] | [0.6642][scores] | 0.5159 | 0.6406 | 0.7256 | 0.6785 | Reference (trained on this ground) |
| R9 unchanged (never saw RescueNet) | [0.2401][scores] | [0.1481][scores] | [0.3500][scores] | 0.2939 | 0.1531 | 0.6729 | 0.1596 | Reference (zero-shot satellite) |
| **Bars, fixed before A1** | **0.47** | **0.23** | (none) | | | | | Both met by A3 |

- **Gain over zero-shot R9 on unseen ground (TTA):** `+0.2942` building IoU (`0.2401` to `0.5343`), `+0.2634` destroyed IoU (`0.1481` to `0.4115`), and `+0.1746` mIoU (`0.3500` to `0.5246`).
- **What having seen the ground is worth (A2 minus A3 on the exact same 436 photos, TTA):** `+0.1203` building IoU (`0.6546` vs `0.5343`), `+0.1284` destroyed IoU (`0.5400` vs `0.4115`), and `+0.1397` mIoU (`0.6642` vs `0.5246`).
- **Same prediction code as A2-2:** A2 on the 46 held-out photos from RescueNet's official test split reproduces A2-2's per-photo counts identically (92 of 92 photo-mode counts match, `0.00000%` of pixels differ; [checks.json][checks]).

**Against the pre-run expectation ([plan, section 6](TaskA3_AreaSplit_Plan.md#6-my-expectation-written-before-the-run)):**
- **Passes both bars:** right (`0.5343 >= 0.47` and `0.4115 >= 0.23`).
- **Destroyed IoU 0.30 to 0.55:** right ([0.4115][scores]).
- **Building IoU 0.55 to 0.72:** slightly outside on the low side ([0.5343][scores], `0.0157` below `0.55`).
- **0.02 to 0.10 below A2 in building IoU:** wider than expected (`0.1203` below A2's `0.6546`). Seeing the same streets in training gave A2 a larger lift than anticipated, especially on intact buildings (`0.5159` vs `0.2925`).
- **R9 unchanged near its A1 level:** right (`0.2401` building IoU, `0.1481` destroyed IoU).

**What this shows, and what it still doesn't show:**
- **It shows** that fine-tuning R9 for ~0.73 GPU hours adapts the satellite model to RescueNet's straight-down drone camera and 0.5 m scale well enough to clear both bars on **unseen streets** (`0` overlap with training or validation).
- **Caveats that remain:**
  1. **Same storm and town (Hurricane Michael, Mexico Beach):** A3 tests unseen ground inside the same disaster and drone campaign, not a new storm or a different city.
  2. **Hardest-hit part of town:** 174 of the 436 held-out photos (40%) contain a destroyed building, compared with 19% in training and 10% in validation. As noted in the plan before running, destroyed IoU benefits from dense destroyed pixels, whereas intact buildings are scarcer and harder to separate from minor damage here.
  3. **Satellite scores after fine-tuning were not re-measured.** R9 itself, the 8-bit browser file, and the website stay unchanged unless a separate drone mode is explicitly added.

## The area split (A3-0)

Built on 3 Dec on CPU ([config.json][aconfig], [checks.json][achecks]), using the exact geographic rule fixed in the plan (origin 29.9457 deg N, 85.4126 deg W; coastal axis bearing 302 deg; 10 m safety margin around every turned photo footprint):

| Zone | Photos | From RescueNet train / val / test | Holding no / minor / major damage / total destruction | Overlap with other zones |
|---|---|---|---|---|
| **Test (north-west end, >= 1,394 m)** | 436 | 347 / 43 / 46 | 102 / 118 / 76 / **174** | **0** of 436 overlap train or val |
| **Train (middle band)** | 3,513 | 2,807 / 359 / 347 | 1,514 / 1,317 / 937 / 672 | Separated by 10 m gaps on both ends |
| **Validation (south-east end, <= -1,180 m)** | 425 | 348 / 36 / 41 | 246 / 238 / 140 / 44 | **0** of 425 overlap train or test |
| Dropped in test gap | 45 | 34 / 4 / 7 | 20 / 16 / 8 / 5 | Excluded |
| Dropped in val gap | 75 | 59 / 7 / 9 | 20 / 22 / 27 / 10 | Excluded |

- All 19 checks passed, including `0` pixel duplicates across all 4,494 photos and `4,044` of `4,044` training/validation photos reproducing A2-0's 0.5 m arrays identically.

## The epoch, chosen on validation only (A3-1)

Same recipe as A2 (R9 weights, crop 128, 40 epochs, seed 42, Lovasz joining at epoch 33) and the same selection rule fixed before running: highest `min(building IoU / 0.47, destroyed IoU / 0.23)` on the 425 south-east validation photos at 0.5 m with TTA; ties to higher mIoU.

**Chosen epoch: [31 of 40][choice]** (`a3_chosen.pth`, 130,439,435 bytes, MD5 `d7682e66df1b4ef5b2cd209dab269989`). Selected rows from [val_per_epoch.csv][valcsv] (validation, TTA):

| Epoch | Building IoU | Destroyed IoU | mIoU | Intact IoU | Damaged IoU | Score |
|---|---|---|---|---|---|---|
| 0 (R9 unchanged) | 0.4057 | 0.0302 | 0.4045 | 0.4085 | 0.2732 | 0.1315 |
| 1 | 0.4871 | 0.0581 | 0.4094 | 0.3080 | 0.3513 | 0.2528 |
| 5 | 0.6220 | 0.0696 | 0.4660 | 0.4371 | 0.4017 | 0.3025 |
| 10 | 0.6109 | 0.0532 | 0.4583 | 0.4266 | 0.3994 | 0.2311 |
| 20 | 0.6376 | 0.0718 | 0.4664 | 0.4482 | 0.3867 | 0.3124 |
| 26 | 0.6643 | 0.0745 | 0.4786 | 0.4649 | 0.4132 | 0.3240 |
| **31 (chosen)** | **0.6477** | **0.0750** | **0.4713** | **0.4379** | **0.4128** | **0.3263** |
| 34 | 0.6688 | 0.0710 | 0.4727 | 0.4393 | 0.4164 | 0.3089 |
| 40 (last) | 0.6630 | 0.0670 | 0.4649 | 0.4201 | 0.4093 | 0.2912 |

- As warned in the plan, the south-east validation zone holds only 44 photos with a destroyed building (3% of RescueNet's destroyed pixels), so validation destroyed IoU stayed low and noisy (`0.05` to `0.075`) and determined the choice score on every epoch. Even so, validation building IoU rose steadily from `0.4057` to `0.669`, and epoch 31 transferred cleanly to the held-out north-west area (`0.5343` building IoU, `0.4115` destroyed IoU).
- Training loss stepped from `0.0441` (epoch 32) to `0.1489` (epoch 33) when Lovasz (`0.4`) joined the loss, exactly as in A2 and R9.

## Confusion matrix and error analysis (0.5 m, TTA, 436 held-out photos)

Pixels from [confusion_A3_tta.csv][cmA3]. The share of each true class is in brackets.

| True \ Predicted (A3 TTA) | Background | Intact | Damaged | Destroyed |
|---|---|---|---|---|
| Background | 7,610,989 (96.9%) | 11,722 (0.1%) | 104,511 (1.3%) | 130,173 (1.7%) |
| Intact | 16,490 (13.4%) | 43,816 (35.7%) | **55,604 (45.3%)** | 6,789 (5.5%) |
| Damaged | 52,119 (19.3%) | 15,200 (5.6%) | 195,686 (72.4%) | 7,191 (2.7%) |
| Destroyed | **152,617 (41.8%)** | 174 (0.0%) | 2,550 (0.7%) | 209,460 (57.4%) |

- **Background falsely called destroyed drops by 9.5x vs zero-shot R9:** from `1,239,036` pixels (`3.40x` true destroyed area in [confusion_R9_tta.csv][cmR9]) down to `130,173` pixels (`0.36x` true destroyed in [confusion_A3_tta.csv][cmA3]; A2 on the same photos: `109,136` pixels, `0.30x` in [confusion_A2_tta.csv][cmA2]). Across the 262 held-out photos containing no destroyed building, `65` still receive some destroyed pixels under A3 (vs `115` under R9 and `34` under A2; [per_photo.csv][perphoto]).
- **Building detection (any grade):** A3 finds `70.8%` of true building pixels at `68.5%` precision (R9: `66.0%` recall / `27.4%` precision; A2 seen ground: `79.3%` recall / `78.9%` precision).
- **Two main remaining errors on unseen ground:** `45.3%` of true intact building pixels are graded as damaged (pulling intact IoU to `0.2925`), and `41.8%` of true destroyed pixels are missed as background (vs `27.2%` under A2).

## GPU hours

| Step | Hardware | Notebook time |
|---|---|---|
| A3-0 area split (`taska-a3-0-area-split`) | CPU | [17.4 min][aconfig] |
| A3-1 smoke test (1 epoch + val) | 1x Tesla T4 (`acc4`) | [2.0 min][smoke] |
| A3-1 full fine-tune (40 epochs + val) | 1x Tesla T4 (`acc4`) | [42.0 min][choice] |
| A3-2 held-out test (A3, A2, R9 on 436 photos) | CPU (`acc4`) | [22.3 min][config] |

Total GPU notebook time: **44.0 min (~0.73 GPU hours)** against the plan's 0.75 h estimate and 2.5 h guard.

## For the paper

"Because RescueNet's official split is by photo rather than by area (449 of 450 test photos overlap training or validation ground), we evaluate spatial generalization on a held-out geographic split of Mexico Beach (436 north-west photos, separated by a 10 m buffer with 0 overlapping training or validation photos; 3,513 train and 425 south-east validation photos). Starting from our after-only satellite U-Net R9 and fine-tuning for 40 epochs (42 min on one T4), the chosen epoch (31) clears both pre-registered bars on unseen ground at 0.5 m with 8-view TTA: building IoU rises from 0.2401 (zero-shot R9) to 0.5343 (bar 0.47) and destroyed IoU rises from 0.1481 to 0.4115 (bar 0.23), with mIoU 0.5246. On the exact same 436 photos, A2 (which saw this ground during training under RescueNet's split) scores 0.6546 building IoU and 0.5400 destroyed IoU, showing that seen-ground overlap accounts for roughly 0.12 IoU on both metrics. This confirms short fine-tuning adapts R9 to straight-down UAV imagery on unseen streets within the same storm, while cross-event drone transfer remains future work."

## Files

| Folder | Files |
|---|---|
| [results/TaskA3-area/](results/TaskA3-area/) (A3-0) | [checks.json][achecks] (19/19 passed), [config.json][aconfig] |
| [results/TaskA3-finetune/](results/TaskA3-finetune/) (A3-1) | [choice.json][choice], [smoke_choice.json][smoke], [val_per_epoch.csv][valcsv], [config.json][ftconfig], [checks.json][ftchecks] |
| [results/TaskA3-RescueNet-area/](results/TaskA3-RescueNet-area/) (A3-2) | [scores.csv][scores], [confusion_A3_tta.csv][cmA3], [confusion_A2_tta.csv][cmA2], [confusion_R9_tta.csv][cmR9], [per_photo.csv][perphoto], [checks.json][checks], [config.json][config] |

**Licence and privacy:** numbers only. No RescueNet photo, mask, or derived image is committed to git or placed on the website. The arrays (`tamannamou123/rescuenet-area`) and checkpoint (`a3_chosen.pth`) remain private on Kaggle.

## A3 with seed 7 (7 Dec)

Asked in [Plan 5, task 1](../Plan_5/Plan_5_Brief.md): one seed can be lucky, so A3 ran again with a second seed. Abrar's script started it on 7 Dec, from copies of A3's two notebooks ([training](taska-a3-1s7-finetune-r9-area.ipynb), [test](taska-a3-2s7-test-area-once.ipynb)). I compared every code cell with A3's: only the seed (7 instead of 42), the output names and the expectation differ. Same zones, same recipe, same epoch rule, same bars.

**Result: A3s7 fails.** It misses the building bar and passes the destroyed bar.

**What I checked:**
- All [5 training checks][s7ftchecks] and all [9 test checks][s7checks] passed, and neither [log][s7log1] ([test log][s7log2]) holds a failed check.
- [choice.json][s7choice]: all 40 epochs ran ([43.7 min][s7choice] on a T4), and the epoch kept was **epoch [1][s7choice] of 40**. The test run scored that same checkpoint (its MD5 check passed).
- [scores.csv][s7scores]: I recomputed building, destroyed and mean IoU from [confusion_A3_tta.csv][s7cmA3]. They match to 4 decimals.

**Against the rule and the expectation, both fixed before the run** (in the [training notebook](taska-a3-1s7-finetune-r9-area.ipynb) and the [Plan 5 brief](../Plan_5/Plan_5_Brief.md)):

| Fixed before the run | Result (436 held-out photos, 0.5 m, TTA) | Met? |
|---|---|---|
| **Rule:** building IoU at least 0.47 | [0.3851][s7scores] | **no** |
| **Rule:** destroyed IoU at least 0.23 | [0.3267][s7scores] | yes |
| Expected building IoU 0.50 to 0.57 | [0.3851][s7scores] | no (0.115 below) |
| Expected destroyed IoU 0.36 to 0.46 | [0.3267][s7scores] | no (0.033 below) |

**Both seeds and their mean** (the same 436 held-out photos, 0.5 m, TTA):

| | Epoch kept | Building IoU | Destroyed IoU | mIoU |
|---|---|---|---|---|
| A3, seed 42 | [31][choice] of 40 | [0.5343][scores] | [0.4115][scores] | [0.5246][scores] |
| A3s7, seed 7 | [1][s7choice] of 40 | [0.3851][s7scores] | [0.3267][s7scores] | [0.4347][s7scores] |
| **Mean of the two seeds** | | **0.4597** | **0.3691** | **0.4796** |
| Bars | | 0.47 | 0.23 | |

- The mean misses the building bar too, by 0.010. Because A3s7 fails, the paper gives both seeds rather than the mean, as the rule fixed before the run said.
- **Why seed 7 failed: the epoch rule kept a barely trained model.** The rule keeps the epoch with the highest min(building IoU ÷ 0.47, destroyed IoU ÷ 0.23) on the validation zone.
  - In both seeds, destroyed IoU set that minimum on all 40 epochs ([seed 42][valcsv], [seed 7][s7val]), so building IoU never counted.
  - The validation zone holds only 44 photos with a destroyed building, so its destroyed IoU stays between about 0.05 and 0.09 and moves by chance from epoch to epoch.
  - Seed 7's epoch 1 beat epoch 16 by 0.0007 of validation destroyed IoU (0.0905 against 0.0898), while its validation building IoU was 0.3577 against 0.6510 ([val_per_epoch.csv][s7val]).
  - The plan warned that this validation zone was weak ([section 3](TaskA3_AreaSplit_Plan.md#3-validation-from-the-training-side-only-with-its-own-gap)). This run shows how much that matters.
- **What epoch 1 gets wrong on the held-out area:** it calls 265,474 background pixels intact buildings, against 11,722 for seed 42's epoch 31 ([seed 7][s7cmA3], [seed 42][cmA3]). That pulls its building precision from 0.685 to 0.492 and its intact IoU from 0.2925 to 0.1122.
- A2's and R9's rows in the seed-7 run match A3's run to 4 decimals ([seed 7][s7scores], [seed 42][scores]). A2's TTA row differs only from the 6th decimal, from the CPU's arithmetic in the 8-view average.

**What this means:** seed 42 shows that the recipe *can* clear both bars on unseen ground. It isn't reliable yet, because the epoch choice rests on a validation zone with too little destruction to measure. A fairer repeat needs a new rule, fixed before a new run: for example, a validation zone with more destroyed buildings, or keeping the last epoch. The held-out test zone must never be used to choose.

**Files:** [results/TaskA3s7-finetune/](results/TaskA3s7-finetune/) ([choice.json][s7choice], [val_per_epoch.csv][s7val], [checks.json][s7ftchecks], [config.json][s7ftconfig]) and [results/TaskA3s7-RescueNet-area/](results/TaskA3s7-RescueNet-area/) ([scores.csv][s7scores], [confusion_A3_tta.csv][s7cmA3], [checks.json][s7checks], [config.json][s7config], and [Abrar's README][s7readme] with more of the epoch table). The checkpoint `a3s7_chosen.pth` stays private on Kaggle.

[s7choice]: results/TaskA3s7-finetune/choice.json
[s7val]: results/TaskA3s7-finetune/val_per_epoch.csv
[s7ftchecks]: results/TaskA3s7-finetune/checks.json
[s7ftconfig]: results/TaskA3s7-finetune/config.json
[s7log1]: results/TaskA3s7-finetune/taska-a3-1s7-finetune-r9-area.log
[s7log2]: results/TaskA3s7-RescueNet-area/taska-a3-2s7-test-area-once.log
[s7scores]: results/TaskA3s7-RescueNet-area/scores.csv
[s7cmA3]: results/TaskA3s7-RescueNet-area/confusion_A3_tta.csv
[s7checks]: results/TaskA3s7-RescueNet-area/checks.json
[s7config]: results/TaskA3s7-RescueNet-area/config.json
[s7readme]: results/TaskA3s7-RescueNet-area/README.md
[achecks]: results/TaskA3-area/checks.json
[aconfig]: results/TaskA3-area/config.json
[choice]: results/TaskA3-finetune/choice.json
[smoke]: results/TaskA3-finetune/smoke_choice.json
[valcsv]: results/TaskA3-finetune/val_per_epoch.csv
[ftconfig]: results/TaskA3-finetune/config.json
[ftchecks]: results/TaskA3-finetune/checks.json
[scores]: results/TaskA3-RescueNet-area/scores.csv
[config]: results/TaskA3-RescueNet-area/config.json
[checks]: results/TaskA3-RescueNet-area/checks.json
[cmA3]: results/TaskA3-RescueNet-area/confusion_A3_tta.csv
[cmA2]: results/TaskA3-RescueNet-area/confusion_A2_tta.csv
[cmR9]: results/TaskA3-RescueNet-area/confusion_R9_tta.csv
[perphoto]: results/TaskA3-RescueNet-area/per_photo.csv
