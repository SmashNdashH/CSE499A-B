# Layer 3 step 2c: the ceiling test, R11 with edited before-photos

**Result: even a before-photo that is perfect except at the damaged and destroyed buildings leaves R11 below the bar. The test decides nothing, but by the meaning fixed before the run, it supports the write-up at Gate A. All nine checks passed.**
- With the edited before-photos, which are edited, not real photos, R11 scores mIoU 0.5334 on the 605 clean pairs. That is 0.0270 below the bar of 0.5604 ([`rule_tests.csv`](rule_tests.csv)).
- It is no better than R9, which reads no before-photo at all (0.5402). The difference is −0.0068, and the middle 95% of the resamples runs from −0.0282 to +0.0137.
- So when R11 sees everything except what the damaged and destroyed buildings looked like before, its lead over R9 is gone. With the real before-photo, that lead is +0.0403. To pass, a generator would have to draw what those buildings looked like before, and the after-photo doesn't show that.
- We expected about 0.465, so the result is 0.068 higher than our estimate. The estimate assumed that R11 would read the damaged and destroyed buildings as badly as with `copy`, and it doesn't ("Problems and anything surprising", below). The meaning stays the same, because the result is below 0.5604.

![Step 2c's sample sheet: step 2a's 12 clean sample pairs. In each group of three: the after-photo, the edited picture (edited, not a real photo) and the real before-photo](samples.jpg)

*[`samples.jpg`](samples.jpg), on step 2a's 12 sample pairs. In each group of three, the middle picture, framed in red, is **edited, not a real photo**: the real before-photo, with the pixels that the true mask calls damaged or destroyed taken from the lined-up after-photo. Its title gives the share taken. That share runs from 0.0% for the Harvey pair (only 183 pixels) to 17.4% for the second Turkey pair.*

## What and why

At Gate A, the question is whether a better generator than pix2pix could pass the rule. Step 2c measures a ceiling for that, instead of estimating it. For each validation pair, it makes an edited before-photo: the real before-photo, with every pixel that the true mask calls damaged or destroyed taken from the after-photo. The after-photo is first lined up with the before-photo, using R16c step 6's alignment. Such a picture stands for a generator that draws everything perfectly, except what the damaged and destroyed buildings looked like before the disaster. R11 reads it in its before-photo slot, and `real`, `copy` and R9 run again beside it. The test decides nothing: the rule (brief, section 4) judges generators, and this picture uses the true masks, so the system could never make it. It is not one of the brief's steps. Abrar asked that any update or change that helps the project be made without waiting for him.

## How

- **Notebook:** [`layer3-step2c-ceiling-test.ipynb`](../../layer3-step2c-ceiling-test.ipynb), saved with the full run's outputs.
  - It is step 2b's notebook with one before-photo source changed. The evaluation code is word for word the same. Its first cell lists what changed: Cell 2's settings, a new Cell 5b that makes the edited pictures, and Cell 8's checks 6 to 9 and per-class IoU.
  - Cell 5b's alignment (`gray`, `measure_shift`, `move`) is R16c step 6's, word for word ([`r16c-step6-aligned-crops.ipynb`](../../../Champion_Task/r16c-step6-aligned-crops.ipynb), Cell 4). Phase correlation measures the shift between the two photos. The shift is used only when the response is at least 0.05 and the shift is at most 64 px. Then the after-photo is moved back by it.
  - The code that ran is the tested file's, except `SMOKE_TEST = False`.
  - Before Kaggle, the notebook ran on the PC on all 645 pairs, with a stand-in for R11 and R9 and with step 2b's counts. All nine checks passed. For all 605 clean pairs, the shifts it measured were R16c step 6's ([`shifts.csv`](../../../Champion_Task/R16c-results/step6/shifts.csv)).
- **Where:** Kaggle, Ridita's own account, notebook `layer3-step2c-ceiling-test`. Accelerator "GPU T4 x2", of which the notebook uses one T4. Internet on, to install segmentation-models-pytorch 0.3.4, as in steps 1 and 2b.
- **Inputs,** from the run notebook's metadata:
  - the dataset `abrarmohammedtanzim/disasterm3-mirror` (Kaggle version 17834943);
  - the dataset `abrarmohammedtanzim/disasterm3-r11-r9-checkpoints` (Kaggle version 22331169);
  - the output of step 0's full run (`layer3-step0-pairs-and-checks`, version 371043607).

  Step 2a's output is not needed.
- **The edited pictures** ([`edited_pictures.csv`](edited_pictures.csv); [`summary.json`](summary.json): `edited_pictures`):
  - There are 645 of them, one for each validation pair. They were written to `/tmp/edited` during the run and not kept: Cell 5b makes them again from the dataset and the masks.
  - The shift was used in 522 of the 645 pairs, and in 483 of the 605 clean ones.
  - 8,173,177 pixels were taken from the after-photo, 1.21% of all: 6,365,066 damaged and 1,808,111 destroyed. On the 605 clean pairs, 8,000,168, or 1.26%.
  - 283 of the 645 pairs have no damaged or destroyed pixels, so their edited picture is the real before-photo.
- **Checkpoints:** the same R11 and R9 as in steps 1 and 2b, by SHA-256 ([`summary.json`](summary.json): `checkpoints`).
- **Smoke test** (`SMOKE_TEST = True`): version 1, on 29 Nov, 06:02 to 06:29 UTC, on E5 step 2's first 8 validation pairs. All nine checks passed, in 27.2 min ([`smoke-test/summary.json`](smoke-test/summary.json)). On those 8 pairs ([`smoke-test/scores.csv`](smoke-test/scores.csv)):
  - R11 real scored 0.6190 / 0.0906 and R9 0.5546 / 0.1227, the same as E5 step 2;
  - `copy` scored 0.3599 / 0.0172, the same as in steps 1 and 2b;
  - the edited pictures scored 0.4734 / 0.0022.
- **Full run** (`SMOKE_TEST = False`): on 29 Nov, 08:00 to 08:48 UTC (the saved notebook's record). It started as soon as the smoke test had passed, as Abrar asked on 26 Nov.
  - It took 47.8 min from Cell 2 on. The edited pictures took 1.8 min, R11's three runs 18.8 min and R9's 5.8 min ([`summary.json`](summary.json): `minutes`, `edited_pictures`, `model_minutes`).
- **Versions,** from [`summary.json`](summary.json): Python 3.13.16, PyTorch 2.11.0+cu130, segmentation-models-pytorch 0.3.4, NumPy 2.1.3, OpenCV 4.14.0, pandas 2.3.3, scikit-learn 1.6.1, Matplotlib 3.10.0.
- **Seed 42:** the split's `random_state=42`, and the 10,000 resamples of the rule's tests ([`summary.json`](summary.json): `resampling`).

## Expected before the run

Copied from the notebook's first cell, fixed on 29 Nov:

> **The expectation, fixed on 29 Nov before any run**
> - All nine checks pass.
> - R11 with the edited before-photos, on the 605 clean pairs with 8-view TTA: mIoU about **0.465**. That is between `copy` (0.4046) and R9 (0.5402), so below the bar of 0.5604.
>   - The estimate comes from step 2b's per-class IoU: R11 real's background and intact (0.9746 and 0.6821) with R11 copy's damaged and destroyed (0.1616 and 0.0431). (0.9746 + 0.6821 + 0.1616 + 0.0431) / 4 = 0.4654.
>   - So, per class: background and intact near R11 real's, damaged and destroyed near `copy`'s.
> - On Turkey, no gain: R11's destroyed IoU there is 0 even with the real before-photo (step 1).
> - Building IoU and building precision: no prediction.
> - What the result will mean, fixed now:
>   - **below 0.5604:** even a generator that is perfect everywhere except the damaged and destroyed buildings fails the rule. To pass, a generator would have to draw what those buildings looked like before, and the after-photo doesn't show that. This supports the write-up at Gate A, not step 3;
>   - **0.5604 or above:** such a generator would pass without undoing any damage, so a better generator than pix2pix might pass. That is an argument for step 3, and Abrar decides.
> - The smoke test's 8 pairs: no number is fixed for the edited pictures, because 8 pairs are too few.

## Result, against that expectation

| Expected | Found | From |
|---|---|---|
| All nine checks pass | All nine passed. The bar stays 0.5604; our own numbers give 0.560378 | [`summary.json`](summary.json): `checks`, `bar`, `own_bar` |
| R11 with the edited before-photos: mIoU about 0.465 | **0.5334**: 0.068 higher than the estimate of 0.4654 | [`rule_tests.csv`](rule_tests.csv) |
| Between `copy` (0.4046) and R9 (0.5402), so below the bar of 0.5604 | Yes, but just under R9 (−0.0068), far from `copy`. It is 0.0270 below the bar | [`rule_tests.csv`](rule_tests.csv) |
| Per class, background and intact near R11 real's | Yes: 0.9735 and 0.6800, against 0.9746 and 0.6821 | [`summary.json`](summary.json): `per_class_iou` |
| Per class, damaged and destroyed near `copy`'s | No: 0.3362 and 0.1440. That is between `copy`'s (0.1616 and 0.0431) and real's (0.3963 and 0.2692) | [`summary.json`](summary.json): `per_class_iou` |
| No gain on Turkey | None: destroyed IoU 0.0000. mIoU 0.4079, about the same as with the real before-photo (0.4073) | [`scores.csv`](scores.csv): group `Turkey` |
| Building IoU and building precision: no prediction | 0.7308 and 0.8329, near R11 real's 0.7429 and 0.8347 | [`scores.csv`](scores.csv) |
| Below 0.5604, the result supports the write-up at Gate A, not step 3 | It is below 0.5604, so it supports the write-up | [`rule_tests.csv`](rule_tests.csv) |

**The rule's three tests** on the 605 clean pairs, from [`rule_tests.csv`](rule_tests.csv). Here they decide nothing, because no row is a generator.

| Run | mIoU | 1. Reaches 0.5604 | 2. Minus R9 (middle 95%) | 3. Minus `copy` (middle 95%) | Would pass |
|---|---|---|---|---|---|
| R11 real | 0.5805 | yes | +0.0403 (0.0154 to 0.0632) | +0.1760 (0.1457 to 0.2087) | yes, as the reference |
| R11 copy | 0.4046 | no | −0.1356 (−0.1552 to −0.1146) | (itself) | no |
| **R11 edited** (`folder:/tmp/edited`; edited, not a real photo) | **0.5334** | **no** | **−0.0068 (−0.0282 to +0.0137)** | **+0.1289 (+0.1059 to +0.1516)** | **no** |

For comparison, step 2b's pix2pix pictures scored 0.4216 ([step 2b's `rule_tests.csv`](../step2b/rule_tests.csv)), 0.1118 below this ceiling.

**Each run on the 605 clean pairs,** with 8-view TTA. mIoU, building IoU and building precision come from [`scores.csv`](scores.csv) (mode `tta`, pairs `clean`, group `all`), and each class's IoU from [`summary.json`](summary.json) (`per_class_iou`):

| Run | mIoU | Background | Intact | Damaged | Destroyed | Building IoU | Building precision |
|---|---|---|---|---|---|---|---|
| R11 real | 0.5805 | 0.9746 | 0.6821 | 0.3963 | 0.2692 | 0.7429 | 0.8347 |
| R11 copy | 0.4046 | 0.9461 | 0.4674 | 0.1616 | 0.0431 | 0.5040 | 0.6781 |
| **R11 edited** | **0.5334** | **0.9735** | **0.6800** | **0.3362** | **0.1440** | **0.7308** | **0.8329** |
| R9 | 0.5402 | 0.9515 | 0.5645 | 0.3576 | 0.2874 | 0.5905 | 0.6686 |
| *Step 2b: R11 generated (pix2pix)* | *0.4216* | *0.9422* | *0.4082* | *0.2331* | *0.1029* | *0.4343* | *0.6851* |

- The pix2pix row's class IoUs are counted from step 2b's [`per_pair.csv`](../step2b/per_pair.csv). Its mIoU, building IoU and building precision are in step 2b's [`scores.csv`](../step2b/scores.csv).
- The whole gap between the edited picture and the real before-photo is in two classes: damaged (0.3362 against 0.3963) and destroyed (0.1440 against 0.2692). Background and intact differ by only 0.0011 and 0.0021.
- Without TTA the order is the same: R11 real 0.5742, R9 0.5338, R11 edited 0.5278 and `copy` 0.4016 ([`scores.csv`](scores.csv): mode `std`).
- On all 645 pairs, too: R11 edited 0.5380, R9 0.5440 ([`scores.csv`](scores.csv): pairs `all`).

**How R11 calls the truly damaged and destroyed pixels,** on the 605 clean pairs with 8-view TTA, counted from [`per_pair.csv`](per_pair.csv):

| Run | Truly damaged pixels (6,347,869): called damaged | Truly destroyed pixels (1,652,299): called destroyed |
|---|---|---|
| R11 real | 58.3% | 35.2% |
| R11 edited | 48.6% | 18.2% |
| R11 copy | 18.2% | 4.7% |
| R9 | 54.3% | 50.1% |

**Turkey and the rest,** mIoU / destroyed IoU, 8-view TTA, clean pairs ([`scores.csv`](scores.csv)):

| Run | Turkey (64 pairs) | Not Turkey (541 pairs) |
|---|---|---|
| R11 real | 0.4073 / 0.0000 | 0.6120 / 0.3875 |
| R11 copy | 0.2729 / 0.0000 | 0.4383 / 0.0684 |
| R11 edited | 0.4079 / 0.0000 | 0.5492 / 0.2108 |
| R9 | 0.3860 / 0.2577 | 0.5660 / 0.3068 |

Outside Turkey, the edited pictures fall further below R9: −0.0168.

**By event,** for the 12 events with at least 20 clean pairs ([`scores.csv`](scores.csv), mode `tta`, pairs `clean`):
- The edited pictures beat R9 in 8 of the 12, and `copy` in all 12.
- They fall below R9 in pinery_bushfire (−0.1272), hurricane_michael (−0.0700), portugal_wildfire (−0.0451) and socal_fire (−0.0315). Portugal_wildfire alone holds 105 of the 605 clean pairs.

## Checks

| Check | Result |
|---|---|
| 1. Step 0's `pairs.csv`: its full run, the same split, 605 clean | passed: 6,443 pairs, 5,798 / 645, 605 clean, the same events |
| 2. The gray colour is the training before-photos' mean, (86, 91, 69) | passed: the mean (85.5376, 90.7482, 69.2667) of 5,798 photos |
| 3. R11 real reproduces E5 step 2 (within 0.001) | passed: 0.5805 / 0.2692 on the 605 clean pairs, 0.5875 / 0.2965 on all 645 |
| 4. R9 reproduces E5 step 2 (within 0.001) | passed: 0.5402 / 0.2874 on the 605, 0.5440 / 0.3001 on all 645 |
| 5. Every run scored every validation pair | passed: 5,160 rows, 4 runs × 2 modes × 645 pairs |
| 6. One edited picture for each of the 645 validation pairs, 1024 × 1024, reading back exactly; the real before-photo outside the damaged and destroyed pixels, the lined-up after-photo inside | passed: all four hold for each of the 645 pictures |
| 7. The pixels taken from the after-photo are the truth's damaged and destroyed pixels, pair for pair | passed: 645 of 645 pairs, 8,173,177 pixels |
| 8. R11 `copy` gives step 2b's numbers again (within 0.001) | passed: 0.4046 / 0.0431 on the 605, 0.4081 / 0.0532 on all 645 |
| 9. The sample sheet: step 2a's 12 clean sample pairs, labelled "edited, not a real photo" | passed: 12 pairs, 12 of them clean |

From [`summary.json`](summary.json) (`checks`, `reproduction`, `copy_reproduction`, `edited_pictures`), [`edited_pictures.csv`](edited_pictures.csv) and the printout of the notebook's last cell.

**Checked again on the PC after the run,** from the files above:
- R11 real, `copy` and R9 give step 2b's counts exactly: not one pixel differs in any of their 1,290 rows each ([`per_pair.csv`](per_pair.csv) against [step 2b's](../step2b/per_pair.csv)).
- In the 283 pairs with nothing to replace, R11's counts with the edited picture equal its counts with the real before-photo, in both modes. So R11 read the edited pictures from the right files.
- [`edited_pictures.csv`](edited_pictures.csv) has the PC test's shifts and replaced pixels for all 645 pairs.

## Problems and anything surprising

**Our estimate, about 0.465, was 0.068 too low.** It took R11 real's background and intact IoU and `copy`'s damaged and destroyed IoU. So it assumed that R11 would read the damaged and destroyed buildings as badly as with `copy`. It reads them much better ([`per_pair.csv`](per_pair.csv), the table above):
- with the edited pictures, R11 calls 48.6% of the truly damaged pixels damaged (`copy` 18.2%, real 58.3%), and 18.2% of the truly destroyed pixels destroyed (`copy` 4.7%, real 35.2%);
- a possible reason, not tested: with `copy`, R11 sees no change anywhere in the pair, which it never saw in training. It then fails even on intact buildings (intact IoU 0.4674 against 0.6821). With the edited picture, 98.7% of the pixels are the real before-photo. So R11 works as usual, and it reads much of the damage from the after-photo alone, as R9 does.

The meaning fixed before the run stays, because the result is below 0.5604. But the margin is smaller than the estimate suggested: 0.0270 below the bar, not 0.0950.

**The edited picture is not something a generator could make.** It follows the true mask's outlines, and it is the real before-photo everywhere else. So a generator that passes would have to be about as good as the real before-photo outside the damaged and destroyed buildings, and better than this picture inside them. The edit also leaves seams along the true outlines, where the real before-photo meets the after-photo. We don't know whether they help or hurt R11.

**`changed_px` differs slightly from the PC test.** In 26 of the 645 pictures, the number of pixels whose value actually changed differs from the PC test's by 1 to 3. The likely cause: OpenCV 4.14 (Kaggle) and 5.0 (the PC) round the sub-pixel shift differently. The shifts, the replaced pixels and the checks are the same, and R11 read Kaggle's own pictures.

## Next

**Gate A** (brief, section 5): Abrar chooses between step 3 (a diffusion model) and the write-up. Step 5 is out, because pix2pix doesn't pass.

**Our proposal stays the write-up (step 6), and this test supports it:**
- Even a picture that is perfect except at the damaged and destroyed buildings leaves R11 0.0270 below the bar, and no better than R9.
- pix2pix (0.4216) is 0.1118 below even this ceiling.
- To pass, a diffusion model would have to draw, from the after-photo alone, what the damaged and destroyed buildings looked like before, and do it better than this picture does. The after-photo shows them only damaged.

## Files

- [`edited_pictures.csv`](edited_pictures.csv): one row for each of the 645 pairs. Each row holds:
  - the measured shift (`dx`, `dy`, `response`), and whether it was used;
  - the pixels taken from the after-photo: damaged, destroyed, all of them (`replaced_px`), and how many of them changed value (`changed_px`);
  - the checks on the picture: its size, that it reads back exactly, and that it is the real before-photo outside and the lined-up after-photo inside.
- [`per_pair.csv`](per_pair.csv): 5,160 rows, one for each run (R11 real, R11 copy, R11 edited, R9), mode (standard, 8-view TTA) and pair (645). Each row holds:
  - the pair's 16 pixel counts `t<truth>_p<prediction>`;
  - its event, its source and its clean flag.
- [`scores.csv`](scores.csv): mIoU, destroyed IoU, building IoU and building precision.
  - They cover each run and mode, on all pairs and on the clean ones.
  - Each is given overall, for Turkey, for the rest, and for each event.
- [`rule_tests.csv`](rule_tests.csv): the rule's three tests for each R11 run, on the 605 clean pairs (10,000 resamples, seed 42).
- [`samples.jpg`](samples.jpg): the sample sheet above. Each edited picture in it is labelled "edited, not a real photo".
- [`summary.json`](summary.json):
  - the settings, the library versions and the checkpoints' SHA-256;
  - the edited pictures' settings and counts, and the 12 sample pairs;
  - the gray colour, the reproduction of E5 step 2 and of step 2b's `copy`, each run's per-class IoU, the bar, the rule's tests and the checks.
- [`smoke-test/`](smoke-test/): the smoke run's output files, except its sample sheet, which stays on Kaggle (version 1).
