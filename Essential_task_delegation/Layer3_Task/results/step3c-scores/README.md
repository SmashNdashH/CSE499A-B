# Layer 3 · Step 3c, the pictures scored without R11: step 2d's scores for step 3a's pictures

**Result: step 3a's pictures (generated, not photos) are further from the real before-photos than the after-photos are, almost everywhere, and they change the damaged buildings no more than the intact ones.**
- **By L1** (the mean colour difference), away from the damage they are much worse than copying the after-photo: share recovered −0.45, where pix2pix's pictures got +0.16. At the damaged and destroyed buildings they are about as far as copying (−0.03; the interval holds 0).
- **By LPIPS**, which compares how pictures look, they are worse than copying everywhere: −0.19 at the damage, against pix2pix's −0.04.
- **They don't change the damaged buildings more than the intact ones** (A2): AUC 0.51, about `copy`'s 0.5. The real before-photo, `blur` and pix2pix all score 0.61 to 0.62.
- **As a set they look less like real photos than pix2pix's pictures do:** KID 0.037 against 0.026 (`copy` 0.003).
- **They are not short of fine detail** (A4): about three times the real photo's share. So they are washed out and smeared, not blurred (see "Surprising").

All seven checks passed, and step 2d's numbers for `copy`, `blur`, pix2pix and `edited` came back exactly ([`summary.json`](summary.json)). These scores describe the pictures. **They decide nothing**: the rule alone judges a generator, and step 3a's model failed it through R11 (0.3816, [step 3c](../step3c-ip2p/README.md)).

## What and why

On 30 Nov Abrar asked that every generator be judged by the same rule and bar, "with step 2d's scores beside it" ([plan](../../plan-picture-scores-and-step3.md), section 6). This run gives step 3a's pictures step 2d's four scores. It is step 2d's notebook with step 3a's 645 pictures added as a fifth picture, `ip2p`. [Step 2d](../step2d/README.md) explains the scores:
- **A1, closeness per region:** the share recovered, 1 − distance(picture) ÷ distance(`copy`), inside the true mask's background, intact, damaged and destroyed pixels. 0 means no better than copying the after-photo, 1 means the real before-photo, and below 0 means worse than copying.
- **A2, change at the right buildings:** within each pair, the chance that a damaged or destroyed building changed more from the after-photo than an intact one did (an AUC). `copy` is exactly 0.5.
- **A3, realism as a set:** KID (and FID) of 256 × 256 crops against crops of the real before-photos. 0 means no difference.
- **A4, fine detail:** log2 of the picture's share of fine detail over the real photo's. 0 means the same share.

Step 2d's README, written after its run, said how to read these scores for a new generator: compare it with `blur`, not only with `copy`; read A1 at the damage and away from it separately; and for A2, prefer destroyed against intact, where the real photo is clearly above `blur`.

## How

- **Notebook:** [`layer3-step3c-picture-scores.ipynb`](../../layer3-step3c-picture-scores.ipynb), the run notebook with its outputs, run with `NEW_GENERATORS = ["ip2p"]`.
  - It is step 2d's notebook ([`layer3-step2d-picture-scores.ipynb`](../../layer3-step2d-picture-scores.ipynb)), and nothing in the scores changed. Only these parts did: the first cell and the section notes; Cell 2, which finds step 3a's `generated_before_photos.zip`, checks it and unpacks it; Cell 6, which reads, lines up and scores each ip2p picture beside pix2pix's and records its whole-picture PSNR and LPIPS; and Cell 8, where check 2 also covers the ip2p pictures.
  - Each ip2p picture is lined up on the before-photo with its pair's shift, exactly as pix2pix's are.
  - With `NEW_GENERATORS = ["ip2p", "flux3"]` it would also score step 3b's pictures. Step 3b is on hold, so that was not run.
- **Tested on the PC first,** on 1 Dec, in smoke and full mode. All seven checks passed in both.
  - Neither generator's pictures are on the PC, so 645 blurred after-photos stood in for both pix2pix's and step 3a's.
  - Smoke mode used 8 pairs with the real LPIPS and Inception networks; full mode, all 645 pairs with fast stand-ins for them.
- **Kaggle:** Ridita's account, notebook `layer3-step3c-picture-scores`, GPU T4 (one is used), internet on. The inputs, from the notebook's own record:
  - the dataset `abrarmohammedtanzim/disasterm3-mirror` (version 17834943);
  - step 0's full-run output (`layer3-step0-pairs-and-checks`, 371043607);
  - step 2a's full-run output (`layer3-step2a-pix2pix-train`, 374689093). Its zip's SHA-256, `8a757623…`, is the one in step 2a's `summary.json`;
  - step 3a's generation output (`layer3-step3a-ip2p-generate`, 376917262). Its zip's SHA-256, `cb5959ae…`, is the one in that output's `summary.json`.
- **Smoke test** (`SMOKE_TEST = True`, on E5 step 2's first 8 validation pairs): its printout and files were not downloaded, so no smoke numbers are given here.
- **Full run** (`SMOKE_TEST = False`): 4 Dec, 03:10 to 03:49 UTC; 38.7 min by its summary, of which scoring the 645 pairs took 17.1 min.
- **Versions:** Python 3.13.16, torch 2.11.0+cu130, numpy 2.1.3, OpenCV 4.14.0, pandas 2.3.3, lpips 0.1.4, torch-fidelity 0.4.0. Seed 42; 10,000 resamples for the 95% intervals.

## Expected before the run

Copied from the notebook's first cell:

> **The expectation, fixed on 1 Dec before any run**
> - All seven checks pass, and step 2d's numbers for `copy`, `blur`, `pix2pix` and `edited` come out exactly as in step 2d (the same code and pictures).
> - For each new generator (`ip2p` and `flux3` alike; it describes them and decides nothing):
>   - **A1, L1:** like pix2pix, a larger share recovered away from the damage than at the damaged and destroyed buildings, because most of what a generator changes is the colour of the whole scene;
>   - **A1, LPIPS:** at the damaged and destroyed buildings between −0.05 and +0.10, at least pix2pix's −0.044: a diffusion model draws more photo-like texture;
>   - **A2:** within 0.05 of blur's AUC (0.6150 in step 2d), which is the real photo's too, so A2 will not separate them; destroyed against intact: no prediction;
>   - **A3, KID:** between `copy`'s (0.0030) and pix2pix's (0.0258): more photo-like than pix2pix, less than the after-photos;
>   - **A4:** within ±0.5 of the real photo's fine detail.
> - Turkey, other events: no prediction.

## Result, against the expectation

All numbers are on the 605 clean pairs, with 95% intervals in brackets.

| Expected | Found | From |
|---|---|---|
| All seven checks pass; step 2d's numbers for `copy`, `blur`, pix2pix and `edited` come out exactly as in step 2d | **Yes:** all seven passed, and every row of step 2d's five files came back the same, number for number | [`summary.json`](summary.json); "Checks" below |
| ip2p, A1, L1: like pix2pix, a larger share recovered away from the damage than at the damaged and destroyed buildings | **No, the reverse, and both below 0:** away from the damage **−0.4526** (−0.5282 to −0.3849), at the damage **−0.0332** (−0.0983 to +0.0235) | [`picture_scores.csv`](picture_scores.csv) |
| ip2p, A1, LPIPS: at the damage between −0.05 and +0.10, at least pix2pix's −0.044 | **No:** **−0.1879** (−0.2339 to −0.1472), below the range and below pix2pix | [`picture_scores.csv`](picture_scores.csv) |
| ip2p, A2: within 0.05 of blur's AUC (0.6150) | **No:** **0.5076** (0.4583 to 0.5565), about `copy`'s 0.5 | [`picture_scores.csv`](picture_scores.csv) |
| ip2p, A2, destroyed vs intact: no prediction | 0.4609 (0.3644 to 0.6001) | [`picture_scores.csv`](picture_scores.csv) |
| ip2p, A3, KID: between `copy`'s (0.0030) and pix2pix's (0.0258) | **No:** **0.0373**, less photo-like than pix2pix's pictures | [`set_scores.csv`](set_scores.csv) |
| ip2p, A4: within ±0.5 of the real photo's fine detail | **No:** **+1.5934** (+1.5192 to +1.6678): about three times the real photo's share | [`picture_scores.csv`](picture_scores.csv) |
| `flux3` (step 3b): the same guesses | Not run: step 3b is on hold (Abrar, 1 Dec) | |
| Turkey, other events: no prediction | See the tables below | [`picture_scores.csv`](picture_scores.csv), [`set_scores.csv`](set_scores.csv) |
| The run: about 50 minutes (the first cell's how-to) | 38.7 min | [`summary.json`](summary.json) |

So **every guess for ip2p missed, all on the same side.** The expectation assumed a diffusion model would draw photo-like pictures, closer to the before-photo than pix2pix's. It drew washed-out ones, further from it than the after-photo.

**A1, share recovered** (0 = `copy`, 1 = the real before-photo; [`picture_scores.csv`](picture_scores.csv)). `edited` is exactly 1 outside the damage and 0 inside it by L1, as in step 2d.

| Region (pixels) | blur, L1 | pix2pix, L1 | **ip2p, L1** | blur, LPIPS | pix2pix, LPIPS | **ip2p, LPIPS** |
|---|---|---|---|---|---|---|
| Background (574.9 M) | 0.0293 | 0.1687 | **−0.5201** (−0.6001 to −0.4473) | −0.4478 | −0.0121 | **−0.2048** |
| Intact (40.8 M) | 0.0399 | 0.1104 | **+0.0169** (−0.0382 to +0.0648) | −0.4846 | −0.0296 | **−0.1750** |
| Damaged (6.3 M) | 0.0524 | 0.0347 | **−0.0930** (−0.1623 to −0.0253) | −0.5266 | −0.0623 | **−0.2210** |
| Destroyed (1.6 M) | 0.0500 | 0.1376 | **+0.1293** (+0.0660 to +0.1805) | −0.3566 | +0.0127 | **−0.0824** |
| Damaged + destroyed (7.9 M) | 0.0517 | 0.0624 | **−0.0332** (−0.0983 to +0.0235) | −0.4860 | −0.0444 | **−0.1879** |
| Background + intact (615.7 M) | 0.0306 | 0.1614 | **−0.4526** (−0.5282 to −0.3849) | −0.4504 | −0.0133 | **−0.2027** |

- By L1, ip2p is worse than `blur` everywhere except on the destroyed buildings.
- By LPIPS, it is worse than copying everywhere, but less bad than `blur`, which looks very unlike a photo to LPIPS.

**A2, change at the right buildings** (AUC within pairs; [`picture_scores.csv`](picture_scores.csv)):

| Buildings compared | Real before-photo | `copy` | blur | pix2pix | **ip2p** |
|---|---|---|---|---|---|
| Damaged or destroyed vs intact (240 pairs, 181,550 comparisons) | 0.6159 (0.5560 to 0.6792) | 0.5 | 0.6150 (0.5590 to 0.6703) | 0.6082 (0.5522 to 0.6661) | **0.5076** (0.4583 to 0.5565) |
| Destroyed vs intact (137 pairs, 52,130 comparisons) | 0.7929 (0.6778 to 0.8736) | 0.5 | 0.6972 (0.5485 to 0.8025) | 0.7119 (0.5750 to 0.8119) | **0.4609** (0.3644 to 0.6001) |

`edited` is 0.0004 and 0.0002, as in step 2d. On destroyed against intact, the comparison step 2d advised, ip2p is below both `blur` and pix2pix, and its interval holds 0.5.

**A3, realism as a set** (KID: 0 = no difference from the real before-photos; [`set_scores.csv`](set_scores.csv)):

| Picture | KID, all 605 (spread) | FID, all 605 | KID, Turkey (64) | KID, the rest (541) |
|---|---|---|---|---|
| `copy` | 0.0030 (0.0004) | 32.5 | 0.0308 | 0.0030 |
| blur | 0.0476 (0.0018) | 78.3 | 0.0551 | 0.0520 |
| pix2pix | 0.0258 (0.0011) | 62.6 | 0.1140 | 0.0244 |
| edited | −0.0003 (0.0001) | 1.8 | −0.0028 | −0.0003 |
| **ip2p** | **0.0373** (0.0014) | **86.7** | **0.1147** | **0.0381** |
| Real before-photos, one half of the pairs against the other | 0.0008 (0.0002) | | | |

**A4, fine detail** (log2 of the ratio to the real before-photo: 0 = the same, +1 = twice the share; [`picture_scores.csv`](picture_scores.csv)):

| Picture | All 605 | Turkey (64) | The rest (541) |
|---|---|---|---|
| `copy` | +0.0655 (−0.0618 to +0.1906) | −1.7922 | +0.2853 |
| blur | −6.9674 | −8.8135 | −6.7490 |
| pix2pix | +0.0342 (−0.0273 to +0.0956) | −0.0589 | +0.0452 |
| edited | +0.0389 | +0.0342 | +0.0395 |
| **ip2p** | **+1.5934** (+1.5192 to +1.6678) | **+1.0760** | **+1.6547** |

**ip2p in Turkey and the rest** (Cell 8's printout; [`picture_scores.csv`](picture_scores.csv)):
- A1, L1, at the damage: Turkey +0.0916 (+0.0275 to +0.1515), the rest −0.0942 (−0.1670 to −0.0230). Away from it: Turkey +0.0631, the rest −0.6279.
- A1, LPIPS, at the damage: Turkey −0.1181, the rest −0.2086.
- A2: Turkey 0.4791 (0.4292 to 0.5184), the rest 0.5098 (0.4571 to 0.5619). Destroyed vs intact: Turkey 0.4682, the rest 0.4600.
- Of the 12 events below, only Turkey has both L1 shares above 0. There `copy` itself is far from the before-photo (PSNR 10.16 dB, against 19.20 elsewhere; [step 3a's generation](../step3a-generate/similarity.csv)), so there is more to gain.

**Each event.** These are the 12 events with at least 20 clean pairs ([`picture_scores.csv`](picture_scores.csv), the `event: …` groups). pix2pix's counts are in brackets.
- ip2p's L1 share at the damaged and destroyed buildings is below 0, worse than copying, in **5 of 12** (pix2pix 7): Florence, Harvey, Midwest flooding, Pinery and Portugal.
- It is above `blur`'s there in 4 (pix2pix 4): Nepal, Santa Rosa, SoCal and Turkey.
- Its L1 share **away from** the damage is below 0 in **10 of 12** (pix2pix 1). The exceptions are Pinery and Turkey.
- Its LPIPS share at the damage is below 0 in **all 12** (pix2pix 11).
- Its A4 is above +1 in all 12: from +1.08 (Turkey) to +2.13 (Harvey).

## Checks

| Check | Result | Found |
|---|---|---|
| 1. Step 0's `pairs.csv`: its full run, the same split, 605 clean | Passed | 6,443 pairs, 5,798 / 645, 605 clean, same events |
| 2. Every generator's pictures (step 2a's and the new ones'): its full run's zip, 645 PNGs, one for each validation pair, 1024 × 1024 | Passed | pix2pix 645 PNGs, zip SHA-256 as in its `summary.json`; ip2p 645 PNGs, zip SHA-256 as recorded |
| 3. Step 2a's whole-picture PSNR and LPIPS again, for `copy` and pix2pix, within 0.0001 | Passed | Largest difference over 645 pairs: PSNR 3.6e-15, LPIPS 6.0e-8 |
| 4. Edited's L1: exactly 0 outside the damaged and destroyed pixels, exactly `copy`'s inside them | Passed | Outside: all 0; inside: the same as `copy` |
| 5. `copy` differs from the lined-up after-photo by exactly 0 at every building; its AUC is exactly 0.5 | Passed | 24,974 buildings; AUC 0.5 |
| 6. Every picture of every scored pair scored | Passed | 645 pairs, 12,900 region rows, 24,974 buildings, 2,580 crops per picture |
| 7. Every number finite: distances, KIDs, FIDs where given, fine-detail shares (0 to 1), Inception features | Passed | Yes |

Checked on the PC after the run:
- **The run notebook:** its code is the tested build's, except Cell 2's `SMOKE_TEST` line.
- **Step 2d's numbers came back exactly.** Every row of step 2d's five files (`per_pair.csv`, `region_scores.csv`, `buildings.csv`, `set_scores.csv` and `picture_scores.csv`) is in this run's, with every value the same. The added rows and columns are ip2p's only: 2,580 region rows, 3 KID rows and 396 score rows.
- **ip2p's whole-picture PSNR and LPIPS** here equal step 3a's own ([its generation](../step3a-generate/similarity_per_pair.csv)) exactly, on all 645 pairs.
- **A1's shares** came out the same when added up again from [`region_scores.csv`](region_scores.csv) by a separate script, for every picture and region (largest difference 2.4e-15).
- **A2's twelve AUCs** came out the same when worked out again from [`buildings.csv`](buildings.csv) by a separate script, with their pairs and comparisons (240 and 181,550; 137 and 52,130).

## Problems and anything surprising

- **Why A1 at the damage looks less bad than away from it.** It is not because ip2p brings damaged buildings back.
  - ip2p's pictures are about equally far from the real before-photo everywhere: mean L1 37.6 away from the damage and 40.1 at it.
  - The after-photo is close to the before-photo away from the damage (25.9), but already far at it (38.8).
  - So ip2p loses much more against `copy` where `copy` was good.
- **On destroyed buildings alone, its L1 share is +0.13,** like pix2pix's +0.14. But by LPIPS it is worse than copying there (−0.08), and by A2 it does not change destroyed buildings more than intact ones (0.46, interval 0.36 to 0.60).
- **A4 measures a share, so "three times the fine detail" needs care.** A4 is the part of a picture's contrast (in gray) that sits at the finest scale, from 0.25 cycles per pixel up.
  - A washed-out picture has little contrast at large scales, so its share of fine detail rises even with no more fine texture.
  - From the shares alone, the two can't be told apart. What A4 does show: these pictures are not blurred in the usual sense. A blur pushes A4 far below 0, as `blur`'s −6.97 shows.
  - So the softness in step 3a's sample sheets is lost shapes, not lost fine detail. Step 3a's READMEs and the write-up said "blurred" before this run. They now say "washed out and smeared".
- **FID and KID disagree about ip2p against `blur`.** By FID, ip2p is further from real photos than `blur` (86.7 against 78.3); by KID it is closer (0.037 against 0.048). Both put it well behind pix2pix and `copy`.
- **In Turkey, ip2p's pictures are as far from photos as pix2pix's** (KID 0.1147 against 0.1140), against `copy`'s 0.0308.
- **No smoke-test files.** They were not downloaded (see "How").

## Next

- The write-up ([Layer3_Task/README.md](../../README.md)) adds these scores to its step 2d section.
- Step 3b stays on hold (Abrar, 1 Dec): it was to run only if step 3a passed the rule.

## Files

- [`summary.json`](summary.json): the settings, the library versions, both generators' zips (SHA-256), check 3's largest differences, the headline numbers and the checks.
- [`per_pair.csv`](per_pair.csv): one row per validation pair. It holds the event, the clean flag, the shift and border used, step 2a's PSNR and LPIPS computed again, ip2p's PSNR and LPIPS, and A4's fine-detail shares with their log2 ratios.
- [`region_scores.csv`](region_scores.csv): one row per pair, picture and region of the true mask, with its pixels and the sums of A1's L1 and LPIPS distances.
- [`buildings.csv`](buildings.csv): one row per true building of at least 20 pixels. It holds its pair, pixels and class, and A2's mean change from the lined-up after-photo for each picture and the real before-photo.
- [`set_scores.csv`](set_scores.csv): A3's KID (mean and spread) and FID for each picture: on all judged pairs, for Turkey and for the rest, plus the half-against-half reference.
- [`picture_scores.csv`](picture_scores.csv): every score with its 95% interval, on all judged pairs, for Turkey, for the rest and per event.
- No pictures were written. Step 3a's are in the output of `layer3-step3a-ip2p-generate`, and pix2pix's in step 2a's.
