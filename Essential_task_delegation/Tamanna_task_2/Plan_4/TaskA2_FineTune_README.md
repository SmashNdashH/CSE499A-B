# Task A2 results: R9 fine-tuned on RescueNet's drone photos

**Owner:** Tamanna. **Plan:** [TaskA2_FineTune_Plan.md](TaskA2_FineTune_Plan.md), approved by Abrar on 1 Dec 2026, with his pixel-hash addition. **Why:** in A1, R9 failed both bars on these photos ([A1 README](TaskA_RescueNet_README.md)). **Runs:** 1–2 Dec 2026 on my Kaggle account.
- **A2-0 (data):** CPU; [26.9 min][ctrain] for train and [7.3 min][cval] for validation.
- **A2-1 (fine-tune):** one Tesla T4, [45.5 min][choice] for the whole notebook.
- **A2-2 (test, once):** CPU, [15.4 min][config].

## Result

**The fine-tuned R9 passes both bars on RescueNet's test split.** At 0.5 m per pixel with 8-view TTA, on all 450 test photos:

| | A2 (R9 fine-tuned) | R9 before (A1) | Bar | Met? |
|---|---|---|---|---|
| Building IoU | [0.7382][scores] | [0.3182][A1scores] | 0.47 | yes |
| Destroyed IoU | [0.5594][scores] | [0.0994][A1scores] | 0.23 | yes |
| mIoU | [0.6626][scores] | [0.3649][A1scores] | (none) | |
| Destroyed recall | [0.7185][scores] | [0.5773][A1scores] | (none) | |
| Destroyed precision | [0.7163][scores] | [0.1072][A1scores] | (none) | |

- **The bars are A1's**, fixed before either run: 80% of R9's clean-validation scores on DisasterM3 (building IoU [0.5905][L4], destroyed IoU [0.2874][E5]).
- **Abrar's duplicate check:**
  - [0 photos are pixel-identical][dup] between any two splits (train/validation, train/test, validation/test);
  - [0 photos are pixel-identical][dup] within any one split.
  - So the score "without the test photos also in train or validation" is the same 450 photos and the same numbers ([config.json][config], [test_photos_in_train_or_val.csv][dupcsv], which is empty).
- **It doesn't come from shrinking the masks.** The same predictions scored at the masks' full size give building IoU [0.7430][scores] and destroyed IoU [0.5622][scores].

**My expectation, written before the run, was only partly right:**
- Building IoU 0.55 to 0.75: **right** ([0.7382][scores]).
- Destroyed IoU 0.25 to 0.45: **wrong, too low.** It came out at [0.5594][scores].
- Damaged stays the weakest class: **wrong under TTA.** The three building grades score almost the same: intact [0.5541][scores], destroyed [0.5594][scores], damaged [0.5632][scores]. Without TTA, damaged ([0.5339][scores]) is lowest, but only by 0.001 over intact ([0.5349][scores]).

**What this does and doesn't show:**
- **It shows** that a short fine-tune adapts R9 to the drone camera and the 0.5 m scale.
- **It doesn't show transfer to a new disaster.** RescueNet's official split takes training, validation and test photos from the same storm (Hurricane Michael) and the same drone flights.
  - The pixel hash finds only *identical* photos. Neighbouring frames from one flight can overlap and show the same buildings slightly shifted, and that overlap **was not measured**.
  - Part of the jump may come from seeing the same streets in training. Abrar asked on 2 Dec for this to be measured with the photos' GPS positions.
  - **Measured (A2-3 below): 449 of the 450 test photos show ground that training or validation photos also show, 421 of them completely** ([overlap_per_test_photo.csv][ovphoto]).
- **How the fine-tuned model now scores on satellite photos was not measured.** R9 itself, its 8-bit file and the website are unchanged.

## A2-3: the GPS overlap check (asked by Abrar on 2 Dec; CPU only)

**His request:** read every photo's GPS position from its header and work out the ground it covers. List the test photos whose ground overlaps any training or validation photo's, with the overlap share. Then score the test split again without them (epoch 38, the same code, TTA) and report two rows: all 450 photos, and only the photos with no overlap.

**My expectation, written before the run:**
- **Almost every test photo overlaps.** I expect 430 to 450 of the 450 test photos to overlap at least one training or validation photo, and 0 to 20 to have no overlap at all. I expect the median overlap share to be above 80%.
- **Why:** RescueNet's photos come from continuous drone flights. Its official split is by photo, not by flight or by area, so each test photo's neighbours on the same flight line are mostly training photos.
- Before writing this, I read only three validation photos' headers, to learn which fields they carry. No overlap was computed.
- **If 10 or more test photos have no overlap,** I expect A2 to stay above both bars on them, but lower than on all 450: building IoU 0.60 to 0.74, destroyed IoU 0.35 to 0.56.
- **If fewer than 10 have none,** the no-overlap row is reported but too small to read as a score. RescueNet's own split then can't measure transfer to unseen ground, and that is the finding.

**The method, fixed before the run** (notebook [taska-a2-3-gps-overlap.ipynb](taska-a2-3-gps-overlap.ipynb)):
- **Each photo's position** is its EXIF GPS latitude and longitude, in metres east and north of the photos' mean position. Over a few kilometres this flat projection is accurate to well under a metre.
- **Each photo's ground** is a rectangle centred on that position:
  - its size is the photo's width and height times its GSD (A1's formula, from the header), about 81 × 61 m;
  - it is turned to the camera's heading (DJI's gimbal yaw). A rectangle turned by 180° is the same rectangle.
- **A test photo's overlap share** is the share of its ground covered by at least one training or validation photo's rectangle. It is measured on a 0.5 m grid of points across the test photo, the same scale the scores use. The shares with training alone and with validation alone are reported too.
- **"Overlap" means a share above 0.** Abrar's no-overlap row is the photos with a share of exactly 0.
- **Two information rows, decided now:** test photos with overlap shares below 10% and below 50%. GPS error of a few metres can make neighbouring photos touch at their edges, so these show how the scores change with the threshold. They decide nothing.
- **The scores are A2-2's own per-photo counts** (epoch 38, TTA; [per_photo.csv][perphoto]), summed over each set by A2-2's `metrics()`, as A2-2 scored its "without duplicates" row.
  - The model isn't run again, and the test masks aren't read again. A rerun would give the same counts.
  - The notebook first checks that summing all 450 photos reproduces A2-2's [scores.csv][scores] exactly.
- **Control:** R9's A1 counts ([A1's per_photo.csv](results/TaskA-RescueNet/per_photo.csv)) are scored on the same sets. R9 never saw RescueNet, so if R9's scores also shift on the no-overlap photos, those photos are simply harder or easier, not unseen.

**Result.** Run on 2 Dec on CPU, [4.1 min][ovconfig]; [all 11 checks passed][ovchecks], including that all 450 photos reproduce A2-2's and A1's reported scores exactly.

- **449 of the 450 test photos overlap** a training or validation photo; [1 doesn't][ovconfig].
  - All 449 overlap a training photo, and [436][ovconfig] also overlap a validation photo.
- **Most are covered completely.** The median overlap share is [1.000][ovconfig], and 421 of the 450 test photos have every 0.5 m point of their ground covered by training or validation photos ([overlap_per_test_photo.csv][ovphoto]).
  - Only [2][ovconfig] have a share below 10%, and 4 below 90%.
- **Why:**
  - The photos were taken about 17 m apart along each flight line: the median distance from a test photo's centre to the nearest training or validation photo's centre is 17.1 m. Each photo covers about [81 × 61 m][ovconfig].
  - So a test photo's ground is overlapped by a median of 38 training photos and 5 validation photos ([overlap_per_test_photo.csv][ovphoto]).
  - For 448 of the 450, one single training or validation photo covers at least half of it.
- **Where and when:** all 4,494 photos come from one area of about 3 × 4 km (latitude [29.927 to 29.955, longitude −85.430 to −85.389][ovchecks]), taken on [13 and 14 Oct 2018][ovconfig].

**Against my expectation:** all three parts came out inside ([config.json][ovconfig]).
- 449 overlapping (expected 430 to 450).
- 1 with no overlap (expected 0 to 20).
- Median share 1.000 (expected above 0.80).
- With fewer than 10 photos without overlap, the score expectation doesn't apply, as written before the run.

**The two rows Abrar asked for** (0.5 m with TTA; [scores_by_overlap.csv][ovscores]):

| Test photos | Photos | A2 building IoU | A2 destroyed IoU | R9 (control) building IoU | R9 (control) destroyed IoU |
|---|---|---|---|---|---|
| All | 450 | 0.7382 | 0.5594 | 0.3182 | 0.0994 |
| No overlap | 1 | 0.8279 | 0.0000 (see below) | 0.6842 | 0.0000 (see below) |

- **The one photo without overlap (16508.jpg) holds no damaged or destroyed building.** It has [15,285 background and 3,795 intact pixels][perphoto] at 0.5 m.
  - Neither model predicts any destroyed pixel in it, so its destroyed IoU of 0 is 0 out of 0, not a miss. The notebook's "does not pass" verdict on that row means nothing.
  - One photo can't be read as a score, as I wrote before the run.
- **The two information rows** (share below 10% and below 50%) hold the same 2 photos: 16508.jpg and 16196.jpg (0.9% overlap). Neither holds a destroyed building ([per_photo.csv][perphoto]).

**What it means:**
- **RescueNet's official test split shows almost no ground that training didn't see.** So A2's pass measures how well R9 adapts to the drone camera and the 0.5 m scale **on streets it was trained on**. It does not measure unseen ground or a new disaster.
- **With only one photo free of overlap, this check can't split the jump from A1 to A2** into how much comes from the new camera and scale and how much from having seen the same ground.
- **An honest test of unseen ground within RescueNet would need a split by area:** hold out one part of the town, with a gap around it, and fine-tune on the rest. That would be a new run (a plan, GPU hours) and is Abrar's decision.
- **In the paper, A2's numbers should carry this caveat.**

## The epoch, chosen on validation only

The rule, fixed in the plan before the run: the epoch with the highest min(building IoU ÷ 0.47, destroyed IoU ÷ 0.23) on RescueNet's 449 validation photos at 0.5 m with TTA; ties to the higher mIoU. Epoch 0 (R9 unchanged) is reference only.

**The chosen epoch is [38 of 40][choice].** From [val_per_epoch.csv][valcsv] (validation, TTA):

| Epoch | Building IoU | Destroyed IoU | mIoU | Score |
|---|---|---|---|---|
| 0 (R9 unchanged) | 0.3067 | 0.0618 | 0.3801 | 0.2687 |
| 1 | 0.5682 | 0.2558 | 0.5350 | 1.1122 |
| 5 | 0.6597 | 0.3515 | 0.5958 | 1.4037 |
| 10 | 0.6612 | 0.3925 | 0.6166 | 1.4069 |
| 20 | 0.7050 | 0.4207 | 0.6359 | 1.5001 |
| 30 | 0.7237 | 0.4507 | 0.6602 | 1.5398 |
| **38 (chosen)** | **0.7321** | **0.4702** | **0.6615** | **1.5576** |
| 40 (last) | 0.7311 | 0.4694 | 0.6619 | 1.5556 |

- **Every epoch from the first cleared both bars on validation** ([val_per_epoch.csv][valcsv]).
- **Building IoU limited the score in every epoch but the first,** so the rule picked the epoch with the highest validation building IoU.
- **The choice mattered little.** Epochs 34 to 40 all score between 1.5446 and 1.5576 ([val_per_epoch.csv][valcsv]); the last epoch would have given about the same model.
- **The training loss jumps at epoch 33**, from [0.0506 to 0.1584][valcsv], because Lovász (0.4) joins the loss there, as in R9's recipe. It is a change of loss, not a divergence; the validation scores keep rising.
- **On test, epoch 38 scores close to its validation numbers:**
  - building IoU [0.7382][scores] on test against [0.7321][choice] on validation;
  - destroyed IoU [0.5594][scores] on test against [0.4702][choice] on validation, so destroyed is higher on test.

## The data

| Split | Photos and masks | Holding each grade (no / minor / major damage / total destruction) | GSD, cm per pixel | Checks |
|---|---|---|---|---|
| Train | [3,595][chtrain] | [1,523 / 1,365 / 956 / 729][ctrain] | [1.944 to 2.513][ctrain] | [7 passed][chtrain] |
| Validation | [449][chval] | [185 / 164 / 117 / 92][cval] | [1.944 to 2.500][cval] | [10 passed][chval] |
| Test | [450][checks] | [194 / 182 / 115 / 84][config] | [1.984 to 2.500][config] | [8 passed][checks] |

- **Source:** RescueNet's official figshare items, version 1.
  - Train zip: [18,699,171,789 bytes, MD5 `7ab79503e940de6301098a01a035a62f`][chtrain].
  - Validation zip: [2,373,908,074 bytes, MD5 `51360be8ea3f73233605a767801c9d1c`][chval].
  - Both were checked before use. The test split is A1's, checked in A0.
- **Licence:** as in A1. We follow the stricter CC BY-NC-ND 4.0 and share **numbers only**. No photo, mask or picture made from them is in git, in this README or on the website. The data stays in the private Kaggle datasets `tamannamou123/rescuenet-train`, `rescuenet-val` and `rescuenet-test`.
- **Processing:** A1's code throughout. Each photo is shrunk to 0.5 m per pixel using its own GSD (area averaging for photos, nearest-neighbour for masks), with A1's class mapping (2 → intact, 3 and 4 → damaged, 5 → destroyed, everything else → background).
- **The test split was read only twice:**
  - in A2-0, to hash its photos (no mask read, nothing scored);
  - in A2-2, once, to score.

## All test scores

From [scores.csv][scores] (all 450 photos). The rule uses the 0.5 m TTA row, which is in bold.

| Scored at | Mode | mIoU | Building IoU | Destroyed IoU | Destroyed recall | Destroyed precision | Intact IoU | Damaged IoU |
|---|---|---|---|---|---|---|---|---|
| 0.5 m | standard | 0.6463 | 0.7258 | 0.5447 | 0.7513 | 0.6645 | 0.5349 | 0.5339 |
| **0.5 m** | **TTA** | **0.6626** | **0.7382** | **0.5594** | **0.7185** | **0.7163** | **0.5541** | **0.5632** |
| 0.5 m, scored at full size | standard | 0.6459 | 0.7287 | 0.5467 | 0.7521 | 0.6669 | 0.5293 | 0.5358 |
| 0.5 m, scored at full size | TTA | 0.6629 | 0.7430 | 0.5622 | 0.7208 | 0.7186 | 0.5491 | 0.5666 |
| 1.25 m | standard | 0.3662 | 0.3310 | 0.1312 | 0.2235 | 0.2413 | 0.2050 | 0.1978 |
| 1.25 m | TTA | 0.3650 | 0.3233 | 0.1102 | 0.1458 | 0.3108 | 0.1984 | 0.2162 |

- **At 1.25 m, which decides nothing, A2 is far weaker:** building IoU [0.3233][scores], destroyed IoU [0.1102][scores].
- That is still better than R9 at 1.25 m: building [0.1147][A1scores], destroyed [0.0518][A1scores].
- A2 trained only at 0.5 m.

## Confusion matrix (0.5 m, TTA)

Pixels from [confusion_0.5m.csv][cm05]. The share of each true class is in brackets.

| True \ Predicted | Background | Intact | Damaged | Destroyed |
|---|---|---|---|---|
| Background | 8,329,853 (98.7%) | 16,037 (0.2%) | 56,073 (0.7%) | 34,651 (0.4%) |
| Intact | 27,581 (10.4%) | 172,381 (65.0%) | **63,894 (24.1%)** | 1,332 (0.5%) |
| Damaged | 56,727 (15.8%) | 29,871 (8.3%) | 270,609 (75.6%) | 747 (0.2%) |
| Destroyed | **33,806 (26.2%)** | 0 (0.0%) | 2,530 (2.0%) | 92,749 (71.9%) |

The matrices at full size ([confusion_0.5m_at_full_size.csv][cmfull]) and at 1.25 m ([confusion_1.25m.csv][cm125]) are in the same folder, each with a `_without_duplicates` copy. With no duplicates, the copies are the same.

## What the errors show (information; decides nothing)

- **A1's main error is mostly gone.**
  - Background marked destroyed fell from [581,803 pixels][A1cm] to [34,651][cm05]. That's 0.27 times the [129,085][cm05] truly destroyed pixels; in A1 it was 4.5 times.
  - Counted from the 0.5 m TTA rows of [per_photo.csv][perphoto]:
    - 91 of the 450 photos still have some such pixels (A1: 190), and the 45 photos with the most hold 88% of them;
    - 27 of the 366 photos with no destroyed building still get destroyed pixels (A1: 127).
- **Finding buildings at all**, any grade ([confusion_0.5m.csv][cm05]): 84% of building pixels are found, and 86% of the pixels called building are buildings. In A1 these were 61% and 40%.
- **The main error now is the grade, not the building:**
  - 24.1% of intact pixels are called damaged;
  - 8.3% of damaged pixels are called intact.
- **Destroyed buildings are still missed more than they are invented:**
  - 26.2% of destroyed pixels are called background;
  - only 0.4% of background is called destroyed.

## GPU hours

| Step | Notebook time on the T4 |
|---|---|
| Smoke test (one full epoch plus a full validation) | [2.1 min][smoke] |
| Full run (40 epochs, validation every epoch) | [45.5 min][choice] |
| Of which training, summed over 40 epochs | [19.2 min][valcsv] |
| Of which validation with TTA (epoch 0 and 40 epochs) | [22.9 min][valcsv] |

- **Total: about 0.8 GPU hours of notebook time**, against the plan's estimate of about 1.2 and its guard of 2.5.
- The time guard wasn't needed: [all 40 epochs ran][choice], at [1.03 min per epoch][choice].
- Kaggle's quota also counts session start-up and any idle time, which isn't recorded here. A2-0 and A2-2 used no GPU.

## The checks

All passed before anything was trained or scored:
- **A2-0 train** ([7][chtrain]): the zip's size and MD5, photos and masks paired, flight data, upright, mask size, mask values, GSD range.
- **A2-0 validation** ([10][chval]): the same 7, plus 450 test photos hashed and `hashes_train.csv` found with 3,595 rows.
- **A2-1** ([4][ftchecks]): train and validation arrays, R9's checkpoint by its bytes and MD5 (the file A1 scored), and R9 loading with every key matched.
- **A2-2** ([8][checks]): A1's 7, plus `checkpoint_is_chosen_epoch`. This checks that the checkpoint's MD5 [`704f02d36aaca622f73b04fb83df2950`][checks] matches A2-1's [choice.json][choice] (epoch 38) from the full run, not the smoke test.
- **The settings** ([config.json][ftconfig]) are R9's in every value except the crop: 128 instead of 768.

The fine-tuned weights (`a2_chosen.pth`, [130,439,435 bytes][choice]) stay in the private Kaggle notebook output. They're not in git or on the website.

## For the paper

"Fine-tuning R9 on RescueNet's 3,595 drone training photos at 0.5 m per pixel (40 epochs, 46 minutes on one T4) raises its building IoU on the 450 test photos from 0.32 to 0.74 and its destroyed IoU from 0.10 to 0.56. But RescueNet's official split is by photo, not by area: 449 of the 450 test photos show ground that training or validation photos also show, 421 of them completely. So this shows that the model adapts to a new camera and scale on ground it was trained on, not that it transfers to unseen ground or a new disaster."

## Next

- These results and three lines went to Abrar on 2 Dec.
- On 2 Dec he asked for the GPS overlap check (section A2-3 above). The expectation and method were pushed before it ran, and it ran the same day: 449 of 450 test photos overlap.
- For Abrar to decide: whether to test unseen ground with a split by area (a new plan and GPU hours), or to report A2 with the caveat above.
- Nothing was tuned on the test split. The rule, the epoch choice and the expectation were fixed in the plan before the run, and A2-2 ran once.

## Files

| Folder | Files |
|---|---|
| [results/TaskA2-data/](results/TaskA2-data/) (A2-0) | [duplicates_across_splits.json][dup], [test_photos_in_train_or_val.csv][dupcsv], [checks_train.json][chtrain], [config_train.json][ctrain], [checks_val.json][chval], [config_val.json][cval] |
| [results/TaskA2-finetune/](results/TaskA2-finetune/) (A2-1) | [choice.json][choice] (the chosen epoch, its validation scores and confusion, R9 unchanged on validation, the checkpoint's MD5, the duplicate report), [val_per_epoch.csv][valcsv], [config.json][ftconfig], [checks.json][ftchecks] |
| [results/TaskA2-RescueNet/](results/TaskA2-RescueNet/) (A2-2) | [scores.csv][scores] (both photo sets), six confusion CSVs, [per_photo.csv][perphoto], [checks.json][checks], [config.json][config] |
| [results/TaskA2-overlap/](results/TaskA2-overlap/) (A2-3) | [overlap_per_test_photo.csv][ovphoto] (every test photo's overlap shares; no GPS coordinates), [scores_by_overlap.csv][ovscores] (A2 and R9 on each set), [checks.json][ovchecks], [config.json][ovconfig] |

Also: [results/a2_smoke_test_printout.txt][smoke], the GPU smoke test's printout.

The zips, the 0.5 m arrays (`.pkl`), the per-photo hash lists and the weights stay on Kaggle, private.

**To reproduce:**
1. [taska-a2-0-train-data.ipynb](taska-a2-0-train-data.ipynb) on CPU; make its output the private dataset `rescuenet-train`.
2. [taska-a2-0-val-data.ipynb](taska-a2-0-val-data.ipynb) on CPU, with `rescuenet-test` and `rescuenet-train` attached; make its output `rescuenet-val`.
3. [taska-a2-1-finetune-r9.ipynb](taska-a2-1-finetune-r9.ipynb) on a T4 with `SMOKE_TEST = False`. That one line in Cell 2 is the only difference from the committed notebook.
4. [taska-a2-2-test-once.ipynb](taska-a2-2-test-once.ipynb) on CPU, with `rescuenet-test` and A2-1's output attached.
5. [taska-a2-3-gps-overlap.ipynb](taska-a2-3-gps-overlap.ipynb) on CPU, with the three RescueNet datasets and the outputs of A2-2 and A1 attached.

[scores]: results/TaskA2-RescueNet/scores.csv
[config]: results/TaskA2-RescueNet/config.json
[checks]: results/TaskA2-RescueNet/checks.json
[cm05]: results/TaskA2-RescueNet/confusion_0.5m.csv
[cmfull]: results/TaskA2-RescueNet/confusion_0.5m_at_full_size.csv
[cm125]: results/TaskA2-RescueNet/confusion_1.25m.csv
[perphoto]: results/TaskA2-RescueNet/per_photo.csv
[choice]: results/TaskA2-finetune/choice.json
[valcsv]: results/TaskA2-finetune/val_per_epoch.csv
[ftconfig]: results/TaskA2-finetune/config.json
[ftchecks]: results/TaskA2-finetune/checks.json
[dup]: results/TaskA2-data/duplicates_across_splits.json
[dupcsv]: results/TaskA2-data/test_photos_in_train_or_val.csv
[chtrain]: results/TaskA2-data/checks_train.json
[ctrain]: results/TaskA2-data/config_train.json
[chval]: results/TaskA2-data/checks_val.json
[cval]: results/TaskA2-data/config_val.json
[smoke]: results/a2_smoke_test_printout.txt
[ovphoto]: results/TaskA2-overlap/overlap_per_test_photo.csv
[ovscores]: results/TaskA2-overlap/scores_by_overlap.csv
[ovchecks]: results/TaskA2-overlap/checks.json
[ovconfig]: results/TaskA2-overlap/config.json
[A1scores]: results/TaskA-RescueNet/scores.csv
[A1cm]: results/TaskA-RescueNet/confusion_0.5m.csv
[E5]: ../../Champion_Task/E5-results/E5/README.md
[L4]: ../../Champion_Task/L4-results/L4/README.md
