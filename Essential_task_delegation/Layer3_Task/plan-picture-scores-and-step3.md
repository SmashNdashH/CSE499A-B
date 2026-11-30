# Layer 3: scoring the generated pictures without R11, and other generators

*Plan of 29 Nov 2026. Abrar asked Ridita to plan the rest of Layer 3 herself; he gets the final report. Her decisions, taken the same day, are in section 5.*

Abrar asked two things on 29 Nov:
1. Can the generated before-photos be scored in some other way, not by our own model (R11)?
2. Besides pix2pix, which generators should we test?

## In short

- **1. Yes.** We can score the pictures themselves, with no model of ours. A new notebook, **step 2d**, asks four questions:
  - Are the pictures close to the real before-photo at the damaged and destroyed buildings?
  - Do they differ from the after-photo at those buildings, and not elsewhere?
  - Do they look like real before-photos, as a set?
  - Is their fine detail real or invented?

  It costs about 1 GPU hour and scores copy, pix2pix, step 2c's edited pictures and any later generator. Two more scores can be added: SAM 3 (an outside model, the brief's step 4) and a blind test by teammates.
- **These scores answer a different question from the rule:** "is it a good before-photo?", not "can R11 use it?". So they decide nothing. The rule (brief §4) and its bar of 0.5604 stay as fixed.
- **2. The brief names three diffusion candidates** for step 3: Palette, InstructPix2Pix-style fine-tuning and ChangeDiff. After checking each, only **InstructPix2Pix-style fine-tuning** fits both our task and a T4.
  - Palette trains from scratch, which needs far more GPU time than we have.
  - ChangeDiff makes new synthetic pairs from text; it can't take our after-photo.
  - DiffusionSat (a satellite diffusion model, not in the brief) needs about 4 A100 GPUs for 20 hours for its ControlNet.
- **If step 3 goes ahead:** first a check of about 1.5 GPU hours (§3), with a stop rule; then about 22–25 GPU hours in all, with the report by 8 Dec (updated 30 Nov, when step 3a was built). Its chance of passing is low (step 2c).

## 1. What we already know

On the 605 clean pairs, with 8-view TTA:

| Before-photo given to R11 | R11 mIoU | Closeness to the real before-photo, whole picture: PSNR / SSIM / LPIPS |
|---|---|---|
| Real | 0.5805 | (the target) |
| None (R9, after-photo only) | 0.5402 | |
| **The bar** | **0.5604** | |
| Edited (step 2c): real, except at the damaged and destroyed buildings | 0.5334 | not computed |
| pix2pix (step 2b) | 0.4216 | 19.23 / 0.4588 / 0.4586 |
| Copy: the after-photo itself | 0.4046 | 18.24 / 0.4588 / 0.4620 |

Sources: [step 1 scores](results/step1/scores.csv), [step 2b scores](results/step2b/scores.csv), [step 2c rule tests](results/step2c/rule_tests.csv), [step 2a similarity](results/step2a/similarity.csv).

- **Step 2a already scored the pictures without R11.** By PSNR, SSIM and LPIPS, pix2pix is barely closer to the real before-photo than the after-photo is.
- **But those scores cover the whole picture,** and only **1.26%** of the pixels are damaged or destroyed buildings (8,000,168 of the 605 clean pictures' pixels, [`edited_pictures.csv`](results/step2c/edited_pictures.csv)). So they mostly measure what didn't change.

## 2. Part A: step 2d, scoring the pictures without R11

**The question:** is the generated picture a good before-photo where it matters?

**Notebook:** `layer3-step2d-picture-scores.ipynb`.
- **Inputs:** the mirror, step 0's output and step 2a's output (the 645 pictures). It needs none of our checkpoints.
- **Pictures scored:** copy, pix2pix, edited (made again as in step 2c, 1.8 min) and, later, any step 3 generator. The real before-photo is the target.
- **Lined up first:** each picture is moved onto the before-photo's frame with the pair's shift, exactly as step 2c moved the after-photo (phase correlation, same limits). This is needed because the true masks follow the before-photo.
- **Results:** in `results/step2d/`, with a README in the brief's §6 format. The expectation goes in Cell 0 before the run, as always.

| | Score | What it asks | Model used | Fixed points |
|---|---|---|---|---|
| A1 | **Closeness per region:** L1, SSIM and LPIPS inside the background, intact, damaged and destroyed pixels of the true mask. The headline number is the **share recovered**, 1 − distance(picture, real) ÷ distance(copy, real). | Did it bring the damaged buildings back to their before-look, and leave the rest alone? | None. LPIPS uses a fixed AlexNet, as in step 2a. | Copy 0 by definition, real 1. Below 0 is worse than copying. |
| A2 | **Change at the right buildings:** for each true building, the mean difference between the picture and the after-photo. Then the AUC for telling damaged or destroyed buildings from intact ones. AUC is the chance that a random damaged building differs more than a random intact one. | Does the picture differ from the after-photo where the damage is, and not elsewhere? | None | Copy exactly 0.5 (no difference anywhere). The real before-photo's own AUC, for reference. |
| A3 | **Realism as a set:** KID, and FID beside it, on 256-px crops, against the real before-photos. KID (Kernel Inception Distance) is how far apart two sets of pictures are in a standard image network's features. It suits small sets better than FID. | Do the pictures look like real before-photos? | A fixed ImageNet network (Inception), the standard for these scores | Copy (real after-photos) |
| A4 | **Fine detail:** the picture's high-frequency energy against the real before-photo's, signed. Plus means invented texture, minus means blur. | Tests step 2b's explanation that invented texture made R11 find fewer buildings | None | Copy and real |

Every score is given for the 605 clean pairs, for Turkey and the rest separately, and per event. Each has a 95% interval from redrawing the pairs 10,000 times with seed 42, as the rule does.

**Checks (it stops if one fails):**
1. It reproduces step 2a's whole-picture PSNR, SSIM and LPIPS for copy and pix2pix, within 0.0001, before anything new is trusted.
2. Edited is identical to the real before-photo outside the damaged and destroyed pixels (distance 0). Inside them it scores exactly as copy does.
3. Copy's share recovered is exactly 0, and its A2 AUC exactly 0.5.
4. There are 605 clean pairs and 645 pictures, and the zip's SHA-256 matches step 2a's summary.

**Can be added, only if you say:**
- **A5, SAM 3 (the brief's step 4):** an outside model looks for buildings on the pictures.
  - On all 645 pairs, its outlines covered 49% of the destroyed-building area on the real before-photo, but 9% on the after-photo ([E3](../Champion_Task/E3-results/E3/README.md), grid 1). Does a generated before-photo raise that 9%?
  - About 1 GPU hour (E3 took 0.5–2.1 s per picture).
  - It needs SAM 3 access on Ridita's Hugging Face account. Approval can take days, so she would request it now.
- **A6, a blind test by three teammates:**
  - 60 building crops (20 intact, 20 damaged, 20 destroyed), each shown three times: from the real before-photo, from the copy and from pix2pix. All 180 crops are shuffled.
  - Each crop asks: "intact, damaged, destroyed or can't tell?"
  - About 25 minutes per person; no GPU.
  - **It needs one exception to rule 5.** The label goes on the sheet ("some of these pictures are generated, not photos") and in the answer key, not on each picture. A label on each picture would give the answers away.

**Not used, and why:**
- **An outside damage model as the judge,** as a 2026 editing paper ([RSEdit](https://arxiv.org/abs/2603.13708)) did. Public xBD models were trained on xBD's photos, and those may include our validation photos.
- **A vision-language model rating the pictures.** Our 7B is weak at reading damage, and the large online models would need the photos uploaded.
- **Whole-picture scores alone,** for the reason in §1.

**Time:** about 1 day to build and test on the PC. On Kaggle, the smoke test takes about 15 minutes and the full run about 1 hour.

## 3. Part B: other generators (step 3, only if you choose it)

| Model | What it is | Licence | Fits our task and a T4? | Verdict |
|---|---|---|---|---|
| [Palette](https://arxiv.org/abs/2111.05826) (Saharia et al. 2022) | Image-to-image diffusion in pixel space | No official code. The [unofficial PyTorch code](https://github.com/Janspiry/Palette-Image-to-Image-Diffusion-Models) is MIT. | It trains from scratch. That code's own CelebA-HQ model took 930K iterations on 2 GPUs for 5 days. Our step 3 budget is about 10–12 T4 hours of training. | **No** |
| [InstructPix2Pix](https://arxiv.org/abs/2211.09800)-style (Brooks et al., CVPR 2023) | Fine-tunes a latent diffusion model that edits a given picture | The [`timbrooks/instruct-pix2pix`](https://huggingface.co/timbrooks/instruct-pix2pix) checkpoint is MIT (its model card), 0.9B parameters, built on Stable Diffusion 1.5 (CreativeML OpenRAIL-M). The [diffusers training script](https://github.com/huggingface/diffusers/tree/main/examples/instruct_pix2pix) is Apache-2.0. | It starts from a model that already edits pictures. The script supports fp16, gradient checkpointing and 8-bit Adam, and its own example trains at 256 px. The smoke test measures the memory at 512 px on a T4. | **Yes, the one to try** |
| [ChangeDiff](https://arxiv.org/abs/2412.15541) (AAAI 2025) | Makes new synthetic change-detection pairs from text, through layouts | Apache-2.0 (its [README](https://github.com/DZhaoXd/ChangeDiff)) | It doesn't take a real photo as input. It was trained on SECOND, and no weights are released. | **No:** wrong tool |
| [DiffusionSat](https://arxiv.org/abs/2312.03606) (ICLR 2024), not in the brief | Stable Diffusion 2.1 trained on satellite photos. [Its code](https://github.com/samar-khanna/DiffusionSat) has an xBD "temporal inpainting" ControlNet. | Apache-2.0 | No xBD weights are released. A [2025 Stanford student report](https://cs231n.stanford.edu/2025/papers/text_file_840585726-CS231N_Final_Report.pdf) trained that ControlNet on xBD: the full one took 4 GPUs for 20 hours (DiffusionSat's authors used A100s). A low-rank version took 1 A100 for 4 hours, but the report calls its output "fairly blurry". It also needs each photo's coordinates, date and resolution. | **No:** too heavy; future work |

**Step 3 with InstructPix2Pix-style fine-tuning:**

| Part | What | GPU hours |
|---|---|---|
| 3.0 check | R11 with the real before-photo after one round trip through the model's VAE. The VAE is the compressor every Stable Diffusion model uses: it shrinks each picture 8× per side before diffusion and decodes it at the end. **Stop rule, fixed now: if R11 scores below 0.5604 even with these real-but-compressed photos, no generator built on that VAE is expected to pass, and step 3 stops.** Like step 2c, it also runs R11 real, R11 copy and R9, so that it can prove it reproduces them. | about 1.5 (smoke test and full run) |
| 3a | Fine-tune from `timbrooks/instruct-pix2pix` on the 5,798 training pairs only, after-photo in and before-photo out, with one fixed prompt. 512-px crops (256 px if 512 doesn't fit), with the same flip, rotation and crop on both photos as step 2a. Seed 42. The number of steps comes from the smoke test's time per step, to fit two sessions of at most 12 hours, with checkpoints. Built 30 Nov with a 16-hour budget (two sessions), from the smoke test's measured time per pair. | about 16 |
| 3b | Generate the 645 at full size, or in 512-px tiles with overlap (the smoke test decides), with a fixed seed and number of sampler steps | 3–7 |
| 3c | Step 1's notebook with `folder:<pictures>` (the rule, unchanged), plus step 2d's scores | about 2 |

That is about 22–25 GPU hours in all (first estimated at 17–23; on 30 Nov the VAE check took 2.5 h, not 0.7, and step 3a got 16 h of training). With about 17 hours already used (the run times in each step's [results README](results/)), the total stays inside the brief's estimate of 30–50.

**The chance of passing is low:**
- A generator plus R11 is just another after-only model, so it must beat R9, which was trained directly for the job, by at least 0.0202.
- Step 2c gave pictures that are perfect everywhere except at the damage, and they reach only 0.5334. A generator must undo much of the damage *and* be nearly perfect elsewhere. pix2pix wasn't nearly perfect elsewhere: intact IoU 0.4082, against copy's 0.4674 ([step 2c README](results/step2c/README.md), per-class table).
- Diffusion models invent detail, the risk the brief names. Building precision and A4 measure it.
- Stable Diffusion was trained on web pictures, which may include news copies of some disaster satellite photos. That can't be checked.

**A cheap option, not diffusion:** pix2pix with the discriminator switched off (L1 loss only), on the same code, in about 5 GPU hours. It can't pass either, but it tests directly whether invented texture is what hurt R11.

## 4. Dates

| When | What |
|---|---|
| 30 Nov–1 Dec | Step 2d built, tested and run; the 3.0 check, if step 3 goes ahead |
| 2–6 Dec | 3a's training (two sessions), then 3b's generation |
| 7–8 Dec | 3c's scores and the report (the brief's target is 8 Dec) |
| By 12 Dec | The write-up |

Without step 3, step 2d is done by about 2 Dec and the write-up gets the extra time.

## 5. Decided on 29 Nov

1. **Step 2d:** yes, with A1–A4.
2. **A5 (SAM 3):** yes, if access to `facebook/sam3` on Ridita's Hugging Face account is approved by about 5 Dec. Otherwise it is skipped.
3. **A6 (the blind test):** no, because it would need an exception to rule 5.
4. **Step 3:** the 3.0 check runs now. 3a–3c run only if it reaches 0.5604 (its stop rule).
5. **The new scores only describe.** None of them counts for passing: the rule (brief §4) alone decides.

**What doesn't change:**
- the rule (brief §4) and the bar of 0.5604;
- the 605 clean pairs;
- R11 as the judge of the Layer 3 question;
- the test pairs, which stay unused unless a generator passes.
