# Task A plan: R9 on RescueNet's drone photos

**Owner:** Tamanna. **From:** [Plan_4_Brief.md](Plan_4_Brief.md), section 2. **Status:** **approved by Abrar on 1 Dec 2026**, with one change: the MD5 is read in 16 MB chunks. **Run on 1 Dec: R9 does not transfer** (building IoU 0.3182, destroyed IoU 0.0994); see [TaskA_RescueNet_README.md](TaskA_RescueNet_README.md). Notebooks: [taska-a0-rescuenet-download.ipynb](taska-a0-rescuenet-download.ipynb) (A0) and [taska-a1-r9-rescuenet.ipynb](taska-a1-r9-rescuenet.ipynb) (A1, first cell = section 6). The facts below come from the official pages and from reading the zips' file lists and three validation photos' headers.

## In short

| What Abrar asked for | Answer |
|---|---|
| Source | RescueNet's official figshare collection (Scientific Data 10:913, 2023): the **test split**, `segmentation-testset.zip`, [doi:10.6084/m9.figshare.22826459](https://doi.org/10.6084/m9.figshare.22826459), 2,387,196,841 bytes, MD5 `6dbd095cf14d9ddfdf1312d5f1949aeb` |
| Licence | **The two official pages disagree.** figshare: **CC0** for all three segmentation sets. GitHub README: **CC BY-NC-ND 4.0**. We follow the stricter one (section 2). |
| Counts | 4,494 photos: train 3,595, validation 449, **test 450**. The test zip holds 450 photos (`test-org-img/*.jpg`) and their 450 masks (`test-label-img/*_lab.png`). |
| Scale | Read from each photo's own header: about **2.0 cm per pixel** (61 m flying height, camera pointing straight down). Each photo is shrunk to **0.5 m per pixel**, about **162 × 122 pixels**. 1.25 m per pixel (about 65 × 49) is reported beside it and decides nothing. |
| First cell | Section 6, ready to paste into the notebook. |
| Kaggle | My account, beside Abrar's `l2-step6-small-vlm-benchmark` run, which I don't stop or touch. A0 and A1 both run on CPU, so Task A uses **none** of the account's GPU hours. They stay for Abrar's run and, if needed, A2 after the Saturday reset. |

## 1. Source and counts

- **Paper:** Rahnemoonfar, Chowdhury and Murphy, "RescueNet: a high resolution UAV semantic segmentation dataset for natural disaster damage assessment", *Scientific Data* 10, 913 (2023), [doi:10.1038/s41597-023-02799-4](https://doi.org/10.1038/s41597-023-02799-4).
- **Photos:** taken by DJI Mavic Pro drones after Hurricane Michael (Florida, October 2018). Every photo is 4000 × 3000 pixels, JPEG.
- **Split** (paper): train 3,595, validation 449, test 450 (4,494 in all).
- **Files on figshare**, one zip per split:

  | Split | File | Bytes | Contents (read from the zip's file list) |
  |---|---|---|---|
  | Test | `segmentation-testset.zip` | 2,387,196,841 | `test-org-img/`: 450 `.jpg`; `test-label-img/`: 450 `.png` |
  | Validation | `segmentation-validationset.zip` | 2,373,908,074 | `val-org-img/`: 449 `.jpg`; `val-label-img/`: 449 `.png` |
  | Train | `segmentation-trainset.zip` | 18,699,171,789 | not needed for A1 |

- **Mask values** (paper): 0 background, 1 water, 2 building no damage, 3 building minor damage, 4 building major damage, 5 building total destruction, 6 vehicle, 7 road clear, 8 road blocked, 9 tree, 10 pool.

## 2. Licence

- **figshare** (the paper's data record): each segmentation set is listed as **CC0 1.0** (public domain).
- **GitHub README** ([BinaLab/RescueNet...](https://github.com/BinaLab/RescueNet-A-High-Resolution-Post-Disaster-UAV-Dataset-for-Semantic-Segmentation)): "released under the Creative Common License **CC BY-NC-ND**".
- **What we do:** follow the stricter terms, which costs us nothing. A university project is non-commercial use. We cite the paper. We share **no** RescueNet photo, mask, or picture drawn from them (such as R9's map on a photo): numbers only, in the README, the paper and the slides. The brief's rule 2 says the same.

## 3. The scale

**Every photo carries its own flight data.** Three validation photos (10781, 10793, 10803; headers read, not opened as images) show:

| Field | Value |
|---|---|
| Camera | DJI FC220 (the Mavic Pro's) |
| Height above the take-off point (`drone-dji:RelativeAltitude`) | 61.0, 61.0, 61.1 m (200 ft) |
| Camera pitch (`drone-dji:GimbalPitchDegree`) | −89.9, −90.0, −89.9°: straight down |
| Focal length | 4.7 mm; 26 mm full-frame equivalent |
| Size | 4000 × 3000 |

**Ground sample distance per photo**, from its own header:

GSD (m per pixel) = height × 43.27 mm / (focal length, full-frame equivalent × image diagonal in pixels)

Here 43.27 mm is a full frame's diagonal. For these photos that is 61 × 43.27 / (26 × 5000) = **0.0203 m, about 2.0 cm per pixel**. The camera's real focal length and sensor width (4.7 mm, 6.17 mm) give the same 2.0 cm.

**Shrinking, fixed before the run:**
- Each photo is resized to **0.5 m per pixel** with its own GSD: 4000 × 3000 becomes about **162 × 122**. That is 25 times smaller, so each photo covers about 81 × 61 m of ground.
- Photos are shrunk with area averaging (`cv2.INTER_AREA`). Masks are shrunk with nearest-neighbour (`cv2.INTER_NEAREST`), as the brief says, so no label is invented.
- No tiling is needed: every photo is far below 1,024 pixels.
- **Second scale, 1.25 m per pixel** (about 65 × 49), reported beside it. It decides nothing.

**What the scale means:**
- R9 learned from tiles of 1,024 pixels covering up to 2.9 km. Here a whole photo is 81 × 61 m, a few houses, many cut at the edge. That is part of what this test measures.
- **R9 has already seen Hurricane Michael:** xBD's satellite tiles of it are in R9's training set (validation has 42 of them). So this test changes the camera and the scale, not the disaster. A failure can't be blamed on an unseen kind of damage.

## 4. Steps

**A0: the data, a private Kaggle dataset (no scoring, no GPU)**
- A small CPU notebook on my account, `taska-a0-rescuenet-download`, downloads `segmentation-testset.zip` from figshare into its output and checks the MD5:
  ```python
  !wget -q https://ndownloader.figshare.com/files/40583084 -O /kaggle/working/segmentation-testset.zip
  import hashlib
  h = hashlib.md5()
  with open("/kaggle/working/segmentation-testset.zip", "rb") as f:
      for b in iter(lambda: f.read(1 << 24), b""):   # 16 MB at a time (Abrar's change of 1 Dec)
          h.update(b)
  assert h.hexdigest() == "6dbd095cf14d9ddfdf1312d5f1949aeb", h.hexdigest()
  ```
- Its output becomes a **private** dataset, `tamannamou123/rescuenet-test`, holding the zip unchanged. Nothing passes through my PC.
- Fallback: download the zip on my PC and upload it on Kaggle's website as the same private dataset.
- A1 reads the photos straight from the zip, or from its folders if Kaggle unzipped it.
- Checks in A1, which stop the run if they fail:
  - 450 photos and 450 masks, paired by name (`10794.jpg` with `10794_lab.png`);
  - each mask the same size as its photo, with values 0 to 10;
  - each photo has a flying height and a full-frame focal length in its header;
  - every GSD between 1 and 5 cm.
- Reported, deciding nothing: the GSD spread (smallest, median, largest), the share of photos whose camera points within 5° of straight down, and how many photos hold each building class.

**A1: the score (Kaggle, my account, CPU)**
- **On CPU, not GPU.** Shrunk to 0.5 m, a photo is about 162 × 122 pixels, so R9's 8 views of all 450 photos are a small job. E5's code already falls back to the CPU (`DEVICE = "cuda" if available else "cpu"`), so no line changes. The smoke test (8 photos) shows whether CPU is fast enough. If it isn't, I ask Abrar before switching to a GPU.
- R9's checkpoint from Abrar's private Kaggle dataset `abrarmohammedtanzim/disasterm3-r11-r9-checkpoints`, which he shares once he has OK'd this plan. It's found as in E5 step 2.
- E5 step 2's prediction code, word for word: ImageNet normalisation, padding to a multiple of 32 by reflection, the 8 views, one confusion matrix over the whole test set. Every change is listed in the first cell.
- The rule is applied at 0.5 m with 8-view test-time augmentation (TTA), as the brief says.

**If R9 fails:** A2 (a fine-tune on RescueNet's training split) becomes future work in the paper. The brief says so unless A1 finishes early. The one-page A2 plan waits for Abrar's go.

## 5. What I send Abrar after the run

The README (source, licence, counts, the GSD spread, the rule's result, the scores and the confusion matrices), and three lines.

## 6. The notebook's first cell (for Abrar to check before anything runs)

```markdown
# Task A, step A1 · R9 on RescueNet's drone photos (test split)

Plan 4, Task A ([Plan_4_Brief.md](Plan_4_Brief.md) §2; plan: [TaskA_RescueNet_Plan.md](TaskA_RescueNet_Plan.md)).
Owner: Tamanna. Kaggle (my account), CPU: no GPU hours.

**Why**
- Our system reads satellite photos (0.3–2.8 m per pixel). Rescue teams often fly drones, whose photos also look
  straight down but are far sharper: about 2 cm per pixel here, 15 to 140 times sharper.
- Can R9, our after-photo-only U-Net, read a drone photo once it is shrunk to a satellite photo's scale?
- R9 has seen Hurricane Michael from satellite (xBD), so this changes the camera and the scale, not the disaster.

**Data**
- RescueNet (Rahnemoonfar, Chowdhury and Murphy, Scientific Data 10:913, 2023).
- **Test split only:** `segmentation-testset.zip` from figshare (doi:10.6084/m9.figshare.22826459), 2,387,196,841
  bytes, MD5 6dbd095cf14d9ddfdf1312d5f1949aeb. It holds 450 photos (4000 × 3000 JPEG) and 450 masks.
- Licence: figshare says CC0; the GitHub README says CC BY-NC-ND 4.0. We follow the stricter terms: cited,
  non-commercial, and no photo, mask or picture drawn from them is shared. This notebook saves numbers only.
- Read from my private Kaggle dataset `tamannamou123/rescuenet-test`: the figshare zip, unchanged, checked by MD5 in A0.

**Classes, fixed before the run** (the same as DisasterM3's mapping, D5):

| RescueNet mask value | Ours |
|---|---|
| 2 building, no damage | 1 intact |
| 3 building, minor damage | 2 damaged |
| 4 building, major damage | 2 damaged |
| 5 building, total destruction | 3 destroyed |
| 0, 1, 6–10 (background, water, vehicles, roads, trees, pools) | 0 background |

**Scale, fixed before the run**
- Each photo's ground sample distance comes from its own header:
  GSD = RelativeAltitude × 43.27 mm / (FocalLengthIn35mmFilm × diagonal in pixels).
- The three validation photos checked give 61 m, 26 mm, 4000 × 3000, so 0.0203 m per pixel.
- Each photo is resized to **0.5 m per pixel** (about 162 × 122) with cv2.INTER_AREA; its mask with
  cv2.INTER_NEAREST. No tiling (every photo is below 1,024 px).
- 1.25 m per pixel (about 65 × 49) is reported beside it and decides nothing.

**Model and evaluation**
- R9: U-Net, ResNet-50 encoder, 3 input channels (after-photo only), 4 classes. Its checkpoint comes from
  `abrarmohammedtanzim/disasterm3-r11-r9-checkpoints`, found by E5 step 2's `find_checkpoint`.
- The code is copied word for word from E5 step 2 (e5-step2-per-image-counts.ipynb, Cell 5): `load_unet`,
  `unet_input`, `_forward_once` (reflect-pad to a multiple of 32), the 8 TTA views, `predict_std_and_tta`,
  `confusion`, `metrics`.
- One 4 × 4 confusion matrix over all 450 photos. The rule uses the TTA prediction; the standard one (identity
  view) is reported beside it.

**Changes from E5 step 2's code (all of them)**
1. Data: RescueNet's test split in place of DisasterM3's validation split. E5's Cells 3–4 (manifest, masks,
   split) are replaced by a loader for the zip.
2. The class mapping above, applied to each mask.
3. The resizing above, per photo, from its own GSD.
4. R9 only, with 3 channels. `read_triplet` is replaced by reading the after-photo (BGR to RGB, as in E5) and the
   mask. There is no before-photo.
5. Output folder `/kaggle/working/TaskA-RescueNet/`, and no "expected D4 CSV" check: R9 was never scored on
   RescueNet.
6. Information only: the same predictions scored at the masks' original size (prediction enlarged with
   nearest-neighbour), so the result doesn't rest on shrinking the masks.

**Scores**
- At each scale: mIoU, destroyed IoU, building IoU (classes 1–3 merged), destroyed recall and the confusion
  matrix (E5's `metrics`).
- For scale, R9 on clean validation (605 photos, TTA): mIoU 0.5402, destroyed IoU 0.2874 (E5), building
  IoU 0.5905 (L4).

**The rule, fixed before the run (Plan_4_Brief.md §2).** R9 transfers to drone photos if, at 0.5 m per pixel on
RescueNet's test split, with TTA:
1. its building IoU is at least 0.47 (80% of 0.5905), and
2. its destroyed IoU is at least 0.23 (80% of 0.2874).

If it fails, a fine-tune on RescueNet's training split (A2) is future work, and needs Abrar's go.

**My expectation, written before the run**
- Building IoU 0.25 to 0.45, and destroyed IoU 0.05 to 0.20, so R9 fails both parts of the rule.
- Why: a 162 × 122 photo shows a few houses, many cut at the edges, where R9 learned from 1,024-pixel tiles with
  whole neighbourhoods. A drone's colours and shadows also differ from a satellite's, even shrunk.
- At 1.25 m: lower still, since a house becomes about 10 pixels.

**Checks that stop the run**
- The zip's MD5 matches (if Kaggle unzipped it, the 450 + 450 file names match the zip's list instead).
- 450 photos and 450 masks, paired by name, each mask the same size as its photo, with values 0–10.
- Every photo has a height and a full-frame focal length in its header.
- Every GSD is between 1 and 5 cm.
- The checkpoint loads into a 3-channel U-Net with every key matched.

**Reported, deciding nothing:** the GSD spread; the share of photos with the camera within 5° of straight down;
the photos holding each building class; the standard (no-TTA) scores.

**Outputs** in `/kaggle/working/TaskA-RescueNet/`: `scores.csv`, `confusion_0.5m.csv`, `confusion_1.25m.csv`,
`per_photo.csv` (each photo's GSD, size and 4 × 4 counts at both scales), `checks.json`, `config.json`. No photos,
masks or pictures are saved.

**How to run on Kaggle**
1. Settings: Accelerator **None** (CPU) and Internet on (for Cell 1's pinned install). Attach
   `tamannamou123/rescuenet-test` and `abrarmohammedtanzim/disasterm3-r11-r9-checkpoints`. If `find_checkpoint`
   doesn't find R9 there, add the secret `HF_TOKEN`, as in E5 step 2. Abrar's `l2-step6-small-vlm-benchmark`
   notebook on this account is left alone.
2. Run All with `SMOKE_TEST = True` (8 photos).
3. Then set `SMOKE_TEST = False` and Save & Run All (Commit).
```
