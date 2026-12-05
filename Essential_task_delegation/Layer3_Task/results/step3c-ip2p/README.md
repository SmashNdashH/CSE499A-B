# Layer 3 · Step 3c (ip2p): R11 with step 3a's generated before-photos, judged by the rule

**Result: step 3a's InstructPix2Pix-style model fails the rule.** With its 645 pictures (generated, not photos) in R11's before-photo slot, R11 scores mIoU **0.3816** on the 605 clean pairs, with 8-view TTA. That is below the bar of 0.5604, below R9 (0.5402), and even below `copy`, the after-photo itself (0.4046). It fails all three of the rule's tests. All five checks passed ([`summary.json`](summary.json), [`rule_tests.csv`](rule_tests.csv)).

## What and why

Step 3a fine-tuned an InstructPix2Pix-style diffusion model on the 5,798 training pairs ([step 3a](../step3a/)) and generated the 645 validation before-photos with it ([its generation](../step3a-generate/)). Step 3c judges those pictures by the rule of [the brief](../../Layer3_Task_Brief.md), section 4: does R11, given a generated before-photo, recover at least half of what the real before-photo adds over R9? It is step 2b's notebook, which judged pix2pix, with only the picture source changed ([plan](../../plan-picture-scores-and-step3.md), sections 3 and 6).

## How

- **Notebook:** [`layer3-step3c-r11-scores.ipynb`](../../layer3-step3c-r11-scores.ipynb), the run notebook with its outputs, run with `GENERATOR = "ip2p"`.
  - It is step 2b's notebook. Cells 1, 3 to 7 and the section note of part 2 are word for word.
  - Cell 2 finds step 3a's `generated_before_photos.zip`, checks its `summary.json` (step 3a's finished generation run, 645 pictures) and its SHA-256, and unpacks it into `/tmp/ip2p`. Cell 8 says "step 3c (ip2p)".
  - With `GENERATOR = "flux3"`, the same notebook would read step 3b's pictures from Ridita's private Hugging Face repo. Step 3b is on hold, so that was not run.
- **Tested on the PC first,** with a stand-in model for R11 and R9 and step 2b's counts put in: the smoke and full modes for `ip2p` and the smoke mode for `flux3` passed all five checks. Fed step 2b's counts for the generator, it gave step 2b's rule tests back exactly (0.4216; −0.1186, from −0.1328 to −0.1025).
- **Kaggle:** Ridita's account, notebook `layer3-step3c-ip2p`, GPU T4 (one is used), internet on.
  - Inputs: `abrarmohammedtanzim/disasterm3-mirror` (version 17834943), `abrarmohammedtanzim/disasterm3-r11-r9-checkpoints` (22331169), step 0's full-run output (371043607) and step 3a's generation output (`layer3-step3a-ip2p-generate`, 376917262).
  - Its zip's SHA-256, `cb5959ae…`, is the one in that output's `summary.json`. The checkpoints' SHA-256 are step 1's: R11 `2ae81657…`, R9 `e1f16b71…`.
- **Smoke test** (`SMOKE_TEST = True`): 3 Dec, on E5 step 2's first 8 validation pairs. Kaggle marked it successful, and the last cell stops with an error if any check fails. Its printout and files were not downloaded.
- **Full run** (`SMOKE_TEST = False`): 3 Dec, 19:14 to 20:06 UTC, 51.3 min. R11's three runs took 21.5 min and R9's 5.8.
- **Versions:** Python 3.13.16, torch 2.11.0+cu130, segmentation-models-pytorch 0.3.4, numpy 2.1.3, OpenCV 4.14.0, pandas 2.3.3, scikit-learn 1.6.1. Seed 42.

## Expected before the run

Copied from the notebook's first cell:

> **The expectation, fixed on 1 Dec before any run**
> - All five checks pass, so the bar stays 0.5604, and `copy` gives steps 1 and 2b's numbers again: mIoU 0.4046 and destroyed IoU 0.0431 on the 605 clean pairs (smoke test: 0.3599 and 0.0172 on its 8 pairs).
> - **`ip2p` (step 3a):** the guess fixed in step 3a's first cell on 30 Nov, before any training, unchanged: mIoU about **0.48**, above pix2pix (0.4216) but below R9 (0.5402) and the bar. So it fails tests 1 and 2, and the rule, whatever test 3 says.
> - **`flux3` (step 3b):** the guess fixed in step 3b's script on 30 Nov, before any run, unchanged: mIoU about **0.49**, between `copy` and R9, so below the bar and failing the rule; anything from 0.43 to 0.56 would not surprise us.
> - For both: on Turkey, no gain (R11's destroyed IoU there is 0 even with the real before-photo, step 1). Destroyed IoU, building IoU and building precision: no prediction.
> - **What the result will mean:** the rule alone decides. A generator that passes all three tests goes on to the test pairs (the brief's step 5); one that fails any test fails the rule. Step 2d's scores, run beside this notebook, describe the pictures and decide nothing.

## Result, against the expectation

| Expected | Found | From |
|---|---|---|
| All five checks pass, and `copy` gives 0.4046 / 0.0431 again | Yes: `copy` 0.4046 / 0.0431; R11 real and R9 reproduce E5 step 2 | [`summary.json`](summary.json) |
| `ip2p`: mIoU about 0.48, above pix2pix (0.4216) but below R9 and the bar; fails tests 1 and 2 | **0.3816.** Below the bar and R9, as expected, but **below pix2pix and `copy` too**: the guess was too high. It fails all three tests, not only the first two | [`rule_tests.csv`](rule_tests.csv) |
| `flux3`: about 0.49 | Not run: step 3b is on hold (Abrar, 1 Dec) | |
| Turkey: no gain | 0.2221, below `copy`'s 0.2729; destroyed IoU 0, as with every before-photo | [`scores.csv`](scores.csv) |
| Destroyed IoU, building IoU and building precision: no prediction | 0.0927, 0.3316 and 0.6530 (table below) | [`scores.csv`](scores.csv) |
| The rule alone decides | It fails, so step 3a's generator fails the rule. No test pair is used | [`rule_tests.csv`](rule_tests.csv) |

**The scores,** on the 605 clean pairs with 8-view TTA ([`scores.csv`](scores.csv); pix2pix from [step 2b](../step2b/scores.csv)):

| R11 with | mIoU | Destroyed IoU | Building IoU | Building precision |
|---|---|---|---|---|
| The real before-photo | 0.5805 | 0.2692 | 0.7429 | 0.8347 |
| pix2pix's pictures (step 2b) | 0.4216 | 0.1029 | 0.4343 | 0.6851 |
| `copy`, the after-photo | 0.4046 | 0.0431 | 0.5040 | 0.6781 |
| **Step 3a's pictures** (generated, not photos) | **0.3816** | **0.0927** | **0.3316** | **0.6530** |
| R9, no before-photo | 0.5402 | 0.2874 | 0.5905 | 0.6686 |

**Per class** (computed from [`per_pair.csv`](per_pair.csv); pix2pix's from step 2b's):

| R11 with | Background | Intact | Damaged | Destroyed |
|---|---|---|---|---|
| The real before-photo | 0.9746 | 0.6821 | 0.3963 | 0.2692 |
| pix2pix's pictures | 0.9422 | 0.4082 | 0.2331 | 0.1029 |
| `copy` | 0.9461 | 0.4674 | 0.1616 | 0.0431 |
| **Step 3a's pictures** | **0.9343** | **0.3046** | **0.1947** | **0.0927** |

**The rule's three tests** ([`rule_tests.csv`](rule_tests.csv), 10,000 resamples, seed 42):
1. mIoU 0.3816: does not reach 0.5604;
2. minus R9: **−0.1586** (95%: −0.1773 to −0.1386), not above 0;
3. minus `copy`: **−0.0230** (95%: −0.0422 to −0.0009), not above 0.

**Elsewhere** ([`scores.csv`](scores.csv)):
- **Each event:** in the 12 events with at least 20 clean pairs, step 3a's pictures beat `copy` in 5 (Portugal, Michael, Pinery, SoCal by 0.0003, Santa Rosa), pix2pix in 2, and R9 in none.
- **Turkey and the rest:** Turkey 0.2221 (`copy` 0.2729, R9 0.3860); the rest 0.4265 (`copy` 0.4383, R9 0.5660).
- **Without TTA:** 0.3831 (`copy` 0.4016, R9 0.5338).
- **On all 645 pairs:** 0.3883 / 0.1148.

## Checks

| Check | Result | Found |
|---|---|---|
| 1. Step 0's `pairs.csv`: its full run, the same split, 605 clean | Passed | 6,443 pairs, 5,798 / 645, 605 clean, same events |
| 2. The gray colour is the training before-photos' mean, (86, 91, 69) | Passed | (86, 91, 69) from the mean (85.5376, 90.7482, 69.2667) of 5,798 photos |
| 3. R11 real reproduces E5 step 2 within 0.001 | Passed | 605: 0.5805 / 0.2692; 645: 0.5875 / 0.2965 |
| 4. R9 reproduces E5 step 2 within 0.001 | Passed | 605: 0.5402 / 0.2874; 645: 0.5440 / 0.3001 |
| 5. Every run scored every validation pair | Passed | 5,160 rows: 4 runs × 2 modes × 645 pairs |

Checked on the PC after the run:
- **The run notebook:** its code is the tested build's, except Cell 2's `SMOKE_TEST` line.
- **R11 real, R11 `copy` and R9** give step 2b's counts again, pair for pair: 1,290 of 1,290 rows each, comparing [`per_pair.csv`](per_pair.csv) with [step 2b's](../step2b/per_pair.csv).

## Problems and anything surprising

- **The guess was wrong, and on the low side of pix2pix.** The expectation said about 0.48, above pix2pix, because a diffusion model draws more photo-like detail. Instead, step 3a's pictures are washed out and smeared (its [sample sheet](../step3a/samples.jpg)), and further from the real before-photos than the after-photos are: PSNR 15.68 against `copy`'s 18.24 ([its generation](../step3a-generate/similarity.csv)).
- **R11 finds far fewer buildings with them:** intact IoU 0.3046 against `copy`'s 0.4674, building IoU 0.3316 against 0.5040. Its destroyed IoU (0.0927) is above `copy`'s (0.0431) but below pix2pix's (0.1029).
- **No smoke-test files:** they were not downloaded, so its numbers are not given.

## Next

- **Step 3b stays on hold.** Abrar (1 Dec) would fund it only if step 3a passed 0.5604; it did not.
- **Step 2d's four scores** for these pictures, beside pix2pix's: [step 3c's picture scores](../step3c-scores/README.md). The pictures are further from the real before-photos than the after-photos are, almost everywhere, and they change damaged buildings no more than intact ones (AUC 0.51).
- **The write-up:** [Layer3_Task/README.md](../../README.md).

## Files

- [`summary.json`](summary.json): the settings, the library versions, where the pictures came from (the zip's SHA-256), the checkpoints' SHA-256, the gray colour, the reproduction of E5, the bar, the rule's tests and the checks.
- [`per_pair.csv`](per_pair.csv): each run's 16 counts per pair and mode.
- [`scores.csv`](scores.csv): mIoU, destroyed IoU, building IoU and building precision, per run and mode, on all and clean pairs, overall, for Turkey, for the rest and per event.
- [`rule_tests.csv`](rule_tests.csv): the rule's three tests for each R11 run. The `R11 folder:/tmp/ip2p` row is the generator's and decides step 3 for it.
- The 645 pictures stay on Kaggle, in the output of `layer3-step3a-ip2p-generate`.
