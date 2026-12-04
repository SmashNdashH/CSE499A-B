# Layer 3 · Step 3a, generation: the 645 validation before-photos (generated, not photos)

**Result: the 645 pictures were made, and every check passed. They are further from the real before-photos than the after-photos are:** on the 605 clean pairs, PSNR 15.68 dB against `copy`'s 18.24, SSIM 0.4030 against 0.4588, and LPIPS 0.5773 against 0.4620 (lower is closer). R11 judges them in [step 3c](../step3c-ip2p/README.md): 0.3816, which fails the rule.

![Step 2a's 12 sample pairs: after-photo, generated picture and real before-photo](samples.jpg)

*Step 2a's 12 sample pairs. In each group of three, the middle picture, framed in red, is **generated, not a photo**.*

## How

- **Notebook:** [`layer3-step3a-ip2p-generate.ipynb`](../../layer3-step3a-ip2p-generate.ipynb), the run notebook with its outputs. It was built on 30 Nov as "step 3b"; that name went to a second model on 30 Nov ([plan](../../plan-picture-scores-and-step3.md), section 6), so it became step 3a's generation.
- It loads [step 3a](../step3a/README.md)'s fine-tuned UNet (its SHA-256 must be the one in step 3a's `summary.json`) and the pinned model's frozen text encoder and VAE. Each before-photo is made from the after-photo alone, with step 3a's own `generate()`: 20 Euler steps, no guidance, full size, noise seeded by 42 + the pair's index.
- The pictures go into `generated_before_photos.zip`, named like the after-photos, with a README that says they are generated, not photos. The zip stays on Kaggle.
- **Kaggle:** notebook `layer3-step3a-ip2p-generate`, GPU T4, internet on. Inputs: the mirror (17834943), step 0's output (371043607) and step 3a's session 2 output (376772623).
- **Smoke test:** on the 12 sample pairs. Kaggle marked it successful; its files were not downloaded.
- **Full run:** 2 Dec, 00:36 to 03:33 UTC, 176.3 min: 171.1 min for the 645 pictures, 14.0 s each. Zip SHA-256 `cb5959ae…`, 1,118 MB.

## Expected before the run

Copied from the notebook's first cell:

> **The expectation, fixed on 30 Nov before any run**
> - All six checks pass.
> - About 15–25 s per picture, so about 3–4 hours for the 645 (the smoke test's 12 pictures measure it).
> - How close to the real before-photo, on the 605 clean pairs: PSNR about **19.5** (above `copy`'s 18.24; pix2pix's 19.23), SSIM and LPIPS about `copy`'s (0.4588 and 0.4620). These decide nothing.
> - R11's score with these pictures is step 3c's; its guess was fixed in step 3a's first cell (about 0.48).

## Result, against the expectation

| Expected | Found | From |
|---|---|---|
| All six checks pass | Yes | [`summary.json`](summary.json) |
| About 15 to 25 s per picture, 3 to 4 hours for the 645 | 14.0 s each, 171 min | [`summary.json`](summary.json) |
| PSNR about 19.5, above `copy`'s 18.24; SSIM and LPIPS about `copy`'s | **No:** PSNR 15.68, SSIM 0.4030, LPIPS 0.5773, all further from the real before-photo than `copy` | [`similarity.csv`](similarity.csv) |
| R11's score: step 3c's | 0.3816 | [step 3c](../step3c-ip2p/README.md) |

**How close to the real before-photo,** means over the clean pairs ([`similarity.csv`](similarity.csv)):

| Pairs | Generated: PSNR / SSIM / LPIPS | `copy`: PSNR / SSIM / LPIPS |
|---|---|---|
| All 605 clean | 15.68 / 0.4030 / 0.5773 | 18.24 / 0.4588 / 0.4620 |
| Turkey (64) | 11.10 / 0.1491 / 0.6507 | 10.16 / 0.1625 / 0.5862 |
| The rest (541) | 16.23 / 0.4330 / 0.5686 | 19.20 / 0.4939 / 0.4473 |

## Checks

| Check | Result |
|---|---|
| 1. Step 0's `pairs.csv`: its full run; 6,443 pairs, 5,798 / 645, 605 clean; 1024 × 1024 | Passed |
| 2. The fine-tuned UNet is step 3a's: its finished full run, the SHA-256 in its summary, the same model and instruction | Passed (`92a6c4d0…`, 57,980 training pairs) |
| 3. The frozen parts are the pinned InstructPix2Pix's: weight files as recorded | Passed |
| 4. All 645 pictures in the zip: 1024 × 1024 RGB PNG, named like the after-photos, reading back exactly | Passed |
| 5. The sample sheet: 12 clean validation pairs from 11 events, 2 of them Turkey | Passed |
| 6. PSNR, SSIM and LPIPS finite; `copy` matches the PC's numbers | Passed (`copy` 18.243759 / 0.458838 / 0.461990, the PC 18.243759 / 0.458838 / 0.461989) |

Checked on the PC after the run: the code is the tested build's, except Cell 2's `SMOKE_TEST` line.

## Files

- [`summary.json`](summary.json): the settings, the fine-tuned UNet's SHA-256, the generation (time per picture, the zip's SHA-256 and size), the similarity on the clean pairs and the checks.
- [`similarity_per_pair.csv`](similarity_per_pair.csv) and [`similarity.csv`](similarity.csv): PSNR, SSIM and LPIPS of each generated picture and of `copy` against the real before-photo, per pair and in groups.
- [`samples.jpg`](samples.jpg): the sample sheet above.
- `generated_before_photos.zip` stays on Kaggle, in the output of `layer3-step3a-ip2p-generate` (its full run).
