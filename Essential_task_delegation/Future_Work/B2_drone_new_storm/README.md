# B2. The drone map on a new storm: FloodNet (Hurricane Harvey), zero-shot

**Question.** B1's drone models were fine-tuned on RescueNet, drone photos of Hurricane Michael (Florida, 2018). Do they still find buildings on drone photos of a different storm? The paper's Limits section says this is untested.

**Data.** [FloodNet](https://github.com/BinaLab/FloodNet-Supervised_v1.0) (Rahnemoonfar et al., IEEE Access 9:89644-89654, 2021, doi 10.1109/ACCESS.2021.3090981): drone photos taken after Hurricane Harvey (Houston, 2017) with a DJI Mavic Pro, the same drone as RescueNet. Licence: Community Data License Agreement, permissive 1.0 (checked 11 Dec). 2,343 photos split about 60/20/20; only the **test split** is scored. The 13 GB zip is downloaded inside the Kaggle notebook from the dataset's own Dropbox link and deleted after reading. Nothing from it leaves Kaggle except numbers.

**What each part is.**
- **Input:** each test photo and its label mask (FloodNet's ten classes: background, building flooded, building non-flooded, road flooded, road non-flooded, water, tree, vehicle, pool, grass).
- **Scale:** each photo's ground sample distance from its own header (DJI flight height and full-frame focal length), then resized to 0.5 m per pixel (the rule) and 1.25 m (information). This is A1's method, unchanged.
- **Models, no training:** B1's three fine-tuned U-Nets (seeds 42, 7 and 123, epoch 40, checked by MD5 against their `choice.json`) and R9 (satellite only; a reference that decides nothing).
- **Output:** per-photo 4 x 4 pixel counts, the scores per model, scale and mode, each model's confusion at 0.5 m with TTA, the config and the checks. Numbers only.

**Labels, fixed before the run.** FloodNet grades flooding, not structural damage, and has no "destroyed" class.
- **Building** = building flooded + building non-flooded. Our intact, damaged and destroyed are merged too. **Building IoU decides.**
- A stand-in that decides nothing: non-flooded building as our "intact" row, flooded building as our "damaged" row. The confusion then shows how often each model calls a flooded building damaged.

**Rule, fixed before the run.** At 0.5 m with 8-view TTA, **building IoU >= 0.47** (A1's building bar), for each B1 seed and for the three-seed mean.

**Expectation, fixed before the run.** Building IoU 0.35 to 0.55 for the B1 seeds (a new storm and city, the same drone and scale); R9 below them (A1 on RescueNet: 0.318).

**Caveat to state with the result.** Harvey is one of xBD's events, so R9's satellite training saw this storm from space. For R9, FloodNet is a new camera, not a new storm. For B1's drone models it is a new storm.

**Files.**
- [`build_b2_notebook.py`](build_b2_notebook.py) builds [`b2-floodnet-harvey-zero-shot.ipynb`](b2-floodnet-harvey-zero-shot.ipynb). A1's setup and U-Net cells are copied verbatim from [`Tamanna_task_2/Plan_4/taska-a1-r9-rescuenet.ipynb`](../../Tamanna_task_2/Plan_4/taska-a1-r9-rescuenet.ipynb). `--full` turns the smoke test off.
- [`kernel-metadata.json`](kernel-metadata.json): `tamannamou123/b2-floodnet-harvey-zero-shot`, CPU, internet on, with B1's three training notebooks and the R9 checkpoints dataset attached.

**Smoke test (11 Dec, acc4 CPU, 8 photos, all 14 checks passed; [`b2_smoke_out/`](b2_smoke_out/)).**
- The download is complete: 13,057,835,433 bytes, MD5 `65031248e81695b8aa13fcaf872587db`, 3.9 min. The test split has 448 photos and 448 masks, paired by name.
- Every header has the flight height (about 60 m) and the focal length. The ground sample distance is 1.99 to 2.03 cm per pixel, so at 0.5 m a photo is about 160 x 120 px.
- All four models load with every weight matched.
- **A fault, fixed before the full run:** the 8 masks held the values 2 and 4 to 9 only, and the smoke test's rule ("no 0, so numbered 1 to 10") read them as 1-10. They fit 0-9 better: value 9 (grass if numbered from 0) appears in suburban photos where 10 never does. FloodNet's pages list the classes as "1) Background ... 10) Grass" but never give the pixel values (checked 11 Dec on both GitHub pages and the Hugging Face copy).
- **The full run's rule, fixed after the smoke test and before any full score:** over all 448 masks, 0 without 10 means 0-9, 10 without 0 means 1-10, and anything else stops the run. As a cross-check, `value_building_share.csv` gives, per mask value, the share of its pixels each model calls building; the two building values should stand out.
- The smoke test's scores decide nothing (8 photos, and the numbering in doubt).

**First full run (11 Dec, stopped by a check, no score computed; [`b2_full_out/`](b2_full_out/)).** 65 of the 448 test photos have no flight height or focal length in their headers, so their scale can't be measured; the check required all 448.

**The fix, fixed before any full score.**
- The rule is scored on the photos whose own header gives their scale (383 expected).
- The other 65 get the measured photos' median scale (the 383 range only 1.99 to 2.03 cm per pixel; every flight was at about 60 m). They appear only in the `all_photos` rows of `scores.csv`, as information.
- At least 80% of the photos must have their own scale, or the run stops.

**Result (11 Dec, acc4 CPU, 41.7 min scoring; all 14 checks passed; [`b2_full_out/B2-FloodNet-Harvey/`](b2_full_out/B2-FloodNet-Harvey/)).**
- **Inputs, as checked:**
  - the masks are numbered **0 to 9** (0 appears, 10 never does), so building flooded = 1, building non-flooded = 2;
  - 383 of 448 photos carry their own scale: 1.96 to 3.99 cm per pixel, median 2.00 (some flights were higher);
  - the 65 without flight height miss only the height; their focal length is there.
- **The cross-check ([`value_building_share.csv`](b2_full_out/B2-FloodNet-Harvey/value_building_share.csv)) confirms the numbering:**
  - every model calls 63% to 84% of values 1 and 2 "building";
  - roads, water, trees and grass stay under 9%;
  - only pools (44% to 51%) and vehicles (25% to 28%) are often mistaken for buildings.
- **The rule (383 photos with their own scale, 0.5 m, 8-view TTA): B1 does NOT transfer to a new storm on every seed.**

  | Model | Building IoU | Bar 0.47 | Dry buildings called damaged | Flooded buildings called damaged |
  |---|---|---|---|---|
  | B1 seed 42 | 0.2856 | fails | 39% | 18% |
  | B1 seed 7 | 0.6085 | passes | 56% | 67% |
  | B1 seed 123 | 0.5568 | passes | 52% | 54% |
  | B1, three-seed mean | 0.4836 | passes | | |
  | R9 (satellite only; reference) | 0.5274 | decides nothing | 8% | 30% |

  - **All 448 photos (information):** B1 0.3665, 0.6202 and 0.5878; R9 0.5036.
  - **At 1.25 m (information):** every model falls to 0.21 to 0.40, as A1 found on RescueNet.
- **Against the expectation:**
  - B1's seeds were predicted at 0.35 to 0.55. Seed 42 fell below (0.286), seed 7 above (0.609), seed 123 just above (0.557); the mean (0.484) fell inside.
  - R9 was predicted below B1. It beat the mean and seed 42, but not seeds 7 and 123.
- **What it shows:**
  - **Building finding carries over to a new storm on two seeds of three.** The seeds disagree by 0.32, so one fine-tuning seed is not enough to claim transfer.
  - **Seed 42 fails by false alarms on wet ground:** 405,712 background pixels called "damaged", against 48,278 for seed 7. It calls 8.6% of water and 3.9% of grass "building"; the other seeds call under 1%.
  - **B1's "damaged" isn't about flooding:** it calls 39% to 56% of the dry buildings damaged, against R9's 8%. The drone models learned Hurricane Michael's look of damage (RescueNet) and over-call it on Houston's mostly undamaged houses. FloodNet has no structural-damage labels, so this can't be scored as an error, only reported.
  - **The flooded buildings sit mostly in the 65 photos without flight height:** 4,740 flooded-building pixels in the rule's 383 photos, against 164,090 in all 448. The flooded-as-damaged stand-in is therefore thin in the rule's set.
- **For the paper (Limits):** "On drone photos of a new storm (FloodNet, Hurricane Harvey), the fine-tuned drone models found buildings on two of three seeds (building IoU 0.61 and 0.56; the third 0.29, by false alarms on wet ground), and called about half of the undamaged buildings damaged."
