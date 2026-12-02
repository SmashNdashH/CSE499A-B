# Task A2 plan: a short fine-tune of R9 on RescueNet's drone photos

**Owner:** Tamanna. **Why:** A1 failed both bars. At 0.5 m with TTA, R9 scored building IoU 0.3182 and destroyed IoU 0.0994 ([A1 README](TaskA_RescueNet_README.md)). **Status:** **approved by Abrar on 1 Dec 2026. Run 1–2 Dec: passes both bars** (building IoU [0.7382](results/TaskA2-RescueNet/scores.csv), destroyed IoU [0.5594](results/TaskA2-RescueNet/scores.csv)); see [TaskA2_FineTune_README.md](TaskA2_FineTune_README.md). The expectation stays as written. He added one thing: every photo is hashed by its pixels across train, validation and test before training (section 1). It runs on my Kaggle account before the GPU reset on Sat 5 Dec, 06:00, with about 5 GPU hours. **Notebooks:**
- [taska-a2-0-train-data.ipynb](taska-a2-0-train-data.ipynb)
- [taska-a2-0-val-data.ipynb](taska-a2-0-val-data.ipynb)
- [taska-a2-1-finetune-r9.ipynb](taska-a2-1-finetune-r9.ipynb)
- [taska-a2-2-test-once.ipynb](taska-a2-2-test-once.ipynb)

## 1. Data: two private Kaggle datasets (CPU, no GPU hours)

| Split | figshare file (v1) | Bytes | MD5 | Photos + masks | Private dataset |
|---|---|---|---|---|---|
| Train | [40581458](https://doi.org/10.6084/m9.figshare.22825511) `segmentation-trainset.zip` | 18,699,171,789 | `7ab79503e940de6301098a01a035a62f` | 3,595 + 3,595 | `tamannamou123/rescuenet-train` |
| Validation | [40582916](https://doi.org/10.6084/m9.figshare.22826369) `segmentation-validationset.zip` | 2,373,908,074 | `51360be8ea3f73233605a767801c9d1c` | 449 + 449 | `tamannamou123/rescuenet-val` |

- **A2-0**, one CPU notebook per split. Each one:
  - downloads the zip and checks its size and MD5 (read in 16 MB chunks), as A0 did;
  - checks the photos and masks as A1 did: paired by name, the same size, mask values 0–10, flight data in every header, every GSD between 1 and 5 cm;
  - shrinks every photo to **0.5 m per pixel** with A1's own code: each photo's GSD from its header, `INTER_AREA` for photos, `INTER_NEAREST` for masks, and the same class mapping (2 → intact, 3 and 4 → damaged, 5 → destroyed, everything else → background).
- **Abrar's addition (1 Dec):** every photo is hashed by content (MD5 of its decoded pixels).
  - The validation notebook runs second. It also hashes the 450 test photos: it decodes them only, reads no test mask and scores nothing.
  - It then reports how many photos are identical across the three splits, before training starts.
  - Any test photo that also appears in train or validation is listed, and A2-2 scores the test both with and without them.
- The output (the zip unchanged, plus the small 0.5 m arrays) becomes the private dataset. The training zip is 17.4 GiB, which fits Kaggle's 19.5 GiB output limit. The two splits go in separate notebooks because together they would not fit.
- This is RescueNet's official split. Photos from the same flights fall in all three splits, so A2 measures **the same storm seen by the same drone**, not a new event.

## 2. R9's recipe at 0.5 m (copied from [d4-champion-model-R9.ipynb](../../Champion_Task/d4-champion-model-R9.ipynb), [config](../../Champion_Task/R9-results/d4_R9/config.json))

| | R9 (DisasterM3, 6.09 h) | A2 |
|---|---|---|
| Start from | ImageNet encoder | **R9's own weights** (`R9/final_model.pth`, 130,440,207 bytes, MD5 `06222115…`) |
| Training data | 5,798 satellite tiles | 3,595 RescueNet training photos at 0.5 m (about 162 × 122 pixels) |
| Crop | random 768 × 768 of a 1,024 tile | **random 128 × 128** (the largest multiple of 32 that fits most of a photo; padded to 128 if needed, as in R9) |
| Augmentation, copy-paste, sampler | flips, 90° rotations, brightness/contrast; damaged and destroyed buildings pasted (p 0.5, up to 3, ≥100 px, from training photos only); each photo weighted by its rarest class (1, 1, 5, 10) | **same** |
| Loss, optimiser | Focal Tversky (0.3, 0.7, 2.0), with Lovász 0.4 added from epoch 33; AdamW, lr 1e-4, weight decay 1e-5, cosine schedule over 40 epochs, batch 8, mixed precision, gradient clip 1.0, seed 42 | **same** |
| Validation | every 2 epochs; the reported model is the last epoch | **every epoch**, on RescueNet's 449 validation photos at 0.5 m with 8-view TTA (E5's prediction code); the reported model is **the chosen epoch** (section 3) |

The loaders read A2-0's arrays instead of image files. There is no Hugging Face push: the weights stay in the private notebook output, never in git or on the website. The time guard stops training at 2.5 h of training time, in place of R9's 11.3 h. Everything else is R9's code, word for word.

## 3. The epoch, chosen on validation only (fixed before the run)

- Each epoch is scored on the validation split: building IoU and destroyed IoU at 0.5 m with TTA.
- **The chosen epoch has the highest value of min(building IoU ÷ 0.47, destroyed IoU ÷ 0.23).** In words: the epoch that clears both bars by the widest margin. Ties go to the higher mIoU.
- R9 unchanged ("epoch 0") is scored on validation too, for reference only.

## 4. The test split, used once, with the same bars

- **A2-2** is A1's notebook with two changes:
  - the checkpoint is A2's chosen epoch;
  - the output folder is `TaskA2-RescueNet/`.
- There is no smoke test on the test split, because A1 already proved the pipeline. It runs once on CPU, with the same 7 checks and the same scoring.
- It also checks that the checkpoint's MD5 matches A2-1's full-run `choice.json`.
- Every score is given for all 450 test photos and again without the duplicates found in A2-0.
- **The bars are the same:** at 0.5 m with TTA on the 450 test photos, the fine-tuned model passes if its building IoU is **≥ 0.47** and its destroyed IoU is **≥ 0.23**. A1's R9 numbers are reported beside it.

**My expectation, written before the run:** it passes both, with building IoU 0.55 to 0.75 and destroyed IoU 0.25 to 0.45. Damaged stays the weakest class.

## 5. GPU hours (budget about 5; A2-0 and A2-2 use none)

| Step | Estimate |
|---|---|
| GPU smoke test: one full epoch on all 3,595 photos, plus a full validation, so the minutes per epoch are measured rather than scaled from 64 photos (changed while building). Then I stop the session. On a T4: Kaggle's current PyTorch build no longer supports the P100. | about 0.1 h |
| Training: 40 epochs × 449 batches of 128 × 128. R9's epoch was 724 batches of 768 × 768 in 9.2 min, which is 36 times more pixels per batch. | about 0.4 h |
| Validation with TTA every epoch: 40 × 449 photos | about 0.6 h |
| Set-up (pinned install, loading data) | about 0.1 h |
| **Total** | **about 1.2 GPU hours; at most 2.5 h with the time guard** |

If the smoke test's minutes per epoch put 40 epochs above 2.5 h, I stop and ask Abrar before going on.

## 6. Order of work

1. A2-0 for train and validation (CPU), giving the two private datasets.
2. A2-1 on GPU: the smoke test, then the full run (Save & Run All).
3. A2-2 on CPU: the test, once.
4. README and three lines to Abrar: the validation scores per epoch, the chosen epoch, the test scores against the bars beside A1's, and the GPU hours used.

The fine-tuned model is a separate model. R9, its 8-bit file and the website stay as they are. How the fine-tuned model scores on satellite photos is not measured here.
