# Layer 3 · Step 3, the VAE check: R11 with the real before-photos rebuilt by the VAE

**Result: with each real before-photo sent once through the VAE of `timbrooks/instruct-pix2pix`, R11 scores mIoU 0.5755 on the 605 clean pairs. That is only 0.0050 below the real photos (0.5805), and above the bar of 0.5604. By the stop rule fixed in the plan before this notebook was built, step 3a (the training) may start.** All nine checks passed ([`summary.json`](summary.json), [`rule_tests.csv`](rule_tests.csv)).

![Step 2a's 12 sample pairs: after-photo, the VAE picture and the real before-photo](samples.jpg)

*Step 2a's 12 sample pairs, the centre 256 × 256 px of each picture at full resolution: the after-photo, the VAE picture (framed in red: **rebuilt by the VAE, not a real photo**) and the real before-photo. PSNR from 22.5 dB (Turkey) to 34.1 dB (Harvey).*

## What and why

Step 3 would fine-tune an InstructPix2Pix-style model, starting from `timbrooks/instruct-pix2pix` ([plan](../../plan-picture-scores-and-step3.md), section 3). Like every Stable Diffusion model, it doesn't draw pixels directly. Its VAE shrinks each picture 8 times per side into a small "latent", the diffusion model works there, and the VAE's decoder turns the result back into a picture. So every before-photo such a generator makes has been through that decoder. If the VAE alone lost what R11 needs, no generator built on it could pass. This check sends each real before-photo through the VAE once, encoded and decoded, and gives the result to R11. It is about the best before-photo such a generator could hope to give. The plan fixed a stop rule before the notebook was built (section 3, committed in `082f9ee7f`): **below 0.5604, step 3 stops; at 0.5604 or above, step 3a may start.** The VAE picture is not a generator: it is the real before-photo, compressed. So the rule's tests decide nothing here about Layer 3's question.

## How

- **Notebook:** [`layer3-step3-vae-check.ipynb`](../../layer3-step3-vae-check.ipynb), the run notebook with its outputs.
  - It is step 2c's notebook with one before-photo source changed. Cells 3 to 7 are word for word, and Cell 5b's `read_triplet` is Cell 6's.
  - Cell 1 adds one pin, diffusers 0.43.0. Kaggle had it installed already, so Cell 1 installed only segmentation-models-pytorch 0.3.4.
  - Cell 2 downloads the VAE and checks its SHA-256, and tries one full-size round trip before Cell 3's 21 minutes.
  - Cell 5b makes the VAE pictures. Cell 8 has checks 6 to 9 and prints the stop rule's result.
- **The VAE:**
  - `timbrooks/instruct-pix2pix` at revision `31519b5cb02a7fd89b906d88731cd4d6a7bbf88d`;
  - `vae/diffusion_pytorch_model.safetensors`, SHA-256 `a2b5134f4dbc140d9c11f11cba3233099e00af40f262f136c691fb7d38d2194c`;
  - 4 latent channels, 8 times smaller per side, in full precision (fp32), at full size;
  - the encoder's mean, with no sampling, so each picture is made the same way every time.
- **Tested on the PC first:**
  - A probe of the round trip on the centre 512 × 512 px of three before-photos gave 29.5 dB (Portugal), 23.2 (Turkey) and 34.5 (Harvey).
  - The notebook then ran in smoke and full mode with stand-ins: a random model for R11 and R9, with step 2b's counts put in, and a blur for the VAE. All nine checks passed in both.
- **Kaggle:** Ridita's account, notebook `layer3-step3-vae-check`, GPU T4 (one is used), internet on.
  - Inputs: `abrarmohammedtanzim/disasterm3-mirror` (version 17834943), `abrarmohammedtanzim/disasterm3-r11-r9-checkpoints` (22331169) and step 0's full-run output (371043607).
  - The checkpoints' SHA-256 are step 1's: R11 `2ae81657…`, R9 `e1f16b71…` ([`summary.json`](summary.json)).
- **Smoke test** (`SMOKE_TEST = True`): version 1, 30 Nov, 01:55 to 02:22 UTC, 27.2 min, on E5 step 2's first 8 validation pairs. All nine checks passed.
  - R11 real 0.6190 / 0.0906, R9 0.5546 / 0.1227 and `copy` 0.3599 / 0.0172, exactly as before.
  - The VAE pictures gave 0.6110, with a mean PSNR of 29.98 dB.
  - Its output files were not downloaded; these numbers come from its notebook's printout.
- **Full run** (`SMOKE_TEST = False`): version 2, 30 Nov, 02:35 to 04:38 UTC, 123.6 min (122.5 from Cell 2 on).
  - The VAE pictures took 74.4 min, about 6.9 s each; the first round trip took 10.24 s.
  - R11's three runs took 19.4 min and R9's 6.0 ([`summary.json`](summary.json): `minutes`, `model_minutes`, `vae_pictures`).
- **Versions:** Python 3.13.16, torch 2.11.0+cu130, segmentation-models-pytorch 0.3.4, diffusers 0.43.0, numpy 2.1.3, OpenCV 4.14.0, pandas 2.3.3, scikit-learn 1.6.1, matplotlib 3.10.0. Seed 42.

## Expected before the run

Copied from the notebook's first cell:

> **The expectation, fixed on 30 Nov before any run**
> - All nine checks pass.
> - The VAE pictures are close to the real before-photos, but lose fine detail: PSNR about **29 dB** on average, lower on Turkey's sharper photos (about 23).
>   - From a probe on the PC, on the centre 512 × 512 px of three before-photos: Portugal 29.5 dB, Turkey 23.2, Harvey 34.5. That is about 6 dB worse than a slight blur (a Gaussian of sigma 1 px) on the same crops.
> - R11 with the VAE pictures, on the 605 clean pairs with 8-view TTA: mIoU about **0.55**, about 0.03 below R11 real's 0.5805. R11 compares the before-photo's fine detail with the sharp after-photo, and the VAE removes some of it. So **probably below the bar**, and step 3 would stop. This guess is uncertain: anything from 0.52 to 0.58 would not surprise us.
> - Per class, building IoU and building precision: no prediction.
> - On Turkey, no gain: R11's destroyed IoU there is 0 even with the real before-photo (step 1).
> - What the result will mean, fixed in the plan: **below 0.5604, step 3 stops here; at 0.5604 or above, step 3a may start.** It decides nothing else.
> - The smoke test's 8 pairs: no number is fixed for the VAE pictures, and the stop rule is not read on them.

## Result, against the expectation

| Expected | Found | From |
|---|---|---|
| All nine checks pass | Yes | [`summary.json`](summary.json) |
| PSNR about 29 dB on average, lower on Turkey (about 23) | **29.73 dB** on the 605 clean pairs (29.63 on all 645), from 21.22 to 36.40. Turkey 24.04, the rest 30.40 | [`vae_pictures.csv`](vae_pictures.csv) |
| R11 with the VAE pictures: mIoU about 0.55, so probably below the bar (0.52 to 0.58 would not surprise) | **0.5755, above the bar.** Inside the stated range, but on the other side of the bar from the guess: the VAE costs only 0.0050 | [`rule_tests.csv`](rule_tests.csv) |
| Per class, building IoU, building precision: no prediction | Each at most 0.011 below the real photos (table below) | [`summary.json`](summary.json), [`scores.csv`](scores.csv) |
| Turkey: no gain | 0.4054, against the real photos' 0.4073; destroyed IoU 0 for both | [`scores.csv`](scores.csv) |
| The stop rule: below 0.5604, step 3 stops; at 0.5604 or above, step 3a may start | 0.5755: **step 3a may start** | [`summary.json`](summary.json) (`stop_rule`) |
| The run: about 1 hour (the first cell's how-to) | 122.5 min: the VAE pictures alone took 74.4 | [`summary.json`](summary.json) |

**The scores,** on the 605 clean pairs with 8-view TTA ([`scores.csv`](scores.csv)):

| R11 with | mIoU | Destroyed IoU | Building IoU | Building precision |
|---|---|---|---|---|
| The real before-photo | 0.5805 | 0.2692 | 0.7429 | 0.8347 |
| **The VAE picture** (rebuilt by the VAE, not a real photo) | **0.5755** | 0.2661 | 0.7347 | 0.8243 |
| R9, no before-photo | 0.5402 | 0.2874 | 0.5905 | 0.6686 |
| `copy`, the after-photo | 0.4046 | 0.0431 | 0.5040 | 0.6781 |

**Per class** ([`summary.json`](summary.json), `per_class_iou`):

| R11 with | Background | Intact | Damaged | Destroyed |
|---|---|---|---|---|
| The real before-photo | 0.9746 | 0.6821 | 0.3963 | 0.2692 |
| The VAE picture | 0.9735 | 0.6769 | 0.3853 | 0.2661 |

**Against R9 and `copy`** ([`rule_tests.csv`](rule_tests.csv), 10,000 resamples, seed 42):
- VAE minus R9: **+0.0353** (95%: +0.0108 to +0.0574).
- VAE minus `copy`: +0.1709 (+0.1413 to +0.2030).
- The table's `passes_rule` column says True for the VAE row, but that means nothing here: the VAE picture is the real before-photo, compressed, not a generator.

**Elsewhere** ([`scores.csv`](scores.csv)):
- **Each event:** in each of the 12 events with at least 20 clean pairs, the VAE pictures are within 0.009 of the real photos (from −0.0086, Santa Rosa, to +0.0015, SoCal). They are above R9 in all 12, from +0.0035 (Pinery) to +0.1240 (Tuscaloosa).
- **Without TTA:** 0.5683, against the real photos' 0.5742.
- **On all 645 pairs:** 0.5821 / 0.2924.

## Checks

| Check | Result | Found |
|---|---|---|
| 1. Step 0's `pairs.csv`: its full run, the same split, 605 clean | Passed | 6,443 pairs, 5,798 / 645, 605 clean, same events |
| 2. The gray colour is the training before-photos' mean, (86, 91, 69) | Passed | (86, 91, 69) from the mean (85.5376, 90.7482, 69.2667) of 5,798 photos |
| 3. R11 real reproduces E5 step 2 within 0.001 | Passed | 605: 0.5805 / 0.2692; 645: 0.5875 / 0.2965 |
| 4. R9 reproduces E5 step 2 within 0.001 | Passed | 605: 0.5402 / 0.2874; 645: 0.5440 / 0.3001 |
| 5. Every run scored every validation pair | Passed | 5,160 rows: 4 runs × 2 modes × 645 pairs |
| 6. One VAE picture per validation pair, 1024 × 1024, reading back exactly, PSNR between 20 and 45 dB | Passed | 645 of 645 for each; PSNR 21.22 to 36.40 dB |
| 7. The VAE is InstructPix2Pix's: the recorded SHA-256, 4 latent channels, 8 times smaller per side | Passed | as recorded |
| 8. R11 `copy` gives step 2b's numbers again within 0.001 | Passed | 605: 0.4046 / 0.0431; 645: 0.4081 / 0.0532 |
| 9. The sample sheet: step 2a's 12 clean sample pairs, labelled "rebuilt by the VAE, not a real photo" | Passed | 12 pairs, 12 clean |

Checked on the PC after the run:
- **Both run notebooks:** their code is the tested build's, except Cell 2's `SMOKE_TEST` line.
- **The other three runs:** R11 real, R11 `copy` and R9 give step 2b's counts, pair for pair. That holds for 1,290 of 1,290 rows each, comparing [`per_pair.csv`](per_pair.csv) with [step 2b's](../step2b/per_pair.csv).

## Problems and anything surprising

- **The guess was wrong.** The VAE does lose fine detail. Its PSNR, about 30 dB, was about 6 dB worse than a slight blur in the PC probe. But R11 barely notices: −0.0050. So the VAE is not what stands between a latent diffusion generator and the bar.
- **The run took twice as long as the notebook said.** The VAE pictures took 74 min, about 6.9 s each at full size in full precision on a T4, not the second or so assumed.
- **An extra file in Kaggle's output.** Kaggle added `__huggingface_repos__.json` to the output: its own record of the Hugging Face model downloaded. It is not one of the notebook's outputs and is not kept here.
- **No smoke-test files.** They were not downloaded, so the smoke numbers above come from its notebook's printout.

## Next

- **By the stop rule, step 3a may start** (plan, section 3):
  - fine-tune an InstructPix2Pix-style model from `timbrooks/instruct-pix2pix` on the 5,798 training pairs only;
  - a smoke test first, then about 10–12 GPU hours in two sessions;
  - then 3b (generating the 645 before-photos) and 3c (step 1's notebook and step 2d's scores).
- **What this check does not say:** that a generator will pass. [Step 2c](../step2c/README.md) showed that pictures perfect everywhere except at the damage reach only 0.5334. The generator would have to undo much of the damage itself, from the after-photo alone.

## Files

- [`summary.json`](summary.json): the settings, the library versions, the checkpoints' SHA-256, the gray colour, the VAE and its pictures' PSNR, the reproduction of E5 and of step 2b's `copy`, each run's per-class IoU, the bar, the rule's tests, the stop rule's result and the checks.
- [`per_pair.csv`](per_pair.csv): each run's 16 counts per pair and mode.
- [`scores.csv`](scores.csv): mIoU, destroyed IoU, building IoU and building precision, per run and mode, on all and clean pairs, overall, for Turkey, for the rest and per event.
- [`rule_tests.csv`](rule_tests.csv): the rule's three tests for each R11 run. For the VAE row they decide nothing.
- [`vae_pictures.csv`](vae_pictures.csv): each VAE picture's pair, event and clean flag, PSNR, mean absolute difference and checks.
- [`samples.jpg`](samples.jpg): the sample sheet above.
- The VAE pictures themselves stayed in the run's `/tmp`. Anyone can make them again from the dataset and the VAE.
