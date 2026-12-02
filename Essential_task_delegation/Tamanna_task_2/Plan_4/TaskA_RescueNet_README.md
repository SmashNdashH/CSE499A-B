# Task A results: R9 on RescueNet's drone photos

**Owner:** Tamanna. **Plan:** [TaskA_RescueNet_Plan.md](TaskA_RescueNet_Plan.md), approved by Abrar on 1 Dec 2026. **Run:** 1 Dec 2026 on Kaggle, CPU only (no GPU hours), [17.5 minutes][config] for all 450 test photos.

## Result

**R9 does not transfer to drone photos.** At 0.5 m per pixel with 8-view TTA, it fails both parts of the rule:

| On RescueNet's test split, 0.5 m, TTA | R9 | Bar (80% of clean validation) | Met? | R9 on clean validation, TTA |
|---|---|---|---|---|
| Building IoU | [0.3182][scores] | 0.47 | no | [0.5905][L4] |
| Destroyed IoU | [0.0994][scores] | 0.23 | no | [0.2874][E5] |
| mIoU | [0.3649][scores] | (none) | | [0.5402][E5] |
| Destroyed recall | [0.5773][scores] | (none) | | |

- Building IoU falls to 54% of its clean-validation value, and destroyed IoU to 35%.
- **Both scores fall inside the expectation written before the run** (building IoU 0.25 to 0.45, destroyed IoU 0.05 to 0.20; the notebook's first cell and the [plan, section 6](TaskA_RescueNet_Plan.md#6-the-notebooks-first-cell-for-abrar-to-check-before-anything-runs)).
- **It doesn't come from shrinking the masks.** The same predictions scored at the masks' full size give [0.3152 and 0.1000][scores].
- At 1.25 m per pixel, which decides nothing, it is worse: building IoU [0.1147][scores] and destroyed IoU [0.0518][scores].

## Source, version, licence and counts

- **Source:** RescueNet's official figshare item, [doi:10.6084/m9.figshare.22826459](https://doi.org/10.6084/m9.figshare.22826459), **version 1** (published 6 Dec 2023). The file is `segmentation-testset.zip`: 2,387,196,841 bytes, MD5 `6dbd095cf14d9ddfdf1312d5f1949aeb`. A0 checked both before anything was used ([A0's saved output](taska-a0-rescuenet-download.ipynb)).
- **Paper:** Rahnemoonfar, Chowdhury and Murphy, *Scientific Data* 10, 913 (2023), [doi:10.1038/s41597-023-02799-4](https://doi.org/10.1038/s41597-023-02799-4). The photos were taken by DJI Mavic Pro drones after Hurricane Michael (Florida, 2018).
- **Licence:** figshare says CC0; the GitHub README says CC BY-NC-ND 4.0. We follow the stricter terms: we cite the paper, use the data non-commercially, and share **numbers only**. No photo, mask or picture made from them is in git, in this README or on the website. The data stays in the private Kaggle dataset `tamannamou123/rescuenet-test`.
- **Counts:**
  - [450 photos and 450 masks][checks], paired by name;
  - photos holding each building grade ([config.json][config]):
    - no damage: 194;
    - minor damage: 182;
    - major damage: 115;
    - total destruction: 84.
- **True pixels at 0.5 m** ([scores.csv][scores]):
  - background: 8,436,614;
  - intact: 265,188;
  - damaged: 357,954;
  - destroyed: 129,085.
- **Class mapping** (fixed before the run; the same as DisasterM3's):
  - 2 → intact;
  - 3 and 4 → damaged;
  - 5 → destroyed;
  - everything else → background.

## The scale

- Each photo's ground sample distance comes from its own header (flight height and full-frame focal length): [1.98 to 2.50 cm per pixel, median 2.03][config].
- Flight heights ran from [59.6 to 75.1 m][config]. The camera pointed within 5° of straight down on [all 450 photos][config].
- Each photo was shrunk to 0.5 m per pixel (about 162 × 122 pixels for most photos, so one photo covers about 81 × 61 m) and to 1.25 m per pixel (about 65 × 49 pixels). Photos were shrunk with area averaging, masks with nearest-neighbour.

## The checks

[All 7 passed][checks] before anything was scored:
1. `photos_and_masks`: 450 photos and 450 masks, paired by name.
2. `flight_data`: a flight height and focal length in every header.
3. `upright`: every photo is stored upright.
4. `mask_size`: every mask is the same size as its photo.
5. `gsd_range`: every GSD is between 1 and 5 cm.
6. `checkpoint_loads`: R9 loads with every key matched.
7. `mask_values`: every mask has one channel and values 0 to 10.

Details:
- Kaggle unzipped the dataset, so A1 read the folders. The zip's size and MD5 were checked in A0.
- **R9's checkpoint:** `disasterm3-r11-r9-checkpoints/R9/final_model.pth`, [130,440,207 bytes, MD5 `06222115c3a7c1a819295b6b20031a69`][config]. E5 step 2's own `find_checkpoint` found it, so the fallback (change 7 in the first cell) wasn't used.
- **Smoke test first:** 8 photos, [all 7 checks passed, 0.3 minutes on CPU][smoke], before the full run.

## All scores

From [scores.csv][scores]. The rule uses the 0.5 m TTA row, which is in bold.

| Scored at | Mode | mIoU | Building IoU | Destroyed IoU | Destroyed recall | Destroyed precision | Intact IoU | Damaged IoU |
|---|---|---|---|---|---|---|---|---|
| 0.5 m | standard | 0.3595 | 0.2939 | 0.0854 | 0.5632 | 0.0915 | 0.3611 | 0.1197 |
| **0.5 m** | **TTA** | **0.3649** | **0.3182** | **0.0994** | **0.5773** | **0.1072** | **0.3748** | **0.0982** |
| 0.5 m, scored at full size | standard | 0.3568 | 0.2915 | 0.0863 | 0.5640 | 0.0925 | 0.3518 | 0.1197 |
| 0.5 m, scored at full size | TTA | 0.3618 | 0.3152 | 0.1000 | 0.5770 | 0.1079 | 0.3637 | 0.0987 |
| 1.25 m | standard | 0.2558 | 0.1087 | 0.0469 | 0.5312 | 0.0490 | 0.1576 | 0.0390 |
| 1.25 m | TTA | 0.2682 | 0.1147 | 0.0518 | 0.4608 | 0.0552 | 0.1708 | 0.0295 |

TTA adds a little at 0.5 m: building IoU rises from 0.2939 to 0.3182.

## Confusion matrix (0.5 m, TTA)

Pixels from [confusion_0.5m.csv][cm05]. The share of each true class is in brackets.

| True \ Predicted | Background | Intact | Damaged | Destroyed |
|---|---|---|---|---|
| Background | 7,746,431 (91.8%) | 88,136 (1.0%) | 20,244 (0.2%) | **581,803 (6.9%)** |
| Intact | 66,466 (25.1%) | 174,023 (65.6%) | 21,103 (8.0%) | 3,596 (1.4%) |
| Damaged | 172,543 (48.2%) | 110,948 (31.0%) | 39,240 (11.0%) | 35,223 (9.8%) |
| Destroyed | 54,196 (42.0%) | 0 (0.0%) | 372 (0.3%) | 74,517 (57.7%) |

The matrices at full size ([confusion_0.5m_at_full_size.csv][cmfull]) and at 1.25 m ([confusion_1.25m.csv][cm125]) are in the same folder.

## What the errors show (information; decides nothing)

- **R9 marks background as destroyed.** 581,803 background pixels are predicted destroyed: 4.5 times the 129,085 truly destroyed pixels.
  - They are 84% of every pixel predicted destroyed, and 84% of every background pixel predicted as any building ([confusion_0.5m.csv][cm05]).
  - So R9 finds 58% of destroyed pixels, but only 11% of the pixels it calls destroyed are right.
- **These false alarms sit in a few photos** (counted from the 0.5 m TTA rows of [per_photo.csv][perphoto]).
  - 190 of the 450 photos have some. The 45 photos with the most hold 60% of them.
  - 127 of the 366 photos with no destroyed building still get destroyed pixels.
- **Damaged is mostly missed:** 48% of damaged pixels are called background, 31% intact, and 11% damaged.
- **Intact is the class R9 reads best:** 66% of intact pixels are called intact, and 25% background.
- **Finding buildings at all**, any grade, from [confusion_0.5m.csv][cm05]: R9 finds 61% of building pixels, and 40% of the pixels it calls building are buildings.
- **Possible reasons (not tested):**
  - A photo shrunk to 0.5 m covers about 81 × 61 m: a few houses, many cut at the edges. R9 learned on 1,024-pixel satellite tiles of whole neighbourhoods.
  - RescueNet's background includes blocked roads and fallen trees, which may look like rubble from above.
  - R9 has already seen Hurricane Michael from satellite (xBD), so the drop comes from the camera and the scale, not from an unseen kind of damage.

## For the paper

"On RescueNet's 450 drone test photos of Hurricane Michael, shrunk to 0.5 m per pixel, R9's building IoU falls from 0.59 to 0.32 and its destroyed IoU from 0.29 to 0.10. Most of the errors are background marked as destroyed. A satellite-trained U-Net does not read drone photos without retraining."

## Next

- A1 failed and finished early. On 1 Dec Abrar said yes to **A2**: a short fine-tune of R9 on RescueNet's training split, scored once on the test split.
- The one-page plan is [TaskA2_FineTune_Plan.md](TaskA2_FineTune_Plan.md). It goes to Abrar first, and runs on my account before the GPU reset on Sat 5 Dec, 06:00.
- **A2 ran on 1–2 Dec and passes both bars:** building IoU [0.7382](results/TaskA2-RescueNet/scores.csv), destroyed IoU [0.5594](results/TaskA2-RescueNet/scores.csv). See [TaskA2_FineTune_README.md](TaskA2_FineTune_README.md).
- Nothing was tuned on the test split: the rule, the scale and the expectation were all fixed in the first cell before the run.

## Files

In [results/TaskA-RescueNet/](results/TaskA-RescueNet/), A1's output on Kaggle, unchanged:

| File | What it holds |
|---|---|
| [scores.csv][scores] | All six score rows |
| [confusion_0.5m.csv][cm05], [confusion_0.5m_at_full_size.csv][cmfull], [confusion_1.25m.csv][cm125] | 4 × 4 pixel counts (TTA) |
| [per_photo.csv][perphoto] | Each photo's GSD, flight height, camera pitch, size and 16 counts, at each scale and mode |
| [checks.json][checks] | The 7 checks |
| [config.json][config] | Data, checkpoint, device, time, GSD spread, the rule and its result |

Also: [results/smoke_test_printout.txt][smoke], the smoke test's printout.

**To reproduce:**
1. Run [taska-a0-rescuenet-download.ipynb](taska-a0-rescuenet-download.ipynb), then make its output a private dataset.
2. Run [taska-a1-r9-rescuenet.ipynb](taska-a1-r9-rescuenet.ipynb) with `SMOKE_TEST = False`. That one line in Cell 2 is the only difference from the committed notebook.

Both notebooks run on CPU.

[scores]: results/TaskA-RescueNet/scores.csv
[config]: results/TaskA-RescueNet/config.json
[checks]: results/TaskA-RescueNet/checks.json
[cm05]: results/TaskA-RescueNet/confusion_0.5m.csv
[cmfull]: results/TaskA-RescueNet/confusion_0.5m_at_full_size.csv
[cm125]: results/TaskA-RescueNet/confusion_1.25m.csv
[perphoto]: results/TaskA-RescueNet/per_photo.csv
[smoke]: results/smoke_test_printout.txt
[E5]: ../../Champion_Task/E5-results/E5/README.md
[L4]: ../../Champion_Task/L4-results/L4/README.md
