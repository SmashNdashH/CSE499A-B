# Model comparison report: every model we trained or tested (25 Nov 2026; §4.10 added 1 Dec; §3.10 and §4.14 added 12 Dec)

This report puts every model in the project side by side, scored the same way, in two families:

- **The damage-map (segmentation) models**, from the CSE499A baseline to the mix the system uses now.
- **The vision-language models**, both ours and the DisasterM3 paper's, in every number format we made: full, half, 8-bit and 4-bit precision.

Every number is copied from a results file, linked under its table. Nothing new was run for this report.

**In short**

- **Damage maps.** The best map is C4: our before-and-after U-Net on xBD photos, and find-then-grade on the photos from other sources.
  - On the 2,007 unseen test pairs it scores a destroyed-building IoU of **0.4477** since 2 Dec (first version 0.4296), with each building graded by three graders that see its surroundings, averaged. The U-Net alone scores 0.3984 and find-then-grade alone 0.3898.
  - Both leads hold beyond chance.
  - Its U-Net half also runs as a 33.2 MB 8-bit file on a processor with no GPU, for a loss of 0.0014 destroyed IoU.
- **Language models.** Our distilled 3B (c) has the highest mean over the six benchmark tasks of any model listed here, ours or the paper's.
  - It scores 43.74% at half precision and 44.49% in 4 bits. DisasterM3's fine-tuned 7B scores 40.45%, our 7B 39.20% and GPT-4.1 42.28%.
  - Its lead comes from counting, road damage and relational reasoning. It trails the 7Bs on disaster type, bearing bodies and scene.
- **Counting.** The 3B's counting lead on the fair questions holds only while it sees the answer options. Asked for a plain number, it falls below a rule that never looks at the photo: 35.6% against 40.9%.
- **Number formats.** In 4 bits the 3B needs 3.03 GB of GPU memory at peak, against 8.13 GB at half precision, and it is just as accurate: 439 questions right only in 4 bits, 439 right only at half precision.
  - On a laptop with no GPU it needs 4.67 GB of memory and 84 s per question, with the same accuracy as on the GPU (39.72% against 40.83%, no difference beyond chance).
- **Since 10 Dec (§3.10, §4.14).** The future-work tests changed nothing in the system: the vision-language encoders as graders (D1a, D1c, D1b), the neighbour graph (D5) and open footprints as the finder (D8 a) all failed their rules, and so did the second reinforcement-learning design (B4) and free-form questions (B7). Shifted onto each photo first, the footprints find buildings as well as SAM 3 (D8 a2: 0.548 against 0.507), but as the finder for photos without a before-photo they fail against the after-only U-Net (D8 b: destroyed IoU 0.265 against 0.365). The drone map passes a second look on unseen ground (B1) but does not transfer to a new storm on every seed (B2). D2a, the 3B's frozen encoder as the map's encoder, beats R11 alone (0.363 against 0.269) but adds nothing inside the hybrid (§3.10). B3, the 3B trained on exact counts, cuts the mean count error from 4.12 to 3.52 but still doesn't beat the blind rule (38.2% against 40.9%), so it fails (§4.14). B6, the 3B with "why?" explanations as a second skill, scores 45.50% on the six tasks against today's 43.74% (`p = 8e-9`), next to the recipe's two-seed mean of 45.28% (§4.12), so the explanations cost no accuracy; they wait for a human check (§4.14).

## Contents

1. [What the models do](#1-what-the-models-do)
2. [How to read the scores](#2-how-to-read-the-scores)
3. [Damage-map models](#3-damage-map-models)
4. [Vision-language models](#4-vision-language-models)
5. [What the system uses now](#5-what-the-system-uses-now)
6. [What hasn't been measured](#6-what-hasnt-been-measured)
7. [Sources](#7-sources)

---

## 1. What the models do

The system takes two satellite photos of the same place, one taken before a disaster and one after. Two kinds of model work on them:

- **A damage-map model (segmentation)** colours every pixel of the after-photo as background, intact building, damaged building or destroyed building. From that map the system shows where the destroyed buildings are, and counts them.
- **A vision-language model (VLM)** reads the photos together with a question in words, and answers in words. Ours answer the DisasterM3 benchmark's multiple-choice questions, and our 7B also writes the reports.

DisasterM3 ([arXiv:2505.21089](https://arxiv.org/abs/2505.21089)) is the paper and dataset our project builds on. Its benchmark scores VLMs on six multiple-choice tasks:

| Task (the paper's code) | What it asks | Answered in our system by | Can the damage map answer it? |
|---|---|---|---|
| Disaster type (DTR) | Which disaster happened: flood, fire, earthquake and so on | the 3B (c) | No |
| Bearing bodies (BBR) | Which kinds of things the disaster hit: buildings, roads, farmland and so on | the 3B (c) | No |
| Building counting (BDC) | How many buildings are in a damage class, picked from five options | the 3B (c) | Partly. C4's map can be counted, but on the fair questions its count is no better than a rule that never sees the photo ([§4.6](#46-counting-is-the-counting-real)) |
| Road damage (DRE) | How much road is flooded or covered in debris, picked from options | the 3B (c) | No: our maps have no road class |
| Scene (DSR) | What kind of land the photo shows: residential, industrial, forest and so on | the 3B (c) | No |
| Relational reasoning (ORR) | How damaged objects relate to each other, for example where the undamaged buildings are relative to an open square people can shelter in | the 3B (c) | No |

---

## 2. How to read the scores

### Damage maps

| Term | Meaning |
|---|---|
| Pair | A before-photo and an after-photo of the same place, 1024 × 1024 pixels each |
| Validation set | 645 pairs held back from DisasterM3's training pairs (a random 10%, seed 42). Used to compare training recipes; never trained on |
| Clean validation | The 605 validation pairs that aren't near-copies of a training pair. In 40 pairs from two xBD fires (`socal_fire`, `woolsey_fire`), the before-photo also appears in a training pair (found 26 Oct, [E5](Champion_Task/E5-results/E5/README.md)) |
| Test set | DisasterM3's benchmark pairs, never used to train or choose anything: 2,067 colour-photo pairs with damage masks, or **2,007** after dropping 57 copies of training or validation photos and 3 broken pairs ([E6](Champion_Task/E6-results/E6/README.md)) |
| IoU (intersection over union) | For one class: the pixels that both the model and the truth give that class, divided by the pixels that either one gives it. 1 is perfect, 0 is no overlap |
| mIoU | The mean IoU of the four classes: background, intact, damaged, destroyed |
| Destroyed IoU | The IoU of the destroyed class alone. The hardest class (0.33% of all pixels) and the one rescue teams need most. Our first goal (O1) asks for mIoU above 0.52 and destroyed IoU above 0.30 on validation, on two seeds |
| Building IoU | IoU with the three building classes merged: how well a model finds buildings at all, whatever their damage |
| Destroyed recall | The share of truly destroyed pixels the model calls destroyed |
| TTA (test-time augmentation) | The model reads 8 versions of each photo pair (4 rotations, each also mirrored), turns each answer back the right way, and averages the 8 probability maps. No retraining, but 8 times the time |
| Seed | The starting number for training's random choices. Rerunning with another seed shows how far a score moves by luck: here about 0.005 mIoU and 0.013 destroyed IoU |
| Last epoch | Every U-Net is scored as it stands after its last training round. Validation scores are never used to pick a checkpoint |

### Benchmark questions

| Term | Meaning |
|---|---|
| Accuracy | The share of multiple-choice questions answered right |
| Mean of six | The plain average of the six tasks' accuracies, as the paper reports it (not weighted by the number of questions per task) |
| Colour-photo (optical) questions | The benchmark's 10,675 questions on ordinary colour photos across the six tasks. The paper also has radar (SAR) questions, which we don't use |
| Clean questions | Without the 186 questions whose after-photo is also a DisasterM3 training photo |
| Fair counting questions | Building-counting questions whose largest option is 20 or less: 2,000 of 3,580. On the other 1,580, the middle-sized option is always the right one, so a rule can score 100% there without looking at the photo |
| Blind rule | Picks an option from the option numbers alone and never looks at the photo: on a question with an option above 20, the middle one; otherwise the second smallest. It scores 66.98% on all counting questions and 40.9% on the fair ones |
| p (exact McNemar test) | Compares two models question by question, using only the questions just one of them got right. Below 0.05: the difference is very unlikely to be luck |
| Greedy | The model always writes its most likely next word, so the same question always gets the same answer |

### Number formats (precision)

A model is millions or billions of numbers (its weights). Storing each in fewer bits makes the model smaller and lighter on memory, at some risk to accuracy.

| Format | Bits per weight | What it is, and where we use it |
|---|---|---|
| FP32 | 32 | Full precision. How PyTorch stores our trained U-Nets (130 MB each) |
| fp16 | 16 | Half precision. How our merged language models are stored, and how they run on a GPU |
| INT8 (static) | 8 | Each weight and each intermediate value is rounded to one of 256 levels, with the ranges measured beforehand on 100 training photos. "Keep 1+3" means four convolutions stay in FP32: the first layer, two layers of the last decoder block, and the output layer. Used for the U-Nets on a laptop CPU and in a browser, through ONNX Runtime |
| NF4 (4-bit) | 4 | The bitsandbytes library's "4-bit NormalFloat": each weight is stored as one of 16 levels spaced like a bell curve, and turned back into fp16 for each calculation. Used for the language models on a GPU, and to hold the base model during training (QLoRA) |
| Q4_K_M | mostly 4, some 6 | llama.cpp's 4-bit format for running on a CPU: weights in small blocks of 4-bit numbers, one scale per block, with a few sensitive layers kept at 6 bits. The 3B's vision part stays in 16 bits (f16). Used for the 3B on a laptop |

---

## 3. Damage-map models

### 3.1 The network and the base recipes

Every damage map up to R12 comes from one kind of network, a **U-Net**:

- Its **encoder** shrinks the photo into features. It starts from a ResNet pretrained on ImageNet, a large set of everyday photos.
- Its **decoder** grows the features back into a full-size map, with one score per class for every pixel.
- **Skip connections** carry fine detail from the encoder to the decoder.

It is built with the `segmentation_models_pytorch` library and trained on one Kaggle T4 GPU, in fp16 mixed precision.

| Setting | CSE499A baseline (B1) | D4 reference (R1) | R11 (the U-Net half of C4) |
|---|---|---|---|
| Network | U-Net, ResNet-34 encoder | U-Net, ResNet-50 encoder | U-Net, ResNet-50 encoder |
| Input | After-photo (3 colour channels) | After-photo (3 channels) | After-photo and before-photo (6 channels) |
| Training images | Whole photo shrunk from 1024 to 512 px | Random 768 × 768 crops of the 1024 px photo | Same as R1 |
| Loss | 0.5 × class-weighted cross-entropy + 0.5 × Dice | Focal Tversky (α 0.3, β 0.7, γ 2.0) for 32 epochs, then 0.6 × Focal Tversky + 0.4 × Lovász for the last 8 | Same as R1 |
| Sampling | Every photo equally often | Every photo equally often | A photo with destroyed pixels is drawn 10 times as often, one with damaged pixels 5 times |
| Copy-paste | No | No | No |
| Batch, epochs | 16, 40 | 8, 40 | 8, 40 |
| Optimiser | AdamW, learning rate 1e-4, weight decay 1e-5, cosine schedule | Same | Same |
| Seed | 42 | 42 | 42 |
| Scored on | The 645 validation photos shrunk to 512 px | The 645 validation photos at full size, last epoch | Same as R1 |
| GPU time | n/a | 7.2 h | 6.6 h |

- **The losses, in plain words:**
  - Cross-entropy grades every pixel's class.
  - Dice grades how well the predicted shapes overlap the true ones.
  - Focal Tversky counts a missed pixel of a class (β 0.7) more heavily than a false alarm (α 0.3), and puts more weight on the hard pixels (γ 2.0).
  - Lovász is a smooth stand-in for IoU itself, so the model trains on something close to the score it's judged by.
- **Copy-paste** pastes cut-outs of damaged and destroyed buildings onto training photos.

Sources:
- the configs: [R1](Champion_Task/R1-results/d4_R1/config.json), [R11](Champion_Task/R11-results/d4_R11/config.json);
- the notebook: [d4-champion-model-R11.ipynb](Champion_Task/d4-champion-model-R11.ipynb);
- the baseline: [Ablation_Study_Reference_and_QA_Prep.md §1](Ablation_Study_Reference_and_QA_Prep.md#1-baseline-configuration--segmentation-model-1ipynb).

### 3.2 The first sprint: one change each from the CSE499A baseline (13 Oct)

Each team member changed one thing at a time. Scored on the 645 validation pairs, from each notebook's saved output.

> **Not directly comparable across groups:** the A runs trained for only 10 epochs, the B and C runs were scored on photos shrunk to 512 px, and the D runs on random crops. D4 (§3.3) rescored everything under one protocol.

| Run | Who | Change from the baseline | mIoU | Damaged IoU | Destroyed IoU | Note |
|---|---|---|---|---|---|---|
| **B1** | n/a | **The CSE499A baseline** (§3.1) | **0.4619** | 0.2636 | **0.1658** | Destroyed recall 0.661, destroyed precision 0.18 |
| A1 | Aryan | 10-epoch reference, every photo equally often | 0.3978 | 0.1831 | 0.0898 | 10 epochs |
| A2 | Aryan | Sampler: photos with destroyed pixels drawn 10×, damaged 5× | 0.4051 | 0.1783 | 0.1017 | 10 epochs |
| A3 | Aryan | Copy-paste of damaged and destroyed buildings (bank from training photos only) | 0.4017 | 0.1783 | 0.0949 | 10 epochs |
| B2 | Tamanna | U-Net++ | 0.4405 | 0.2458 | 0.1307 | Batch 8 |
| B3 | Tamanna | U-Net++ with scSE attention | 0.4367 | 0.2311 | 0.1252 | Batch 8 |
| B4 | Tamanna | DeepLabV3+ | 0.4052 | 0.1935 | 0.0923 | Highest destroyed recall (0.761), but destroyed precision 0.095 |
| B5 | Tamanna | MA-Net | 0.2314 | 0 | 0 | Predicted background everywhere |
| C2 | Noman | Focal Tversky 0.3 / 0.7 / 2.0 | 0.5181 | 0.3306 | 0.2568 | The sprint's biggest single gain |
| C3 | Noman | Focal Tversky 0.25 / 0.75 / 1.33 | 0.5203 | 0.3333 | 0.2727 | |
| C4 (sprint run)* | Noman | Focal Tversky, then + Lovász for the last 8 epochs | 0.5233 | 0.3326 | 0.2722 | |
| **C5** | Noman | C4 (sprint run) with a ResNet-50 encoder | **0.5296** | **0.3372** | **0.2790** | The sprint's best |
| C6 | Noman | C4 (sprint run) with an EfficientNet-B4 encoder | 0.5257 | 0.3355 | 0.2725 | 36% slower |
| D1b | Ridita | Random 512 px crops (batch 16) | 0.4452 | 0.2628 | 0.1070 | Scored on random crops |
| D1b + TTA | Ridita | Same, with TTA | 0.4540 | 0.2750 | 0.1222 | |
| D1c | Ridita | Random 768 px crops (batch 8) | 0.4757 | 0.2904 | 0.1768 | |
| D1c + TTA | Ridita | Same, with TTA | 0.4902 | 0.3192 | 0.1953 | |
| D3 | Ridita | Another 768 px model | 0.4824 | 0.3020 | 0.1857 | |
| D3 + TTA | Ridita | Same, with TTA | 0.4864 | 0.3044 | 0.1946 | |

\* "C4 (sprint run)" is Noman's run C4 from the sprint. It is a different thing from **C4, the damage map** the system uses now (§3.6), which was candidate 4 in the E7 step 2c choice.

Rescored under one protocol, the B-series reproduces these numbers ([E0](Champion_Task/E0-results/d4_E0/D4_E0_rescored.csv)). With TTA, B1 rises to 0.4689 / 0.1763.

`UPDATE.md` and [Project_Guide.md §7.1](Project_Guide.md) give B1's destroyed IoU as 0.152. The notebook's saved output and E0's rescore both give **0.1658**, which is the figure used here (see the errata in [Ablation_Study_Reference_and_QA_Prep.md §8](Ablation_Study_Reference_and_QA_Prep.md)).

Source: [Ablation_Study_Reference_and_QA_Prep.md §4](Ablation_Study_Reference_and_QA_Prep.md#4-per-member-results-notebook-verified).

### 3.3 The D4 runs: one change each from R1 (validation, all 645 pairs, 18 Oct)

Every run uses R1's recipe (§3.1) with the one change listed. All runs use the same split and the same scoring: full-size photos, last epoch, one confusion matrix over the whole set.

| Run | Change from R1 | mIoU | Damaged IoU | Destroyed IoU | Destroyed recall | mIoU, TTA | Destroyed IoU, TTA | GPU-h |
|---|---|---|---|---|---|---|---|---|
| R1 | The reference (seed 42) | 0.5374 | 0.3578 | 0.2686 | 0.467 | 0.5440 | 0.2822 | 7.2 |
| R1b | R1 repeated, same seed | 0.5427 | 0.3602 | 0.2796 | 0.482 | 0.5452 | 0.2832 | 7.3 |
| R1s7 | R1 with seed 7 | 0.5402 | 0.3542 | 0.2815 | 0.486 | 0.5443 | 0.2839 | 6.5 |
| R2 | Copy-paste of destroyed buildings | 0.5369 | 0.3564 | 0.2681 | 0.432 | 0.5415 | 0.2676 | 6.5 |
| R3 | Focal Tversky 0.25 / 0.75 / 1.33 | 0.5402 | 0.3635 | 0.2790 | 0.507 | 0.5444 | 0.2845 | 6.2 |
| R4 | U-Net++ (batch 4, two steps per update) | 0.5267 | 0.3416 | 0.2551 | 0.464 | 0.5324 | 0.2628 | 20.1 |
| R5 | Sampler (destroyed 10×, damaged 5×) | 0.5354 | 0.3460 | 0.2898 | 0.524 | 0.5391 | 0.2917 | 6.2 |
| R8 | Stronger augmentation (colour shifts, contrast, elastic and grid warps, cut-outs) | 0.5342 | 0.3498 | 0.2703 | 0.452 | 0.5374 | 0.2714 | 6.3 |
| R9 | Sampler + copy-paste | 0.5373 | 0.3471 | 0.2921 | 0.500 | 0.5440 | **0.3001** | 6.1 |
| R10 | Sampler + R3's loss settings | 0.5345 | 0.3433 | 0.2891 | 0.520 | 0.5406 | 0.2969 | 6.7 |
| R9s7 | R9 with seed 7 | 0.5382 | 0.3500 | 0.2847 | 0.503 | 0.5453 | 0.2941 | 6.4 |

Two recipes averaged over their seeds, with TTA:
- **R1's recipe** (R1, R1b, R1s7): mIoU 0.5445, destroyed IoU 0.2831.
- **R9's recipe** (R9, R9s7): mIoU 0.5447, destroyed IoU 0.2971.

So no single change beat R1 beyond the seed noise. R9's 0.3001 passed 0.30 on one seed only, and its seed-7 repeat gave 0.2941. That ended fine-tuning of the after-only U-Net and led to the structural changes below.

Source: [Ablation_Study_Reference_and_QA_Prep.md §7](Ablation_Study_Reference_and_QA_Prep.md#7-pre-d4-ablations-and-the-champion-model), each run's CSV in `Champion_Task/R*-results/`.

### 3.4 Before-and-after input: R11, its seed repeat, and more xBD data (validation, all 645 pairs)

R11 is R5's recipe (the sampler, no copy-paste) with the before-photo added as three more input channels. It lets the model compare each building with how it looked before the disaster.

| Run | Change | mIoU | Damaged IoU | Destroyed IoU | Destroyed recall | mIoU, TTA | Damaged IoU, TTA | Destroyed IoU, TTA | GPU-h |
|---|---|---|---|---|---|---|---|---|---|
| R11 | Before-photo added (6 channels), seed 42 | 0.5811 | 0.3828 | 0.2911 | 0.388 | 0.5875 | 0.3956 | 0.2965 | 6.6 |
| R11s7 | R11 with seed 7 | 0.5867 | 0.4006 | 0.2869 | 0.374 | 0.5913 | 0.4081 | 0.2928 | 6.8 |
| R12 | R11 + 1,619 extra xBD tiles (8,021 destroyed buildings) | 0.5820 | 0.3894 | 0.2898 | 0.384 | 0.5883 | 0.3997 | 0.2945 | 6.4 |

- **mIoU** rose by about 0.044 over the after-only U-Nets: 0.5875 against R9's 0.5440, both with TTA.
- **Where it misses, it misses less badly.** Only 28% of R11's missed destroyed pixels are called background, against 58% for R9. Mistaking a destroyed building for empty ground is the worst kind of miss.
- **Destroyed IoU did not rise** on validation.
- **Extra xBD tiles (R12) changed nothing** beyond noise: +0.007 destroyed IoU on the xBD photos, −0.002 on the others ([E4](Champion_Task/E4-results/E4/README.md)).

Sources: [R11](Champion_Task/R11-results/d4_R11/D4_R11.csv), [R11s7](Champion_Task/R11s7-results/d4_R11s7/D4_R11s7.csv), [R12](Champion_Task/R12-results/d4_R12/D4_R12.csv), [E5](Champion_Task/E5-results/E5/README.md).

### 3.5 Find-then-grade: find each building, then grade it

A different approach from the U-Net. It works one building at a time instead of one pixel at a time.

1. **Find.** SAM 3 (Meta's Segment Anything Model 3) draws an outline around every object that matches a text prompt. It has 841 million parameters and runs in fp16 on a T4.
   - It is given the prompt "building" on the before-photo, cut into four quarters so that small buildings appear larger.
   - Each outline counts as one building.
2. **Grade.** A grader we trained decides each building's damage.
   - **What it is:** a Siamese ResNet-18, meaning two copies of one small image network. One reads the before-crop, the other the after-crop, and their features are compared.
   - **What it reads:** a 128 × 128 px crop of the before-photo and of the after-photo around the building, with a 32 px margin.
   - **What it outputs:** intact, damaged, destroyed, or not a building.
   - **What it was trained on:** SAM 3's outlines on 5,218 training images. Its epoch and its per-class score offsets were chosen on 580 held-out training images.
   - **Seeds:** three copies were trained, with seeds 42, 43 and 44. The file is about 45 MB.
3. **Map.** Each outline is filled with its grade, giving a pixel map that is scored like the U-Nets' maps.

How it got there (validation):

| Step | What changed | Destroyed IoU (mIoU) | Verdict | Source |
|---|---|---|---|---|
| R16 | First grader (96 px crops, equal class shares) | 0.261 at best | Not kept: calls too many intact buildings damaged | [R16](Champion_Task/R16-results/) |
| R16b | Grades corrected by the real class shares, no retraining | 0.274 (0.585) | Not kept | [R16b](Champion_Task/R16b-results/) |
| R16c step 1 | A perfect grader on the same outlines: the ceiling | 0.614 (0.766) | The grader is the weak part, not the finding | [step 1](Champion_Task/R16c-results/step1/README.md) |
| R16c step 2 | Stronger grader (128 px crops, 20 epochs, score offsets) plus R11's building pieces that SAM 3 missed | 0.316 / 0.311, two seeds, all 645 | Kept | [step 2](Champion_Task/R16c-results/step2/README.md) |
| R16c step 3 | Step 2 with R11s7's pieces | 0.309 / 0.301 | Holds on a second U-Net seed | [step 3](Champion_Task/R16c-results/step3/README.md) |
| R16c step 5 | Grader trained on SAM 3's outlines; SAM 3's outlines only | Clean: 0.3161 / 0.3051 | Passes on clean data | [step 5](Champion_Task/R16c-results/step5/README.md) |
| R16c step 5b | Third grader seed (44) | Clean: 0.2982; mean of three **0.3065** | Goal 1 met on the mean, narrowly | [step 5b](Champion_Task/R16c-results/step5b/README.md) |
| R16c step 6 | Crops aligned between the two photos | 0.3048 against 0.3066 | No help | [step 6](Champion_Task/R16c-results/step6/README.md) |
| R16c step 7 | Small buildings' crops enlarged 2× by super-resolution (Swin2SR, Real-ESRGAN) before grading | 0.3025 and 0.3006 against 0.3066 | Worse, beyond noise | [step 7](Champion_Task/R16c-results/step7/README.md) |
| R16c step 8 | A smaller penalty on the destroyed score | C4 falls from 0.3501 to 0.2287 with no penalty | Keep today's penalty | [step 8](Champion_Task/R16c-results/step8/README.md) |

**The graders on the true buildings** (macro F1, the average over classes of the F1 score, which balances finding a class's buildings against being right when calling it):
- validation: 0.7367, 0.7303 and 0.7540 for seeds 42, 43 and 44;
- test: 0.6979, 0.6830 and 0.6860.

**The grader against our 7B on 300 true validation buildings** ([L0b](Champion_Task/L0b-results/L0b/README.md), [L0b step 2](Champion_Task/L0b-results/step2/README.md)). Each model was shown one building and asked its grade.

| Grader of the building | Right of 300 |
|---|---|
| Our Siamese grader (seed 42) | **212** |
| Our 7B as it is (vision part frozen in training): called 298 of the 300 intact | 100 |
| Our 7B with all 32 vision blocks adapted (L0b) | 176 (but 86 destroyed right, against the grader's 66) |
| The two combined, rule A / rule B | 201 / 211 (no better than the grader alone: p = 0.15 / 1.0; rule A corrected 10 Dec from a reported 207) |

### 3.6 The four damage maps, on clean validation and on the unseen test pairs

**The candidates for mixing the two methods** (605 clean validation pairs; E7 step 2c, the rule fixed before the run). Destroyed IoU is the mean of the three grader seeds.

| Map | mIoU | Destroyed IoU | Building IoU |
|---|---|---|---|
| R9 alone, after-only U-Net, TTA | 0.5402 | 0.2874 | 0.5905 |
| R11 alone, before-and-after U-Net, TTA | 0.5805 | 0.2692 | **0.7429** |
| Find-then-grade alone | 0.5474 | 0.3068* | 0.6307 |
| C1: R11 grades SAM 3's outlines | 0.5304 | 0.2139 | 0.6272 |
| C2: the grader decides building or not, R11 decides the class | 0.5307 | 0.2125 | 0.6307 |
| C3: blend of the two maps, weight 0.25 / 0.5 / 0.75 | 0.5314 / 0.5410 / 0.5559 | 0.2135 / 0.2391 / 0.3097 | 0.6293 / 0.6314 / 0.6321 |
| **C4: R11 on xBD photos, find-then-grade on the others** | **0.5881** | **0.3501** | 0.6822 |

\* 0.3068 uses seed 43's rebuilt score (0.3063). Step 5b's 0.3065 uses its published score (0.3051). The gap is explained in [E5's note](Champion_Task/E5-results/E5/README.md).

**Why C4 works:** R11 does well on xBD photos, the source of 560 of the 645 validation pairs and of most of its training. It does badly on the other sources. On the Turkey earthquake's test pairs its destroyed IoU is 0.0867, while find-then-grade holds up there (0.3231).

**Once on the 2,007 clean test pairs** (E7 step 2 and step 2c; nothing was tuned on these pairs):

| Map | mIoU | Intact IoU | Damaged IoU | Destroyed IoU | Building IoU | Destroyed precision | Destroyed recall | Destroyed IoU, Turkey | Destroyed IoU, without Turkey |
|---|---|---|---|---|---|---|---|---|---|
| R11, single view | 0.5613 | 0.6320 | 0.2869 | 0.3848 | 0.6869 | 0.5395 | 0.5730 | 0.0822 | 0.4548 |
| R11, TTA | **0.5721** | **0.6407** | **0.3057** | 0.3984 | **0.6944** | 0.5631 | **0.5766** | 0.0867 | **0.4672** |
| Find-then-grade, seed 42 | 0.5179 | 0.4888 | 0.2513 | 0.4055 | 0.5395 | 0.6387 | 0.5262 | 0.3446 | 0.4230 |
| Find-then-grade, seed 43 | 0.5121 | 0.4778 | 0.2460 | 0.3983 | 0.5405 | 0.6416 | 0.5123 | 0.3299 | 0.4189 |
| Find-then-grade, seed 44 | 0.5087 | 0.4908 | 0.2516 | 0.3657 | 0.5447 | 0.5091 | 0.5650 | 0.2954 | 0.3896 |
| Find-then-grade, mean of three | 0.5129 | 0.4858 | 0.2496 | 0.3898 | 0.5416 | 0.5965 | 0.5345 | 0.3231 | 0.4105 |
| C4 (first version, 19 Nov) | 0.5555 | n/a | n/a | 0.4296 | 0.6221 | 0.5859 | 0.6181 | 0.3231 | 0.4610 |
| C4, three graders averaged (E8, 2 Dec) | 0.5603 | n/a | n/a | 0.4379 | 0.6233 | 0.5951 | 0.6239 | 0.3554 | 0.4609 |
| **C4, three graders that see more, averaged** (R16c step 9, since 2 Dec) | 0.5657 | n/a | n/a | **0.4477** | 0.6237 | 0.6029 | 0.6350 | 0.3760 | 0.4686 |
| A perfect grader on SAM 3's outlines (the ceiling) | 0.6648 | 0.5341 | 0.6092 | 0.5898 | 0.5457 | 0.8556 | 0.6550 | 0.6965 | 0.5626 |

- **C4 against R11:** +0.0312 destroyed IoU. In 10,000 redraws of the test pairs, the middle 95% of the gain runs from +0.0075 to +0.0569, and 99.4% of redraws show a gain.
- **The grading, improved twice on 2 Dec, each step picked on validation and confirmed once on the test pairs:** the three graders averaged per building (E8) add +0.0084 (middle 95% of redraws +0.0047 to +0.0124); three graders that see 96 px of each building's surroundings (ResNet-50, 160 px crops) add +0.0098 more (+0.0013 to +0.0195). Sources: [E8](Champion_Task/E8-results/README.md), [R16c step 9](Champion_Task/R16c-results/step9/compare/README.md).
- **C4 against find-then-grade:** +0.0397, with a middle 95% of +0.0265 to +0.0545, and 100% of redraws show a gain.
- **R11 is still best at finding buildings** (building IoU 0.6944) and has the highest mIoU. C4 gives up some of both to find more destroyed buildings outside xBD.
- Step 2c reports only the four columns shown for C4.
- For the find-then-grade mean on Turkey, step 2c prints 0.3231 and E7 step 2's table 0.3233.

Sources: [E5](Champion_Task/E5-results/E5/README.md), [E7 step 2](Champion_Task/E7-results/step2/README.md), [E7 step 2c](Champion_Task/E7-results/step2c/README.md).

### 3.7 The building finders: SAM 3 against the small EfficientSAM3 models

The small models were tested to see whether the finding step could run without a big GPU. 605 clean validation pairs, prompt "building", on the before-photo cut into four quarters.

| Finder | Parameters | File | Time per photo on a T4, fp16: whole / four quarters | Peak GPU memory | Building IoU (four quarters) |
|---|---|---|---|---|---|
| **SAM 3** | 841 M | 3,450 MB | 0.54 s / 2.11 s | 4.07 GB | **0.6302** (0.4821 on the whole photo) |
| EfficientSAM3 EV-M | 97 M | 468 MB | 0.14 s / 0.59 s | 1.15 GB | 0.0103 |
| EfficientSAM3 RV-M | 101 M | 482 MB | 0.16 s / 0.63 s | 1.17 GB | 0.0173 |
| EfficientSAM3 TV-M | 104 M | 493 MB | 0.18 s / 0.71 s | 1.19 GB | 0.0541 |
| For scale: R9, a U-Net with TTA | 33 M | 130 MB | n/a | n/a | 0.5905 |

As we ran them, the small models are not usable. That may be our fault rather than the models'.
- **The follow-up check** ([L4b](Champion_Task/L4b-results/L4b/README.md)) ran them on the repository's own example photo. Not every model found the dog and the person in it.
- **So our setup is likely broken**, and the near-zero scores say nothing final about EfficientSAM3 until that is fixed.
- **Either way, SAM 3 stays the finder.**

Sources: [L4](Champion_Task/L4-results/L4/README.md), [L4b](Champion_Task/L4b-results/L4b/README.md).

### 3.8 Every number format of the U-Nets: full precision, ONNX, 8-bit, in a browser

**On a 4-thread processor with no GPU** (Kaggle's Intel Xeon at 2.20 GHz, standing in for a field laptop). Scored on the 645 validation pairs without TTA. Time is the median of three runs per photo on 50 photos.

| Model | Format | File | Time per photo | mIoU | Destroyed IoU | Destroyed IoU lost | Usable (lost under 0.01)? |
|---|---|---|---|---|---|---|---|
| R9 (after-only) | PyTorch FP32 | 130.4 MB | 4,632 ms | 0.5373 | 0.2921 | 0 | the reference |
| R9 | ONNX FP32 | 130 MB | 2,707 ms (2,289 in L1b's session) | 0.5373 | 0.2921 | 0 | yes |
| R9 | ONNX INT8, dynamic (ranges measured while running) | 32.7 MB | 15,468 ms | 0.5358 | 0.2897 | 0.0024 | accurate, but 6× slower than FP32 |
| R9 | ONNX INT8, static, every layer in 8 bits | 33.1 MB | 1,801 ms | 0.5251 | 0.2817 | 0.0104 | no |
| R9 | ONNX INT8, static, keep 1+1 in FP32 | 33.1 MB | 1,651 ms | 0.5363 | 0.2918 | 0.0003 | yes |
| R9 | **ONNX INT8, static, keep 1+3 in FP32** | **33.1 MB** | **1,601 ms** | 0.5363 | 0.2918 | **0.0003** | **yes: R9's edge model** |
| R11 (before-and-after) | ONNX FP32 | 130 MB | 2,364 ms | 0.5811 | 0.2911 | 0 | the reference |
| R11 | ONNX INT8, static, keep 1+1 in FP32 | 33.1 MB | 1,835 ms | 0.5801 | 0.2897 | 0.0014 | yes |
| R11 | **ONNX INT8, static, keep 1+3 in FP32** | **33.2 MB** | **1,751 ms** | 0.5801 | 0.2897 | **0.0014** | **yes: R11's edge model** |

On the 605 clean pairs, R11's 8-bit file scores 0.5733 / 0.2630, against 0.5742 / 0.2641 in FP32: a loss of 0.0011.

**In a web browser** (24 Oct, R9's 8-bit file from L1b, one 1024 px photo, a PC with 20 threads). It is timed on the first run, then on later runs.

| Model and engine | Chrome | Edge | Same class as the native run |
|---|---|---|---|
| INT8 (33 MB), WebAssembly | 3.3–4.0 s, then 2.1–4.8 s | 4.8–6.4 s, then 3.3–5.5 s | 100% of pixels |
| FP32 (130 MB), WebAssembly | 3.5–5.0 s, then 3.9–6.5 s | 4.6–5.9 s, then 3.7–4.3 s | 100% |
| FP32, WebGPU | 4.8–5.6 s, then 1.2–1.7 s | 3.4–3.8 s, then 1.0–1.3 s | 100% |
| INT8, WebGPU | failed | failed | n/a |

INT8 on WebGPU fails because ONNX Runtime Web 1.20.1 can't run one 8-bit operation. R11's 8-bit file hasn't been timed in a browser yet (§6).

Sources: [L1](Champion_Task/L1-results/L1/README.md), [L1b](Champion_Task/L1B-results/L1b/README.md), [L1c](Champion_Task/L1C-results/L1c/README.md), [T3 browser test](Champion_Task/T3-browser-test/README.md).

### 3.9 The DisasterM3 paper's segmentation, for scale only

The paper's Table 3 scores a different task: **referring segmentation**. A VLM is given a sentence (for example, asking for the intact buildings within 100 m of the lava) and outlines what it describes. It is scored by mIoU over those outlines, not by our four-class pixel map, so these numbers **can't be compared with ours**.

| Model (the paper's) | mIoU | cIoU | Building | Road |
|---|---|---|---|---|
| LISA-7B, untrained | 27.5 | 22.1 | 25.0 | 11.9 |
| LISA-7B, fine-tuned on DisasterM3 | 44.8 | 43.7 | 41.2 | 27.6 |
| PSALM-1.3B, untrained | 9.7 | 6.3 | 10.2 | 2.6 |
| PSALM-1.3B, fine-tuned on DisasterM3 | **50.5** | **44.5** | **49.1** | **30.5** |
| HyperSeg-3B, untrained | 16.6 | 14.5 | 17.0 | 7.5 |
| GeoPixel-7B (a remote-sensing model), untrained | 14.3 | 14.2 | 18.1 | 8.5 |

Colour-photo setting, in %. Source: the DisasterM3 paper, Table 3 ([arXiv:2505.21089](https://arxiv.org/abs/2505.21089)).

### 3.10 Added 10–12 Dec: future-work tests of the damage map

Each test had its pass rule written before its run. The map tests were scored on the 605 clean validation pairs; the test pairs were not used unless the table says so. **The reference is E9**, today's hybrid map with step 9's three graders: destroyed IoU **0.3905** on clean validation. To replace a grader, a candidate had to beat E9 by at least +0.005 destroyed IoU while losing at most 0.01 mIoU.

| Item | What it tried | Result | Verdict | Source |
|---|---|---|---|---|
| D1a | The 3B's vision encoder, frozen, with a small head trained as the building grader | Alone 0.3015; with E9's graders 0.3685. Sharper photos: 0.150 against E9's 0.345 | Fails; E9 stays | [D1 README](Future_Work/D1_vlm_grader/README.md) |
| D1c | The same with our 7B's vision encoder, frozen | Alone 0.3164; with E9 0.3717 | Fails | [D1 README](Future_Work/D1_vlm_grader/README.md) |
| D1b | The 3B's vision encoder fine-tuned with LoRA as the grader (3 seeds) | Grades on held-out buildings 0.618 to 0.625 IoU (E9's ResNet-50s 0.626 to 0.631); alone 0.3380; with E9 **0.3848** | Fails, but level with E9 within noise | [D1 README](Future_Work/D1_vlm_grader/README.md) |
| D5 | A graph network that grades each building with its neighbours (8 nearest within 64 px), 3 seeds | With E9 0.3722 (−0.018); a version with no edges −0.016, so the neighbours add nothing | Fails; E9 stays | [D5 README](Future_Work/D5_neighbour_graph_grader/README.md) |
| D8 (a) | Microsoft's open building footprints as the "find" step in place of SAM 3 | Building IoU 0.438 against SAM 3's 0.507 on the same 433 test pairs (rule: within 0.05). A shift check shows the footprints sit 2 to 3 m off the photos | Fails | [D8 README](Future_Work/D8_open_footprints/README.md) |
| D8 (a2) | The same footprints, each pair's shifted (up to ±10 px) onto SAM 3's before-photo outlines, never the truth | **0.548** against SAM 3's 0.507 (same rule); shifted onto the after-photo's edges instead, 0.490. 192 of 433 shifts at the search edge | Passes | [D8 README](Future_Work/D8_open_footprints/README.md) |
| D8 (b) | Footprints shifted onto the after-photo, each graded by step 9's grader with the before-crop removed (3 seeds), against the after-only U-Net (R9, TTA) on the 375 clean validation pairs with coordinates | Destroyed IoU 0.265 against R9's 0.365, mIoU 0.536 against 0.587; worst on the wildfires, whose footprints postdate the fires | Fails; R9 stays the fallback without a before-photo; test not used | [D8 README](Future_Work/D8_open_footprints/README.md) |
| A2 | A routing rule that learns which photos find-then-grade helps | Only 21 clean validation pairs from the 8 non-xBD events: not enough to choose a rule | No rule chosen; today's routing stays | [A2 README](Future_Work/A2_routing_rule/README.md) |
| A3 | Mark buildings the three graders disagree on ("needs a look") | Marked buildings graded right 58.5% against 91.8% for the rest (validation); 62.8% against 92.0% (test, once) | Passes all three rules; for the site | [A3 README](Future_Work/A3_needs_a_look/README.md) |
| D2a | The 3B's vision encoder, frozen, as the damage map's encoder (a dense change map, R11's recipe, 15 epochs, 3 seeds) | Alone: destroyed IoU 0.363 / 0.354 (seeds 42 / 7) against R11's 0.269, mIoU 0.604 / 0.603 against 0.581; the gain is all on the sharper photos (Turkey 0.34 against 0.00). In the hybrid in R11's place: 0.387 / 0.388 against E9's 0.3905 | Step 1 passes, step 2 fails: E9 stays; test not used | [D2 README](Future_Work/D2_vlm_change_backbone/README.md) |
| D2b | The same encoder fine-tuned with LoRA (rank 16, all 32 blocks' attention), warm-started from D2a's decoder, 3 epochs, 2 seeds | Alone: destroyed IoU 0.367 / 0.368 against R11's 0.269, mIoU 0.611 / 0.613; +0.009 over D2a on average (inside the 0.013 seed noise), nothing on xBD photos (0.429 / 0.434 against R11's 0.436). In the hybrid: 0.387 / 0.390 against E9's 0.3905 | Step 1 passes, step 2 fails: E9 stays; test not used | [D2 README](Future_Work/D2_vlm_change_backbone/README.md) |

**Drone photos** (the after-only U-Net fine-tuned on RescueNet; bars 0.47 building IoU and 0.23 destroyed IoU, fixed before A1):

| Item | What it tried | Result | Verdict | Source |
|---|---|---|---|---|
| B1 | A steadier epoch rule and three seeds, on A3's 436 held-out photos of unseen ground | Building IoU 0.543, destroyed IoU 0.399 (mean of 3 seeds) | Passes, as a second look at the same zone | [B1 README](Future_Work/B1_drone_epoch/README.md) |
| B2 | B1's three models on a new storm: FloodNet's test photos of Hurricane Harvey, no further training | Building IoU 0.609 and 0.557 pass, seed 42 0.286 fails (false alarms on wet ground); mean 0.484; R9 0.527. About half of the undamaged buildings called damaged (R9: 8%) | Does not transfer on every seed | [B2 README](Future_Work/B2_drone_new_storm/README.md) |

**What changed in the system:** nothing. E9 stays the grader, today's routing stays, SAM 3 stays the finder. A3's marking goes to the site.

---

## 4. Vision-language models

### 4.1 Which models, and how each was made

All of ours are Qwen2.5-VL models, a VLM family released by Alibaba's Qwen team.

**How our models were trained.** We train with **LoRA**: a small add-on of extra weights (an "adapter"), trained in place of the whole model, on the language part only. During training the base model is held in 4 bits (NF4), which is what **QLoRA** means. Afterwards the adapter is merged into the base model's weights, which are then stored in fp16.

| Model | Made by | Starting model | Training | Training data | Photo size when answering | Where it's stored |
|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B, untrained | Qwen team; the paper's scores | n/a | None for disasters | General images and text | Qwen's default (full size) | n/a |
| Qwen2.5-VL-7B, untrained | Qwen team; the paper's scores | n/a | None for disasters | General images and text | Full size | n/a |
| DisasterM3's fine-tuned 7B | The paper's authors; the paper's scores | Qwen2.5-VL-7B | Fine-tuned by the authors on their training set | DisasterM3's Instruct set: 92,968 question-answer pairs, colour and radar | Full size | n/a |
| **Our first 7B** (CSE499A) | Abrar | Qwen2.5-VL-7B-Instruct | QLoRA: LoRA rank 64, alpha 16, dropout 0.05; learning rate 2e-4, cosine; 1 epoch; 256 examples per update (two T4s × 128) | DisasterM3's Instruct set | Trained at 256–512 × 28 × 28 pixels (about 616 px); scored at full size (1036 px) | `AbrarAlam/disasterm3-qwen2.5vl7b-mergedFP` (fp16) |
| **Our 7B** (L0 step 2, kept 28 Oct) | Abrar | Our first 7B | A new LoRA adapter on top (rank 64, alpha 16), same recipe, 28 updates | 7,018 examples: disaster type (1,627) and relational reasoning (1,882), plus an equal replay of the other tasks | Trained and scored at full size (up to 1036 px) | `AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP` (fp16) |
| **Our 3B (b), soft labels** | Abrar | Qwen2.5-VL-3B-Instruct | QLoRA, the 7B's recipe (rank 64, alpha 16, learning rate 2e-4, cosine, 256 per update, 1 epoch, 208 updates). Loss: half the usual loss on the right answer, half matching our 7B's top-20 next-word probabilities | 53,032 training examples (the 501 held-out after-photos left out); the 7B's probabilities on the 38,271 checkable ones | At most 602,112 pixels (756 px for a 1024 px photo) | Adapter `AbrarAlam/disasterm3-qwen25vl3b-l2`, folder `b/final` |
| **Our 3B (c), the 7B's checked answers** | Abrar | Qwen2.5-VL-3B-Instruct | QLoRA, the same recipe (211 updates); the usual loss only | 53,838 examples: the same 53,032, of which 1,079 use our 7B's own worded answer (kept only where its final answer was right), plus 806 multiple-choice examples (building counting 483, road damage 253, relational 70, with the benchmark's options, answered right by our 7B) | 756 px | Adapter `AbrarAlam/disasterm3-qwen25vl3b-l2`, folder `c/final`; versions in fp16, NF4 and Q4_K_M (§4.4) |

"Distilled" means the 3Bs learned from our 7B (their teacher): (b) from its probabilities, (c) from its checked answers.

Sources: [first 7B's training notebook](../support/Abrar/Implementation_DisasterM3/train_qwen_disasterm3_ddp.ipynb), [L0 step 2 training](Champion_Task/L0-step2-results/train-session1/L0S2-train/README.md), [3B (b)](Champion_Task/L2-step2-results/train-b-session8/L2S2-b/README.md), [3B (c)](Champion_Task/L2-step2-results/train-c-session6/L2S2-c/README.md), the 7B's [checked answers](Champion_Task/L2-step1-results/new-teacher/L2S1-new-teacher/README.md), [multiple-choice examples](Champion_Task/L2-step1-results/options-rerun/L2S1c/README.md) and [soft labels](Champion_Task/L2-step1-results/soft-labels/L2S1b/README.md).

### 4.2 The six tasks: every 7B and 3B (all 10,675 colour-photo questions)

Accuracy in %. Our rows are greedy, and our 3B rows use the overflow fix (24 Nov, §4.4). The paper's rows are the paper's own numbers from its own runs. "Format" is the precision each model ran in when it was scored.

| Model | Format when scored | DTR | BBR | BDC | DRE | DSR | ORR | **Mean of six** |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B, untrained (paper) | n/a | 56.10 | 5.70 | 29.90 | 21.20 | 30.80 | 13.80 | 26.25 |
| Our 3B (b), soft labels | fp16, one T4 | 63.74 | **21.98** | 19.93 | 27.57 | 36.92 | 24.71 | 32.47 |
| **Our 3B (c), the 7B's answers** | fp16, one T4 | 62.04 | 16.65 | **49.79** | 46.63 | 35.38 | 51.98 | **43.74** |
| **Our 3B (c), 4 bits** | NF4, one T4 | 63.17 | 16.55 | 48.17 | **48.72** | 34.63 | **55.71** | **44.49** |
| Qwen2.5-VL-7B, untrained (paper) | n/a | 66.60 | 4.70 | 34.20 | 29.30 | 28.30 | 23.90 | 31.17 |
| Our first 7B (CSE499A) | fp16, two T4s | 75.64 | 20.94 | 30.09 | 32.39 | 40.06 | 31.12 | 38.37 |
| Our 7B (L0 step 2) | fp16, two T4s | 76.77 | 19.99 | 30.31 | 33.03 | **40.46** | 34.62 | 39.20 |
| DisasterM3's fine-tuned 7B (paper) | n/a | **83.60** | 21.50 | 34.30 | 29.40 | 37.70 | 36.20 | 40.45 |

**The gaps that matter, in points** (mean of six):

| Comparison | Mean of six | Where the gap is |
|---|---|---|
| 3B (c) − untrained 3B | +17.49 | Largest on relational reasoning (+38.18) and road damage (+25.43) |
| 3B (c) − 3B (b) | +11.27 | (c) far ahead on counting (+29.86) and relational reasoning (+27.27); (b) ahead on bearing bodies (+5.33) |
| 3B (c) − our 7B (its teacher) | +4.54 | The 3B ahead on counting (+19.48), relational reasoning (+17.36) and road damage (+13.60); behind on disaster type (−14.73), scene (−5.08) and bearing bodies (−3.34) |
| 3B (c), 4 bits − fp16 | +0.75 | No difference beyond chance (below) |
| Our 7B − untrained 7B | +8.03 | Ahead everywhere except counting (−3.89) |
| Our 7B − DisasterM3's fine-tuned 7B | −1.25 | Behind on disaster type (−6.83) and counting (−3.99); ahead on road damage (+3.63) and scene (+2.76) |

**Question by question** (exact McNemar, over all six tasks' questions):

| A against B | Only A right | Only B right | A − B, points | p |
|---|---|---|---|---|
| 3B (c) against 3B (b) | 2,428 | 912 | +14.20 | < 10⁻¹⁰⁰ |
| 3B (c) against our 7B | 1,732 | 852 | +8.24 | < 10⁻⁶⁰ |
| 3B (c), 4 bits against fp16 | 439 | 439 | 0.00 | 1.0 |
| Our 7B against our first 7B | 158 | 115 | +0.40 | 0.011 |

The points here are over all questions pooled, so they differ from the mean-of-six gaps above.

Caveats:
- Our 3Bs read photos at 756 px, every other model at full size.
- The paper's rows can't be tested question by question, because we only have its percentages.

Source: [the comparison](Champion_Task/L2-step4-results/full/comparison/README.md), from [L0 step 1](Champion_Task/L0-step1-results/L0S1/README.md), [L0 step 2](Champion_Task/L0-step2-results/new-partA/L0S2/README.md), [L2 run 5](Champion_Task/L2-step4-results/full/L2S4/README.md), [L3](Champion_Task/L3-results/full/L3/README.md) and the paper's Table 2.

### 4.3 Every model in the paper's Table 2, beside our best two

The paper's own numbers (accuracy in %, colour-photo questions), one decimal as printed; ours to two decimals. The mean of six is recomputed from the six tasks to two decimals, as for our rows. Sorted by the mean of six.

| Model | Kind | DTR | BBR | BDC | DRE | DSR | ORR | Mean of six |
|---|---|---|---|---|---|---|---|---|
| **Our 3B (c), 4 bits** | ours, distilled | 63.17 | 16.55 | 48.17 | **48.72** | 34.63 | 55.71 | **44.49** |
| **Our 3B (c), fp16** | ours, distilled | 62.04 | 16.65 | **49.79** | 46.63 | 35.38 | 51.98 | 43.74 |
| GPT-4.1 | commercial | 79.6 | 7.2 | 25.5 | 25.0 | **52.4** | **64.0** | 42.28 |
| InternVL3-8B, fine-tuned on DisasterM3 | paper's fine-tune | 79.3 | **23.9** | 29.1 | 24.9 | 42.6 | 50.6 | 41.73 |
| Qwen2.5-VL-72B | untrained | 74.8 | 6.8 | 34.8 | 28.9 | 47.0 | 50.8 | 40.52 |
| Qwen2.5-VL-7B, fine-tuned on DisasterM3 | paper's fine-tune | **83.6** | 21.5 | 34.3 | 29.4 | 37.7 | 36.2 | 40.45 |
| GPT-4o | commercial | 80.5 | 10.6 | 24.2 | 21.4 | 49.4 | 49.8 | 39.32 |
| InternVL3-78B | untrained | 72.5 | 5.3 | 29.4 | 28.7 | 43.5 | 56.1 | 39.25 |
| Our 7B (L0 step 2) | ours | 76.77 | 19.99 | 30.31 | 33.03 | 40.46 | 34.62 | 39.20 |
| InternVL3-14B | untrained | 62.0 | 4.9 | 27.4 | 23.6 | 42.5 | 54.1 | 35.75 |
| Qwen2.5-VL-32B | untrained | 54.7 | 11.6 | 33.2 | 30.9 | 36.7 | 44.8 | 35.32 |
| InternVL3-8B | untrained | 53.5 | 4.0 | 30.3 | 24.1 | 39.6 | 36.2 | 31.28 |
| Qwen2.5-VL-7B | untrained | 66.6 | 4.7 | 34.2 | 29.3 | 28.3 | 23.9 | 31.17 |
| Kimi-VL-A3B-Think | untrained | 51.6 | 7.4 | 24.4 | 25.4 | 27.0 | 24.4 | 26.70 |
| Qwen2.5-VL-3B | untrained | 56.1 | 5.7 | 29.9 | 21.2 | 30.8 | 13.8 | 26.25 |
| Kimi-VL-A3B-Instruct | untrained | 66.3 | 4.0 | 20.4 | 15.0 | 28.9 | 18.9 | 25.58 |
| LLaVA-OV-7B | untrained | 53.5 | 3.7 | 26.4 | 24.2 | 16.3 | 22.7 | 24.47 |
| TeoChat-7B | remote-sensing VLM | 64.9 | 2.0 | 22.5 | 23.3 | 6.9 | 18.2 | 22.97 |
| EarthDial-4B | remote-sensing VLM | 58.1 | 3.2 | 30.2 | 20.8 | 10.6 | 14.5 | 22.90 |
| Random guess | n/a | 20 | n/a | 20 | 20 | n/a | 20 | n/a |

LLaVA-1.5-7B and GeoChat-7B are left out because the paper gives them only two tasks.

**The paper's report scores aren't comparable.** The paper also scores written reports, on a 0–5 scale judged by GPT-4.1. Its fine-tuned 7B scores 3.90 for captions and 3.11 for advice. We judged our reports differently (§4.9), so there is no matching row for ours.

Source: the DisasterM3 paper, Table 2 ([arXiv:2505.21089](https://arxiv.org/abs/2505.21089)).

### 4.4 Every number format of our language models: memory, speed and accuracy

**The overflow fix (23–24 Nov).** In fp16, one layer of the 3B's vision part can produce numbers too large for 16 bits.
- **Before the fix**, the first full runs gave broken answers: 220 in 4 bits, and 327 for the 3B (c) at fp16.
- **The fix:** that layer (`visual.blocks.31.mlp.down_proj`) now runs in fp32, and the rest of the vision part in fp16, as in training.
- **Since the fix:** 0 broken answers. All 3B numbers here are from after it.

**Memory and speed** (one question at a time; the T4 rows timed on the same 60 questions, 10 per task):

| Model and format | Where it runs | Files on disk | Memory after loading | Peak memory while answering | Seconds per question (mean / median) | Scored accuracy |
|---|---|---|---|---|---|---|
| Our 7B, fp16 | Two T4 GPUs (the model split across both) | n/a | 7.6 + 9.0 GB* | n/a | not timed one at a time | 39.20% mean of six, all questions |
| Our 7B, NF4 4-bit | One T4 GPU | n/a | 5.91 GB | 8.64 GB | 4.825 / 5.715 | not scored on the benchmark (speed and memory only) |
| Our 3B (c), fp16 | One T4 GPU | 7.51 GB | 7.53 GB | 8.13 GB | 1.620 / 1.859 | 43.74% mean of six, all questions |
| **Our 3B (c), NF4 4-bit** | One T4 GPU | 2.40 GB | **2.42 GB** | **3.03 GB** | 1.719 / 1.913 | **44.49%** mean of six, all questions |
| **Our 3B (c), Q4_K_M** (vision part f16) | Laptop CPU, no GPU (Intel i9-13900H, 14 threads, llama.cpp) | 3.27 GB (1.93 GB language + 1.34 GB vision) | n/a | **4.67 GB** of RAM | **84.04 / 96.68** | 39.72% on 360 questions (the T4's NF4: 40.83% on the same) |
| Our 3B (b), fp16 | One T4 GPU | n/a | n/a | n/a | not timed | 32.47% mean of six, all questions |
| Our first 7B, fp16 | Two T4 GPUs | n/a | 7.6 + 9.0 GB* | n/a | not timed | 38.37% mean of six, all questions |

\* As printed on loading in [L0 step 1's notebook](Champion_Task/l0-step1-image-size-check.ipynb) (the first 7B; our current 7B has the same size).

- **NF4 is slower than fp16 on the GPU** (1.72 s against 1.62 s) because every weight is turned back into fp16 before each calculation. It needs a little over a third of the peak memory (3.03 against 8.13 GB).
- **The laptop takes about 50 times as long as the T4**, mostly reading the photos: about 1,371 prompt tokens per question at 16.5 tokens/s, then the answer at 7.5 tokens/s. Its server is ready 14.8 s after starting.
- **Two answers apart:** the 4-bit and fp16 3Bs give the same answer on 56.5–90.7% of questions, depending on the task. They gain and lose the same number (439 each way).

**The 3B (c) in its three formats, by task:**

| Task | fp16, all questions | NF4, all questions | Same answer, fp16 and NF4 | NF4 on the T4, 360 questions | Q4_K_M on the laptop, same 360 | Same answer, T4 and laptop |
|---|---|---|---|---|---|---|
| DTR | 62.04 | 63.17 | 90.7% | 55.00 | 53.33 | 90.0% |
| BBR | 16.65 | 16.55 | 64.4% | 11.67 | 10.00 | 68.3% |
| BDC | 49.79 | 48.17 | 88.1% | 46.67 | 51.67 | 86.7% |
| DRE | 46.63 | 48.72 | 89.2% | 43.33 | 40.00 | 88.3% |
| DSR | 35.38 | 34.63 | 56.5% | 35.00 | 35.00 | 65.0% |
| ORR | 51.98 | 55.71 | 84.0% | 53.33 | 48.33 | 83.3% |
| **Overall** | 43.74 (mean of six) | 44.49 (mean of six) | n/a | **40.83** (all 360) | **39.72** (all 360) | 80.3% |

- **Laptop against T4:** only the laptop right on 14 questions, only the T4 on 18 (p = 0.597).
- **The 360 questions are a sample** (L3's 10 timed questions per task plus 50 drawn at random), so their scores differ from the full benchmark's. Compare the two columns of the same sample.
- **Expected against measured** (expectation written before the run): memory was met (4.67 GB against at most 6 GB) and so was accuracy, but speed was not (84 s against 10–60 s).

Sources: [L3](Champion_Task/L3-results/full/L3/README.md), [hand-off and formats](Champion_Task/L3-results/full/L3/handoff/README.md), [laptop](Champion_Task/L3-results/laptop/README.md).

### 4.5 Clean scores (without the 186 questions whose after-photo is a training photo)

| Model | DTR | BBR | BDC | DRE | DSR | ORR | Mean of six | Change from all questions |
|---|---|---|---|---|---|---|---|---|
| Our 3B (b) | 62.68 | 21.71 | 19.62 | 27.70 | 36.66 | 24.88 | 32.21 | −0.26 |
| Our 3B (c), fp16 | 60.93 | 16.39 | 49.62 | 46.29 | 35.09 | 52.23 | 43.43 | −0.31 |
| Our 3B (c), 4 bits | 62.10 | 16.44 | 48.00 | 48.36 | 34.28 | 55.87 | 44.17 | −0.32 |
| Our first 7B | 74.93 | 20.70 | 29.85 | 32.33 | 39.71 | 31.34 | 38.14 | −0.23 |
| Our 7B | 76.09 | 19.79 | 30.05 | 33.04 | 40.11 | 34.86 | 38.99 | −0.21 |

No score moves by more than 1.11 points, and no task changes which model is ahead.

Sources: [the comparison](Champion_Task/L2-step4-results/full/comparison/README.md), [checks](Champion_Task/L2-step4-results/full/checks/README.md).

### 4.6 Counting: is the counting real?

**The trap in the benchmark:** on 1,580 of the 3,580 building-counting questions, the largest option is above 20, and there the middle-sized option is always right. A rule that never sees the photo scores 66.98% on all counting questions. So counting is judged on the **2,000 fair questions** (largest option 20 or less), where the best rule that looks only at the options' positions scores 40.9%.

**On the fair questions** (E7 step 3c; accuracy in %):

| Counter | What it does | All 3,580 | Fair 2,000 | Fair, clean 1,945 | Pattern 1,580 (middle always right) |
|---|---|---|---|---|---|
| Blind rule | Picks by the options' sizes only | 66.98 | 40.90 | 40.87 | 100.0 |
| C4's map, joined blobs | Counts the buildings in C4's map, picks the nearest option | 35.34 | 42.20 | 41.59 | 26.65 |
| C4's building table | Counts one row per building | 33.66 | 42.10 | 41.49 | 22.97 |
| R11's map alone | As C4, with R11's map | 33.02 | 41.55 | 40.93 | 22.22 |
| Find-then-grade's map alone | As C4, with find-then-grade's map | 32.88 | 40.25 | 40.05 | 23.54 |
| Our 7B | Picks an option itself | 30.34 | 32.00 | 31.52 | 28.23 |
| **Our 3B (c), fp16** | Picks an option itself | 49.83 | **57.45** | **57.22** | 40.19 |
| Our 3B (c), 4 bits | Picks an option itself | 48.21 | 53.90 | 53.62 | 41.01 |

On the 2,002 fair questions of the comparison, our 3B (b) scores 32.22% and our first 7B 32.07%.

| Test (fair questions) | Only A right | Only B right | p | Reading |
|---|---|---|---|---|
| C4 against the blind rule | 585 | 559 | 0.46 | C4 counts no better than the rule |
| C4 against our 7B | 519 | 315 | < 10⁻¹¹ | C4 counts better than our 7B |
| 3B (c) against C4 | 616 | 311 | < 10⁻²³ | The 3B ahead |
| 3B (c) against the blind rule | 616 | 285 | < 10⁻²⁸ | The 3B ahead |

**With no options shown** (L2 step 4d). The 3B (c) was asked for a plain number on the same fair questions, to see whether its lead comes from counting or from the options:

| Count from | Exact | Within 1 | Median error | Mean error (buildings) |
|---|---|---|---|---|
| 3B, no options (its number) | 21.9% | 40.2% | 2.0 | 4.12 |
| 3B, with options (its pick) | 57.4% | 68.4% | 0.0 | **1.95** |
| C4, raw count | 13.2% | 42.8% | 2.0 | 3.78 |
| C4, nearest option | 42.2% | 54.9% | 1.0 | 2.46 |
| Blind rule | 40.9% | 56.8% | 1.0 | 2.20 |

- **Snapped to the nearest option, the 3B's number is right on 35.6%**, below the blind rule's 40.9% (p = 0.002).
- **Its number is closer to the truth than C4's raw count** on 824 questions, and C4's is closer on 801 (p = 0.59): level.
- **So no model here has shown that it counts buildings** better than the rule. The 3B's lead on the fair questions comes from choosing among the options.

Sources: [E7 step 3c](Champion_Task/E7-results/step3c/README.md), [L2 step 4d](Champion_Task/L2-step4-results/full/no-options/README.md), [checks](Champion_Task/L2-step4-results/full/checks/README.md).

### 4.7 Choosing between the two 3Bs (1,962 held-out training questions, before the benchmark)

The choice between (b) and (c) was made on questions about 501 training after-photos that were held out of the 3Bs' training, so the benchmark stayed unseen.

| Model | Rule's score* | DTR | BBR | BDC | DRE | DSR | ORR |
|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B, untrained | 27.80 | 66.67 | 6.75 | 30.94 | 24.24 | 38.79 | 8.00 |
| Our 3B (b), soft labels | 35.95 | **77.38** | **24.94** | 21.99 | 31.96 | **50.57** | 10.00 |
| **Our 3B (c), the 7B's answers** | **45.12** | 73.81 | 19.22 | **53.23** | **48.48** | 41.95 | **47.00** |

\* The rule's score leaves out counting questions whose largest option is above 20 (the pattern above).

- Only (c) was right on 338 questions and only (b) on 185 (p < 0.0001).
- Each 3B lost the same 50 questions to the overflow (§4.4), so the choice stands.

Source: [L2 step 3](Champion_Task/L2-step3-results/full/L2S3/README.md).

### 4.8 The hand-off: the 3B first, the 7B when the 3B is unsure

The plan was for the 3B to answer every question, and to pass a question to the 7B when the 3B's confidence (the geometric mean of its answer's token probabilities, calibrated at temperature 2.0) fell below a threshold. The threshold was chosen on one half of the questions, by a rule fixed before the run, and reported on the other half.

| Method (reporting half) | Share answered by the 3B | Mean of six | Seconds per question |
|---|---|---|---|
| Our 7B alone | 0% | 39.31 | 4.83 |
| Our 3B (c), 4 bits, alone | 100% | 45.04 | 1.72 |
| The hand-off at the chosen threshold (0.0000) | 100% | 45.04 | 1.72 |
| A per-task split: the 7B for disaster type, bearing bodies and scene | 59.3% | **48.15** | n/a (both models loaded, about 11 GB) |
| A perfect hand-off (right if either model is right): the ceiling | n/a | 54.98 | n/a |

- **The hand-off never hands off.** The 3B alone beats the 7B on average, so the rule set the threshold to zero and the 3B answers everything.
- **Splitting by task would gain about 3 points**, but it needs both models loaded at once. That decision is Abrar's.
- **On calibration:** the 3B's confidence was badly overconfident at temperature 1 (expected calibration error 0.40). At 2.0 the error falls to 0.12.

Source: [the hand-off](Champion_Task/L3-results/full/L3/handoff/README.md), [Task_Ledger.md (L3)](Task_Ledger.md).

### 4.9 Other jobs for language models: database queries and reports

**Writing database queries** (H2b, 297 test items: 261 answerable, 36 that can't be answered from the table). Could a model turn a question into a query on the building table (117,687 buildings)?

Passing needed two things:
- **accuracy** of at least 90% on the answerable items;
- **a reliability score RS(10) above 0.** Each item scores +1 for a right answer or for declining an unanswerable one, 0 for declining an answerable one, and −10 for a wrong answer or for answering an unanswerable one.

Each model was tested in both formats:

| Model | Format | Accuracy | Unanswerable ones declined | RS(10) | Passes? |
|---|---|---|---|---|---|
| Our 7B | NF4 4-bit | 69.0% | 94.4% | −89.6 | No |
| Our 7B | fp16 | 73.6% | 94.4% | −68.7 | No |
| Qwen2.5-VL-3B, untrained | NF4 4-bit | 46.4% | 36.1% | −365.7 | No |
| Qwen2.5-VL-3B, untrained | fp16 | 56.3% | 52.8% | −253.9 | No |
| Qwen2.5-Coder-1.5B (a code model) | NF4 4-bit | 56.7% | 25.0% | −283.8 | No |
| Qwen2.5-Coder-1.5B | fp16 | 55.6% | 30.6% | −301.0 | No |
| Qwen2.5-Coder-3B | NF4 4-bit | 72.0% | 80.6% | −162.6 | No |
| Qwen2.5-Coder-3B | fp16 | **73.9%** | 75.0% | −151.5 | No |

No model passed in either format, so the system uses fixed, hand-written queries. Source: [H2b](Champion_Task/H2b-results/H2b/README.md).

**Writing the reports** (T2b, ten test scenes, six reports each, so 60 per writer). The writer gets the facts from the damage map and passages from the response guidelines, and writes the report. Both ran in fp16, split across Kaggle's two T4s by the vLLM server.

| Measure | Our 7B | Qwen2.5-3B-Instruct (reads text only) |
|---|---|---|
| Wrong or misused numbers left after the flow asked the writer again | **3** | 15 |
| Made-up guideline IDs in the finished reports | 3, then 0 with the ID guard (23 Nov) | 0 |
| Reports finished | 60 | 60 |
| Minutes per scene | **6.2** | 18.0 |
| GPU memory for the weights, per GPU | 7.9 GiB | 2.9 GiB |
| Verdict, by the rule fixed before the run | **Stays the writer** | n/a |

Sources: [T2b](Offline_RAG_KR2/results/t2b/README.md), [ID guard](Offline_RAG_KR2/results/t2b_id_guard/README.md).

---

### 4.10 Added 29 Nov – 1 Dec: small open models, the 4-bit 7B, full-size photos, a laptop CPU, reinforcement learning

**Small open models, untrained, on all 10,675 questions** (L2 step 6, run B; L2 step 4's prompts and scorer; fp16, greedy, each model at its default photo size):

| Model | DTR | BBR | BDC | DRE | DSR | ORR | Mean of six |
|---|---|---|---|---|---|---|---|
| **Our 3B (c), fp16** | 62.04 | 16.65 | 49.79 | 46.63 | 35.38 | 51.98 | **43.74** |
| Qwen3-VL-4B, untrained | 64.02 | 7.33 | 24.45 | 23.88 | 26.21 | 54.31 | 33.37 |
| InternVL3-2B, untrained | 49.01 | 6.48 | 28.64 | 27.94 | 22.82 | 26.92 | 26.97 |
| Qwen3-VL-2B, untrained | 61.47 | 8.82 | 24.03 | 23.98 | 23.67 | 17.02 | 26.50 |
| Qwen2.5-VL-3B, untrained, our run with the overflow fix | 55.24 | 5.53 | 30.76 | 23.23 | 30.64 | 13.87 | 26.55 |
| Qwen2.5-VL-3B, untrained, our run without it (443 overflowed) | 52.97 | 5.28 | 29.81 | 22.64 | 30.34 | 13.87 | 25.82 |
| Qwen2.5-VL-3B, untrained, the paper | 56.1 | 5.7 | 29.9 | 21.2 | 30.8 | 13.8 | 26.25 |

- **Our scorer matches the paper's:** our run of the untrained 3B scores **26.55** with the overflow fix, against the paper's 26.25.
- **Overflow:** in run B, 443 of its answers (4%) overflowed in fp16 (only "!"), giving 25.82. They were asked again with L2 step 4's fix (L2 step 6b, 1 Dec, 0.52 h, [results](Champion_Task/L2-step6-results/full-B-fix/L2S6B/README.md)): 0 overflowed. The other three models had no overflow.
- **Question by question (exact McNemar):**
  - our 3B is ahead of all four beyond chance, +15.7 to +19.1 points pooled over the 10,675 questions;
  - against the untrained Qwen2.5-VL-3B with the fix: 2,747 against 959, +16.75 points pooled (p = 2.0 × 10⁻¹⁹⁷);
  - by task, it is ahead on every task against InternVL3-2B;
  - level, with no difference beyond chance (Bonferroni, p above 0.0018): disaster type against Qwen3-VL-2B (p = 0.92), Qwen3-VL-4B (p = 0.54) and the fixed Qwen2.5-VL-3B (p = 0.011), and relational reasoning against Qwen3-VL-4B (p = 0.29).
- **Fair counting (2,002 questions):** ours 57.39; the four 28.9–34.9, all below the blind rule's 40.91.
- **Clean subset (without the 186 copied after-photos):** 43.43 for ours against 33.12 or lower.

Sources: [the comparison](Champion_Task/L2-step6-results/compare/README.md) ([notebook](Champion_Task/l2-step6-compare.ipynb)); runs [B](Champion_Task/L2-step6-results/full-B/L2S6/README.md) and [A](Champion_Task/L2-step6-results/full-A-session2/L2S6/README.md) (InternVL3-2B finished in a second session).

**Other results:**

| What | Result | Reading | Source |
|---|---|---|---|
| Our 7B in 4 bits (NF4), all 10,675 questions | Mean of six 37.56, against 39.20 in fp16 (p = 3.5 × 10⁻¹², `summary.json`; written "p < 10⁻⁴" here until 23 Dec); BBR −7.13 | The 4-bit 7B isn't level; the 7B stays in fp16 | [L3 step 7](Champion_Task/L3-results/step7/full/README.md) |
| Our 3B (c) at full photo size | fp16 44.20, NF4 45.16; fair counting 58.49 and 54.75 | The size caveat is dropped: the smaller photos cost nothing | [L2 step 4e](Champion_Task/L2-step4-results/full-size/full/compare/README.md) |
| C4 on a laptop CPU | 163 s per photo (SAM 3), grader 0.54 s, peak 6.85 GB; 7 of 8 outline sets match the GPU's | C4 runs with no GPU, slowly | [L3 step 8](Champion_Task/L3-results/step8/README.md) |
| Reinforcement learning (GRPO) on counting with no options | Exact counts 22.6% → 13.7%; mean error 4.20 → 3.54 buildings; snapped 34.2% against the blind rule's 40.9% | Fails: it learned to guess toward the middle; the 3B (c) stays as trained | [L2 step 5b](Champion_Task/L2-step5-results/b-full/L2S5B/README.md) |

### 4.11 Added 2 Dec: does our 3B need the photo? (L2 step 7)

Our 3B (c) with its photos taken out of the prompt, and Qwen2.5-3B-Instruct (text only) given C4's facts for each photo (building counts by class, the share of the image they cover, hot spots), on the same 10,675 questions, prompts and scorer ([comparison](Champion_Task/L2-step7-results/compare/README.md), [notebook](Champion_Task/l2-step7-no-photo-check.ipynb)).

| Task | With photos | No photo | Text-only 3B with C4's facts |
|---|---|---|---|
| Disaster type | 62.04 | 22.38 | 27.76 |
| Damaged objects | 16.65 | 7.88 | 0.00 |
| Building counting | 49.79 | **51.88** | 28.89 |
| Road damage | 46.63 | **46.79** | 22.06 |
| Scene | 35.38 | 9.77 | 6.23 |
| Relations | 51.98 | 19.93 | 3.61 |
| **Mean of six** | **43.74** | 26.44 | 14.76 |

- **The rule, fixed before the run:** a text-only run replaces the 3B only if level with it on the paired test. Neither is (p < 10⁻¹⁰⁰ over all questions), so **vision stays**, and both runs are the paper's "no photo" baselines.
- **The finding: the counting tasks don't need the photo.**
  - Without its photos the 3B counts buildings slightly better (51.88 against 49.79, beyond chance). On the 2,002 fair counting questions it scores 64.04% against 57.39% with photos (p = 8 × 10⁻¹⁷); roads don't change.
  - The options carry a second pattern: when 0 is one of them (440 fair questions) it is never right, and the second-smallest option is right 41% of the time.
- **What this changes in the comparison with the paper:**
  - On the four tasks that need the photo, our 3B scores 41.51, behind GPT-4.1 (50.80), the paper's fine-tuned InternVL3-8B (49.10) and 7B (44.75), and our own 7B (42.96).
  - Its lead in the mean of six comes from the two counting tasks (48.21 against 25–32).
  - Counting is judged instead by the error of an exact number (L2 step 4d) and by the table's count error.
- **Expectation against result:** 5 of 7 met. Road damage did not fall to chance without the photo, and the text-only model given the facts counted below the table itself (28.89% against 33–35%).
- **L2 step 7b (2 Dec): the 806 multiple-choice training examples taught it** ([comparison](Champion_Task/L2-step7b-results/compare/README.md)). Without photos, on the 2,002 fair counting questions:

  | Model, photos taken out | Fair counting | Mean of six |
  |---|---|---|
  | Our 3B (c) | **64.04%** | 26.44 |
  | Our 7B (the teacher) | 48.55% | 17.62 |
  | The untrained Qwen2.5-VL-3B | 34.67% | 13.55 |
  | Our 3B (b) (no multiple-choice examples) | 30.22% | 15.27 |
  | The blind rule | 40.91% | n/a |

  (c) beats all three beyond chance (exact McNemar, p < 0.05/3) and (b) doesn't beat the blind rule, so the reading rule fixed before the runs gives "the multiple-choice examples taught it". Our 7B reads the options a little too (48.55% against 40.91%, beyond chance). Expectation: 5 of 6 met.

### 4.12 A second training seed for the 3B (c) (2 Dec)

- **The run:** the same recipe, seed 7, 211 steps over 6 sessions ([results](Champion_Task/L2-step4-results/cs7-full/L2S4/README.md)).
- **Result:** mean of six **46.81** (seed 42: 43.74): disaster type 63.17, damaged objects 16.90, building counting 54.12, road damage 48.82, scene 35.28, relations 62.59. Fair counting 63.49% against the blind rule's 40.91% (p ≈ 10⁻⁵⁴).
- **By the rule fixed on 30 Nov, the result holds:** both conditions are met (above 40.45 and 39.20; fair counting beats the blind rule).
- **Seed noise: +3.07 points,** all in building counting (+4.33), road damage (+2.19) and relations (+10.61), the tasks where the options help (beyond chance; disaster type, damaged objects and scene don't move).
- **Decided 3 Dec:** seed 42 stays the system's model, since every other test used it; the paper reports both seeds and their mean, 45.28.
- **Expectation:** 1 of 3 met (the loss as expected; the mean and fair counting came in above their ranges).

### 4.13 Generated before-photos when none exist (Layer 3, closed 6 Dec)

- **Question:** when no pre-disaster photo exists, can a generator synthesize a before-photo so R11 (6-channel before+after U-Net) beats R9 (after-only U-Net, 0.5402 mIoU on the 605 clean pairs)?
- **Pre-registered three-part rule (605 clean validation pairs, R11 with 8-view TTA):** (1) mIoU at least 0.5604 (halfway between R9 at 0.5402 and R11 real at 0.5805), (2) beats R9 beyond chance (95% CI > 0), and (3) beats copying the after-photo in as the before-photo (`copy`, 0.4046) beyond chance.
- **Results** ([step 2b](Layer3_Task/results/step2b/rule_tests.csv), [step 2c](Layer3_Task/results/step2c/rule_tests.csv), [step 3c](Layer3_Task/results/step3c-ip2p/rule_tests.csv), [picture scores](Layer3_Task/results/step3c-scores/set_scores.csv)):

  | Before-photo source | R11 mIoU (clean 605, TTA) | vs R9 (0.5402) | vs copy (0.4046) | Rule verdict |
  |---|---:|---:|---:|---|
  | Real before-photo | 0.5805 | +0.0403 | +0.1760 | Reference |
  | Real before-photo via InstructPix2Pix VAE (step 3.0) | 0.5755 | +0.0353 | +0.1709 | Check passed (> 0.5604) |
  | R9 (no before-photo) | 0.5402 | 0.0000 | +0.1356 | Fallback baseline |
  | Real everywhere except damaged/destroyed buildings (step 2c ceiling) | 0.5334 | -0.0068 | +0.1289 | Below R9 |
  | pix2pix generated (step 2b) | 0.4216 | -0.1186 | +0.0170 | Fails tests 1 & 2 |
  | After-photo copied in (`copy`) | 0.4046 | -0.1356 | 0.0000 | Baseline |
  | Fine-tuned InstructPix2Pix (step 3a / 3c, 10 epochs / 57,980 pairs) | **0.3816** | **-0.1586** | **-0.0230** | **Fails all 3 tests** |
  | Flat gray image | 0.2464 | -0.2938 | -0.1582 | Baseline |

- **Diagnostics (step 3c):** InstructPix2Pix scored Destroyed IoU 0.0927, Building IoU 0.3316, and Turkey mIoU 0.2221 (vs copy 0.2729, R9 0.3860). Image scores on the 605 clean pairs confirmed distortion across intact areas: L1 share recovered `-0.4526` away from damage (`-0.0332` at damage), LPIPS `-0.1879` at damage (`-0.2027` away), AUC `0.5076`, KID `0.0373` (FID `86.7`, worse than pix2pix `0.0258` / `62.6` and `copy` `0.0030` / `32.5`), and fine-detail log2 ratio `+1.5934`.
- **Decision (6 Dec):** Layer 3 closes as a negative result; step 3b (paid CraftX GPU) is closed; when no before-photo exists, the system stays on R9.

### 4.14 Added 10–12 Dec: future-work tests of the language models

| Item | What it tried | Result | Verdict | Source |
|---|---|---|---|---|
| B3 | Train the 3B to answer counting questions with an exact number, no options | 2,002 fair questions, no options: snapped 38.21% against the blind rule's 40.91% (`p = 0.135`); mean error 3.52 against 4.12 (C4 3.78); exact 23.63% against today's 3B's 21.90%. Better than today's 3B (seed 42) on all three (`p ≤ 0.008`); against its seed 7 (22.63%, 35.46%, 4.07, level with seed 42) snapped and error still better (`p = 0.0005`, `2e-8`), exact not (`p = 0.13`) | Fails (test 1 fails, test 2 passes); today's 3B stays | [B3 and B4 README](Future_Work/B3_B4_counting/README.md) |
| B4 | Reinforcement learning (GRPO) for counting, second design with three fixes | Stopped after 11 updates; snapped to the nearest option 33.1% against the blind rule's 40.9% | Fails; not rerun, since B3 failed | [B3 and B4 README](Future_Work/B3_B4_counting/README.md) |
| B6 | "Why?" explanations as a second skill of the 3B (1,650 checked explanations in the mix) | Mean of six 45.50% against today's 3B's 43.74% on the same 10,675 questions (`p = 8e-9`), but within seed noise (seed 7 of the same recipe: 46.81%, §4.12); explanations 32 of 50 pass the code fact-check (teacher 86.2%), counting 1 of 10, and 23 of 50 claim "verified mask facts" B6 never saw | Accuracy passes; the human check of the 50 explanations decides the rest | [B5 to B7 README](Future_Work/B5_B7_skills/README.md) |
| B7 | Free-form questions on the building table, second try | 59.8% answerable accuracy against the 90% bar | Fails; the fixed queries stay | [B5 to B7 README](Future_Work/B5_B7_skills/README.md) |
| B5 | Bangla reports, a probe on 2 scenes | 0 wrong numbers, both ways | The probe passes | [B5 to B7 README](Future_Work/B5_B7_skills/README.md) |
| B5 full | Bangla reports: our 7B translates all 60 checked English reports of the ten test pairs (430 paragraphs; 17 Dec) | 78 numbers added (rule 0; 68 of them in two looping paragraphs), 6 paragraphs mostly English (rule 0), 85 of 280 citation IDs lost (rule 0), 18.7% of numbers dropped; meaning errors no rule catches ("EMS-98 grade" became "soil coordinate") | Fails all three rules; 107 of 430 paragraphs were cut off at the output cap | [B5 to B7 README](Future_Work/B5_B7_skills/README.md) |
| B5 second version | The same, line by line, with numbers, citation IDs and file names as placeholders and any failing piece kept in English (17 Dec) | 209 of 1,671 pieces (12.5%) kept in English against a 5% rule; 0 numbers added, 0 IDs lost, 0 dropped; 63% of paragraphs entirely in Bangla; 138 of the 139 cut-off pieces are the 7B looping | Fails; the 7B loops or echoes its instruction on about 1 piece in 8; the site keeps the code-written Bangla summary; a dedicated offline translator in the same harness is the next option | [B5 to B7 README](Future_Work/B5_B7_skills/README.md) |
| B5 with IndicTrans2 | The same harness with a dedicated English-to-Bangla translator (IndicTrans2 1B, rotary-position version by its authors; beam search 5; 18 Dec) | 52 of 1,671 pieces (3.1%) kept in English against a 5% rule; 0 numbers added, 0 IDs lost, 0 dropped; 88.6% of paragraphs entirely in Bangla; 3.5 minutes on one T4 (the 7B: 22.3 on two) | Passes; no looping or echoed instructions; the remaining failures are long pieces copied through in English; closed at one sentence in the paper's Conclusion (Abrar, 18 Dec) | [B5 to B7 README](Future_Work/B5_B7_skills/README.md) |

| B3b | B3's exact-count training with at most 300 examples per count (4,278; "1" at 7% instead of 23%), 228 steps over 6 sessions (19 to 22 Dec) | 2,002 fair questions, no options: snapped **32.52%** against the blind rule's 40.91% (fails); mean error 3.84 (passes, bar 4.12); exact 18.18%. Worse than B3 on all three (`p ≤ 0.0001`). "1" answers 694 (B3 1,365), but "10" answers 876; much better on 6 to 20 buildings, much worse on 1 to 5 | Fails; B3 stays the better counter, today's 3B stays | [B3, B4 README](Future_Work/B3_B4_counting/README.md), "B3b result" |
| B6b | B6 retrained on 1,593 teacher explanations that name no hidden source (217 steps over 5 sessions, 19 to 21 Dec) | Six tasks **44.85%** against today's 3B's 43.74% in the same session (paired `p = 1e-6`, within seed noise; B6 45.50%). Held-out explanations: **0 of 50** name a hidden source (rule at most 2; B6 23), 31 of 50 pass the code fact-check (B6 32), counting 0 of 10 (round counts invented) | Passes everything code checks; the 50-sample human check (Abrar) decides the rest | [B5 to B7 README](Future_Work/B5_B7_skills/README.md), "B6b" |
| D3 | One 3B that answers and draws: a drawing token whose hidden state drives a mask head on the vision features (LISA-style); trained on DisasterM3's referring-segmentation entries plus the six tasks (79 steps, 20,160 examples; 20 Dec) | Six tasks **44.10%** against today's 3B's 43.74% on the same 10,675 questions (rule 1, bar 42.74%: passes; within seed noise). Counting from the drawn mask on the 2,002 fair questions: snapped **18.7%** against the blind rule's 40.9%, mean error 26.4 (rule 2: fails). Masks on 507 held-out requests: gIoU 0.295, cIoU 0.486 (intact 0.46, damaged 0.18, destroyed 0.07). Its own counting in words: level with today's 3B (21.98% exact, 34.97% snapped, mean error 4.20) | Fails; the hybrid map and today's 3B stay | [D3 README](Future_Work/D3_talk_and_draw/README.md) |

## 5. What the system uses now

| Job | Model | Format | Where it runs | Its score |
|---|---|---|---|---|
| Damage map, full system | **C4**: R11 with TTA on xBD photos, find-then-grade (SAM 3 + three step-9 graders, averaged) on the others | R11 in FP32; SAM 3 in fp16 | A GPU (SAM 3 needs about 4 GB of a T4), or a laptop processor at about 164 s per photo (L3 step 8) | Test destroyed IoU **0.4477**, mIoU 0.5657 (since 2 Dec; first version 0.4296) |
| Damage map, no GPU | **R11 alone** | ONNX INT8, keep 1+3 (33.2 MB) | A processor with no GPU (1.75 s per pair on 4 threads of Kaggle's Xeon), or a browser | Validation destroyed IoU 0.2897 without TTA (FP32: 0.2911) |
| Answers to questions about the photos | **Our 3B (c)** | NF4 4-bit (2.40 GB) | One T4: 3.03 GB peak, 1.72 s per question | Mean of six **44.49%** |
| The same, no GPU | **Our 3B (c)** | Q4_K_M + f16 vision (3.27 GB) | A laptop CPU: 4.67 GB, 84 s per question | 39.72% on 360 questions, level with the T4 |
| Reports | **Our 7B** | fp16 | Two T4 GPUs (7.9 GiB each) | 3 wrong or misused numbers left in 60 reports |
| Queries on the building table | Fixed, hand-written queries | n/a | n/a | No model passed H2b |

---

## 6. What hasn't been measured

| Gap | Why it matters | What it would take |
|---|---|---|
| C4 in a browser | Measured on a laptop CPU on 30 Nov (163 s per photo, §4.10), not in a browser, where SAM 3's 3.45 GB doesn't fit | A smaller finder that works (EfficientSAM3 didn't) |
| R11's 8-bit file in a browser | The browser test used R9's 8-bit file. R11's has the same size and differs only in its first layer, but it hasn't been timed there | A rerun of the T3 browser kit with R11's file |
| The 3B (c) in Q4_K_M on all 10,675 questions | It was scored on 360 questions, at about 84 s each | About 10 days of laptop time, so not planned |
| The 3B (b) in 4 bits | (c) was chosen, so (b) was never converted | Not needed |
| Our reports on the paper's 0–5 scale | The paper's report scores (judged by GPT-4.1) can't be set beside ours | Scoring our reports with the same judge and rubric |

---

## 7. Sources

All under `Essential_task_delegation/`, except the paper, the first 7B's training notebook and `UPDATE.md`.

**The guides used here:**
- [Ablation_Study_Reference_and_QA_Prep.md](Ablation_Study_Reference_and_QA_Prep.md);
- [Project_Guide.md](Project_Guide.md), Part 7.

**Damage maps:**
- [E0](Champion_Task/E0-results/d4_E0/D4_E0_rescored.csv);
- the run CSVs: [R1](Champion_Task/R1-results/d4_R1/D4_R1.csv), [R9](Champion_Task/R9-results/d4_R9/D4_R9.csv), [R11](Champion_Task/R11-results/d4_R11/D4_R11.csv), [R11s7](Champion_Task/R11s7-results/d4_R11s7/D4_R11s7.csv), [R12](Champion_Task/R12-results/d4_R12/D4_R12.csv);
- [E4](Champion_Task/E4-results/E4/README.md), [E5](Champion_Task/E5-results/E5/README.md), [E6](Champion_Task/E6-results/E6/README.md);
- [E7 step 2](Champion_Task/E7-results/step2/README.md), [E7 step 2c](Champion_Task/E7-results/step2c/README.md);
- R16c [step 5](Champion_Task/R16c-results/step5/README.md), [step 5b](Champion_Task/R16c-results/step5b/README.md), [step 7](Champion_Task/R16c-results/step7/README.md), [step 8](Champion_Task/R16c-results/step8/README.md);
- [L0b](Champion_Task/L0b-results/L0b/README.md), [L0b step 2](Champion_Task/L0b-results/step2/README.md);
- [L4](Champion_Task/L4-results/L4/README.md), [L4b](Champion_Task/L4b-results/L4b/README.md);
- [Layer 3 step 2b](Layer3_Task/results/step2b/rule_tests.csv), [step 2c](Layer3_Task/results/step2c/rule_tests.csv), [step 3c](Layer3_Task/results/step3c-ip2p/rule_tests.csv), [step 3c picture scores](Layer3_Task/results/step3c-scores/set_scores.csv).

**Smaller formats:**
- [L1](Champion_Task/L1-results/L1/README.md), [L1b](Champion_Task/L1B-results/L1b/README.md), [L1c](Champion_Task/L1C-results/L1c/README.md);
- [T3 browser test](Champion_Task/T3-browser-test/README.md);
- [L3](Champion_Task/L3-results/full/L3/README.md), [L3 hand-off](Champion_Task/L3-results/full/L3/handoff/README.md), [L3 laptop](Champion_Task/L3-results/laptop/README.md).

**Language models:**
- [the six-task comparison](Champion_Task/L2-step4-results/full/comparison/README.md), [checks](Champion_Task/L2-step4-results/full/checks/README.md), [no options](Champion_Task/L2-step4-results/full/no-options/README.md);
- [L2 step 3](Champion_Task/L2-step3-results/full/L2S3/README.md);
- L2 step 2, [(b)](Champion_Task/L2-step2-results/train-b-session8/L2S2-b/README.md) and [(c)](Champion_Task/L2-step2-results/train-c-session6/L2S2-c/README.md);
- [L0 step 1](Champion_Task/L0-step1-results/L0S1/README.md), [L0 step 2](Champion_Task/L0-step2-results/new-partA/L0S2/README.md);
- [E7 step 3c](Champion_Task/E7-results/step3c/README.md);
- [H2b](Champion_Task/H2b-results/H2b/README.md), [T2b](Offline_RAG_KR2/results/t2b/README.md).

**The paper:** Wang et al., *DisasterM3: A Remote Sensing Vision-Language Dataset for Disaster Damage Assessment and Response*, [arXiv:2505.21089](https://arxiv.org/abs/2505.21089), Tables 2 and 3.
