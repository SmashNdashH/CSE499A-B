> **Latest:** [Live website: aftermap.vercel.app](https://aftermap.vercel.app) | [Final report (PDF)](others/CSE499B_Final_report.pdf) | [Final presentation](others/CSE499B_Final_Presentation.html) | [Future-work results to 22 Dec](#47-future-work-results-to-22-dec) | [What's new: our novelties and innovations](#whats-new-our-novelties-and-innovations) | [Every result, comparison and decision (1 Dec 2026)](#4-results-comparisons-and-decisions-as-of-1-dec-2026) | [Model comparison report](Essential_task_delegation/Model_Comparison_Report.md) | [1-minute video demonstration (1 Dec 2026)](others/CSE499B_1-min_video_demonstration.mp4) | [How to run each part](#how-to-run-each-part) | [Visual walkthrough & screenshots](Essential_task_delegation/Wireframes/README.md) | [All weekly updates and presentations](#5-weekly-updates-and-presentations) | [Progress tracker](Essential_task_delegation/Progress_Tracker.md) | [CSE499A archive](others/CSE499A/README.md)

---

# Resource-Efficient Neural Architectures for Post-Disaster Damage Assessment and Rescue Guidance

**Learning reference:** [LEARNING_GUIDE.md](Essential_task_delegation/Aryan_Task/LEARNING_GUIDE.md) explains the project's terminology, model families, segmentation, RAG, metrics, and deployment concepts.

> **CSE499B/EEE499B/ETE499B: Senior Design II, Section 13, Project Group 5, North South University**  
> **Team:** Abrar Mohammed Tanzim Alam, Ridita Afrin Riya, Aryan Sami, Tamanna Akter Mou, Abdullah Al Noman

![Home page of our offline disaster damage mapping website](Essential_task_delegation/Wireframes/live/01_home.jpg)
*The Home page of our live website, [aftermap.vercel.app](https://aftermap.vercel.app), which also works offline. Behind the headline are the 144 mapped buildings of a real Santa Rosa wildfire pair, shown as a 3D point-cloud city in their damage colours (green = intact, yellow = damaged, red = destroyed). Scrolling flies through six stages that explain the system.*

---

## 1. The Problem We Are Solving (In Plain Words)

### What we are building

After an earthquake, flood or storm, rescue coordinators need to know within hours which buildings collapsed, how many, and where to search first, often with no internet and only a laptop. Our system takes a satellite image of an area before the disaster and one after it, and produces:

- **a damage map, building by building:** each building marked intact, damaged or destroyed;
- **counts** of intact, damaged and destroyed buildings, answered from a table of the buildings, never guessed by a language model;
- **a rescue-priority heatmap** with the most urgent spots circled;
- **written reports for rescue teams** that cite official guidelines (EMS-98 damage grades, INSARAG search-and-rescue, Sphere humanitarian standards), written by our own vision-language model (VLM) with the internet switched off.

All of it is meant to run offline, on hardware small enough to take into the field, including an **8-bit (33 MB) field model** that runs directly inside a web browser in **3–5 seconds** with zero data leaving the device.

### Why existing approaches fall short

In the first 72 hours of a disaster, responders face three practical barriers that shaped this design:

1. **Manual satellite review is too slow:** Inspecting thousands of roofs across high-resolution satellite photos by hand takes days.
2. **AI language models guess and hallucinate numbers:** Asking a standard VLM *"How many buildings are destroyed in this satellite photo?"* leads to guessed counts and invented safety claims, which is why our counts come strictly from fixed queries on the building table.
3. **Cloud AI does not work when the internet is down:** Field teams cannot rely on internet connectivity or paid cloud APIs during an active disaster.

> **Decision Support Only:** Every screen and printed report carries the reminder: *"A model's estimate, to be checked by people on the ground."* Heatmaps show damage density, not survivor locations.

---

## What's New: Our Novelties and Innovations

**In one line:**
- a 3-billion-parameter model that outscores GPT-4.1 and every model in the DisasterM3 paper;
- a damage map that runs inside a web browser with no internet;
- rescue reports with zero wrong numbers.

All of it runs offline, and all of it was trained on free GPUs.

Each point below is new against the DisasterM3 paper (the NeurIPS 2025 benchmark we build on) and the closest systems we reviewed (BDAChat, GeoPixel and DisasTeller), or is a result no model in that paper reaches. Every claim links to the run that proves it.

### Model training

- **Our 3B model beats GPT-4.1 and every model in the DisasterM3 paper.**
  - At just 3 billion parameters it scores **43.74** on the benchmark's six tasks.
  - That beats GPT-4.1 (42.28), the paper's fine-tuned 7B (40.45) and 8B (41.73), and its own 7B teacher (39.20).
  - In 4 bits, small enough for a laptop, it scores **44.49**.
  - **Not one lucky run:** trained a second time with another seed, it scores **46.81**. The first seed stays the system's model, since every other test used it; across the two seeds the mean is 45.28.
  - **Where the lead comes from:** our "no photo" check (L2 step 7) shows the lead is in the two counting tasks. The 3B answers those as well with its photos taken away, because the options give the answer away (see the benchmark's flaws below).
    - The 806 multiple-choice examples in its training taught it to read them (L2 step 7b). Without photos, on the 2,002 fair counting questions it scores 64.04%. The same recipe without those examples scores 30.22%, the untrained 3B 34.67% and our 7B 48.55%.
    - On the four non-counting tasks it scores 41.51, behind GPT-4.1 (50.80) and the paper's fine-tuned 8B (49.10) and 7B (44.75).

  Sources: [comparison](Essential_task_delegation/Champion_Task/L2-step4-results/full/comparison/README.md), [second seed](Essential_task_delegation/Champion_Task/L2-step4-results/cs7-full/L2S4/README.md), ["no photo" check](Essential_task_delegation/Champion_Task/L2-step7-results/compare/README.md), [why it reads the options](Essential_task_delegation/Champion_Task/L2-step7b-results/compare/README.md).
- **A student that surpasses its teacher.** Our distillation recipe trains the small model only on the teacher's answers that are verified correct, plus 806 multiple-choice examples. So it inherits the teacher's knowledge without its mistakes. It beat the classic recipe (copying the teacher's probabilities) by **45.12 to 35.95** on held-out questions (p < 0.0001). Source: [L2 step 3](Essential_task_delegation/Champion_Task/L2-step3-results/full/L2S3/README.md).
- **Our training, not model size, makes the difference.** Four open models, untrained for disasters, score 26.5 to 33.4 with the same prompts. They include the newer Qwen3-VL at 2B and at 4B. Our 3B is ahead of all four beyond chance. Source: [L2 step 6](Essential_task_delegation/Champion_Task/L2-step6-results/compare/README.md).
- **A one-layer fix that rescues 16-bit Qwen2.5-VL on free GPUs.**
  - **The problem:** free T4 GPUs lack the bfloat16 number format, so one layer of the model's vision part overflows in 16-bit, and the model answers only "!". That broke 327 answers.
  - **The fix:** we traced the overflow to that single layer and run only it at full precision. Result: **0 broken answers**.
  - **The check:** our rerun of the untrained model reproduces the paper's score (26.55 against 26.25).

  Sources: [diagnosis](Essential_task_delegation/Champion_Task/L2-step2-results/fp16-diagnostic/L2S2b/README.md), [rerun](Essential_task_delegation/Champion_Task/L2-step6-results/full-B-fix/L2S6B/README.md).
- **From satellite to drone photos on unseen ground in under one GPU hour.**
  - Fine-tuned for 0.73 GPU hours at 0.5 m per pixel on a geographic split of Mexico Beach (**Task A3**, 0 overlapping photos across train, validation and test), our satellite U-Net passes both bars on **unseen ground** (436 held-out north-west photos): building IoU **0.534** (bar 0.47; up from 0.240 zero-shot R9) and destroyed-building IoU **0.412** (bar 0.23; up from 0.148), mIoU **0.525**.
  - On RescueNet's official split (**A2**, where a GPS check A2-3 found 449 of 450 test photos overlap seen training or validation ground), the same fine-tune scores **0.738** building IoU and **0.559** destroyed IoU (and **0.655** / **0.540** on A3's exact 436 photos), quantifying the seen-ground overlap lift at roughly 0.12 IoU.
  - **A second seed (7 Dec) misses the building bar** (0.385 building, 0.327 destroyed): its epoch rule kept epoch 1 of 40, because the validation zone has too little destruction to choose well. So the pass holds for one of two seeds.
  - **What remains out of scope:** A3 tests unseen streets within the same storm (Hurricane Michael, hardest-hit part of town, 40% holding destroyed buildings), not a new storm or city.

  Sources: [A3 unseen-ground results](Essential_task_delegation/Tamanna_task_2/Plan_4/TaskA3_AreaSplit_README.md), [A2 with GPS overlap check (A2-3)](Essential_task_delegation/Tamanna_task_2/Plan_4/TaskA2_FineTune_README.md).

### Model design

- **Buildings found with zero training.**
  - SAM 3, Meta's foundation segmentation model, outlines every building on the before-photo from the single word "building": no labels, no clicks, no fine-tuning.
  - Siamese graders then rate each building's damage from its before and after crops. Since 2 Dec, three of them, each seeing 96 px of the building's surroundings, and their judgements are averaged.
  - The closest published system, BDAChat, needs a SAM fine-tuned on labelled buildings and a 7B language model for every building.

  Sources: [step 5b](Essential_task_delegation/Champion_Task/R16c-results/step5b/README.md), [how we compare](Essential_task_delegation/Research_Directions_Beyond_Finetuning.md#84-what-we-can-and-cannot-claim).
- **C4: a hybrid damage map that beats both of its parts.**
  - **How it works:** C4 sends each photo to the method that handles it best: the before-and-after U-Net for xBD-style photos, and find-then-grade for the rest.
  - **Graders that see more, averaged (since 2 Dec):** each building is graded by three networks that see 96 px of its surroundings, and their judgements are averaged. Averaging alone added 0.008 with no training; the graders that see more added 0.010 on top.
  - **How it was chosen:** each step on validation, then scored once on 2,007 unseen test pairs.
  - **The result:** destroyed-building IoU **0.448**, above both parts alone (0.398 and 0.390) and 49% above our 0.30 goal.

  Sources: [E7 step 2c](Essential_task_delegation/Champion_Task/E7-results/step2c/README.md), [E8](Essential_task_delegation/Champion_Task/E8-results/README.md), [R16c step 9](Essential_task_delegation/Champion_Task/R16c-results/step9/compare/README.md).
- **Counts that never come from a language model.**
  - Every building becomes a row in a table: its class, area, position, and distance to the nearest destroyed building. Every count is an exact query on that table.
  - Language models guess numbers: passing the counts through our 7B cut accuracy from 37.0% to 27.0%. So no count ever goes through one.

  Source: [ledger](Essential_task_delegation/Task_Ledger.md).
- **Every count comes with a likely range.** The range is frozen on validation and tested once. It contains the true number of destroyed buildings on **89.1%** of unseen photos, and it's **2.23× narrower** than a blind rule's ranges. Source: [H5](Essential_task_delegation/Tamanna_task_2/Plan_3/README.md).
- **Rescue reports with zero wrong numbers.**
  - **What writes them:** our 7B writes six reports for rescue teams with the internet off.
  - **What they're written from:** the building table, the counts, the heatmap, and the EMS-98, INSARAG and Sphere guidelines.
  - **The checker:** a built-in checker verifies every number against those facts while the model writes, and sends back any section with a wrong, unsourced or misused number.
  - **The result:** **0** bad numbers in 12 reports. The cloud system we started from, DisasTeller on Google's Gemini, had 0 citations and 33 invented plan numbers.
  - **Across ten events (7 Dec):** the same flow on ten unseen test pairs, one per disaster event, wrote 60 reports with internet off. All ten pass the five pass rules, and the check finds **0 wrong, unsourced or misused numbers among 1,027**.

  Sources: [run 4](Essential_task_delegation/Offline_RAG_KR2/results/t2_step5_c4_fix3/README.md), [number check](Essential_task_delegation/Offline_RAG_KR2/results/t2_step7/README.md), [ten events](Essential_task_delegation/Offline_RAG_KR2/results/t2_step8_ten/README.md).
- **Generated before-photos tested and rejected (closed 6 Dec, negative result).**
  - **Why we tested it:** our best maps compare a before-photo with an after-photo. For places with no before-photo, we tested whether pix2pix or a fine-tuned InstructPix2Pix diffusion model (10 epochs, 57,980 pairs, 12.9 h on T4) can synthesize a usable before-photo for R11.
  - **The result:** although real before-photos passed through InstructPix2Pix's VAE scored 0.5755 mIoU (above the 0.5604 bar), both generators failed our pre-registered decision rule on the 605 clean validation pairs: pix2pix scored **0.4216** mIoU and fine-tuned InstructPix2Pix scored **0.3816** mIoU (below copying the after-photo at 0.4046 and far below our after-only U-Net R9 at 0.5402). When no before-photo exists, the system stays on R9.

  Source: [Layer 3 results](Essential_task_delegation/Layer3_Task/results/step3c-ip2p/rule_tests.csv).

### Testing the benchmark itself

- **We found three flaws in a NeurIPS 2025 benchmark.**
  - **Leaks:** comparing image contents by pixel hash shows that 40 of the 645 validation pairs share a before-photo with training, and 186 benchmark questions use a training photo. We report every score on the clean data too. Source: [E5](Essential_task_delegation/Champion_Task/E5-results/E5/README.md).
  - **Counting questions answerable without the photo:**
    - **The first pattern:** a rule that never looks at the image gets 66.98% right; it picks the middle option whenever the largest is above 20.
    - **A second pattern on the rest:** even on the 2,002 questions where that trick fails, the options give the answer away. When 0 is one of the options (440 questions) it is never right, and the second-smallest option is right 41% of the time.
    - **What it means:** with its photos taken away, our 3B scores **64.0%** on those questions, more than with them (57.4%). So the benchmark's counting scores don't show counting from the photo, and we judge counting by how far an exact number is from the truth instead.

    Sources: [E7 step 3c](Essential_task_delegation/Champion_Task/E7-results/step3c/README.md), ["no photo" check](Essential_task_delegation/Champion_Task/L2-step7-results/compare/README.md).
  - **Misaligned photo pairs:** before- and after-photos are shifted by more than 2 pixels in 52% of the benchmark's BRIGHT pairs. Source: [ledger](Essential_task_delegation/Task_Ledger.md).

### Offline: in a browser and on a laptop

- **The damage map runs entirely inside a web browser.**
  - **What runs:** the before-and-after U-Net, compressed to 8 bits (33 MB, within 0.0014 destroyed IoU of full precision).
  - **Where:** on the visitor's own photos, in their browser, in 3–5 seconds. There's no server and no upload.
  - **The match:** the output is the same, pixel for pixel, as the model run natively.
  - **Offline:** the site installs as an app and keeps working with the internet off.

  Sources: [L1c](Essential_task_delegation/Champion_Task/L1C-results/L1c/README.md), [browser test](Essential_task_delegation/Champion_Task/T3-browser-test/README.md), [website](Essential_task_delegation/T3_Website/README.md).
- **No GPU needed.**
  - **The 3B:** on an ordinary laptop processor, in 4 bits, it needs 4.67 GB of RAM and answers as well as on a GPU: 39.72% against 40.83% on the same 360 questions (p = 0.597, no real difference).
  - **C4's full map:** 163.7 seconds per photo on the same kind of processor.

  Sources: [laptop](Essential_task_delegation/Champion_Task/L3-results/laptop/README.md), [map on a CPU](Essential_task_delegation/Champion_Task/L3-results/step8/README.md).
- **A website that proves its numbers.** Every number on the site is tied to its source file and the exact text in it. The build refuses to publish if a single number doesn't match (48 numbers checked). Source: [how it works](Essential_task_delegation/T3_Website/README.md#where-every-number-comes-from).

**How we know it's real:**
- every expectation and pass rule was written down before its run;
- every test set was scored once;
- every head-to-head comparison uses paired statistical tests.

See [how to read the numbers](#41-how-to-read-the-numbers).

---

## 2. How the System Works (Visual Walkthrough)

```text
Before photo ──► SAM 3 outlines every building ──┐
                                                 ▼
After photo  ──► Siamese ResNet-18 grader  ──► Building-level damage map + SQLite building table
                 (or 6-channel Before+After U-Net; best results combine both by imagery source)
                                                 │
         ┌───────────────────────────────────────┼────────────────────────────────────────┐
         ▼                                       ▼                                        ▼
 Fixed table queries                  Damage-density heatmap                    Offline hybrid search
 (exact counts & filters)         (3 search hot spots + 3 safe zones)      (405 EMS-98 / INSARAG / Sphere chunks)
         │                                       │                                        │
         └──────────────► Fine-tuned Qwen2.5-VL-7B (fixed offline workflow) ◄─────────────┘
                                                 │
                                                 ▼
                         Six structured responder reports with real citations
```

Below is the step-by-step flow as shown on the **How it works** page of our live website. These screenshots were taken from it on 20 Dec ([`Wireframes/live/`](Essential_task_delegation/Wireframes/live/)). The first prototype's 43 screenshots, with notes, are in [`Essential_task_delegation/Wireframes/`](Essential_task_delegation/Wireframes/README.md).

| Step 1: Two Satellite Photos | Step 2: Every Building Gets a Grade |
|---|---|
| ![Step 1: Before and after photos](Essential_task_delegation/Wireframes/live/02_how_step1.jpg) | ![Step 2: Building damage map](Essential_task_delegation/Wireframes/live/03_how_step2.jpg) |
| **Input:** A $1024 \times 1024$ before-disaster photo and after-disaster photo of the same location from the [DisasterM3](others/lit%20review_research%20papers/) dataset. | **Segmentation & Grading:** Each building is classified as **Intact** (green), **Damaged** (yellow), or **Destroyed** (red, hatched). The system's map, **C4**, uses the before-and-after U-Net on xBD-style photos and find-then-grade on the others: destroyed IoU **0.448** on 2,007 unseen test pairs, against 0.398 and 0.390 for each alone. |

| Step 3: Each Building Becomes a Table Row | Step 4: Counts Come From the Table |
|---|---|
| ![Step 3: Building table row](Essential_task_delegation/Wireframes/live/04_how_step3.jpg) | ![Step 4: Counts from the table](Essential_task_delegation/Wireframes/live/05_how_step4.jpg) |
| **Structured Table:** Each building outline is stored as a row with its ID, class, pixel area, center coordinates, and distance to the nearest destroyed building. | **Deterministic Counting:** Counts are read directly from the table (`37.0%` accuracy on 1,701 benchmark questions from the table alone vs. `27.0%` when passed through the 7B VLM). |

| Step 5: Where to Search First (Heatmap) | Step 6 & 7: Offline Guidelines & Six Reports |
|---|---|
| ![Step 5: Danger heatmap and safe areas](Essential_task_delegation/Wireframes/live/06_how_step5.jpg) | ![Step 7: Six offline reports](Essential_task_delegation/Wireframes/live/08_how_step7.jpg) |
| **Hot Spots & Safe Staging:** Purple shows dense damage. Circles `1`–`3` mark priority search hot spots; squares `S1`–`S3` mark open ground farthest from damage. | **Offline Reports:** Hybrid search retrieves relevant EMS-98, INSARAG, and Sphere passages (`27/30` recall), and our fine-tuned 7B writes six responder reports offline, from C4's building table, counts and heatmap. Every number is checked while it writes: **0** wrong, unsourced or misused numbers among 1,027 in 60 reports for ten unseen test pairs. The photo is faded on this step because the reports were written for other test pairs, and the page says so. |

---

## 3. Inside the Interactive Showcase Website (live at [aftermap.vercel.app](https://aftermap.vercel.app))

We built a 7-page offline-capable web application where every number is automatically verified against its source file in this repository on every build, and **no network request ever leaves the local machine**. The live site is built from [`Essential_task_delegation/T3_Website_v2/`](Essential_task_delegation/T3_Website_v2/README.md), and the screenshots below were taken from it on 20 Dec. The first prototype, [`T3_Website/`](Essential_task_delegation/T3_Website/README.md), is kept as it was.

Added to the live site since the first prototype (to 17 Dec):
- **Home:** a 3D point-cloud city of a real gallery map, which the camera flies through as six stages explaining the system scroll by. It comes with four colour themes.
- **Bangla:** a language switch (বাংলা) on all seven pages.
- **Explore:** an offline street map and "Open in Google Maps" links for the 4 gallery pairs with map coordinates, still with no outside requests.
- **Offline:** after the first visit, the site works with the internet switched off.
- **Top bar:** it tucks away while you scroll down and comes back when you scroll up.

### Interactive Map Workspace (`Explore`)

| Inspecting Individual Buildings | Answering Fixed Spatial Questions |
|---|---|
| ![Clicking a building on Explore](Essential_task_delegation/Wireframes/live/11_explore_click-a-building.jpg) | ![Fixed question and its query](Essential_task_delegation/Wireframes/live/13_explore_fixed-question.jpg) |
| Click any building on the map (which also zooms and pans) to see its exact row from the building table: damage class, area, centre, bounding box, and distance to the nearest destroyed building. | Select a pre-verified responder question (here, *"How many intact buildings are within 100 px of a destroyed building?"*) to highlight the exact 14 buildings and view the underlying query. |

| 3D Damage View | Ground-Truth Comparison Layer |
|---|---|
| ![3D damage city view](Essential_task_delegation/Wireframes/live/18_explore_3d-damage-city.jpg) | ![Ground truth overlay](Essential_task_delegation/Wireframes/live/21_explore_layer_ground-truth.jpg) |
| Extrudes the 2D building footprints by damage state (intact tallest, damaged lower, destroyed almost flat) for quick visual triage, labelled on the page as a 3D view of 2D results, not a reconstruction: a block's height only repeats its class. | Toggle the dataset's true labels underneath our model's outlines to inspect exactly where the model succeeds and where it misses. |

### Real Performance Across Six Disaster Types (Typical Cases, Not Cherry-Picked)

The gallery includes six validation pairs, one per disaster type, selected by a rule fixed *before* inspecting the maps: the pair with the **median Destroyed IoU** for each event among clean validation pairs with at least 5,000 destroyed pixels. This shows both where the models work well and where they struggle ([source](Essential_task_delegation/Champion_Task/T3-gallery-export-results/README.md)). Each picture is the before-and-after model's map as Explore first shows it, with the before-photo left of the slider and the after-photo right of it:

| | | |
|---|---|---|
| <img src="Essential_task_delegation/Wireframes/live/23_event_hurricane-harvey.jpg" alt="Hurricane Harvey" width="260"><br>**Hurricane Harvey** (Flood/Wind)<br>Destroyed IoU: `0.000` (U-Net) / `0.000` (Find-then-grade) | <img src="Essential_task_delegation/Wireframes/live/24_event_midwest-flooding.jpg" alt="Midwest flooding" width="260"><br>**Midwest Flooding** (Flood)<br>Destroyed IoU: `0.000` (U-Net) / `0.000` (Find-then-grade) | <img src="Essential_task_delegation/Wireframes/live/25_event_moore-tornado.jpg" alt="Moore tornado" width="260"><br>**Moore Tornado** (Tornado)<br>Destroyed IoU: `0.659` (U-Net) / `0.531` (Find-then-grade) |
| <img src="Essential_task_delegation/Wireframes/live/26_event_palu-tsunami.jpg" alt="Palu tsunami" width="260"><br>**Palu Tsunami** (Tsunami)<br>Destroyed IoU: `0.277` (U-Net) / `0.314` (Find-then-grade) | <img src="Essential_task_delegation/Wireframes/live/27_event_santa-rosa-wildfire.jpg" alt="Santa Rosa wildfire" width="260"><br>**Santa Rosa Wildfire** (Wildfire)<br>Destroyed IoU: `0.752` (U-Net) / `0.762` (Find-then-grade) | <img src="Essential_task_delegation/Wireframes/live/28_event_turkey-earthquake.jpg" alt="Turkey earthquake" width="260"><br>**Turkey Earthquake** (Off-nadir angle)<br>Destroyed IoU: `0.000` (U-Net) / **`0.460`** (Find-then-grade) |

### In-Browser Field Model (`Try it`) & Transparent Report Auditing (`Reports`)

| In-Browser 33 MB Field Model (`Try it`) | Word-for-Word Offline Reports (`Reports`) |
|---|---|
| ![Try it in-browser model](Essential_task_delegation/Wireframes/live/31_try-it_result.jpg) | ![Offline reports with error annotations](Essential_task_delegation/Wireframes/live/33_reports.jpg) |
| Runs our 8-bit U-Net (`33 MB`) via WebAssembly directly on the visitor's device, with zero server uploads, matching native execution on **100% of pixels** (`0 / 1,048,576` differ). It takes **2.1 to 5.5 s** per photo after the first run in Chrome and Edge on a 20-thread PC ([browser test](Essential_task_delegation/Champion_Task/T3-browser-test/README.md)). The screenshot, from a headless browser on that PC, took 10.4 s. | Shows the twelve reports our system wrote offline for two unseen test pairs, word for word, beside the pair's map. Every number in them was checked (0 wrong), and wording that doesn't match the photo, the map or the facts is underlined, with a note explaining it. |

---

## 4. Results, Comparisons and Decisions (as of 1 Dec 2026)

This section is the consolidated record: every step we took, what it scored, what it was compared with, and what we decided. Each overview table is followed by collapsible blocks (click a title) with the full comparison behind each decision; the benchmark ranking is shown in full. The CSE499A experiments are in the [archived CSE499A README](others/CSE499A/README.md). The full tables are in [`Model_Comparison_Report.md`](Essential_task_delegation/Model_Comparison_Report.md), every decision with its reason is in [`Task_Ledger.md`](Essential_task_delegation/Task_Ledger.md), and the day-by-day log is in [`Progress_Tracker.md`](Essential_task_delegation/Progress_Tracker.md). The final paper, slides, poster, website and app were due on 8 Dec.

### 4.1 How to read the numbers

- **IoU (intersection over union)** measures how well a predicted area overlaps the true area: `0` is no overlap, `1` is a perfect match.
  - **mIoU** is the average over the four classes (background, intact, damaged, destroyed).
  - **Destroyed IoU** is our hardest and most important score: destroyed buildings are only **0.33%** of all pixels.
  - **Building IoU** treats all three building classes as one ("is this a building at all?").
- **Clean validation (605 pairs):** an audit ([E5](Essential_task_delegation/Champion_Task/E5-results/E5/README.md)) found that 40 of the 645 validation pairs share a before-photo with the training set. Validation scores below use the 605 clean pairs.
- **Unseen test set (2,007 pairs):** built from the dataset's official test split ([E6](Essential_task_delegation/Champion_Task/E6-results/E6/README.md)), including 414 pairs from the Turkey earthquake. Nothing was tuned on it; it is used only to confirm.
- **The question benchmark:** DisasterM3's **10,675 colour-photo questions** in six tasks:
  - **DTR:** disaster type;
  - **BBR:** objects bearing the disaster;
  - **BDC:** building damage counting;
  - **DRE:** road damage;
  - **DSR:** disaster scene;
  - **ORR:** relational reasoning.

  The **mean of six** is the average of the six task scores.
- **Fair counting questions (2,002):** in 1,580 counting questions the middle answer option is always right, so a **blind rule** that never looks at the photo scores 66.98%. On the counting questions whose largest option is 20 or less, the blind rule scores 40.9%, and models are judged there.
- **"Beyond chance"** means an exact McNemar test: the same questions, compared one by one, with p < 0.05.
- **TTA (test-time augmentation):** the map is predicted on 8 flipped and turned copies of the photo and averaged.
- **Precision formats:**
  - **fp16:** 16-bit numbers;
  - **NF4:** 4-bit numbers, for a GPU;
  - **Q4_K_M:** 4-bit numbers, for llama.cpp on a laptop CPU.
- **LoRA / QLoRA:** training a small add-on to a model instead of the whole model; QLoRA keeps the base model in 4 bits while doing so.
- **Distillation:** a small model learns from a big one; here our 3B (3 billion parameters) learned from our 7B.

### 4.2 The four goals: where we stand

| Goal | Target | Where we stand (3 Dec 2026) | Status |
|---|---|---|---|
| **O1. Building damage map** | Destroyed IoU above 0.30 and mIoU above 0.52 | **C4, the system's map** (the before-and-after U-Net on xBD-style photos, find-then-grade on the sharper ones; since 2 Dec each building is graded by three graders that see its surroundings, averaged): **0.3905** destroyed IoU and 0.6008 mIoU on clean validation; **0.4477** and 0.5657 once on the 2,007 unseen test pairs ([E7 step 2c](Essential_task_delegation/Champion_Task/E7-results/step2c/README.md), [E8](Essential_task_delegation/Champion_Task/E8-results/README.md), [R16c step 9](Essential_task_delegation/Champion_Task/R16c-results/step9/compare/README.md)) | **Met** on validation and test |
| **O2. Questions and counting** | Beat the base model's 34.2% on counting; re-score all six tasks | **Our distilled 3B scores 43.74 on the mean of six** (44.49 in 4 bits; 46.81 for a second training seed): above its teacher, our 7B (39.20), the paper's fine-tuned 7B (40.45) and GPT-4.1 (42.28) ([comparison](Essential_task_delegation/Champion_Task/L2-step4-results/full/comparison/README.md), [second seed](Essential_task_delegation/Champion_Task/L2-step4-results/cs7-full/L2S4/README.md)). Its 806 multiple-choice training examples taught it to read the counting options ([L2 step 7b](Essential_task_delegation/Champion_Task/L2-step7b-results/compare/README.md)). Counting: 49.79% on all counting questions, **57.45% on the fair ones** against the blind rule's 40.9%; but with its photos taken away it scores 64.04% on the fair ones, so these numbers show the options, not counting from the photo ([L2 step 7](Essential_task_delegation/Champion_Task/L2-step7-results/compare/README.md)). Asked for a plain number with no options, it is right on only 35.6% once snapped to the nearest option ([L2 step 4d](Essential_task_delegation/Champion_Task/L2-step4-results/full/no-options/README.md)), so the counts the system reports come from the damage map, with a likely range ([H5](Essential_task_delegation/Tamanna_task_2/Plan_3/README.md)) | **Met**, with the counting caveat stated |
| **O3. Offline reports** | Reports written offline by our own model, from our map, counts, heatmap and guidelines, with real citations | The whole chain ran with the internet off: **0 wrong, unsourced or misused numbers in the 12 reports** on two test pairs ([T2 step 5](Essential_task_delegation/Offline_RAG_KR2/results/t2_step5_c4/README.md)). Our 7B stays the writer: 3 wrong numbers against 15 for a small text-only model ([T2b](Essential_task_delegation/Offline_RAG_KR2/results/t2b/README.md)). **On a laptop with no GPU (3 Dec):** the same flow with our 7B in 4 bits wrote both pairs' 12 reports in 45–50 min per pair, with **244 numbers, 0 wrong, unsourced or misused** ([laptop run](Essential_task_delegation/Offline_RAG_KR2/results/t2_laptop/t2_laptop/README.md)). **On ten unseen events (7 Dec):** 60 reports, **1,027 numbers, 0 wrong, unsourced or misused**, every scene passing the five rules ([T2 step 8](Essential_task_delegation/Offline_RAG_KR2/results/t2_step8_ten/README.md)) | **Met** on ten test events on GPUs, and on two pairs on a laptop processor |
| **O4. Field-ready models** | A compact segmenter and a 3B distilled from our 7B | **33 MB 8-bit U-Net**, 1.6–1.8 s per photo on a 4-thread CPU, within 0.0014 destroyed IoU of full precision, 3–5 s in a browser ([L1b](Essential_task_delegation/Champion_Task/L1B-results/L1b/README.md), [L1c](Essential_task_delegation/Champion_Task/L1C-results/L1c/README.md)). **The 3B in 4 bits peaks at 3.03 GB** on a T4; on a laptop CPU with no GPU it needs 4.67 GB and answers as on the T4, at 84 s per question ([laptop](Essential_task_delegation/Champion_Task/L3-results/laptop/README.md)). C4's full map also runs on a laptop CPU: 164 s per photo ([L3 step 8](Essential_task_delegation/Champion_Task/L3-results/step8/README.md)) | **Met** |

---

### 4.3 Damage maps: every step, its result and the decision

| # | Step (dates) | What we tried | Result (destroyed IoU unless stated) | Compared with | Decision |
|---|---|---|---|---|---|
| 1 | CSE499A baseline (B1) | U-Net, ResNet-34, after-photo only, photos shrunk to 512 px | mIoU 0.4619, destroyed 0.1658 | n/a | Starting point |
| 2 | Team sprint (13 Oct) | Each member changed one thing: sampling, copy-paste, architecture (U-Net++, DeepLabV3+, MA-Net), loss, encoder, crops | Best: Focal Tversky + Lovász loss with a ResNet-50 encoder, 0.5296 / 0.2790 | B1 | That loss and encoder became the reference recipe (R1) ([sprint](Essential_task_delegation/Ablation_Study_Reference_and_QA_Prep.md)) |
| 3 | One change at a time from R1 (to 18 Oct) | Copy-paste, loss settings, U-Net++, a rare-class sampler, stronger augmentation, sampler + copy-paste (R9), each scored on all 645 pairs | No change beat R1 beyond seed noise. R9 reached **0.3001** with TTA on seed 42, but **0.2941** on seed 7 (mean 0.2971) | R1's three seeds: mean 0.2831 | **Fine-tuning the after-only U-Net closed (18 Oct)**; structural changes next |
| 4 | Before-and-after input (R11) | The before-photo added as 3 more input channels | mIoU **0.5875** (+0.044), destroyed 0.2965; only 28% of missed destroyed pixels called background, against 58% for R9 | R9 | **Kept**: the U-Net half of the system ([R11](Essential_task_delegation/Champion_Task/R11-results/d4_R11/D4_R11.csv)) |
| 5 | More training data (R12) | 1,619 extra xBD tiles | No change beyond noise (0.2945 against 0.2965) | R11 | Not used ([E4](Essential_task_delegation/Champion_Task/E4-results/E4/README.md)) |
| 6 | Leak audit (E5, 26 Oct) | Image hashes compared across the splits | 40 of 645 validation pairs share a before-photo with training | n/a | **Every validation score is reported on the 605 clean pairs** |
| 7 | Find-then-grade (R16 to R16c) | SAM 3 outlines every building on the before-photo; our Siamese ResNet-18 grader grades each building from before- and after-crops | **0.3065** on clean validation, mean of 3 grader seeds | 0.30 target | **Goal O1 met on clean validation**, narrowly ([step 5b](Essential_task_delegation/Champion_Task/R16c-results/step5b/README.md)) |
| 8 | Ideas tested on the grader | Aligned crops; super-resolution of small crops (Swin2SR, Real-ESRGAN); a smaller destroyed penalty | 0.3048; 0.3025 and 0.3006; C4 falls from 0.3501 to 0.2287 | 0.3066 | **None adopted** ([step 6](Essential_task_delegation/Champion_Task/R16c-results/step6/README.md), [7](Essential_task_delegation/Champion_Task/R16c-results/step7/README.md), [8](Essential_task_delegation/Champion_Task/R16c-results/step8/README.md)) |
| 9 | Smaller building finders (L4) | Three EfficientSAM3 models in place of SAM 3 | Building IoU 0.010–0.054 | SAM 3's 0.6302 | **SAM 3 stays the finder** ([L4](Essential_task_delegation/Champion_Task/L4-results/L4/README.md)) |
| 10 | Our 7B as the grader (L0b) | The 7B's vision part trained on building crops | 176 of 300 buildings right | Our grader: 212 | **The grader stays** ([L0b](Essential_task_delegation/Champion_Task/L0b-results/L0b/README.md)) |
| 11 | Mixing the two maps (E7, 19 Nov) | Five ways to combine the U-Net and find-then-grade, chosen on validation before the test | **C4 (U-Net on xBD-style photos, find-then-grade on the others): 0.3501** validation, **0.4296** on the 2,007 unseen test pairs | U-Net alone 0.3984, find-then-grade alone 0.3898 (test) | **C4 is the system's damage map** (table below) |
| 12 | Field formats (L1, L1b, L1c) | ONNX, 8-bit with the first and last layers kept full precision | 33 MB, 1.6–1.8 s per photo on a CPU, loss ≤ 0.0014 destroyed IoU; 100% pixel match in a browser | Full precision | **The 8-bit U-Net is the field and browser model** |
| 13 | A laptop with no GPU (L3 step 8, 30 Nov) | C4's full map (SAM 3 + grader) on a laptop CPU | 163.7 s per photo, 6.85 GB at peak; 7 of 8 outline sets match the GPU's | n/a | C4 can run with no GPU, slowly; the 8-bit U-Net stays the fast map |
| 14 | Drone photos (Task A, 1-6 Dec) | The after-only U-Net (R9) on RescueNet's drone photos at 0.5 m: zero-shot (A1), fine-tuned on RescueNet's official split (A2), GPS overlap check (A2-3), and fine-tuned on a strict geographic area split with 10 m gap and 0 overlap (A3, 436 held-out north-west photos) | A1: building IoU **0.318**, destroyed **0.099**. A2 (official split, seen ground): **0.738** and **0.559**. **A3 (unseen ground, 436 photos): building IoU 0.5343, destroyed IoU 0.4115, mIoU 0.5246** (vs R9 0.2401 / 0.1481 and A2 0.6546 / 0.5400 on the same 436 photos) | Bars fixed before A1: 0.47 and 0.23 | **A3 passes both bars on unseen ground** (0.73 GPU h on a T4, epoch 31 of 40, 0 overlapping test photos); **a second seed fails the building bar** (0.3851 / 0.3267, epoch 1 of 40 kept), so it holds for one of two seeds ([A3s7](Essential_task_delegation/Tamanna_task_2/Plan_4/results/TaskA3s7-RescueNet-area/README.md)). Shows adaptation to straight-down drone imagery on unseen streets within the same storm; seen-ground overlap in A2 added ~0.12 IoU ([A1](Essential_task_delegation/Tamanna_task_2/Plan_4/TaskA_RescueNet_README.md), [A2/A2-3](Essential_task_delegation/Tamanna_task_2/Plan_4/TaskA2_FineTune_README.md), [A3](Essential_task_delegation/Tamanna_task_2/Plan_4/TaskA3_AreaSplit_README.md)) |
| 15 | Generated before-photos (Layer 3, closed 6 Dec) | When no before-photo exists, generate one with pix2pix (step 2b) or fine-tuned InstructPix2Pix (step 3a, 10 epochs / 57,980 pairs); also tested VAE round-trip (3.0) and real-except-damage ceiling (2c) | VAE check: 0.5755 mIoU; edited ceiling: 0.5334; pix2pix: **0.4216**; fine-tuned InstructPix2Pix: **0.3816** mIoU, **0.0927** destroyed IoU (fails all three tests: -0.1586 vs R9, -0.0230 vs copy) | Bar 0.5604; R9 (no before-photo) 0.5402; copy 0.4046 | **Closed (negative result):** system stays on R9 when no before-photo exists; paid CraftX run (step 3b) cancelled ([step 3c](Essential_task_delegation/Layer3_Task/results/step3c-ip2p/rule_tests.csv), [scores](Essential_task_delegation/Layer3_Task/results/step3c-scores/set_scores.csv)) |
| 16 | One grader made of three (E8, 2 Dec) | Each building graded by the average of the three graders' probabilities, instead of three separate maps. Also tried: the U-Net's vote inside each outline, and leaning on neighbouring buildings | **0.3626** on validation, **0.4379** on the 2,007 unseen test pairs (+0.0084; 95% of 10,000 redraws +0.005 to +0.012); Turkey 0.323 → 0.355 | C4 as before: 0.3501 and 0.4296 | **Adopted on 2 Dec**, with no training; replaced the same evening by step 17. The U-Net's vote and the neighbours added nothing beyond it ([E8](Essential_task_delegation/Champion_Task/E8-results/README.md)) |
| 17 | Graders that see more (R16c step 9, 2 Dec) | Three new graders: a Siamese ResNet-50 (instead of ResNet-18) on 160 px crops with 96 px of each building's surroundings (instead of 128 and 32), averaged; also all six graders averaged | **0.3905** on validation, **0.4477** on the 2,007 unseen test pairs (+0.0098; 95% of 10,000 redraws +0.001 to +0.020); Turkey 0.355 → 0.376; all six averaged 0.3819 on validation | Step 16: 0.3626 and 0.4379 | **Adopted: C4's grading since 2 Dec**, 3.9 GPU h of training ([step 9](Essential_task_delegation/Champion_Task/R16c-results/step9/compare/README.md)) |
| 18 | Two more grader tries (R16c steps 10 and 11, 7 Dec) | Step 10: step 9's graders shown each crop in 8 flips and turns, answers averaged (no training). Step 11: three ConvNeXt-Tiny graders on step 9's crops, alone and averaged with step 9's | Validation: 8 flips and turns **0.3865**; ConvNeXt graders **0.3727** alone, **0.3851** averaged with step 9's. Both graded held-out training buildings better than step 9 | Step 17: 0.3905 (rule: +0.005 needed) | **Neither adopted; step 9's graders stay.** Not run on the test pairs, as the rule fixed before the runs says ([steps 10-11](Essential_task_delegation/Champion_Task/R16c-results/step11/compare/README.md)) |

**Why C4 works** ([E7](Essential_task_delegation/Champion_Task/E7-results/step2/README.md)): on the 2,007 unseen test pairs, the two methods score almost the same overall, but they fail in different places:

| Method on 2,007 Unseen Test Pairs | Destroyed IoU (All 2,007 Pairs) | Destroyed IoU (Turkey Earthquake, 414 Pairs) | Destroyed IoU (All Other Events, 1,593 Pairs) | Mean IoU | Building Footprint IoU |
|---|---:|---:|---:|---:|---:|
| **Before-and-After U-Net** (ResNet-50, 8-view TTA) | 0.3984 | 0.0867 | **0.4672** | **0.5721** | **0.6944** |
| **Find-then-Grade** (SAM 3 outlines + Siamese ResNet-18 grader) | 0.3898 | **0.3233** | 0.4105 | 0.5129 | 0.5416 |
| **Combined Mix (C4)** (U-Net on xBD imagery, Find-then-Grade on others) | 0.4296 | 0.3231 | 0.4610 | 0.5555 | 0.6221 |
| C4 with one grader made of three (E8, 2 Dec) | 0.4379 | 0.3554 | 0.4609 | 0.5603 | 0.6233 |
| **C4 with three graders that see more** (R16c step 9, since 2 Dec) | **0.4477** | **0.3760** | 0.4686 | 0.5657 | 0.6237 |

- **Why they complement each other:** The Before-and-After U-Net is stronger on standard overhead xBD satellite imagery (`0.4672`), but almost completely misses destroyed buildings in the off-nadir Turkey earthquake imagery (`0.0867`). Find-then-grade outlines buildings one by one with SAM 3 and grades each crop, achieving **`0.3233`** on Turkey.
- **Confirmed beyond noise:** Across 10,000 bootstrap redraws of the 2,007 test pairs ([E7 step 2c](Essential_task_delegation/Champion_Task/E7-results/step2c/README.md)), the Combined Mix leads the U-Net alone by **+0.031** (`95% CI: +0.008 to +0.057`) and leads Find-then-grade alone by **+0.040** (`95% CI: +0.027 to +0.055`).

---

#### The comparisons behind each damage-map step

Click a step to see its full comparison. Numbers are on the 645 validation pairs unless a table says clean (605) or test (2,007).

<details>
<summary><b>Step 2 · The team sprint (13 Oct): one change each from the CSE499A baseline</b></summary>

Not directly comparable across groups: the A runs trained for 10 epochs only, the B and C runs were scored on photos shrunk to 512 px, and the D runs on random crops.

| Run | Change from the baseline | mIoU | Damaged IoU | Destroyed IoU | Note |
|---|---|---|---|---|---|
| **B1** | The CSE499A baseline | 0.4619 | 0.2636 | 0.1658 | Destroyed recall 0.661, precision 0.18 |
| A1 | 10-epoch reference | 0.3978 | 0.1831 | 0.0898 | 10 epochs |
| A2 | Sampler: destroyed photos 10×, damaged 5× | 0.4051 | 0.1783 | 0.1017 | 10 epochs |
| A3 | Copy-paste of damaged and destroyed buildings | 0.4017 | 0.1783 | 0.0949 | 10 epochs |
| B2 | U-Net++ | 0.4405 | 0.2458 | 0.1307 | |
| B3 | U-Net++ with scSE attention | 0.4367 | 0.2311 | 0.1252 | |
| B4 | DeepLabV3+ | 0.4052 | 0.1935 | 0.0923 | Highest destroyed recall (0.761), precision 0.095 |
| B5 | MA-Net | 0.2314 | 0 | 0 | Predicted background everywhere |
| C2 | Focal Tversky 0.3 / 0.7 / 2.0 | 0.5181 | 0.3306 | 0.2568 | The biggest single gain |
| C3 | Focal Tversky 0.25 / 0.75 / 1.33 | 0.5203 | 0.3333 | 0.2727 | |
| C4 (sprint run) | Focal Tversky, then + Lovász for the last 8 epochs | 0.5233 | 0.3326 | 0.2722 | Not the C4 damage map |
| **C5** | The same with a ResNet-50 encoder | **0.5296** | **0.3372** | **0.2790** | The sprint's best |
| C6 | The same with EfficientNet-B4 | 0.5257 | 0.3355 | 0.2725 | 36% slower |
| D1c + TTA | Random 768 px crops, with TTA | 0.4902 | 0.3192 | 0.1953 | Scored on crops |
| D3 + TTA | Another 768 px model, with TTA | 0.4864 | 0.3044 | 0.1946 | |

Source: [Ablation_Study_Reference_and_QA_Prep.md §4](Essential_task_delegation/Ablation_Study_Reference_and_QA_Prep.md).
</details>

<details>
<summary><b>Step 3 · One change at a time from R1 (to 18 Oct): 11 runs, two seeds where it mattered</b></summary>

Every run uses R1's recipe (ResNet-50 U-Net, Focal Tversky then Lovász, 768 px crops, 40 epochs) with the one change listed.

| Run | Change from R1 | mIoU | Damaged IoU | Destroyed IoU | Destroyed recall | mIoU, TTA | Destroyed IoU, TTA | GPU-h |
|---|---|---|---|---|---|---|---|---|
| R1 | The reference (seed 42) | 0.5374 | 0.3578 | 0.2686 | 0.467 | 0.5440 | 0.2822 | 7.2 |
| R1b | R1 repeated, same seed | 0.5427 | 0.3602 | 0.2796 | 0.482 | 0.5452 | 0.2832 | 7.3 |
| R1s7 | R1 with seed 7 | 0.5402 | 0.3542 | 0.2815 | 0.486 | 0.5443 | 0.2839 | 6.5 |
| R2 | Copy-paste of destroyed buildings | 0.5369 | 0.3564 | 0.2681 | 0.432 | 0.5415 | 0.2676 | 6.5 |
| R3 | Focal Tversky 0.25 / 0.75 / 1.33 | 0.5402 | 0.3635 | 0.2790 | 0.507 | 0.5444 | 0.2845 | 6.2 |
| R4 | U-Net++ | 0.5267 | 0.3416 | 0.2551 | 0.464 | 0.5324 | 0.2628 | 20.1 |
| R5 | Sampler (destroyed 10×, damaged 5×) | 0.5354 | 0.3460 | 0.2898 | 0.524 | 0.5391 | 0.2917 | 6.2 |
| R8 | Stronger augmentation | 0.5342 | 0.3498 | 0.2703 | 0.452 | 0.5374 | 0.2714 | 6.3 |
| R9 | Sampler + copy-paste | 0.5373 | 0.3471 | 0.2921 | 0.500 | 0.5440 | **0.3001** | 6.1 |
| R10 | Sampler + R3's loss settings | 0.5345 | 0.3433 | 0.2891 | 0.520 | 0.5406 | 0.2969 | 6.7 |
| R9s7 | R9 with seed 7 | 0.5382 | 0.3500 | 0.2847 | 0.503 | 0.5453 | 0.2941 | 6.4 |

Averaged over seeds, with TTA: **R1's recipe** mIoU 0.5445, destroyed 0.2831; **R9's recipe** 0.5447 and **0.2971**. R9 passed 0.30 on one seed only, so the goal was not claimed and fine-tuning closed. Source: [Ablation_Study_Reference_and_QA_Prep.md §7](Essential_task_delegation/Ablation_Study_Reference_and_QA_Prep.md).
</details>

<details>
<summary><b>Between steps 3 and 4 · Diagnosis and data checks (E1, E2, D5, D5b, E3, E5, E6): what they found and what each decided</b></summary>

| Check | What it did | Result | Decision |
|---|---|---|---|
| E0 | Rescored the sprint's runs under one protocol | The B-series reproduced; B1 with TTA 0.4689 / 0.1763 | One scoring protocol for every later run |
| E1 · error diagnosis | Where do R9's missed destroyed pixels go? | **59.5% called background**, 24% intact, 17% damaged; building IoU 0.584 (0.591 with TTA) | Gate G2 (40% or more to background) → **before-and-after input (R11) first** |
| E2 · majority vote per building | Give every predicted blob its majority class | Destroyed IoU fell from 0.292 to 0.228 (0.300 to 0.234 with TTA), on R1 and R9s7 too | **Dropped** |
| D5 · xBD converter | Turn xBD tiles DisasterM3 left out into masks with DisasterM3's rules | Label map `[0, 1, 2, 2, 3, 255]`, agreeing on 97.8% of building pixels; **447 of the 1,007 new tiles are benchmark images** | Such tiles may train only a model that never answers benchmark questions |
| D5b · xBD tier3 | The same for tier3's 6,369 tiles | 97.2% agreement; the 3,122 tiles that aren't benchmark images hold no destroyed building | R12 adds 612 tiles, for the damage map only |
| E3 · SAM 3 as a finder | SAM 3, prompt "building", no training | Before-photo as a 2×2 grid: **building IoU 0.630** against R9's 0.591 (0.6302 against 0.5905 on clean pairs), 2.1 s per photo | **SAM 3 does the finding** (Gate G3) |
| E5 · leak audit | Image hashes across train, validation and benchmark | 40 of 645 validation pairs share a before-photo with training; 186 benchmark questions use a training after-photo | Clean validation (605) and clean scores reported beside every number |
| E6 · the test split | The official test split's ground truth, built once | 2,007 clean test pairs (414 from Turkey), nothing tuned on them | Used only to confirm choices made on validation |
| BRIGHT audit | DisasterM3's copies of BRIGHT tiles checked for scale and alignment | 0.30 m per pixel (xBD: 1.25–2.82 m); before- and after-photos shifted by more than 2 px in 52% of pairs, more than 5 px in 10%, worst 56 px | Aligned crops tested for the grader (no help, step 8 below) |

Sources: [Task_Ledger.md §4](Essential_task_delegation/Task_Ledger.md), [E1](Essential_task_delegation/Champion_Task/d4-champion-model-E1.ipynb), [D5](Essential_task_delegation/Champion_Task/d5-xbd-converter.ipynb), [E3](Essential_task_delegation/Champion_Task/e3-sam3-building-finding.ipynb), [E5](Essential_task_delegation/Champion_Task/E5-results/E5/README.md), [E6](Essential_task_delegation/Champion_Task/E6-results/E6/README.md).
</details>

<details>
<summary><b>Steps 4–5 · Before-and-after input (R11), its seed repeat, and extra xBD data (R12)</b></summary>

| Run | Change | mIoU | Damaged IoU | Destroyed IoU | Destroyed recall | mIoU, TTA | Damaged IoU, TTA | Destroyed IoU, TTA |
|---|---|---|---|---|---|---|---|---|
| R9 (for comparison) | After-photo only | 0.5373 | 0.3471 | 0.2921 | 0.500 | 0.5440 | n/a | 0.3001 |
| **R11** | Before-photo added (6 channels), seed 42 | 0.5811 | 0.3828 | 0.2911 | 0.388 | **0.5875** | 0.3956 | 0.2965 |
| R11s7 | R11 with seed 7 | 0.5867 | 0.4006 | 0.2869 | 0.374 | 0.5913 | 0.4081 | 0.2928 |
| R12 | R11 + 1,619 extra xBD tiles | 0.5820 | 0.3894 | 0.2898 | 0.384 | 0.5883 | 0.3997 | 0.2945 |

- mIoU rose by about 0.044; destroyed IoU did not.
- **Misses are less harmful:** only 28% of R11's missed destroyed pixels are called background, against 58% for R9.
- **R12:** +0.007 destroyed IoU on xBD photos and −0.002 on the others, both within noise ([E4](Essential_task_delegation/Champion_Task/E4-results/E4/README.md)).

</details>

<details>
<summary><b>Steps 6–8 · Find-then-grade, from the first grader to the tests that didn't help (super-resolution, aligned crops, the destroyed penalty)</b></summary>

| Step | What changed | Destroyed IoU (mIoU) | Verdict |
|---|---|---|---|
| R16 | First grader (96 px crops, equal class shares) | 0.261 at best | Calls too many intact buildings damaged |
| R16b | Grades corrected by the real class shares | 0.274 (0.585) | Not kept |
| R16c step 1 | A perfect grader on the same outlines: the ceiling | 0.614 (0.766) | The grader is the weak part, not the finding |
| R16c step 2 | Stronger grader (128 px crops, 20 epochs, score offsets) + R11's pieces SAM 3 missed | 0.316 / 0.311, two seeds, all 645 | Kept; but **without the 40 leaked pairs (E5) steps 2–3 score 0.2838–0.2980** |
| R16c step 3 | Step 2 with R11s7's pieces | 0.309 / 0.301 | Holds on a second U-Net seed |
| R16c step 5 | Grader trained on SAM 3's own outlines; SAM 3's outlines only | Clean: 0.3161 / 0.3051 | Passes on clean data |
| R16c step 5b | Third grader seed (44) | Clean: 0.2982; **mean of three 0.3065** | Goal O1 met on the mean, narrowly |
| R16c step 6 | Crops aligned between the two photos | 0.3048 against 0.3066 | No help |
| R16c step 7 | Small crops enlarged 2× by super-resolution | See below | Worse beyond noise |
| R16c step 8 | A smaller penalty on the destroyed score | C4 falls from 0.3501 to 0.2287 | Keep today's penalty |

**Super-resolution (our supervisor's suggestion, 20 Nov)**, on the 605 clean pairs:

| Grader's input | Destroyed IoU | Macro F1 on the true buildings |
|---|---|---|
| **Ordinary resized crops (kept)** | **0.3066** | **0.732** |
| Swin2SR 2× (trained for pixel accuracy) | 0.3025 | 0.715 |
| Real-ESRGAN 2× (GAN-trained) | 0.3006 | 0.701 |

The graders learned from ordinary crops, and Real-ESRGAN's invented texture hurts most. 62% of real xBD buildings are under 48 px on their longest side, which is why grading them is hard. Graders' macro F1: validation 0.737, 0.730, 0.754; test 0.698, 0.683, 0.686 (seeds 42, 43, 44). Sources: [R16c](Essential_task_delegation/Champion_Task/R16c-results/), [step 7](Essential_task_delegation/Champion_Task/R16c-results/step7/README.md).
</details>

<details>
<summary><b>Step 9 · Building finders: SAM 3 against the small EfficientSAM3 models</b></summary>

| Finder | Parameters | File | Time per photo on a T4: whole / four quarters | Peak GPU memory | Building IoU |
|---|---|---|---|---|---|
| **SAM 3** | 841 M | 3,450 MB | 0.54 s / 2.11 s | 4.07 GB | **0.6302** |
| EfficientSAM3 EV-M | 97 M | 468 MB | 0.14 s / 0.59 s | 1.15 GB | 0.0103 |
| EfficientSAM3 RV-M | 101 M | 482 MB | 0.16 s / 0.63 s | 1.17 GB | 0.0173 |
| EfficientSAM3 TV-M | 104 M | 493 MB | 0.18 s / 0.71 s | 1.19 GB | 0.0541 |
| For scale: R9 U-Net, TTA | 33 M | 130 MB | n/a | n/a | 0.5905 |

A follow-up check suggests our setup of the small models may be at fault, so their scores aren't final; SAM 3 stays either way ([L4](Essential_task_delegation/Champion_Task/L4-results/L4/README.md), [L4b](Essential_task_delegation/Champion_Task/L4b-results/L4b/README.md)).
</details>

<details>
<summary><b>Step 10 · Who grades a building: our trained grader against our 7B (300 true validation buildings)</b></summary>

| Grader | Right of 300 |
|---|---|
| **Our Siamese grader (seed 42)** | **212** |
| Our 7B as it is (called 298 of 300 intact) | 100 |
| Our 7B with all 32 vision blocks adapted (L0b) | 176 (86 destroyed right, against the grader's 66) |
| The two combined, rule A / rule B | 207 / 211 (no better than the grader: p = 0.59 / 1.0) |

Source: [L0b](Essential_task_delegation/Champion_Task/L0b-results/L0b/README.md).
</details>

<details>
<summary><b>Step 11 · The five ways to mix the two maps (clean validation), and the winner on the unseen test pairs</b></summary>

Chosen on the 605 clean validation pairs by a rule fixed before the run; destroyed IoU is the mean of the three grader seeds.

| Map | mIoU | Destroyed IoU | Building IoU |
|---|---|---|---|
| R9 alone (after-only U-Net, TTA) | 0.5402 | 0.2874 | 0.5905 |
| R11 alone (before-and-after U-Net, TTA) | 0.5805 | 0.2692 | **0.7429** |
| Find-then-grade alone | 0.5474 | 0.3068 | 0.6307 |
| C1: R11 grades SAM 3's outlines | 0.5304 | 0.2139 | 0.6272 |
| C2: the grader decides building or not, R11 the class | 0.5307 | 0.2125 | 0.6307 |
| C3: blend of the two maps, weight 0.25 / 0.5 / 0.75 | 0.5314 / 0.5410 / 0.5559 | 0.2135 / 0.2391 / 0.3097 | 0.6293 / 0.6314 / 0.6321 |
| **C4: R11 on xBD photos, find-then-grade on the others** | 0.5881 | 0.3501 | 0.6822 |
| C4 with one grader made of three (E8, 2 Dec) | 0.5938 | 0.3626 | 0.6826 |
| **C4 with three graders that see more** (R16c step 9, since 2 Dec) | **0.6008** | **0.3905** | 0.6829 |

**Once on the 2,007 unseen test pairs:**

| Map | mIoU | Destroyed IoU | Building IoU | Destroyed precision | Destroyed recall | Turkey | Without Turkey |
|---|---|---|---|---|---|---|---|
| R11, TTA | **0.5721** | 0.3984 | **0.6944** | 0.5631 | 0.5766 | 0.0867 | **0.4672** |
| Find-then-grade, seed 42 / 43 / 44 | 0.5179 / 0.5121 / 0.5087 | 0.4055 / 0.3983 / 0.3657 | 0.5395 / 0.5405 / 0.5447 | 0.6387 / 0.6416 / 0.5091 | 0.5262 / 0.5123 / 0.5650 | 0.3446 / 0.3299 / 0.2954 | 0.4230 / 0.4189 / 0.3896 |
| **C4** | 0.5555 | 0.4296 | 0.6221 | 0.5859 | 0.6181 | 0.3231 | 0.4610 |
| C4 with one grader made of three (E8, 2 Dec) | 0.5603 | 0.4379 | 0.6233 | 0.5951 | 0.6239 | 0.3554 | 0.4609 |
| **C4 with three graders that see more** (R16c step 9, since 2 Dec) | 0.5657 | **0.4477** | 0.6237 | 0.6029 | 0.6350 | 0.3760 | 0.4686 |
| A perfect grader on SAM 3's outlines (ceiling) | 0.6648 | 0.5898 | 0.5457 | 0.8556 | 0.6550 | 0.6965 | 0.5626 |

C4 beats R11 by +0.031 (95% of 10,000 redraws: +0.008 to +0.057) and find-then-grade by +0.040 (+0.027 to +0.055). E8's grader made of three adds +0.0084 on top (+0.005 to +0.012), and R16c step 9's graders that see more another +0.0098 (+0.001 to +0.020), each confirmed once on these pairs after it was picked on validation ([E8](Essential_task_delegation/Champion_Task/E8-results/README.md), [step 9](Essential_task_delegation/Champion_Task/R16c-results/step9/compare/README.md)). Sources: [E7 step 2](Essential_task_delegation/Champion_Task/E7-results/step2/README.md), [step 2c](Essential_task_delegation/Champion_Task/E7-results/step2c/README.md).
</details>

<details>
<summary><b>Step 12 · Every number format of the U-Nets (CPU and browser)</b></summary>

On a 4-thread CPU with no GPU, 645 validation pairs without TTA; time is the median per photo.

| Model | Format | File | Time per photo | mIoU | Destroyed IoU | Lost | Usable? |
|---|---|---|---|---|---|---|---|
| R9 | PyTorch FP32 | 130.4 MB | 4,632 ms | 0.5373 | 0.2921 | 0 | reference |
| R9 | ONNX FP32 | 130 MB | 2,707 ms | 0.5373 | 0.2921 | 0 | yes |
| R9 | ONNX INT8, dynamic | 32.7 MB | 15,468 ms | 0.5358 | 0.2897 | 0.0024 | accurate but 6× slower |
| R9 | ONNX INT8, static, every layer | 33.1 MB | 1,801 ms | 0.5251 | 0.2817 | 0.0104 | no |
| R9 | **ONNX INT8, static, first and last layers kept FP32** | **33.1 MB** | **1,601 ms** | 0.5363 | 0.2918 | **0.0003** | **yes: R9's field model** |
| R11 | ONNX FP32 | 130 MB | 2,364 ms | 0.5811 | 0.2911 | 0 | reference |
| R11 | **ONNX INT8, static, the same layers kept** | **33.2 MB** | **1,751 ms** | 0.5801 | 0.2897 | **0.0014** | **yes: R11's field model** |

**In a browser** (R9's 8-bit file, one 1024 px photo): 3.3–4.0 s in Chrome on the first run, with **100% of pixels** the same as the native run; FP32 on WebGPU 1.2–1.7 s after the first run; INT8 on WebGPU fails. Sources: [L1b](Essential_task_delegation/Champion_Task/L1B-results/L1b/README.md), [L1c](Essential_task_delegation/Champion_Task/L1C-results/L1c/README.md), [browser test](Essential_task_delegation/Champion_Task/T3-browser-test/README.md).
</details>

<details>
<summary><b>Step 14 · Drone photos: R9 on RescueNet zero-shot (A1, 1 Dec), fine-tuned on seen ground (A2/A2-3, 2-3 Dec), and fine-tuned on unseen ground (A3, 3-6 Dec)</b></summary>

| Run and test set (0.5 m per pixel, 8-view TTA unless noted) | Building IoU | Destroyed IoU | mIoU | Destroyed recall |
|---|---|---|---|---|
| **A3, R9 fine-tuned on area split: 436 held-out unseen-ground photos (decides)** | **0.5343** | **0.4115** | **0.5246** | **0.5742** |
| A3s7, same recipe with seed 7 (7 Dec; epoch 1 of 40 kept) | 0.3851 | 0.3267 | 0.4347 | n/a |
| A3 on same 436 photos (standard, no TTA) | 0.5064 | 0.3923 | 0.4975 | 0.5904 |
| A2 on same 436 photos (seen-ground reference) | 0.6546 | 0.5400 | 0.6642 | 0.7256 |
| R9 zero-shot on same 436 photos (reference) | 0.2401 | 0.1481 | 0.3500 | 0.6729 |
| **A2, R9 fine-tuned on RescueNet official split: 450 test photos (449 overlap)** | **0.7382** | **0.5594** | 0.6626 | 0.7185 |
| A2, the same predictions scored at the masks' full size | 0.7430 | 0.5622 | n/a | n/a |
| A2 at 1.25 m per pixel (decides nothing) | 0.3233 | 0.1102 | n/a | n/a |
| **A1, R9 as it is: 450 test photos (zero-shot rule)** | **0.3182** | **0.0994** | 0.3649 | 0.5773 |
| Same predictions scored at the masks' full size | 0.3152 | 0.1000 | n/a | n/a |
| 1.25 m per pixel (decides nothing) | 0.1147 | 0.0518 | n/a | n/a |
| **Bars, fixed before A1** (80% of clean validation) | 0.47 | 0.23 | n/a | n/a |
| R9 on clean validation, for scale | 0.5905 | 0.2874 | 0.5402 | n/a |

**A1:** the main error is background called destroyed, on 4.5 times the truly destroyed area (precision 0.11). Source: [Task A results](Essential_task_delegation/Tamanna_task_2/Plan_4/TaskA_RescueNet_README.md).

**A2 & A2-3 (official split, seen ground):**
- **The recipe:** R9's recipe, started from R9's own weights, on RescueNet's 3,595 training photos at 0.5 m per pixel, with 128 px crops (0.8 GPU hours on a T4, epoch 38 of 40, 0 pixel-identical duplicates).
- **The caveat (checked by A2-3, 3 Dec):** train and test come from the same storm and drone flights; a GPS overlap check found 449 of 450 test photos overlap ground seen in training or validation (421 completely), so A2 measures adaptation on seen ground, not unseen ground. Source: [Task A2 results](Essential_task_delegation/Tamanna_task_2/Plan_4/TaskA2_FineTune_README.md).

**A3 (geographic area split, unseen ground, completed 6 Dec):**
- **The split (A3-0, 3 Dec, 19/19 checks):** north-west end of Mexico Beach held out as test (436 photos, 174 holding a destroyed building), south-east end as validation (425 photos), middle as train (3,513 photos), with 10 m safety buffers dropping 120 photos so **0 of 436 test photos overlap train or validation** and 0 of 425 validation photos overlap train.
- **Training & test (A3-1 & A3-2, 6 Dec, 0.73 GPU h T4 + 22.3 min CPU, all checks passed):** same recipe as A2; chosen epoch **31 of 40** on validation (`0.6477` building IoU, `0.0750` destroyed IoU on the low-destruction south-east zone). Scored once on the 436 held-out photos: **passes both bars** (`0.5343 >= 0.47` building IoU, `0.4115 >= 0.23` destroyed IoU, `0.5246` mIoU), gaining `+0.294` building and `+0.263` destroyed IoU over zero-shot R9 (`0.2401` / `0.1481`), while trailing seen-ground A2 (`0.6546` / `0.5400`) by `0.120` / `0.128` IoU.
- **Pre-run check & remaining scope:** destroyed IoU (`0.4115`) landed inside the pre-run `0.30-0.55` expectation; building IoU (`0.5343`) landed `0.0157` below `0.55-0.72` (45.3% of true intact pixels were graded damaged). Tests unseen streets within the same storm (hardest-hit end of town, 40% holding destroyed buildings), not a new storm.
- **Second seed (A3s7, 7 Dec): fails the building bar** (`0.3851 < 0.47`; destroyed `0.3267` passes). The epoch rule kept epoch 1 of 40: its validation zone has so little destruction that epoch 1's destroyed IoU (`0.0905`) beat epoch 16's (`0.0898`) although epoch 16 found far more buildings (`0.6510` against `0.3577`). So the pass holds for one of two seeds. Source: [A3s7 results](Essential_task_delegation/Tamanna_task_2/Plan_4/results/TaskA3s7-RescueNet-area/README.md).

Source: [Task A3 results](Essential_task_delegation/Tamanna_task_2/Plan_4/TaskA3_AreaSplit_README.md).
</details>

<details>
<summary><b>Step 15 · Generated before-photos (Layer 3): what R11 scores with each kind of before-photo</b></summary>

R11 on the 605 clean pairs with 8-view TTA. The bar is halfway between R9 (no before-photo) and R11 with the real before-photo.

| Before-photo given to R11 | mIoU | Against the bar of 0.5604 |
|---|---|---|
| The real before-photo | 0.5805 | above |
| **The real before-photo after passing through InstructPix2Pix's VAE (step 3.0)** | **0.5755** | **above: the fine-tune (step 3) may start** |
| Real, except edited at the damaged and destroyed buildings (step 2c) | 0.5334 | below |
| R9, which reads no before-photo | 0.5402 | (the bar's lower end) |
| Generated by pix2pix from the after-photo (step 2b) | 0.4216 | below (fails tests 1 and 2; +0.0170 vs copy) |
| The after-photo copied in | 0.4046 | below |
| **Generated by fine-tuned InstructPix2Pix (step 3a / 3c)** | **0.3816** | **below (fails all three tests: -0.1586 vs R9, -0.0230 vs copy)** |
| A flat gray picture | 0.2464 | below |

A before-photo that carries no information or adds synthetic distortion is worse than none; even editing only damaged/destroyed buildings while keeping every intact pixel real (step 2c, 0.5334) stays below R9 (0.5402). Sources: [step 2b](Essential_task_delegation/Layer3_Task/results/step2b/rule_tests.csv), [step 2c](Essential_task_delegation/Layer3_Task/results/step2c/rule_tests.csv), [step 3c](Essential_task_delegation/Layer3_Task/results/step3c-ip2p/rule_tests.csv), [step 3c image scores](Essential_task_delegation/Layer3_Task/results/step3c-scores/set_scores.csv).
</details>

### 4.4 Vision-language models: every step, its result and the decision

All our language models are Qwen2.5-VL models (Alibaba's Qwen team), trained with QLoRA on DisasterM3's training questions. Scores are the mean of six on the 10,675 benchmark questions unless stated.

| # | Step (dates) | What we tried | Result | Compared with | Decision |
|---|---|---|---|---|---|
| 1 | Our first 7B (CSE499A) | Qwen2.5-VL-7B fine-tuned with QLoRA | 38.37 | Untrained 7B: 31.17 (the paper) | Starting point |
| 2 | Counts as text (H1 V2, Oct) | A line with the U-Net's counts added before each question | Every task fell (bearing bodies by 9.9 points) | The same 7B without it | **Dropped**; greedy answers became the standard ([ledger](Essential_task_delegation/Task_Ledger.md)) |
| 3 | Counting through the 7B (Oct) | The map's count given to the 7B to pick an option | 27.0% on 1,701 questions | The table's own count: 37.0% | **Counts never pass through a language model**; they come from the building table |
| 4 | A model writing database queries (H2b) | Our 7B and three smaller models turn questions into queries on the building table | None passed the reliability bar (best accuracy 73.9%, all with negative reliability scores) | Bar: 90% and a positive score | **Fixed, hand-written queries** ([H2b](Essential_task_delegation/Champion_Task/H2b-results/H2b/README.md)) |
| 5 | A better teacher (L0, 28 Oct) | Our 7B trained further on disaster type and relational reasoning | **39.20** | The paper's fine-tuned 7B: 40.45 | **The teacher for distillation** |
| 6 | Two ways to distil a 3B (L2, Nov) | (b) learns the 7B's probabilities; (c) learns the 7B's checked answers plus 806 options examples | (c) 45.12 against (b) 35.95, on 1,962 held-out training questions (p < 0.0001) | n/a | **(c) chosen** before the benchmark was opened ([L2 step 3](Essential_task_delegation/Champion_Task/L2-step3-results/full/L2S3/README.md)) |
| 7 | The overflow fix (23 Nov) | One vision layer overflowed in fp16 (327 broken answers); it now runs at full precision | 0 broken answers | n/a | **The fix is in every 3B run** |
| 8 | The 3B (c) on the benchmark (24 Nov) | All six tasks, fp16 and 4 bits | **43.74** fp16, **44.49** 4 bits (no difference beyond chance) | Its teacher 39.20; the paper's fine-tuned 7B 40.45 and 8B 41.73; GPT-4.1 42.28 | **The 3B is the field model**; it is ahead of every model in the paper's Table 2 ([comparison](Essential_task_delegation/Champion_Task/L2-step4-results/full/comparison/README.md)) |
| 9 | Small open models, untrained (L2 step 6, 1 Dec) | Qwen3-VL-4B, InternVL3-2B, Qwen3-VL-2B and the untrained Qwen2.5-VL-3B, with our prompts and scorer | 33.37, 26.97, 26.50 and 26.55 (the last with the overflow fix; the paper: 26.25, so our scorer matches) | Our 3B: 43.74, ahead of all four beyond chance | **Our training, not model size, makes the difference** ([comparison](Essential_task_delegation/Champion_Task/L2-step6-results/compare/README.md)) |
| 10 | Is the counting real? (L2 step 4d) | The 3B asked for a plain number, with no options | Right on 35.6% once snapped to the nearest option | Blind rule: 40.9% | **Its counting lead comes from reading the options**; reported counts come from the map |
| 11 | Full photo size (L2 step 4e, 30 Nov) | The 3B at full size instead of 756 px | 44.20 fp16, 45.16 4 bits | 43.74 and 44.49 | **Within 1 point: the photo-size caveat is dropped** |
| 12 | Hand-off to the 7B (L3) | The 3B passes a question to the 7B when unsure | The rule set the threshold to zero: the 3B alone (45.04) beats the 7B alone (39.31) | A per-task split: 48.15, but both models loaded (about 11 GB) | **The 3B answers everything**; no split (decided 30 Nov) ([hand-off](Essential_task_delegation/Champion_Task/L3-results/full/L3/handoff/README.md)) |
| 13 | Formats for the field (L3) | The 3B in 4 bits on a T4, and in Q4_K_M on a laptop CPU | 3.03 GB on a T4; 4.67 GB and 84 s per question on the laptop, 39.72% against the T4's 40.83% on the same 360 questions (p = 0.597) | n/a | **The laptop format answers like the GPU, slowly** |
| 14 | Our 7B in 4 bits (L3 step 7, 29 Nov) | The 7B in NF4 on all 10,675 questions | 37.56 | 39.20 in fp16 (p < 10⁻⁴) | **Not level: the 7B stays in fp16** ([step 7](Essential_task_delegation/Champion_Task/L3-results/step7/full/README.md)) |
| 15 | Reinforcement learning for counting (L2 step 5 and 5b, 30 Nov – 1 Dec) | GRPO training on counting questions with no options | Mean error 4.20 → 3.54 buildings, but exact counts 22.6% → 13.7%; snapped 34.2% | Blind rule: 40.9% | **Failed twice: the 3B stays as trained** ([5b](Essential_task_delegation/Champion_Task/L2-step5-results/b-full/L2S5B/README.md)) |
| 16 | Who writes the reports (T2b) | Our 7B against Qwen2.5-3B-Instruct, 60 reports each | 3 wrong numbers against 15; 6.2 against 18.0 minutes per scene | n/a | **Our 7B stays the writer** ([T2b](Essential_task_delegation/Offline_RAG_KR2/results/t2b/README.md)) |
| 17 | The "no photo" check (L2 step 7, 2 Dec) | Our 3B with its photos taken out of the prompt; and Qwen2.5-3B-Instruct (text only) given C4's facts for each photo | 26.44 and 14.76. Without the photo the 3B's disaster type falls from 62.04 to 22.38, scene from 35.38 to 9.77 and relations from 51.98 to 19.93, but building counting stays (51.88 against 49.79) and so does road damage (46.79 against 46.63) | Our 3B with photos: 43.74 | **Vision stays** (rule fixed before the run): the four recognition tasks need the photo. The two counting tasks are answered from the options, which give the answer away ([L2 step 7](Essential_task_delegation/Champion_Task/L2-step7-results/compare/README.md)) |
| 18 | Why the 3B reads the options (L2 step 7b, 2 Dec) | The same "no photo" check on three models that never saw the 806 multiple-choice examples: the 3B (b), the untrained 3B and our 7B | Fair counting without photos: 30.22%, 34.67% and 48.55% | The 3B (c) without photos: 64.04%; blind rule 40.91% | **The multiple-choice examples taught it**, by the rule fixed before the runs; the paper says so ([step 7b](Essential_task_delegation/Champion_Task/L2-step7b-results/compare/README.md)) |
| 19 | A second training seed (L2s7, 30 Nov – 2 Dec) | The 3B (c) trained again with seed 7 (211 steps, 6 sessions), same recipe | **46.81**; fair counting 63.49% | Seed 42: 43.74 and 57.39% | **The result holds by its rule** (above 40.45 and 39.20; fair counting beats the blind rule, p ≈ 10⁻⁵⁴). Seed noise: +3.07, all in counting, road damage and relations. Seed 42 stays the system's model; the paper reports both and their mean, 45.28 ([seed 7](Essential_task_delegation/Champion_Task/L2-step4-results/cs7-full/L2S4/README.md)) |

#### The benchmark: every model, ranked (10,675 colour-photo questions, accuracy in %)

"Paper" rows are the DisasterM3 paper's own numbers (Table 2, [arXiv:2505.21089](https://arxiv.org/abs/2505.21089)); "our run" rows are other people's models scored by our pipeline; "ours" are models we trained.

| # | Model | Source | DTR | BBR | BDC | DRE | DSR | ORR | **Mean of six** |
|---|---|---|---|---|---|---|---|---|---|
| – | Our 3B (c), fp16, second training seed (7); reported for seed noise, not ranked | ours | 63.17 | 16.90 | 54.12 | 48.82 | 35.28 | 62.59 | 46.81 |
| 1 | **Our 3B (c), 4 bits** | ours | 63.17 | 16.55 | 48.17 | **48.72** | 34.63 | 55.71 | **44.49** |
| 2 | **Our 3B (c), fp16** | ours | 62.04 | 16.65 | **49.79** | 46.63 | 35.38 | 51.98 | **43.74** |
| 3 | GPT-4.1 | paper | 79.6 | 7.2 | 25.5 | 25.0 | **52.4** | **64.0** | 42.28 |
| 4 | InternVL3-8B, fine-tuned on DisasterM3 | paper | 79.3 | **23.9** | 29.1 | 24.9 | 42.6 | 50.6 | 41.73 |
| 5 | Qwen2.5-VL-72B | paper | 74.8 | 6.8 | 34.8 | 28.9 | 47.0 | 50.8 | 40.52 |
| 6 | Qwen2.5-VL-7B, fine-tuned on DisasterM3 | paper | **83.6** | 21.5 | 34.3 | 29.4 | 37.7 | 36.2 | 40.45 |
| 7 | GPT-4o | paper | 80.5 | 10.6 | 24.2 | 21.4 | 49.4 | 49.8 | 39.32 |
| 8 | InternVL3-78B | paper | 72.5 | 5.3 | 29.4 | 28.7 | 43.5 | 56.1 | 39.25 |
| 9 | Our 7B (L0 step 2), fp16 | ours | 76.77 | 19.99 | 30.31 | 33.03 | 40.46 | 34.62 | 39.20 |
| 10 | Our first 7B (CSE499A), fp16 | ours | 75.64 | 20.94 | 30.09 | 32.39 | 40.06 | 31.12 | 38.37 |
| 11 | Our 7B, 4 bits | ours | 75.07 | 12.86 | 29.50 | 30.78 | 39.61 | 37.53 | 37.56 |
| 12 | InternVL3-14B | paper | 62.0 | 4.9 | 27.4 | 23.6 | 42.5 | 54.1 | 35.75 |
| 13 | Qwen2.5-VL-32B | paper | 54.7 | 11.6 | 33.2 | 30.9 | 36.7 | 44.8 | 35.32 |
| 14 | Qwen3-VL-4B, untrained | our run | 64.02 | 7.33 | 24.45 | 23.88 | 26.21 | 54.31 | 33.37 |
| 15 | Our 3B (b), soft labels | ours | 63.74 | 21.98 | 19.93 | 27.57 | 36.92 | 24.71 | 32.47 |
| 16 | InternVL3-8B | paper | 53.5 | 4.0 | 30.3 | 24.1 | 39.6 | 36.2 | 31.28 |
| 17 | Qwen2.5-VL-7B | paper | 66.6 | 4.7 | 34.2 | 29.3 | 28.3 | 23.9 | 31.17 |
| 18 | InternVL3-2B, untrained | our run | 49.01 | 6.48 | 28.64 | 27.94 | 22.82 | 26.92 | 26.97 |
| 19 | Kimi-VL-A3B-Think | paper | 51.6 | 7.4 | 24.4 | 25.4 | 27.0 | 24.4 | 26.70 |
| 20 | Qwen2.5-VL-3B, untrained* | our run | 55.24 | 5.53 | 30.76 | 23.23 | 30.64 | 13.87 | 26.55 |
| 21 | Qwen3-VL-2B, untrained | our run | 61.47 | 8.82 | 24.03 | 23.98 | 23.67 | 17.02 | 26.50 |
| 22 | Qwen2.5-VL-3B | paper | 56.1 | 5.7 | 29.9 | 21.2 | 30.8 | 13.8 | 26.25 |
| 23 | Kimi-VL-A3B-Instruct | paper | 66.3 | 4.0 | 20.4 | 15.0 | 28.9 | 18.9 | 25.58 |
| 24 | LLaVA-OV-7B | paper | 53.5 | 3.7 | 26.4 | 24.2 | 16.3 | 22.7 | 24.47 |
| 25 | TeoChat-7B (remote-sensing model) | paper | 64.9 | 2.0 | 22.5 | 23.3 | 6.9 | 18.2 | 22.97 |
| 26 | EarthDial-4B (remote-sensing model) | paper | 58.1 | 3.2 | 30.2 | 20.8 | 10.6 | 14.5 | 22.90 |
| n/a | Random guess | n/a | 20 | n/a | 20 | 20 | n/a | 20 | n/a |

\* With the overflow fix our 3B uses: 443 of its answers (4%) first came out as only "!" in fp16 (25.82); asked again with the fix, 0 overflowed ([step 6b](Essential_task_delegation/Champion_Task/L2-step6-results/full-B-fix/L2S6B/README.md)). 26.55 against the paper's 26.25 for the same model: our scorer matches. Our 3B (c) at full photo size scores 44.20 (fp16) and 45.16 (4 bits). Our 3B reads photos at 756 px; every other model at full size.

**Question by question** (exact McNemar; points are over all questions pooled, so they differ from the mean of six):

| A against B | Only A right | Only B right | A − B (pooled points) | p |
|---|---|---|---|---|
| Our 3B (c) against our 3B (b) | 2,428 | 912 | +14.20 | < 10⁻¹⁰⁰ |
| Our 3B (c) against our 7B, its teacher | 1,732 | 852 | +8.24 | < 10⁻⁶⁰ |
| Our 3B (c), 4 bits against fp16 | 439 | 439 | 0.00 | 1.0 |
| Our 7B against our first 7B | 158 | 115 | +0.40 | 0.011 |
| Our 7B, 4 bits against fp16 | 358 | 570 | −1.99 | 3.5 × 10⁻¹² |
| Our 3B (c) against Qwen3-VL-4B | 2,829 | 1,152 | +15.71 | 2.4 × 10⁻¹⁶⁰ |
| Our 3B (c) against Qwen3-VL-2B | 3,038 | 998 | +19.11 | 1.2 × 10⁻²³⁶ |
| Our 3B (c) against InternVL3-2B | 2,585 | 761 | +17.09 | 3.5 × 10⁻²³⁰ |
| Our 3B (c) against the untrained Qwen2.5-VL-3B (with the overflow fix) | 2,747 | 959 | +16.75 | 2.0 × 10⁻¹⁹⁷ |
| Our 3B (c) on a laptop (Q4_K_M) against the T4 (NF4), 360 questions | 14 | 18 | n/a | 0.597 |

The paper's rows can't be tested question by question, because only their percentages are published. Sources: [comparison of our models](Essential_task_delegation/Champion_Task/L2-step4-results/full/comparison/README.md), [small models](Essential_task_delegation/Champion_Task/L2-step6-results/compare/README.md), [7B in 4 bits](Essential_task_delegation/Champion_Task/L3-results/step7/full/README.md).

#### The comparisons behind each language-model step

<details>
<summary><b>Steps 2–3 · Counting, from the first U-Net counter to the 3B: every counter we tried</b></summary>

**All counting questions** (question sets differ by row, as noted):

| Counter | Questions | Right | Source |
|---|---|---|---|
| R9's blobs, tuned on validation (H1 V1) | 4,982 (optical and radar) | 22.3% (optical 26.5%) | [H1 V1](Essential_task_delegation/Champion_Task/h1-v1-unet-counting.ipynb) |
| Our first 7B, greedy, plain (H1 V2b) | 4,982 | 30.5% (optical 32.0%) | [ledger](Essential_task_delegation/Task_Ledger.md) |
| Our first 7B with the U-Net's fact line (H1 V2b) | 4,982 | 26.6% | [ledger](Essential_task_delegation/Task_Ledger.md) |
| R11's blobs (H2) | optical | 32.96% | [H2](Essential_task_delegation/Champion_Task/H2-results/H2/README.md) |
| R11's map (E7 step 3) | 3,580 optical | 33.02% | [E7 step 3](Essential_task_delegation/Champion_Task/E7-results/step3/README.md) |
| Find-then-grade's map, seed 42 (E7 step 3) | 3,580 | 32.88% | same |
| **C4's map, joined blobs** (E7 step 3) | 3,580 | **35.34%** | same |
| C4's building table, one row per building (E7 step 3b) | E5's clean questions | 33.18% (blobs: 34.89%) | [E7 step 3b](Essential_task_delegation/Champion_Task/E7-results/step3b/README.md) |
| The paper's untrained 7B: the goal's bar | n/a | 34.2% | the paper |
| **Our 3B (c), fp16** | 3,580 | **49.83%** | [E7 step 3c](Essential_task_delegation/Champion_Task/E7-results/step3c/README.md) |
| Blind rule (never sees the photo) | 3,580 | 66.98% | [check](Essential_task_delegation/Champion_Task/benchmark-option-rule-check.ipynb) |

**The fair counting questions** (largest option 20 or less), where the blind rule can't win by picking the middle:

| Counter | Right | Mean count error (buildings) |
|---|---|---|
| Blind rule | 40.90% | 2.20 |
| C4's map | 42.20% | 2.46 |
| R11's map alone / find-then-grade alone | 41.55% / 40.25% | n/a |
| Our 7B | 32.00% | 4.55 |
| **Our 3B (c), fp16** | **57.45%** | **1.95** |
| Our 3B (c), 4 bits | 53.90% | n/a |

C4 against the blind rule: 585 against 559 (p = 0.46, level). 3B against C4: 616 against 311 (p < 10⁻²³). 3B against the blind rule: 616 against 285 (p < 10⁻²⁸).

**With no options shown** (L2 step 4d), the 3B gives a plain number:

| Count from | Exact | Within 1 | Median error | Mean error |
|---|---|---|---|---|
| 3B, no options | 21.9% | 40.2% | 2.0 | 4.12 |
| 3B, with options | 57.4% | 68.4% | 0.0 | 1.95 |
| C4, raw count | 13.2% | 42.8% | 2.0 | 3.78 |
| C4, nearest option | 42.2% | 54.9% | 1.0 | 2.46 |
| Blind rule | 40.9% | 56.8% | 1.0 | 2.20 |

Snapped to the nearest option, the 3B's own number is right on 35.6%, below the blind rule (p = 0.002), so its lead comes from reading the options.

**Counts passed through a language model** (a counting study with our fine-tuned 7B, Oct):

| What the 7B was given | Right |
|---|---|
| The true count from the mask, with the photo | 96.5% |
| The true count, without the photo | 92.7% |
| The question only | 21.1% |
| The photo only | 15.7% |
| R11's count (1,701 questions) | 27.0% |
| **R11's own count, nearest option, no language model (same 1,701)** | **37.0%** |

So the 7B reads a count it is given, but passing a real model's count through it loses 10 points: counts come from the table.
</details>

<details>
<summary><b>Step 4 · Can a model write database queries? (H2, H2b)</b></summary>

H2 first: both Qwen2.5-Coder-3B and our 7B wrote valid queries for 100 counting questions (99 and 100 matching the table), but those all need the same query. H2b then tested free-form questions: 297 items, 261 answerable and 36 that can't be answered from the table. A pass needs at least 90% accuracy and a reliability score RS(10) above 0 (+1 right or a correct refusal, −10 for a wrong answer).

| Model | Format | Accuracy | Unanswerable declined | RS(10) | Passes? |
|---|---|---|---|---|---|
| Our 7B | NF4 | 69.0% | 94.4% | −89.6 | No |
| Our 7B | fp16 | 73.6% | 94.4% | −68.7 | No |
| Qwen2.5-VL-3B, untrained | NF4 | 46.4% | 36.1% | −365.7 | No |
| Qwen2.5-VL-3B, untrained | fp16 | 56.3% | 52.8% | −253.9 | No |
| Qwen2.5-Coder-1.5B | NF4 | 56.7% | 25.0% | −283.8 | No |
| Qwen2.5-Coder-1.5B | fp16 | 55.6% | 30.6% | −301.0 | No |
| Qwen2.5-Coder-3B | NF4 | 72.0% | 80.6% | −162.6 | No |
| Qwen2.5-Coder-3B | fp16 | **73.9%** | 75.0% | −151.5 | No |

Weak for every model: pairs of buildings (6–28%), the "no destroyed building nearby" case (0–22%), positions and distances. **Decision: fixed, hand-written queries only.** Source: [H2b](Essential_task_delegation/Champion_Task/H2b-results/H2b/README.md).
</details>

<details>
<summary><b>An outside check · GEOBench-VLM's xBD counting questions (H4, 21 Nov)</b></summary>

- **119 of its 210 xBD pairs (57%) are DisasterM3 training photos**, pixel for pixel; 91 clean pairs were scored.
- On the 182 clean no-damage and destroyed questions: our map's counting 36.3% against our 7B's 50.0% (p = 0.0003). But our count is nearer the true count 110 times against the 7B's 54 (p = 0.00001), and exact on destroyed questions 52.7% against 2.2%.
- A rule using only the question type scores 77.5%: its options are built around the true count, and the truth is 0 in half the questions.
- **Decision:** GEOBench's xBD counting can't support or refute our counting claim; our evidence stays on DisasterM3's clean benchmark. Source: [ledger, H4](Essential_task_delegation/Task_Ledger.md).

</details>

<details>
<summary><b>Step 5 · A better teacher: photo size and a short extra training round (L0)</b></summary>

| Our 7B | Disaster type | Relational reasoning | Mean of six |
|---|---|---|---|
| First 7B at 512 px (L0 step 1's control, reproducing H1 V2) | 71.1 | 23.3 | n/a |
| First 7B at full size (L0 step 1) | 75.6 | 31.1 | 38.37 |
| **After the extra round at full size (L0 step 2)** | **76.77** | **34.62** | **39.20** |
| The paper's fine-tuned 7B | 83.6 | 36.2 | 40.45 |

Full size recovered 36% and 61% of the two gaps to the paper; the extra round added the rest it could. L0 step 2 against the first 7B, question by question: 158 against 115 (p = 0.011). Sources: [L0 step 1](Essential_task_delegation/Champion_Task/L0-step1-results/L0S1/README.md), [L0 step 2](Essential_task_delegation/Champion_Task/L0-step2-results/new-partA/L0S2/README.md).
</details>

<details>
<summary><b>Step 6 · Distillation: the teacher's answers and the choice between the two 3Bs</b></summary>

**The training data from the 7B:**
- **Checked answers:** with the old teacher, 1,085 of 4,000 (27%) passed the check. With the new teacher (L0 step 2), 1,079 of its worded answers were used.
- **Multiple-choice examples:** 806 kept of 2,249 answered.
- **Probabilities (for (b)):** the 7B's top-20 next-word probabilities on 38,271 checkable examples.

**The choice, on 1,962 held-out training questions** (before the benchmark was opened):

| Model | Rule's score* | DTR | BBR | BDC | DRE | DSR | ORR |
|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B, untrained | 27.80 | 66.67 | 6.75 | 30.94 | 24.24 | 38.79 | 8.00 |
| Our 3B (b), soft labels | 35.95 | **77.38** | **24.94** | 21.99 | 31.96 | **50.57** | 10.00 |
| **Our 3B (c), the 7B's answers** | **45.12** | 73.81 | 19.22 | **53.23** | **48.48** | 41.95 | **47.00** |

\* Leaves out counting questions whose largest option is above 20. Only (c) right on 338, only (b) on 185 (p < 0.0001). Source: [L2 step 3](Essential_task_delegation/Champion_Task/L2-step3-results/full/L2S3/README.md).
</details>

<details>
<summary><b>Steps 7–8 · The overflow fix, the gaps between our models, and clean scores</b></summary>

**The overflow:** before the fix, 327 answers (3B fp16) and 220 (3B, 4 bits) came out as only "!". With the layer `visual.blocks.31.mlp.down_proj` at full precision, 0.

**The gaps that matter** (mean of six, points):

| Comparison | Gap | Where |
|---|---|---|
| 3B (c) − untrained 3B | +17.49 | Largest on relational reasoning (+38.18) and road damage (+25.43) |
| 3B (c) − 3B (b) | +11.27 | (c) far ahead on counting (+29.86) and relational reasoning (+27.27); (b) ahead on bearing bodies (+5.33) |
| 3B (c) − our 7B (its teacher) | +4.54 | Ahead on counting (+19.48), relational (+17.36), road damage (+13.60); behind on disaster type (−14.73), scene (−5.08), bearing bodies (−3.34) |
| Our 7B − untrained 7B | +8.03 | Ahead everywhere except counting (−3.89) |
| Our 7B − the paper's fine-tuned 7B | −1.25 | Behind on disaster type (−6.83) and counting (−3.99); ahead on road damage (+3.63) and scene (+2.76) |

**Clean scores** (without the 186 questions whose after-photo is a training photo):

| Model | Mean of six, all | Clean | Change |
|---|---|---|---|
| Our 3B (b) | 32.47 | 32.21 | −0.26 |
| Our 3B (c), fp16 | 43.74 | 43.43 | −0.31 |
| Our 3B (c), 4 bits | 44.49 | 44.17 | −0.32 |
| Our first 7B | 38.37 | 38.14 | −0.23 |
| Our 7B | 39.20 | 38.99 | −0.21 |
| Small open models (Qwen3-VL-4B / InternVL3-2B / Qwen3-VL-2B / Qwen2.5-VL-3B with the fix) | 33.37 / 26.97 / 26.50 / 26.55 | 33.12 / 26.68 / 26.24 / 26.39 | about −0.25 |

No score moves by more than 1.11 points, and no task changes which model is ahead.
</details>

<details>
<summary><b>Step 9 · Small open models, task by task against our 3B</b></summary>

| Model | Task | Ours | Theirs | Ours − theirs | Only ours right | Only theirs right | p |
|---|---|---|---|---|---|---|---|
| Qwen3-VL-4B | DTR | 62.04 | 64.02 | −1.98 | 45 | 52 | 0.54 |
| | BBR | 16.65 | 7.33 | +9.32 | 272 | 85 | 6.1 × 10⁻²⁴ |
| | BDC | 49.79 | 24.45 | +25.34 | 1,336 | 428 | 1.9 × 10⁻¹⁰⁸ |
| | DRE | 46.63 | 23.88 | +22.75 | 579 | 154 | 9.8 × 10⁻⁵⁹ |
| | DSR | 35.38 | 26.21 | +9.17 | 443 | 259 | 3.8 × 10⁻¹² |
| | ORR | 51.98 | 54.31 | −2.33 | 154 | 174 | 0.29 |
| Qwen3-VL-2B | DTR | 62.04 | 61.47 | +0.57 | 48 | 46 | 0.92 |
| | BBR | 16.65 | 8.82 | +7.83 | 259 | 102 | 7.1 × 10⁻¹⁷ |
| | BDC | 49.79 | 24.03 | +25.76 | 1,268 | 345 | 7.5 × 10⁻¹²⁴ |
| | DRE | 46.63 | 23.98 | +22.64 | 672 | 249 | 1.4 × 10⁻⁴⁵ |
| | DSR | 35.38 | 23.67 | +11.71 | 448 | 213 | 3.6 × 10⁻²⁰ |
| | ORR | 51.98 | 17.02 | +34.97 | 343 | 43 | 3.5 × 10⁻⁵⁹ |
| InternVL3-2B | DTR | 62.04 | 49.01 | +13.03 | 73 | 27 | 4.7 × 10⁻⁶ |
| | BBR | 16.65 | 6.48 | +10.17 | 265 | 61 | 1.9 × 10⁻³¹ |
| | BDC | 49.79 | 28.64 | +21.16 | 983 | 225 | 2.8 × 10⁻¹¹³ |
| | DRE | 46.63 | 27.94 | +18.68 | 549 | 200 | 2.0 × 10⁻³⁸ |
| | DSR | 35.38 | 22.82 | +12.56 | 445 | 193 | 7.4 × 10⁻²⁴ |
| | ORR | 51.98 | 26.92 | +25.06 | 270 | 55 | 3.2 × 10⁻³⁵ |
| Qwen2.5-VL-3B, untrained (overflow fix) | DTR | 62.04 | 55.24 | +6.80 | 53 | 29 | 0.011 |
| | BBR | 16.65 | 5.53 | +11.12 | 263 | 40 | 2.2 × 10⁻⁴¹ |
| | BDC | 49.79 | 30.76 | +19.03 | 1,084 | 402 | 1.9 × 10⁻⁷² |
| | DRE | 46.63 | 23.23 | +23.40 | 728 | 291 | 8.3 × 10⁻⁴⁴ |
| | DSR | 35.38 | 30.64 | +4.74 | 279 | 184 | 1.2 × 10⁻⁵ |
| | ORR | 51.98 | 13.87 | +38.11 | 340 | 13 | 1.9 × 10⁻⁸³ |

Beyond chance means p below 0.05 / 28 (Bonferroni): so disaster type is level against Qwen3-VL-4B, Qwen3-VL-2B and the untrained Qwen2.5-VL-3B (p = 0.011), and relational reasoning against Qwen3-VL-4B; every other task is a lead for ours. On the fair counting questions all four score 28.9–34.9%, below the blind rule's 40.91%; ours 57.39%. Source: [comparison](Essential_task_delegation/Champion_Task/L2-step6-results/compare/README.md).
</details>

<details>
<summary><b>Steps 11–14 · Photo size, the hand-off, the field formats and the 7B in 4 bits</b></summary>

**Full photo size against 756 px** (L2 step 4e):

| Our 3B (c) | Mean of six, 756 px | Full size | Clean, 756 px | Clean, full | Fair counting, 756 px | Fair counting, full |
|---|---|---|---|---|---|---|
| fp16 | 43.74 | 44.20 | 43.43 | 43.92 | 57.39 | 58.49 |
| 4 bits | 44.49 | 45.16 | 44.17 | 44.88 | 53.85 | 54.75 |

**The hand-off** (reporting half of the questions):

| Method | Share answered by the 3B | Mean of six | Seconds per question |
|---|---|---|---|
| Our 7B alone | 0% | 39.31 | 4.83 |
| **Our 3B (c), 4 bits, alone** | 100% | **45.04** | **1.72** |
| The hand-off at the chosen threshold (0) | 100% | 45.04 | 1.72 |
| A per-task split (the 7B for disaster type, bearing bodies, scene) | 59.3% | 48.15 | both models loaded, about 11 GB |
| A perfect hand-off (the ceiling) | n/a | 54.98 | n/a |

The 3B's confidence was overconfident (calibration error 0.40), and 0.12 after scaling at temperature 2.0.

**Memory and speed:**

| Model and format | Where | Peak memory | Seconds per question | Accuracy |
|---|---|---|---|---|
| Our 7B, fp16 | Two T4s | 7.6 + 9.0 GB | n/a | 39.20 |
| Our 7B, NF4 | One T4 | 8.64 GB | 4.83 | 37.56 |
| Our 3B (c), fp16 | One T4 | 8.13 GB | 1.62 | 43.74 |
| **Our 3B (c), NF4** | One T4 | **3.03 GB** | 1.72 | **44.49** |
| Our 3B (c), Q4_K_M | Laptop CPU (i9-13900H) | 4.67 GB of RAM | 84.04 | 39.72 on 360 questions (the T4's NF4: 40.83 on the same) |

**Our 7B in 4 bits against fp16, by task:** DTR 75.07 against 76.77; BBR 12.86 against 19.99 (−7.13, p < 10⁻⁴); BDC 29.50 against 30.31; DRE 30.78 against 33.03 (p = 0.0001); DSR 39.61 against 40.46; ORR 37.53 against 34.62 (+2.91, p = 0.003). Same answer on 78.8% of questions.

Sources: [L2 step 4e](Essential_task_delegation/Champion_Task/L2-step4-results/full-size/full/compare/README.md), [hand-off](Essential_task_delegation/Champion_Task/L3-results/full/L3/handoff/README.md), [laptop](Essential_task_delegation/Champion_Task/L3-results/laptop/README.md), [L3 step 7](Essential_task_delegation/Champion_Task/L3-results/step7/full/README.md).
</details>

<details>
<summary><b>Step 15 · Reinforcement learning for counting: the two runs side by side</b></summary>

GRPO trains the model on a reward computed from its own answers: 8 (or 4) answers per question, each scored by how close it is to the true count.

| | Run 1: the pilot (L2 step 5) | Run 2: the stronger recipe (L2 step 5b) |
|---|---|---|
| Learning rate | 2e-5 | 1e-4 |
| Answers per question | 4 | 8 |
| Questions per update | 8 | 4 |
| True counts used | up to 30 | up to 20 (7,103 training questions) |
| Training | 9 h: 152 updates, 1,216 questions | 9.0 h: 187 updates, 935 questions |
| Question groups with no signal (all answers scored alike) | 22% | 501 of 935 (54%) |
| Mean reward over training | 0.45 → 0.46 → 0.46 | 0.458 → 0.503 |
| The trained adapter | Lost: its scoring stopped on an unreadable photo before the adapter was saved | Saved to Hugging Face before any scoring |
| Exact count, no options (2,002 fair questions), before → after | n/a | 22.6% → 13.7% |
| Mean count error, before → after | n/a | 4.20 → 3.54 buildings (95% interval of the change: −0.86 to −0.49) |
| Snapped to the nearest option, before → after | n/a | 35.6% → 34.2% (blind rule 40.9%) |
| Verdict | No result | **Fails**: below the blind rule; it learned to guess toward the middle |

Sources: [run 2](Essential_task_delegation/Champion_Task/L2-step5-results/b-full/L2S5B/README.md), [run 1](Essential_task_delegation/Champion_Task/L2-step5-results/full/).
</details>

<details>
<summary><b>Step 16 · Who writes the reports: our 7B against a small text-only model (T2b)</b></summary>

| Measure | Our 7B | Qwen2.5-3B-Instruct (text only) |
|---|---|---|
| Wrong or misused numbers left after asking again | **3** | 15 |
| Number problems in the first answers | 22 | 46 |
| Made-up guideline IDs | 3, then 0 with the ID guard (23 Nov) | 0 |
| Reports finished | 60 | 60 |
| Minutes per scene | **6.2** | 18.0 |
| GPU memory for the weights | 7.9 GiB per GPU | 2.9 GiB per GPU |

Source: [T2b](Essential_task_delegation/Offline_RAG_KR2/results/t2b/README.md).
</details>

### 4.5 The rest of the system

| Part | What it does | Result | Source |
|---|---|---|---|
| Building table and counts | One row per building from C4's map; fixed queries answer counts and distances | Fair counting from C4's map: 42.2% (blind rule 40.9%: level, p = 0.46) | [E7 step 3c](Essential_task_delegation/Champion_Task/E7-results/step3c/README.md) |
| Count ranges (H5) | Every count gets a likely range, frozen on validation, tested once | Destroyed: 0.891 of photos covered (0.811 on photos with destroyed buildings); damaged: 0.888 (0.839), median width 8. 2.23× narrower than the blind rule. The unseen Noto earthquake fails (0.441) | [H5](Essential_task_delegation/Tamanna_task_2/Plan_3/README.md) |
| Rescue-priority heatmap | Damage density, 3 hot spots and 3 safe areas per photo | 73.6% of hot spots within 20 px of real damage | [T1 v3](Essential_task_delegation/Champion_Task/T1-results/T1-v3/README.md) |
| Offline guideline search | Hybrid search over 405 passages (EMS-98, INSARAG, Sphere) | 27 of 30 test queries find the right section (bar: 24) | [Offline_RAG_KR2](Essential_task_delegation/Offline_RAG_KR2/README.md) |
| Offline reports | A fixed flow: facts from the map, guideline passages, our 7B writes, every number checked | 0 wrong, unsourced or misused numbers among 1,027 in 60 reports on ten unseen events, internet off | [T2 step 5](Essential_task_delegation/Offline_RAG_KR2/results/t2_step5_c4/README.md), [T2 step 8](Essential_task_delegation/Offline_RAG_KR2/results/t2_step8_ten/README.md) |
| Website and app | 7 pages, the 8-bit U-Net in the browser, installable and offline | Part 1 of the app pushed 30 Nov; the local helper (C4 and the 3B on a laptop) by 6 Dec | [T3_Website](Essential_task_delegation/T3_Website/README.md) |

#### The comparisons behind the rest of the system

<details>
<summary><b>Hot spots: the heatmap's three versions, and how it holds on unseen photos (T1, E7 step 3 and 3b)</b></summary>

**Three versions, 20 photos checked by eye (T1):**

| Version | Circles on damage | On the photo's edge |
|---|---|---|
| v1 | 36 of 48 | 52 of 57 safe spots |
| v2 | 39 of 46 | 12 circles |
| **v3 (kept)** | **41 of 46** | 1 circle (1% of all 645 photos, against v2's 20%) |

**Marked point within 20 px of true damage:**

| Photos | n | Hot spots | Within 20 px of true damage |
|---|---|---|---|
| Validation (R9's maps), all | 645 | 694 | 0.736 |
| Validation, with destroyed buildings | 216 | 397 | 0.851 |
| Validation, without | 429 | 297 | 0.582 |
| **Test (C4's maps), all** | 2,007 | 2,775 | **0.569** |
| Test, with destroyed buildings | 687 | 1,448 | **0.827** |
| Test, without | 1,320 | 1,327 | 0.287 |

On unseen photos with no real damage, C4 marks about twice as many false hot spots as on validation (0.75 against 0.35 per photo). A size gate (v4) kept 99.2% of the hits but didn't raise the share by the required 0.05, so **v3 stays** and every hot spot is worded as a place to check, not a finding. Sources: [T1 v3](Essential_task_delegation/Champion_Task/T1-results/T1-v3/README.md), [E7 step 3](Essential_task_delegation/Champion_Task/E7-results/step3/README.md), [step 3b](Essential_task_delegation/Champion_Task/E7-results/step3b/README.md).
</details>

<details>
<summary><b>Offline reports: from the cloud version to a checked offline chain (T2 steps 5 and 7)</b></summary>

| Run | Where the reports came from | What was measured |
|---|---|---|
| July (before our work) | DisasTeller on Google's Gemini, in the cloud | 0 citations, 33 invented plan numbers |
| First offline proof (11 Nov) | Our 7B, internet off | Passed; 4 false "no danger" claims, 1 invented contact number, 6 contradictions, 11 verifiable citations |
| Quality-fix run (17 Nov) | The same, with fixes | 0 false "no danger", 0 invented contacts, 3 contradictions, 24 verifiable citations |
| T2 step 5, run 1 (20 Nov) | C4's facts on two test pairs | 129 numbers: **13 wrong** ("96%" repeated from one sentence), 5 unsourced staff numbers |
| **T2 step 7, run 2 (20 Nov)** | **The same, with every number checked and re-asked** | **191 numbers: 0 wrong, 0 unsourced**; the 7B then reused counts as staff numbers, caught by eye |
| Run 4 (20 Nov) | A stricter rule against reused counts | **0 wrong, unsourced or misused numbers in the 12 reports** |
| T2 step 8 (7 Dec) | Run 4's flow, unchanged, on ten unseen test pairs (one per event) | **1,027 numbers in 60 reports: 0 wrong, unsourced or misused**; all ten pass the five rules; 5.5 to 6.7 min per scene |

The guideline search behind them finds the right section for 27 of 30 test queries (bar: 24). Sources: [T2 step 5](Essential_task_delegation/Offline_RAG_KR2/results/t2_step5_c4/README.md), [Offline_RAG_KR2](Essential_task_delegation/Offline_RAG_KR2/README.md), [ledger](Essential_task_delegation/Task_Ledger.md).
</details>

<details>
<summary><b>Count ranges (H5): the frozen variant against the plain one, and against the blind rule, on the unseen test pairs</b></summary>

Ranges were frozen on validation (commit `676fc00db`) before the test files were opened, then tested once.

**Destroyed buildings, 2,007 test photos** (coverage = share of photos whose true count falls in the range):

| | **G (frozen)** | C0 (the simplest variant) |
|---|---|---|
| All photos | **0.891** | 0.823 |
| Photos with destroyed buildings (684) | **0.811** | 0.648 |
| Earthquake photos with destroyed buildings (179) | **0.732** | 0.475 |
| Photos with 5 or more destroyed (347) | **0.793** | 0.571 |
| Median width: all / with destroyed / earthquake | 4 / 14 / 22 | 4 / 12 / 16 |

**Damaged buildings (G2):** 0.888 of all photos, 0.839 of the 950 with damaged buildings; median width 8 (expected at most 5: not met). Both classes pass the keep rule (at least 0.85).

**Benchmark questions: our ranges against the blind rule's:**

| Questions | n | Blind: coverage / width | Ours: coverage / width | Ours narrower by |
|---|---|---|---|---|
| All | 3,514 | 0.833 / 67 | 0.887 / 30 | 2.23× |
| Intact | 1,848 | 0.772 / 93 | 0.860 / 41 | 2.27× |
| Damaged | 961 | 0.940 / 54 | 0.900 / 19 | 2.84× |
| Destroyed | 705 | 0.845 / 27 | 0.940 / 21 | 1.29× |
| True answer 20 or more | 1,569 | 0.634 / 93 | 0.842 / 68 | 1.37× |

The five events the segmenter never saw: 0.869 overall, 0.756 on photos with destroyed buildings; the Noto earthquake fails (0.441). Source: [H5 step 4](Essential_task_delegation/Tamanna_task_2/Plan_3/README.md).
</details>

### 4.6 What didn't work, and what it taught us

- **Tuning the after-only U-Net** (13–18 Oct): no recipe beat the reference beyond seed noise. This led to the before-and-after input and find-then-grade.
  - Because the after-photo alone lacks the information: a collapsed building no longer looks like a building, and 59.5% of the destroyed pixels the model missed were called background ([E1](Essential_task_delegation/Champion_Task/E1-results/E1/README.md)).
- **Extra xBD training tiles:** no gain beyond noise.
  - Because the training budget stayed at 5,798 crops per epoch, so the 1,619 extra tiles only widened the pool those crops were drawn from.
  - Even on the xBD photos, where every extra tile belonged, destroyed IoU moved by only +0.007, inside the seed noise of 0.013 ([E4](Essential_task_delegation/Champion_Task/E4-results/E4/README.md)).
- **Super-resolution, aligned crops and a smaller destroyed penalty for the grader:** none helped. Super-resolution made grading slightly worse.
  - Because the grader was already suited to the photos as they are:
    - **Aligned crops:** it had learned on the same shifted photos, so realigning them moved destroyed IoU by only −0.002.
    - **Super-resolution:** the enlargements added no real detail. Swin2SR's were no closer to the true photos than plain resizing, and Real-ESRGAN's were further off. They also made small crops look unlike the ones the grader learned from.
    - **A smaller destroyed penalty:** every step toward calling more buildings destroyed added more false alarms than hits, and C4 fell from 0.350 to 0.229.
- **Two later grader changes (7 Dec):** grading each crop in 8 flips and turns, and ConvNeXt-Tiny graders. Both scored below step 9's graders on the 605 clean validation pairs (0.3865; 0.3727 alone and 0.3851 averaged, against 0.3905), so neither reached the test pairs.
  - Because a better grade on held-out training buildings did not carry over to the map: both graded those buildings better than step 9's graders, yet both made the map worse ([steps 10-11](Essential_task_delegation/Champion_Task/R16c-results/step11/compare/README.md)).

    Sources: [step 6](Essential_task_delegation/Champion_Task/R16c-results/step6/README.md), [step 7](Essential_task_delegation/Champion_Task/R16c-results/step7/README.md), [step 8](Essential_task_delegation/Champion_Task/R16c-results/step8/README.md).
- **Smaller building finders (EfficientSAM3):** found almost no buildings in our photos.
  - Because they replace SAM 3's large image encoder with small ones (EfficientViT, RepViT, TinyViT) and its text encoder with a small MobileCLIP one.
  - Those don't pick out buildings seen from above: the best scored building IoU 0.054, against SAM 3's 0.630 ([L4](Essential_task_delegation/Champion_Task/L4-results/L4/README.md)).
- **Our 7B as a building grader:** worse than the 45 MB grader.
  - Because the small grader is built for exactly this job: it compares each building's before and after crops side by side.
  - The 7B, after a short training on 1,800 building crops, got 176 of 300 buildings right, against the grader's 212. A full training run would have cost about 34 GPU hours ([L0b](Essential_task_delegation/Champion_Task/L0b-results/L0b/README.md)).
- **Counts passed through a language model, and models writing database queries:** both less reliable than the table and fixed queries.
  - Because a language model doesn't reliably copy a number it's given: 27.0% right, against the table's own 37.0% on the same 1,701 questions.
  - And a model writing its own query can get the logic wrong: one forgot to filter by image and answered 33,880 for a single photo ([ledger](Essential_task_delegation/Task_Ledger.md), [H2](Essential_task_delegation/Champion_Task/H2-results/H2/README.md)).
- **The 7B in 4 bits:** loses accuracy, unlike the 3B.
  - Because rounding to 4 bits hit one task hard: recognising damaged objects, where several options can be right. There it changed nearly half of the 7B's answers and cost 7.1 points.
  - The 3B's changed answers cancelled out: 439 right only in 4 bits, and 439 right only in 16 bits ([7B](Essential_task_delegation/Champion_Task/L3-results/step7/full/README.md), [3B](Essential_task_delegation/Champion_Task/L2-step4-results/full/comparison/README.md)).
- **Reinforcement learning for counting:** two runs; the model learned to guess toward the middle.
  - Because the reward gave partial credit for near misses, so shifting answers toward typical values paid off: the mean error fell from 4.20 to 3.54, even as exact counts fell from 22.6% to 13.7%.
  - And 501 of 935 question groups taught it nothing, because all eight answers in each scored the same ([L2 step 5b](Essential_task_delegation/Champion_Task/L2-step5-results/b-full/L2S5B/README.md)).
- **Drone photos:** the satellite U-Net doesn't transfer to them as it is (A1: `0.318` building / `0.099` destroyed IoU). Fine-tuned on RescueNet's drone photos it passes both bars on both RescueNet's official split (A2: `0.738` / `0.559`, seen ground) and a strict zero-overlap geographic split (A3: `0.5343` / `0.4115`, unseen ground, step 14). A second seed missed the building bar (`0.3851` / `0.3267`), because its epoch rule kept epoch 1 of 40.
  - Zero-shot, it called large areas of drone background destroyed (4.5x truly destroyed area in A1; 3.4x on A3's held-out zone).
  - Under 0.8 GPU hours of fine-tuning reduced false destroyed background by 9.5x on unseen streets (`1.24M -> 130k` px) and raised unseen-ground building/destroyed IoU by `+0.294` / `+0.263`, while showing seen-ground overlap accounts for ~`0.12` IoU.
- **Generated before-photos when none exist (Layer 3):** both pix2pix (`0.4216` mIoU) and fine-tuned InstructPix2Pix (`0.3816` mIoU, `0.0927` destroyed IoU) failed all pre-registered decision tests against the `0.5604` bar and our after-only U-Net R9 (`0.5402` mIoU).
  - Because the diffusion model smeared intact areas as well as damaged ones (L1 share recovered `-0.4526` away from damage, KID `0.0373` vs `0.0030` for simply copying the after-photo), so InstructPix2Pix actually scored `-0.0230` mIoU below copying the after-photo (`0.4046`, 95% CI `-0.0422` to `-0.0009`).
  - Even an edited ceiling that kept every intact pixel real (step 2c, `0.5334`) stayed below R9, so when no before-photo exists the system uses R9 directly ([step 3c](Essential_task_delegation/Layer3_Task/results/step3c-ip2p/rule_tests.csv), [image scores](Essential_task_delegation/Layer3_Task/results/step3c-scores/set_scores.csv)).
- **The benchmark's counting options:** a blind rule scores 66.98%. We report fair counting and count error beside accuracy.
  - Because whenever the largest option is above 20, the right answer is always the middle of the five values, on all 1,580 such questions. So the option list gives the answer away ([E7 step 3c](Essential_task_delegation/Champion_Task/E7-results/step3c/README.md)).

### 4.7 Future work: results to 22 Dec

Each item has its pass rule written before its run. Every item's folder is in [`Essential_task_delegation/Future_Work/`](Essential_task_delegation/Future_Work/), with a README giving what it is, why, how, the rule, the expectation and the result. The full table is in [`Model_Comparison_Report.md` §3.10 and §4.14](Essential_task_delegation/Model_Comparison_Report.md), and every item's plan in [`Future_Work_Implementation_Plan.md`](Essential_task_delegation/Future_Work_Implementation_Plan.md).

| Item | What it tried | Result | Status |
|---|---|---|---|
| D1a, D1c, D1b | Vision-language encoders as the building grader: the 3B's frozen, the 7B's frozen, the 3B's fine-tuned with LoRA | With today's graders 0.3685, 0.3717 and 0.3848 destroyed IoU, against today's 0.3905 (clean validation; the rule needs +0.005) | Fail; today's graders stay ([D1](Essential_task_delegation/Future_Work/D1_vlm_grader/README.md)) |
| D5 | A graph network that grades each building with its neighbours | 0.3722 against 0.3905; without neighbours the same drop | Fails ([D5](Essential_task_delegation/Future_Work/D5_neighbour_graph_grader/README.md)) |
| D8 (a), (a2) | Open building footprints (Microsoft) as the "find" step; then shifted onto each photo first | Unshifted: building IoU 0.438 against SAM 3's 0.507 on 433 test pairs. Shifted onto SAM 3's outlines: **0.548**; onto the after-photo's edges: 0.490 | (a) fails, (a2) passes: the gap was misregistration ([D8](Essential_task_delegation/Future_Work/D8_open_footprints/README.md)) |
| D8 (b) | Footprints + an after-only grader, for photos without a before-photo | Destroyed IoU 0.265 against the after-only U-Net's 0.365 (375 clean validation pairs); burned houses often have no footprint | Fails; the after-only U-Net stays the fallback ([D8](Essential_task_delegation/Future_Work/D8_open_footprints/README.md)) |
| A2 | A learned routing rule | 21 clean validation pairs from the 8 non-xBD events: too few to choose one | No rule chosen ([A2](Essential_task_delegation/Future_Work/A2_routing_rule/README.md)) |
| A3 | "Needs a look": mark buildings the three graders disagree on | Marked buildings right 62.8% against 92.0% for the rest (test, once) | Passes; in the paper, not yet on the site ([A3](Essential_task_delegation/Future_Work/A3_needs_a_look/README.md)) |
| B1, B2 | Drone map: a steadier epoch rule and three seeds; then a new storm (FloodNet, Hurricane Harvey) | B1: building 0.543, destroyed 0.399 on unseen ground. B2: building IoU 0.609 and 0.557 pass, one seed 0.286 fails | B1 passes as a second look; B2 does not transfer on every seed ([B1](Essential_task_delegation/Future_Work/B1_drone_epoch/README.md), [B2](Essential_task_delegation/Future_Work/B2_drone_new_storm/README.md)) |
| A1 | A wording check in code for the reports (14 fixed rules: wrong disaster, help described as done, invented contacts or places, claims the map can't support) | Caught 78 of 82 hand-marked problems with 0.50 false alarms per report; a teammate, judging blind, found 19 of 20 sampled flags real (bar 18) | Passes, confirmed by a person ([A1](Essential_task_delegation/Future_Work/A1_report_wording/README.md)) |
| B3 | The 3B trained to give exact counts, scored on 2,002 counting questions with no options | Mean error 3.52 buildings against 4.12 (passes); snapped to the nearest option 38.2% against a no-photo rule's 40.9% (fails, `p = 0.135`). Better than today's 3B on every count measure; a second training seed of today's 3B counts like the first, so the snapped and error gains are B3's own | Fails: both tests were needed; today's 3B stays ([B3, B4](Essential_task_delegation/Future_Work/B3_B4_counting/README.md)) |
| B4, B7 | Reinforcement learning for counting, second design; free-form questions, second try | 33.1% against the blind rule's 40.9%; 59.8% against a 90% bar | Fail ([B3, B4](Essential_task_delegation/Future_Work/B3_B4_counting/README.md), [B5 to B7](Essential_task_delegation/Future_Work/B5_B7_skills/README.md)) |
| D2a | The 3B's vision encoder, frozen, as the damage map's encoder | Alone 0.363 / 0.354 destroyed IoU (two seeds) against R11's 0.269, all from the sharper photos; in the hybrid 0.387 against today's 0.3905 | Beats R11, adds nothing to the hybrid: today's map stays ([D2](Essential_task_delegation/Future_Work/D2_vlm_change_backbone/README.md)) |
| D2b | The same encoder fine-tuned with LoRA | Alone 0.367 / 0.368 (two seeds), a little above frozen and within seed noise; nothing gained on xBD photos; in the hybrid 0.387 / 0.390 against 0.3905 | Beats R11, adds nothing to the hybrid: today's map stays ([D2](Essential_task_delegation/Future_Work/D2_vlm_change_backbone/README.md)) |
| B6 | "Why?" explanations as the 3B's second skill | Mean of six 45.50% against today's 3B's 43.74%, within the 3-point gap between two training seeds of today's 3B; 32 of 50 explanations pass the code fact-check, counting 1 of 10 | Accuracy passes; the explanations wait for a human check ([B5 to B7](Essential_task_delegation/Future_Work/B5_B7_skills/README.md)) |
| D6, D7 | An offline street map and "Open in Google Maps" links for photos with coordinates | On the live site for 4 photo pairs, with 0 outside requests | Done ([D6](Essential_task_delegation/Future_Work/D6_offline_basemap/README.md), [D7](Essential_task_delegation/Future_Work/D7_google_maps_link/README.md)) |
| A1 in the flow | Report rewriting: inside the report chain, a section with a flagged sentence is written again, and a sentence still flagged is removed (as wrong numbers already are) | On the 10 held-out test pairs: 55 flagged sentences in the first drafts, 0 after; 0 of 1,038 numbers wrong; 96.6% of the words kept | Passes all three rules; a teammate's blind reading of 20 rewritten sections is pending ([A1](Essential_task_delegation/Future_Work/A1_report_wording/README.md), "Report rewriting") |
| D4 v1 | A knowledge graph of the guidelines checks whether each cited passage fits its sentence, and whether an action fits the hazard | 35 of the 278 citations in the 60 test reports flagged (expected 10 to 40); 0 actions against the hazard; graph-guided search found 23 of 30 test questions' passages, against 27 for today's search | Waiting for a teammate's blind labels of 45 citations; graph search gives no gain ([D4](Essential_task_delegation/Future_Work/D4_wording_graph/README.md)) |
| B5 | Reports in Bangla, with every number and citation locked in place | Our 7B as translator: 12.5% of 1,671 lines left in English (rule: at most 5%). IndicTrans2, a dedicated 1B translation model: 3.1%, with 0 numbers added, dropped or changed and 0 citations lost | Passes with IndicTrans2; closed at one sentence in the paper ([B5 to B7](Essential_task_delegation/Future_Work/B5_B7_skills/README.md)) |
| C6, D9 | Roads that may be blocked (within 20 m of a building our map grades destroyed), open routes to the hot spots, and the nearest hospitals, from OpenStreetMap | Blocked roads agree with the true labels' at F1 0.668 by road length on the 4 pairs with coordinates (rule 0.60): Santa Rosa 0.97, Moore 0.83, Palu 0.33, Harvey 0 | Passes ([C6, D9](Essential_task_delegation/Future_Work/C6_D9_access_routes/README.md)) |
| C5 | Does damage follow shaking? The US Geological Survey's ShakeMap of the 2017 Puebla earthquake against the 119 Mexico City test tiles | True damage rises with shaking: rank correlation 0.28, permutation p 0.001 (rule: above 0, p < 0.05); 0.16% of buildings damaged in the least-shaken quarter of tiles, 0.73% in the most. Our map's damaged share also rises (6.7% to 16.3%) but is 25 times the true rate | Passes; in the paper ([C5](Essential_task_delegation/Future_Work/C5_shaking_damage/README.md)) |

| D3 | One model that answers and draws: the 3B learns a token that draws a damage mask, so it can outline the buildings it talks about, as LISA does (79 steps, 19 to 20 Dec) | Six tasks 44.10% against today's 3B's 43.74% (rule 1 passes). Counting from its drawn masks: 18.7% snapped against the blind rule's 40.9% (rule 2 fails; mean error 26.4). Mask overlap on 507 held-out requests: gIoU 0.30 (intact 0.46, damaged 0.18, destroyed 0.07). Its own counting in words: level with today's 3B | Fails: its answers hold, but its masks can't count; in the paper as a draft ([D3](Essential_task_delegation/Future_Work/D3_talk_and_draw/README.md)) |
| B6b | B6 retrained on teacher explanations that don't name hidden sources (B6 claimed "verified mask facts" it never sees in 23 of 50; 217 steps, 19 to 21 Dec) | Six tasks 44.85% against 43.74%; **0 of 50** held-out explanations claim an unseen check (rule: at most 2); 31 of 50 pass the code fact-check; counting explanations still invent round numbers | Passes every code check; a person's check of the 50 decides the rest ([B5 to B7](Essential_task_delegation/Future_Work/B5_B7_skills/README.md), "B6b") |
| B3b | B3's exact-count training with at most 300 examples per count, so the model stops leaning on "1" (228 steps, 19 to 22 Dec) | Snapped 32.5% against the blind rule's 40.9% (fails); mean error 3.84 (passes). "1" answers halved (694), but it answers "10" 876 times and does worse than B3 on all three measures | Fails; B3 stays the better counter ([B3, B4](Essential_task_delegation/Future_Work/B3_B4_counting/README.md), "B3b") |

**All of these trainings are finished and scored** (22 Dec), each against a rule written before its run.

**Nothing in the system changed:** today's graders, routing and building finder stay, and so does today's 3B for questions. B6b could replace it only after its explanations pass the human check. The final report and final presentation were submitted on 8 and 9 Dec ([section 5](#5-weekly-updates-and-presentations)). Still in progress: the A0 poster, and a longer version of the paper with the results above.

---

## 5. Weekly Updates and Presentations

### CSE499B (Senior Design II)

| Date | Deliverables | What It Covers |
|---|---|---|
| **7 Oct 2026** | [Review Report (PDF)](others/CSE499B_Review_report.pdf) · [Presentation (PPTX)](others/CSE499B_Review_Presentation.pptx) · [Browser Deck (HTML)](<others/CSE499B Review Presentation (2).html>) | CSE499A bottlenecks, the 4-track segmentation ablation sprint, E-protocol audit, and the CSE499B architecture plan |
| **13 Oct 2026** | [Update 1 (PDF)](others/CSE499B_update_1.pdf) | Controlled segmentation sprint: weighted sampling, decoder architectures, Focal Tversky + Lovász loss, and native 768 crops |
| **28 Oct 2026** | [Update 2 (PDF)](others/CSE499B_update_2.pdf) · [Literature Review (PPTX)](others/CSE499B_Literature_Review.pptx) | Error diagnosis on destroyed buildings and review of 16 research papers guiding our two-stage and temporal architecture |
| **4 Nov 2026** | [Update 3 (PDF)](others/CSE499B_update_3.pdf) · [Proposed Solution (PDF)](others/CSE499B_Proposed_Solution.pdf) | Find-then-grade (SAM 3 + Siamese grader), full-resolution 7B VLM evaluation, leak audit (E5), and end-to-end offline design |
| **11 Nov 2026** | [Update 4 (PDF)](others/CSE499B_update_4.pdf) | First internet-off proof run of the report system, the 2,007-pair unseen test set (E6), and initial website prototype |
| **18 Nov 2026** | **[Update 5 (PDF)](others/CSE499B_update_5.pdf)** · **[Website Screenshots](Essential_task_delegation/Wireframes/README.md)** | 2,007-pair test comparison & combined mix (`0.430` Destroyed IoU), counting benchmark flaw discovery, second offline report run (`24` real citations, `0` false-safety claims), and completed 7-page showcase website |
| **1 Dec 2026** | [1-minute video demonstration (MP4)](others/CSE499B_1-min_video_demonstration.mp4) | The system and the website, end to end, in one minute |
| **8–9 Dec 2026** | **[Final Report (PDF)](others/CSE499B_Final_report.pdf)** · **[Final Presentation (HTML)](others/CSE499B_Final_Presentation.html)** · [Final Presentation (PPTX)](others/CSE499B_Final_Presentation.pptx) | The whole system and its results: the hybrid damage map (`0.448` destroyed IoU on the unseen test pairs), the 3B model (`43.74%` on the six benchmark tasks), the field model in a browser, and offline reports with `0` wrong numbers |
| **23 Dec 2026** | [Final Report, merged (PDF)](others/CSE499B_Final_report_23Dec.pdf) | The submitted report above, brought up to date with every result to 22 Dec, plus a pipeline diagram, a section on bringing the language model closer to the maps, and an appendix that lists all 93 experiments from start to finish on a timeline (21 pages); the new paragraphs are still under the team's review. The submitted version is unchanged |

### CSE499A (Senior Design I)

All Senior Design I deliverables (proposal, updates 1 to 5, [final report (PDF)](others/CSE499A/CSE499A_Final_report.pdf), presentations, and the [1-minute demo video (MP4)](others/CSE499A/CSE499A_1-min_video_demonstration.mp4)) are in [`others/CSE499A/`](others/CSE499A/). The original CSE499A README is archived in [`others/CSE499A/README.md`](others/CSE499A/README.md).

---

## 6. Repository Guide (Where Things Live)

| Folder or File | What It Holds |
|---|---|
| [`Essential_task_delegation/Team_Status.md`](Essential_task_delegation/Team_Status.md) | Plain-language overview of the whole project, glossary of terms, current scores, and each team member's active tasks |
| [`Essential_task_delegation/Progress_Tracker.md`](Essential_task_delegation/Progress_Tracker.md) | Chronological log of every experiment, verification check, and result file |
| [`Essential_task_delegation/Task_Ledger.md`](Essential_task_delegation/Task_Ledger.md) | Structured ledger of every completed task: hypothesis, pre-registered pass rule, and outcome |
| [`Essential_task_delegation/System_Design_Notes.md`](Essential_task_delegation/System_Design_Notes.md) | Technical architecture showing how segmentation, tables, heatmaps, RAG, VLM, and website fit together |
| [`Essential_task_delegation/T3_Website_v2/`](Essential_task_delegation/T3_Website_v2/README.md) | Source code for the live 7-page offline website at [aftermap.vercel.app](https://aftermap.vercel.app) (React 19, TypeScript, Tailwind 4, three.js, ONNX Runtime Web) |
| [`Essential_task_delegation/T3_Website/`](Essential_task_delegation/T3_Website/README.md) | The first prototype of the website, kept as it was |
| [`Essential_task_delegation/Future_Work/`](Essential_task_delegation/Future_Work/) | One folder per future-work item (A1 to A12, B1 to B7, C5, C6, D1 to D10, S1), each with a README: what, why, the rule fixed before its run, the expectation, the result and its files |
| [`Essential_task_delegation/Wireframes/`](Essential_task_delegation/Wireframes/README.md) | 43 desktop and mobile screenshots of the first prototype with step-by-step explanations, and in [`live/`](Essential_task_delegation/Wireframes/live/) 19 screenshots of the live site (20 Dec) |
| [`Essential_task_delegation/Champion_Task/`](Essential_task_delegation/Champion_Task/) | All experiment notebooks (`E0`–`E7`, `R1`–`R16c`, `H1`–`H2b`, `T1`, `L0`–`L2`) and their result folders |
| [`Essential_task_delegation/Offline_RAG_KR2/`](Essential_task_delegation/Offline_RAG_KR2/README.md) | Offline humanitarian guideline search (405 chunks), report bridge (`disasteller_inputs.py`), and offline DisasTeller runs |
| [`others/`](others/) | Weekly update PDFs, review reports, presentations, and reviewed literature |

### How to run each part

The system has four parts, listed here in the order data flows through them. The models are trained in Kaggle notebooks on a free cloud GPU (an NVIDIA T4). The website and the guideline search run on any computer. Model weights and the full datasets are too large for GitHub, so they aren't in this repository; each notebook's results folder records what it ran with and what it scored.

**1. The damage map (C4).** C4 combines two methods: the before-and-after U-Net on xBD-style photos, and find-then-grade on the others. Run these notebooks on Kaggle in this order:

| Step | Notebook | What it does |
|---|---|---|
| Train the U-Net | [d4-champion-model-R11.ipynb](Essential_task_delegation/Champion_Task/d4-champion-model-R11.ipynb) | Trains the U-Net, a network that labels every pixel as background, intact, damaged or destroyed. Its input is the before-photo and after-photo stacked together. |
| Find the buildings | [e3-sam3-building-finding.ipynb](Essential_task_delegation/Champion_Task/e3-sam3-building-finding.ipynb) | SAM 3, Meta's segmentation model, outlines every building when given the word "building". |
| Train the grader | [r16c-step5-grader-on-sam3-outlines.ipynb](Essential_task_delegation/Champion_Task/r16c-step5-grader-on-sam3-outlines.ipynb) | Trains the grader, a small network (45 MB) that looks at each outlined building in both photos and rates its damage. |
| Run both maps on the test pairs | [e7-step2-chain-on-test-pairs.ipynb](Essential_task_delegation/Champion_Task/e7-step2-chain-on-test-pairs.ipynb) | Makes both maps for the 2,007 unseen test pairs. |
| Choose the mix, then test it once | [e7-step2c-mix-choice.ipynb](Essential_task_delegation/Champion_Task/e7-step2c-mix-choice.ipynb) | Picks C4 from five ways of combining the two maps, using validation data only. It then scores C4 once on the test pairs: destroyed IoU 0.4296. |
| Grade with all three graders at once | [e8-building-level-grading.ipynb](Essential_task_delegation/Champion_Task/e8-building-level-grading.ipynb) | Averages the three graders' judgement of each building, picked on validation, then scored once on the test pairs: destroyed IoU 0.4379. Runs on a PC from saved files, with no GPU. |
| Train graders that see more | [r16c-step9-grader-sees-more.ipynb](Essential_task_delegation/Champion_Task/r16c-step9-grader-sees-more.ipynb) | Trains three graders (ResNet-50, 160 px crops with 96 px of surroundings) on a Kaggle T4 and grades every outline of the validation and test photos. |
| Choose and test the new grading | [r16c-step9-compare.ipynb](Essential_task_delegation/Champion_Task/r16c-step9-compare.ipynb) | Picks the three new graders averaged on validation, then scores them once on the test pairs: destroyed IoU **0.4477**, today's C4. Runs on a PC from saved files. |
| Building table and hot spots | [e7-step3-c4-table-and-hot-spots.ipynb](Essential_task_delegation/Champion_Task/e7-step3-c4-table-and-hot-spots.ipynb) | Turns the map into a table with one row per building, which the counts come from, and makes the rescue-priority heatmap. |

**2. The field model.** [l1c-r11-int8.ipynb](Essential_task_delegation/Champion_Task/l1c-r11-int8.ipynb) converts the trained U-Net to an 8-bit ONNX file of 33 MB. It takes 1.6–1.8 s per photo on a 4-thread processor, runs inside the website, and loses at most 0.0014 destroyed IoU.

**3. The small vision-language model (3B).** A vision-language model reads an image and answers questions about it in text.
- [l2-step2-train-3b.ipynb](Essential_task_delegation/Champion_Task/l2-step2-train-3b.ipynb) trains Qwen2.5-VL-3B, a model with 3 billion parameters. It learns from the answers of our fine-tuned 7B model that match the true label, plus 806 multiple-choice examples.
- [l2-step6-compare.ipynb](Essential_task_delegation/Champion_Task/l2-step6-compare.ipynb) scores it, and the other models, on the benchmark of 10,675 questions.

**4. The offline reports.** In [`Essential_task_delegation/Offline_RAG_KR2/`](Essential_task_delegation/Offline_RAG_KR2/README.md):
- **The guideline search, on any computer:**
  - `python guideline_index.py` builds the search index of the guideline passages (EMS-98 damage grades, INSARAG search and rescue, Sphere humanitarian standards);
  - `python guideline_index.py --query "collapsed ground floor"` searches it.
- **The full report run, on Kaggle with the internet turned off:** [t2_step5_c4_fix3_run.ipynb](Essential_task_delegation/Offline_RAG_KR2/t2_step5_c4_fix3_run.ipynb). Our 7B writes six reports for each of two test pairs, using C4's building table, the counts and the guideline passages. Each pair takes about 6 minutes.
- **The number check:** [t2_step7_number_check.ipynb](Essential_task_delegation/Offline_RAG_KR2/t2_step7_number_check.ipynb) checks every number in the reports against the facts. Result: 0 wrong, 0 unsourced and 0 misused.

**The website.** The live version is at [aftermap.vercel.app](https://aftermap.vercel.app); Vercel rebuilds it from [`T3_Website_v2/`](Essential_task_delegation/T3_Website_v2/README.md) on every push that changes that folder. To run it locally you need Node.js 22.18 or later.

```text
cd Essential_task_delegation/T3_Website_v2
npm install
npm run dev -- --port 3005        # then open http://127.0.0.1:3005
```

- **Explore** shows the gallery pairs stored in `public/data/`.
- **Try it** runs the 33 MB field model on your own photos, inside the browser. The model file is not on GitHub, because model files are kept out of git. Copy the file made in part 2 into `public/model/`. Without it, the rest of the site still works, and Try it says the model is missing.
- Every command and check is listed in [T3_Website_v2/README.md](Essential_task_delegation/T3_Website_v2/README.md). The first prototype in [`T3_Website/`](Essential_task_delegation/T3_Website/README.md) still runs the same way on port 3000.

### Inside `Essential_task_delegation/`, by category

**1. Start here: the core documents**

| File | What it is |
|---|---|
| [`Project_Guide.md`](Essential_task_delegation/Project_Guide.md) | The whole project explained from zero: the data, every part of the system, every step and decision, every result in tables, and what remains |
| [`Model_Comparison_Report.md`](Essential_task_delegation/Model_Comparison_Report.md) | Every model we trained or tested, side by side: damage maps, language models, every format, the paper's models and small open models |
| [`Team_Status.md`](Essential_task_delegation/Team_Status.md) | Plain-language overview for the team: glossary, each part's best result, each member's tasks |
| [`Progress_Tracker.md`](Essential_task_delegation/Progress_Tracker.md) | What happened, newest first; the run board; every task's status |
| [`Task_Ledger.md`](Essential_task_delegation/Task_Ledger.md) | Every finished task: why it ran, the rule fixed before it, its result, what it decided |
| [`System_Design_Notes.md`](Essential_task_delegation/System_Design_Notes.md) | How the parts fit together: the chain, the website, the booth setup |
| [`System_Architecture_Plan.md`](Essential_task_delegation/System_Architecture_Plan.md) | Where each part runs, what works with and without the internet, and how the live site is deployed (3 Dec) |
| [`Future_Work_Implementation_Plan.md`](Essential_task_delegation/Future_Work_Implementation_Plan.md) | Every future-work item after the final presentation: what, why, how, its status and its result |

**2. Research and planning**

| File | What it is |
|---|---|
| [`Paper_Audit_and_Integration_Plan.md`](Essential_task_delegation/Paper_Audit_and_Integration_Plan.md) | The research papers we read, what each does, and how we use it |
| [`Research_Directions_Beyond_Finetuning.md`](Essential_task_delegation/Research_Directions_Beyond_Finetuning.md) | October's research directions: SAM 3, edge models, agents |
| [`Repo_Review.md`](Essential_task_delegation/Repo_Review.md) | The supervisor-requested review of the code and the repository: what it found and what was fixed |
| [`Handoff_Plan_4Dec.md`](Essential_task_delegation/Handoff_Plan_4Dec.md) | The plan for the last days before the final deliverables (4 Dec) |

**3. Explainers and preparation**

| File | What it is |
|---|---|
| [`Segmentation_Model_Explained.md`](Essential_task_delegation/Segmentation_Model_Explained.md) | The segmentation U-Net explained step by step |
| [`Ablation_Study_Reference_and_QA_Prep.md`](Essential_task_delegation/Ablation_Study_Reference_and_QA_Prep.md) | The October training runs, with likely questions and answers |
| [`segmentation_improvement_guide.html`](Essential_task_delegation/segmentation_improvement_guide.html), [`Update1_Tutor_Guide.html`](Essential_task_delegation/Update1_Tutor_Guide.html), [`team_task_assignments.html`](Essential_task_delegation/team_task_assignments.html) | The October sprint's improvement guide, its update-1 tutor guide, and its task assignments, as web pages |

**4. Experiments: notebooks, code and results**

| Folder | What it holds |
|---|---|
| [`Champion_Task/`](Essential_task_delegation/Champion_Task/) | Every experiment notebook with a results folder each: the U-Net runs (`R1`–`R12`), evaluations (`E1`–`E7`), find-then-grade (`R16`), counting (`H1`–`H4`), the heatmap (`T1`), the website export (`T3`), the language and field models (`L0`–`L4`), and the Kaggle runner |
| [`Offline_RAG_KR2/`](Essential_task_delegation/Offline_RAG_KR2/README.md) | The offline guideline search and the report writer, with every report run and its checks |
| [`Layer3_Task/`](Essential_task_delegation/Layer3_Task/Layer3_Task_Brief.md) | Generated before-photos: the brief, the step notebooks and their results |
| [`BRIGHT_DisasterM3_Integration/`](Essential_task_delegation/BRIGHT_DisasterM3_Integration/) | The audit of the BRIGHT dataset against DisasterM3, and the plan for using it |
| [`Future_Work/`](Essential_task_delegation/Future_Work/) | The future-work items since 9 Dec, one folder each: its README (rule, expectation, result), code, notebooks and result files ([section 4.7](#47-future-work-results-to-22-dec)) |

**5. The product**

| Folder | What it holds |
|---|---|
| [`T3_Website_v2/`](Essential_task_delegation/T3_Website_v2/README.md) | The live website's source code ([aftermap.vercel.app](https://aftermap.vercel.app)) and its checks |
| [`T3_Website/`](Essential_task_delegation/T3_Website/README.md) | The first prototype's source code (React, TypeScript, ONNX Runtime Web), and the scripts that check it and record the demo video |
| [`Wireframes/`](Essential_task_delegation/Wireframes/README.md) | Screenshots of the website, with notes |

**6. Team members' task folders**

| Folder | What it holds |
|---|---|
| [`Aryan_Task/`](Essential_task_delegation/Aryan_Task/) | Sampling runs, a counting-prompt study, a website prototype and its handover, the app brief |
| [`Noman_task/`](Essential_task_delegation/Noman_task/) | Loss-function runs and a website prototype |
| [`Ridita_Task/`](Essential_task_delegation/Ridita_Task/) | Resolution and inference runs, and the leak-audit prompt |
| [`Tamanna_task/`](Essential_task_delegation/Tamanna_task/), [`Tamanna_task_2/`](Essential_task_delegation/Tamanna_task_2/) | Architecture runs; the edge benchmark, crop inspection, count ranges (H5) and drone-photo plans |

**7. The October sprint's files and housekeeping**

| File or folder | What it is |
|---|---|
| [`all_members_ablation_summary.csv`](Essential_task_delegation/all_members_ablation_summary.csv), [`generate_master_summary.py`](Essential_task_delegation/generate_master_summary.py) | Every member's October sprint result in one table, and the script that writes it |
| [`segmentation-model (1).ipynb`](<Essential_task_delegation/segmentation-model (1).ipynb>) | The first segmentation notebook: a ResNet-34 U-Net trained on DisasterM3's masks |
| [`Manual_Notebook_Renames.md`](Essential_task_delegation/Manual_Notebook_Renames.md) | Renames to make by hand inside notebooks that already ran |
| [`Archive/`](Essential_task_delegation/Archive/) | Older planning notes, kept for reference |
