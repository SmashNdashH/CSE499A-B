# Layer 3: scoring the generated pictures without R11, and other generators

*Plan of 29 Nov 2026. Abrar asked Ridita to plan the rest of Layer 3 herself; he gets the final report. Her decisions, taken the same day, are in section 5. On 30 Nov Abrar made step 3 broader, and on 1 Dec he sent his notes on CraftX, the rented GPUs. Section 6 has his decisions, the model chosen for the new step 3b, its costs and the new dates.*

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

*The dates of 29 Nov. Section 6 has the new ones.*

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

## 6. Abrar's decision of 30 Nov: a broader step 3

**Why.** Step 2c copied the after-photo at the damaged and destroyed buildings, so it shows what R11 does when there is no hint of a building there. A diffusion model can draw a plausible intact building at those spots, which could give R11 the change it needs. So step 3 is a real test, and it gets two generators instead of one.

| Part | What | Where | GPU hours |
|---|---|---|---|
| 2d | A1–A4: done on 30 Nov ([README](results/step2d/README.md)). **A5, SAM 3, is added.** It needs access to `facebook/sam3`, which Meta approves by hand. | Kaggle T4 | about 2 |
| 3a | InstructPix2Pix-style fine-tuning, as in section 3. Its compressor check (the "3.0 check") passed on 30 Nov with 0.5755 ([README](results/step3-vae/README.md)). Training: `layer3-step3a-ip2p-train.ipynb`. Generating the 645 pictures: `layer3-step3a-ip2p-generate.ipynb` (built on 30 Nov as "3b"; renamed, because 3b now means the model below). | Kaggle T4 | about 16, then 3–4 |
| 3b | **One current open image-editing model,** fine-tuned on a rented 48 GB GPU (CraftX: an A6000 or A40, ৳50–53 an hour, on Ridita's own account; all of 3b capped at ৳1,500). Its own compressor check comes first. | The check on Kaggle; the rest on CraftX | check about 2.5; training at most 16; generation about 6–8 |
| 3c | Each generator judged by the same rule and bar (0.5604) through R11, as in step 2b, with step 2d's scores (A1–A5) beside it | Kaggle T4 | about 1.5 per generator |
| 3d | DiffusionSat, on an A100, only if 3a and 3b finish early | — | — |

**The model for 3b, checked on 30 Nov 2026.** Abrar asked for the newest models, chosen by licence (academic use is fine) and memory (48 GB).

| Model | Released | Size | Licence | Fine-tuning on 48 GB? | Verdict |
|---|---|---|---|---|---|
| **[FLUX 3 Image Klein Base](https://huggingface.co/black-forest-labs/flux-3-image-klein-base)** | 15 Oct 2026 | 5.6B image model, plus a 4B text encoder (Qwen3-VL-4B, Apache-2.0) | FLUX Kommunity License v1.0: use and fine-tuning for non-commercial purposes, which include "research, experimentation, and testing for the benefit of public knowledge". Access is given as soon as the licence is accepted. | Yes. Generation at 1024 px needs about 19–24 GiB ([Hugging Face's blog](https://huggingface.co/blog/flux-3), on an H100). The text encoder is needed only once, for our one fixed prompt. | **Chosen** |
| [Qwen-Image-2.1](https://huggingface.co/Qwen/Qwen-Image-2.1) | 20 Sep 2026 | 7B image model | Qwen Research License: research or evaluation only | Probably, but there are no official memory figures and no official training script | Second choice |
| [MiniMax-H3-Image](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image) | 10 Nov 2026 | 33B, distilled to 6 steps | Community licence with territorial limits | No: too big, and distilled | No |
| HunyuanImage 3.0 Instruct | 2025 | 80B (mixture of experts) | Tencent community licence | No: it needs about 8 GPUs of 80 GB | No |
| Step1X-Edit v1.2 | 2025 | about 51 GB to load | Apache-2.0 | No room left for training | No |
| [FLUX.2 [klein] base 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-4B) | Jan 2026 | 4B | Apache-2.0, not gated | Yes | Fallback, if the FLUX 3 licence can't be used |

Why FLUX 3 Image Klein Base:
- It is the newest open editing model that fits a 48 GB GPU with room to train, and its maker releases this Base checkpoint for fine-tuning.
- diffusers 0.43.0, the version step 3a already uses, includes it. It also has an official training script for image-editing LoRAs (`train_dreambooth_lora_flux3_klein_img2img.py`, Apache-2.0), and step 3b follows that script's recipe.
- Its compressor is the strongest of the candidates: 32 latent channels, against Stable Diffusion's 4. On the PC, the same VAE design (FLUX.2's) rebuilt the centre 512 × 512 px of three before-photos at 38.4, 33.2 and 40.6 dB. InstructPix2Pix's VAE gave 29.5, 23.2 and 34.5 on the same crops.

The licence points we keep:
- Non-commercial research only. The LoRA stays in a **private** Hugging Face repo: sharing it would count as "Distribution", which has its own conditions.
- Its acceptable-use list bans military use and surveillance. Disaster damage assessment is neither; the write-up will say so.
- Its outputs may not be used to improve another model of the same kind. We train nothing on them; R11 only judges them.
- The DisasterM3 photos are CC BY-NC-SA 4.0. They are never uploaded anywhere: only the generated pictures, the checkpoints and the logs go to the private repo.

**3b's compressor check** (`layer3-step3b-compressor-check.ipynb`, on Kaggle): the VAE check's notebook with FLUX 3 Image Klein's VAE in place of InstructPix2Pix's. **The stop rule, fixed now, as for 3a: below 0.5604, step 3b stops before any rented GPU time; at 0.5604 or above, its training may start.**
- Abrar's notes of 1 Dec suggest making the 645 compressed pictures on CraftX and scoring them with R11 on Kaggle. We make them on Kaggle too, so the check costs no rented time at all.
- This compressor has 84 million parameters, the same size as 3a's. A Kaggle T4 made 3a's 645 compressed pictures in 74 minutes.
- The only extra need: FLUX 3 Klein's files open only after its licence is accepted, so the notebook reads Ridita's Hugging Face token from a Kaggle secret.

**CraftX, as Abrar found it (1 Dec):**
- One picks a GPU and deploys it. There is no choice of software image or disk size.
- The work is done in a terminal in the browser (no SSH, no Jupyter). It is billed per minute from a prepaid taka wallet, on Ridita's own account.
- "Terminate" is the only way to stop a machine, and it deletes everything on it.
- Prices per hour, which change with demand:

  | GPU | Price per hour |
  |---|---|
  | RTX A5000 (24 GB) | ৳24 |
  | RTX A6000 or A40 (48 GB) | ৳50–53 |
  | L40S (48 GB) | ৳119 |
  | A100 (80 GB) | ৳180–210 |

- **Step 0, a 10-minute access test on the A5000 (about ৳5):** the GPU, Python, pip, the disk, and downloads from Hugging Face and Kaggle. It also shows whether files, and a run, survive a closed browser tab. The output goes to Abrar.
- **The cap: ৳1,500 for all of step 3b.** FLUX 3 Klein fits a 48 GB GPU (A6000 or A40), so no A100 is needed. Abrar asked to be asked before any A100.

**3b's training and generation** (`layer3_step3b_flux3_klein.py`, one script on CraftX):
- LoRA fine-tuning of FLUX 3 Image Klein Base on the 5,798 training pairs only. The after-photo goes in as the reference image and the before-photo is the target. One fixed prompt, the same as 3a's: "turn it into the same place before the disaster".
- The official script's recipe: flow matching (a velocity target), timesteps drawn evenly, the model's fixed shift of 6.93, and LoRA on the attention and feed-forward layers. LoRA rank 32 (BFL's example), 8-bit AdamW, learning rate 1e-4 constant, gradient clipping at 1.0, bf16 and gradient checkpointing.
- As in 3a: 512-px crops with the same flip, rotation and crop on both photos (2a's code), batch 1 with 4 accumulation steps, and seed 42.
- **Training budget: at most 16 GPU hours, the same as 3a's** (Abrar's cap is 20).
- **All of step 3b stays under ৳1,500**, at ৳53 an hour (the top of the A6000's range). The smoke test measures the time per training pair and per picture. From them it proposes the number of training pairs so that the access test, the smoke test, a new machine's set-up, the training and the 645 pictures all fit the cap, with an hour to spare. So the training gets less than 16 hours if the pictures take longer than expected.
- **Expected:** about 1.5 hours for the smoke test, 16 for the training and 6–8 for the 645 pictures, so about 25 hours, ৳1,250–1,350.
- The pictures take longer than Abrar's estimate (1–3 hours) for a reason. FLUX 3 Klein takes the after-photo as a second stream of 4,096 tokens beside the picture's own 4,096, which doubles the work in each of the 28 steps (about 35–50 s per picture on an A6000).
- Generation: the 645 validation before-photos at full size (1024 px), with 20 Euler steps, no CFG and seed 42 + the pair's index. Each is labelled "generated, not a photo".
- CraftX gives only a browser terminal, and terminating deletes everything. So the script pushes each checkpoint (the LoRA, the optimizer state and its place in the data), the training log and the 645 pictures to Ridita's **private** Hugging Face repo as it goes. If it is started again, it continues from the last checkpoint there.
- The data comes from DisasterM3's own Hugging Face copy (`Kingdrone-Junjue/DisasterM3`). As Abrar asked, only the photos needed are downloaded: the 12,886 photos of the 6,443 pairs (19.5 GB) are read straight out of the 29.7 GB `train_images.zip` in byte ranges, and the rest is never downloaded. Every photo is checked by the zip's CRC-32 and against step 0's pixel MD5 in `pairs.csv`.
- The prompt is encoded once, in the smoke test, and kept in the private repo. So a later machine doesn't download the 8.9 GB text encoder again.
- Each run is started with `nohup`, so it keeps going if the browser tab closes. At the end, the 645 pictures also go into one zip on the private repo, for step 3c on Kaggle.
- The script's first lines hold the choice, the compressor check's result and the budget, written before any run.

**Dates** (updated 1 Dec)

Abrar's [Final_Deliverables_Plan.md](../Final_Deliverables_Plan.md) (30 Nov) and his message of 1 Dec set the dates:
- the paper takes its numbers on **Sun 6 Dec**, and every final deliverable is final on **Tue 8 Dec**;
- **by Sun 6 Dec:** step 3a finished (the fine-tune, the 645 pictures and their R11 scoring), and the Layer 3 write-up sent (it was due 12 Dec);
- the second model on CraftX (3b) runs only if it can finish by 6 Dec; otherwise it goes into the paper as future work;
- **if a date slips,** Ridita tells Abrar that day and reports it on GitHub too.

**Abrar's notes of 1 Dec, evening** (after 3a's smoke test passed and its session 1 started):
- **3a's numbers by Wed 2 Dec at the latest; the write-up by "Sat 4 Dec".** 4 Dec 2026 is a Friday, so we asked him which day he means; until he answers, we plan for Fri 4 Dec.
- Each session's executed notebook and logs (never the model's weights) are pushed to GitHub before the next session starts: the smoke test now, session 1 before session 2.
- Session 1's checkpoint must be saved where session 2 can resume from it before anything is scored. It is: in session 1's Kaggle output, which session 2 attaches. The fine-tuned model is written at the end of session 2, before any picture is generated or scored.
- The rule stays as fixed before any run: R11 with the generated before-photos runs once over the 645 validation pairs, and the rule is read on the 605 clean ones (bar 0.5604), as in steps 1, 2b and 2c.
- 3b: its compressor check runs first, and Abrar gets the expected cost before any paid run.

**Abrar's decision of 1 Dec, night: 3b is on hold.** No CraftX spending for now. Step 2c showed that even before-photos perfect everywhere except at the damage stay below the bar, so 3a's result and 2c make the write-up. If 3a passes 0.5604, Abrar is told at once and funds 3b then. Until then:
- neither 3b's compressor check (on Kaggle) nor CraftX's access test is run;
- step 3b's script (`layer3_step3b_flux3_klein.py`, tested on the PC) and its compressor-check notebook stay ready;
- the write-up names 3b as built but not run, future work unless 3a passes.

**3a's numbers slipped by about a day.** Its training ended on 1 Dec at 21:09 UTC and its 645 pictures on 2 Dec at 03:33 UTC (09:33 in Dhaka), all checks passed (the run notebooks' own times). Its R11 scoring (step 3c) then ran only on 3 Dec, 19:14 to 20:06 UTC, so the numbers came on 4 Dec (Dhaka) instead of 2 Dec. Abrar was told on 3 Dec. The write-up stays planned for Fri 4 Dec. *(Corrected on 4 Dec: the note of 3 Dec gave the pictures' end as 3 Dec; that was when they were downloaded.)*

**3b's go or no-go (if it is funded):** its full run starts only if, by the smoke test's estimate, it ends by Sat 5 Dec noon, so that 3c can score it that day. If not, its training is cut to fit; if even that doesn't fit, 3b becomes future work.

| When | What |
|---|---|
| 1 Dec | 3a's smoke test (passed) and session 1; the smoke test pushed; CraftX's 10-minute access test |
| 1–2 Dec night | 3a's session 2, after session 1 is pushed |
| Wed 2 Dec | 3a's 645 pictures, then 3c for 3a (R11 and step 2d's scores): **3a's numbers by Wed 2 Dec** |
| 2–4 Dec | 3b on CraftX: **on hold** (Abrar, 1 Dec night); only if 3a passes 0.5604 and Abrar funds it |
| Fri 4 Dec | **The write-up** (Abrar: "Sat 4 Dec"; asked which day) |
| By Sat 5 Dec noon | 3b's end, only if it was funded; A5 (SAM 3), if access is approved and there is time |
| Sun 6 Dec | The paper takes its numbers |
| Tue 8 Dec | Every final deliverable final |

Kaggle's GPU time is tight: these runs need about 27 hours, beside about 5 already used this week.
