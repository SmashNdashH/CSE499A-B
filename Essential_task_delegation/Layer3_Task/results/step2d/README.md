# Layer 3 · Step 2d: the pictures scored without R11

**Result: pix2pix's pictures (generated, not photos) move the colours toward the real before-photo, but mostly where nothing changed.**
- Away from the damage they get 16% of the way from the after-photo to the real before-photo (L1 share recovered 0.16).
- At the damaged and destroyed buildings they get only 6% (0.06), about as far as a plain blur of the after-photo (0.05).
- By LPIPS, which compares how pictures look, they are slightly worse than the after-photo itself at the damage (−0.04).
- As a set they look less like real photos than the after-photos do: KID 0.026 against 0.003. Yet they have the real photos' amount of fine detail.

All seven checks passed ([`summary.json`](summary.json)). These scores describe the pictures. **They decide nothing**: the rule (brief, section 4) alone judges a generator.

## What and why

Step 2b judged pix2pix by the rule, through R11. It failed: 0.4216 against the bar of 0.5604. Abrar then asked how else the generated pictures could be scored, without R11. The [plan](../../plan-picture-scores-and-step3.md) (section 2, "Part A") chose four scores. Each compares a picture with the real before-photo of the same pair. They ask a different question from the rule's: **is the picture a good before-photo where it matters?**

The four scores (the notebook's first cell explains each in full):
- **A1, closeness per region.** It measures the distance to the real before-photo inside the true mask's background, intact, damaged and destroyed pixels. L1 is the mean colour difference; LPIPS is a network's judgement of how different two pictures look. The headline is the **share recovered**, 1 − distance(picture) ÷ distance(`copy`). 0 means no better than copying the after-photo, 1 means the real before-photo, and below 0 means worse than copying.
- **A2, change at the right buildings.** It works within each pair. It gives the chance that a damaged or destroyed building changed more from the after-photo than an intact one did (an AUC). For `copy`, which changes nothing, it is exactly 0.5.
- **A3, realism as a set.** KID (and FID): how far 256 × 256 crops of the pictures are from crops of the real before-photos, as seen by a standard Inception network. 0 means no difference.
- **A4, fine detail.** log2 of the picture's share of fine detail over the real photo's. 0 means the same amount; below 0 means blurrier.

Four pictures are scored, each against the real before-photo:
- `copy`: the after-photo;
- `blur`: the after-photo blurred (Gaussian, sigma 2 px). It is **a control, not a generator**: a generator has to beat it, not only `copy`;
- `pix2pix`: step 2a's pictures, **generated, not photos**;
- `edited`: step 2c's edited before-photos, **edited, not real photos**. Each is the real before-photo, except at the truly damaged and destroyed pixels, where it is the after-photo.

## How

- **Notebook:** [`layer3-step2d-picture-scores.ipynb`](../../layer3-step2d-picture-scores.ipynb), the run notebook with its outputs.
  - Cells 3 and 4 are step 2c's, word for word: the 6,443 pairs, their 4-class masks, the split and the check against step 0's `pairs.csv`.
  - The reading, lining-up and edited-picture functions are step 2c's. PSNR and LPIPS are step 2a's.
  - Cell 5 adds the new functions, Cell 6 scores every pair, Cell 7 computes A3, and Cell 8 prints the scores and the checks.
- **Tested on the PC first**, in smoke and full mode. All seven checks passed in both.
  - Smoke mode used 8 pairs with the real LPIPS and Inception networks, so check 3 was a real test against step 2a's numbers.
  - Full mode used all 645 pairs with fast stand-ins for the networks.
  - Step 2a's pictures are not on the PC, so a blurred after-photo stood in for them.
  - The PC test changed two things before any Kaggle run: A2 now compares buildings only within a pair, and the `blur` control was added (the first cell says why).
- **Kaggle:** Ridita's account, notebook `layer3-step2d-picture-scores`, GPU T4 (one is used), internet on. The inputs:
  - the dataset `abrarmohammedtanzim/disasterm3-mirror` (Kaggle version 17834943);
  - the output of step 0's full run (`layer3-step0-pairs-and-checks`, version 371043607);
  - the output of step 2a's full run (`layer3-step2a-pix2pix-train`, version 3, Kaggle id 374689093). Its zip's SHA-256, `8a757623…`, is the one in step 2a's `summary.json`.
- **Smoke test** (`SMOKE_TEST = True`): version 1, 30 Nov, on E5 step 2's first 8 validation pairs. Kaggle marked it successful. The last cell stops with an error if any check fails, so all seven passed. Its printout and files were not downloaded, so no smoke numbers are given here.
- **Full run** (`SMOKE_TEST = False`): version 2, 30 Nov, 08:51 to 09:27 UTC, 36.1 min.
  - Cell 3 (the masks) took 18.4 min.
  - Scoring the 645 pairs took 14.3 min.
  - A3 took 2.3 min.
- **Versions:** Python 3.13.16, torch 2.11.0+cu130, numpy 2.1.3, OpenCV 4.14.0, pandas 2.3.3, lpips 0.1.4, torch-fidelity 0.4.0. Seed 42; 10,000 resamples for the 95% intervals.

## Expected before the run

Copied from the notebook's first cell:

> **The expectation, fixed on 30 Nov before any run**
> - All seven checks pass.
> - **A1, blur:** a few percent everywhere (about +0.05 at the damaged and destroyed buildings, +0.03 elsewhere, as in the PC test's stand-in), with LPIPS shares below 0: a blur looks less like the real photo.
> - **A1, pix2pix:**
>   - L1 share recovered about **+0.10** everywhere. Step 2a's whole-picture PSNR (19.23 against copy's 18.24) means pix2pix moves the colours toward the before-look, and about as much at the damaged and destroyed buildings as elsewhere (between +0.05 and +0.15 there).
>   - LPIPS share about **0** (between −0.05 and +0.05), as step 2a's whole-picture LPIPS (0.4586 against 0.4620).
>   - So pix2pix does **not** bring the damaged buildings back much more than it changes the rest, nor much more than `blur` does there.
> - **A1, edited:** about 1 outside the damaged and destroyed pixels and about 0 inside them, by construction (exactly so for L1, check 4).
> - **A2, AUC within pairs:** the real before-photo about **0.65**: real photos taken on different days differ everywhere, so even the truth separates damaged from intact buildings only partly. `blur` about 0.6, because it changes rubble's texture most (in the PC test, 0.62 for the stand-in). pix2pix about **0.6**, no higher than `blur`. Edited about **0**, because it changes everything except the damage.
> - **A3, KID:** edited closest to the real before-photos, then copy, then pix2pix and blur: a GAN's pictures differ from photos in their fine texture. No number is fixed.
> - **A4:** copy about 0 (a real photo); blur far below 0 (about −7, as in the PC test); pix2pix within ±0.5, with no prediction of the sign.
> - Turkey, other events: no prediction.
> - **What the result will mean:** it describes the pictures; it decides nothing. If pix2pix's share recovered at the damaged and destroyed buildings is near its share elsewhere, and near `blur`'s, it learned colours and smoothing, not how damaged buildings looked before. That would be one more reason, beside step 2b's, why R11 couldn't use its pictures.

## Result, against the expectation

All numbers are on the 605 clean pairs, with 95% intervals in brackets.

| Expected | Found | From |
|---|---|---|
| All seven checks pass | Yes | [`summary.json`](summary.json) |
| A1, blur: about +0.05 at the damaged and destroyed buildings, +0.03 elsewhere; LPIPS shares below 0 | **As expected:** L1 +0.0517 and +0.0306; LPIPS −0.4860 and −0.4504 | [`picture_scores.csv`](picture_scores.csv) |
| A1, pix2pix, L1: about +0.10 everywhere; between +0.05 and +0.15 at the damage; about as much there as elsewhere | At the damage **+0.0624** (0.0269 to 0.0949), inside the range. Elsewhere **+0.1614** (0.1407 to 0.1821), higher than guessed. **Not "about as much": 2.6 times as much away from the damage** | [`picture_scores.csv`](picture_scores.csv) |
| A1, pix2pix, LPIPS: about 0 (−0.05 to +0.05) | Inside the range: −0.0444 (−0.0755 to −0.0167) at the damage, −0.0133 (−0.0272 to −0.0001) elsewhere. At the damage it is clearly below 0: worse than copying | [`picture_scores.csv`](picture_scores.csv) |
| So pix2pix brings the damaged buildings back neither much more than it changes the rest, nor much more than `blur` does | **Yes, and more so.** It changes the rest more than the damage. At the damage its interval holds blur's value (0.0517) | [`picture_scores.csv`](picture_scores.csv) |
| A1, edited: about 1 outside the damage, about 0 inside | L1: exactly 1 and exactly 0 (check 4). LPIPS: 0.9854 outside, but **0.2730 inside, not about 0** (see "Surprising") | [`picture_scores.csv`](picture_scores.csv) |
| A2: real about 0.65; blur about 0.6; pix2pix about 0.6, no higher than blur; edited about 0 | Real 0.6159, blur 0.6150, pix2pix 0.6082, edited 0.0004. Roughly as expected, but **blur equals the real photo** (see "Surprising") | [`picture_scores.csv`](picture_scores.csv) |
| A3, KID: edited closest, then copy, then pix2pix and blur | **As expected:** edited −0.0003, copy 0.0030, pix2pix 0.0258, blur 0.0476 | [`set_scores.csv`](set_scores.csv) |
| A4: copy about 0; blur about −7; pix2pix within ±0.5 | **As expected:** copy +0.0655, blur −6.9674, pix2pix +0.0342 (−0.0273 to +0.0956) | [`picture_scores.csv`](picture_scores.csv) |
| Turkey, other events: no prediction | See the tables below | [`picture_scores.csv`](picture_scores.csv), [`set_scores.csv`](set_scores.csv) |
| The run: about 45 minutes (the first cell's how-to) | 36.1 min | The notebook |
| What it means if pix2pix's share at the damage is near its share elsewhere and near blur's: it learned colours and smoothing, not how damaged buildings looked before | At the damage it is near blur's and **below** its share elsewhere. So **it learned colours, mostly where nothing changed, not how damaged buildings looked before.** The "smoothing" part is not supported: A4 finds the real photo's amount of fine detail | All of the above |

**A1, share recovered** (0 = `copy`, 1 = the real before-photo; [`picture_scores.csv`](picture_scores.csv)):

| Region (pixels) | blur, L1 | **pix2pix, L1** | blur, LPIPS | **pix2pix, LPIPS** | edited, L1 / LPIPS |
|---|---|---|---|---|---|
| Background (574.9 M) | 0.0293 | **0.1687** | −0.4478 | **−0.0121** | 1 / 0.9848 |
| Intact (40.8 M) | 0.0399 | **0.1104** | −0.4846 | **−0.0296** | 1 / 0.9926 |
| Damaged (6.3 M) | 0.0524 | **0.0347** (−0.0055 to 0.0745) | −0.5266 | **−0.0623** | 0 / 0.2736 |
| Destroyed (1.6 M) | 0.0500 | **0.1376** (0.0941 to 0.1774) | −0.3566 | **+0.0127** | 0 / 0.2711 |
| Damaged + destroyed (7.9 M) | 0.0517 | **0.0624** | −0.4860 | **−0.0444** | 0 / 0.2730 |
| Background + intact (615.7 M) | 0.0306 | **0.1614** | −0.4504 | **−0.0133** | 1 / 0.9854 |

- The damaged and destroyed buildings are only 1.26% of the pixels judged.
- On destroyed buildings alone, pix2pix's L1 share (0.14) is clearly above blur's (0.05), but still below its share on the background (0.17).
- On damaged buildings it is below blur's (0.03 against 0.05).

**A2, change at the right buildings** (AUC within pairs; [`picture_scores.csv`](picture_scores.csv)):

| Buildings compared | Real before-photo | `copy` | blur | **pix2pix** | edited |
|---|---|---|---|---|---|
| Damaged or destroyed vs intact (240 pairs, 181,550 comparisons) | 0.6159 (0.5560 to 0.6792) | 0.5 | 0.6150 (0.5590 to 0.6703) | **0.6082** (0.5522 to 0.6661) | 0.0004 |
| Destroyed vs intact (137 pairs, 52,130 comparisons) | 0.7929 (0.6778 to 0.8736) | 0.5 | 0.6972 (0.5485 to 0.8025) | **0.7119** (0.5750 to 0.8119) | 0.0002 |

**A3, realism as a set** (KID: 0 = no difference from the real before-photos; [`set_scores.csv`](set_scores.csv)):

| Picture | KID, all 605 (spread) | FID, all 605 | KID, Turkey (64) | KID, the rest (541) |
|---|---|---|---|---|
| `copy` | 0.0030 (0.0004) | 32.5 | 0.0308 | 0.0030 |
| blur | 0.0476 (0.0018) | 78.3 | 0.0551 | 0.0520 |
| **pix2pix** | **0.0258** (0.0011) | **62.6** | **0.1140** | **0.0244** |
| edited | −0.0003 (0.0001) | 1.8 | −0.0028 | −0.0003 |
| Real before-photos, one half of the pairs against the other | 0.0008 (0.0002) | | | |

There are 2,420 crops per picture, 4 per pair. Turkey has only 256 crops, so its KID comes from a single subset, with no spread and no FID.

**A4, fine detail** (log2 of the ratio to the real before-photo: 0 = the same, −1 = half as much; [`picture_scores.csv`](picture_scores.csv)):

| Picture | All 605 | Turkey (64) | The rest (541) |
|---|---|---|---|
| `copy` | +0.0655 (−0.0618 to +0.1906) | −1.7922 | +0.2853 |
| blur | −6.9674 | −8.8135 | −6.7490 |
| **pix2pix** | **+0.0342** (−0.0273 to +0.0956) | **−0.0589** | **+0.0452** |
| edited | +0.0389 | +0.0342 | +0.0395 |

**pix2pix in Turkey and the rest** (Cell 8's printout):
- A1, L1, at the damage: Turkey 0.0930, the rest 0.0474. Elsewhere: Turkey 0.2295, the rest 0.1382.
- A1, LPIPS, at the damage: Turkey +0.0338, the rest −0.0676.
- A2: Turkey **0.4774** (0.4241 to 0.5230), the rest 0.6185. The Turkey value is below 0.5, but its interval holds 0.5. So in Turkey, pix2pix does not change damaged buildings more than intact ones.

**Each event.** These are the 12 events with at least 20 clean pairs ([`picture_scores.csv`](picture_scores.csv), the `event: …` groups).
- pix2pix's L1 share at the damaged and destroyed buildings is **below 0, worse than copying, in 7 of 12**: Florence, Harvey, Matthew, Midwest flooding, Pinery, Portugal and SoCal.
- It is above blur's in only 4: Nepal, Santa Rosa, Turkey and Tuscaloosa.
- It is higher away from the damage than at it in 10 of 12. The two exceptions are Santa Rosa and Tuscaloosa.
- Its LPIPS share at the damage is below 0 in 11 of 12. Turkey is the exception.
- The real before-photo's own A2 is high for fires: Santa Rosa 0.96, Portugal 0.91, Pinery 0.73, SoCal 0.73. Seen from above, burnt-down buildings are gone.
- It is near 0.5 for floods and hurricanes: Nepal 0.46, Harvey 0.47, Florence 0.49, Michael 0.52, Matthew 0.58. Their damage hardly shows from above.

## Checks

| Check | Result | Found |
|---|---|---|
| 1. Step 0's `pairs.csv`: its full run, the same split, 605 clean | Passed | 6,443 pairs, 5,798 / 645, 605 clean, same events |
| 2. Step 2a's pictures: its full run's zip, 645 PNGs, one for each validation pair, 1024 × 1024 | Passed | 645 PNGs; zip SHA-256 as in its `summary.json` |
| 3. Step 2a's whole-picture PSNR and LPIPS again, for `copy` and pix2pix, within 0.0001 | Passed | Largest difference over 645 pairs: PSNR 3.6e-15, LPIPS 6.0e-8 |
| 4. Edited's L1: exactly 0 outside the damaged and destroyed pixels, exactly `copy`'s inside them | Passed | Outside: all 0; inside: the same as `copy` |
| 5. `copy` differs from the lined-up after-photo by exactly 0 at every building; its AUC is exactly 0.5 | Passed | 24,974 buildings; AUC 0.5 |
| 6. Every picture of every scored pair scored | Passed | 645 pairs, 10,320 region rows, 24,974 buildings, 2,580 crops per picture |
| 7. Every number finite: distances, KIDs, FIDs where given, fine-detail shares (0 to 1), Inception features | Passed | Yes |

Checked on the PC after the run:
- **The run notebook:** its code is the tested build's, except Cell 2's `SMOKE_TEST` line.
- **The six files** are the ones in Kaggle's output, byte for byte.
- **A1's four headline shares** came out the same when added up again from [`region_scores.csv`](region_scores.csv) by a separate script: L1 and LPIPS, at the damage and elsewhere, for every picture.
- **A2's eight AUCs** came out the same when worked out again from [`buildings.csv`](buildings.csv) by a separate script. So did their pairs and comparisons: 240 and 181,550; 137 and 52,130.

## Problems and anything surprising

- **A2, as planned, can't tell blurring from restoring.** Blur's AUC (0.6150) equals the real before-photo's (0.6159).
  - A blur changes rough rubble more than smooth roofs. That gives as much "change at the damage" as the true before-photo shows, because two real photos of one place, taken on different days, differ almost everywhere.
  - Destroyed against intact separates them a little better: real 0.79, blur 0.70, pix2pix 0.71. Even there, the intervals overlap.
- **pix2pix changes the undamaged parts more than the damage**: L1 0.16 against 0.06. A good before-photo would do the opposite. The guess of "about as much" was wrong.
- **Edited's LPIPS share at the damage is 0.27, not about 0.**
  - LPIPS judges each pixel through network features that also see the pixels around it. Around a damaged building, the edited picture is the real before-photo.
  - Its L1 share there is exactly 0, as built (check 4).
- **pix2pix has the right amount of fine detail, but its pictures still look less like photos.**
  - A4: pix2pix has the real photo's amount of fine detail (+0.03; the interval holds 0). So it does not add *extra* fine texture overall.
  - A3: as a set, its pictures are much further from real before-photos than the after-photos are (KID 0.026 against 0.003; FID 62.6 against 32.5).
  - So step 2b's possible reason, "it adds texture of its own where nothing changed", still fits only as texture of a different kind, not more of it.
- **Turkey's after-photos are much blurrier than its before-photos.** Copy's A4 there is −1.79: about 3.5 times less fine detail.
  - pix2pix's pictures there have about the before-photos' amount (−0.06).
  - Yet they are the least photo-like of all in Turkey: KID 0.114, against copy's 0.031 and blur's 0.055.
- **Edited's KID is slightly below 0** (−0.0003). This is normal: KID is an unbiased estimate, so for a set that matches the real photos it scatters around 0, sometimes below.
- **No smoke-test files.** They were not downloaded (see "How").

## Next

- **Step 3a**, as the VAE check allowed ([step3-vae](../step3-vae/README.md)): fine-tune the InstructPix2Pix-style model, smoke test first.
- After that, 3b makes the 645 pictures. Then 3c runs two things on them: the rule's test (R11, as in step 2b) and step 2d's scores again, with the new pictures as a fifth picture.
- **How to read 3c's step 2d scores.** These notes were written after this run and are not part of any expectation:
  - compare the new pictures with `blur`, not only with `copy`;
  - read A1 at the damage and away from it separately;
  - for A2, prefer destroyed against intact, where the real photo is clearly above blur.

## Files

- [`summary.json`](summary.json): the settings, the library versions, step 2a's pictures (zip SHA-256), check 3's largest differences, the headline numbers and the checks.
- [`per_pair.csv`](per_pair.csv): one row per validation pair. It holds the event, the clean flag, the shift and border used, step 2a's PSNR and LPIPS computed again, and A4's fine-detail shares with their log2 ratios.
- [`region_scores.csv`](region_scores.csv): one row per pair, picture and region of the true mask, with its pixels and the sums of A1's L1 and LPIPS distances.
- [`buildings.csv`](buildings.csv): one row per true building of at least 20 pixels. It holds its pair, pixels and class, and A2's mean change from the lined-up after-photo for each picture and the real before-photo.
- [`set_scores.csv`](set_scores.csv): A3's KID (mean and spread) and FID for each picture: on all judged pairs, for Turkey and for the rest, plus the half-against-half reference.
- [`picture_scores.csv`](picture_scores.csv): every score with its 95% interval, on all judged pairs, for Turkey, for the rest and per event.
- No pictures were written. The blurred and edited pictures can be made again from the dataset with the notebook's code; pix2pix's are in step 2a's output.
