# Plan 4 brief: drone photos, the after-photo-only mode and your website ideas, 1 Dec 2026

From Abrar. **Owner: Tamanna.** Three tasks:
- A and B come from [System_Design_Notes.md §4.8](../../System_Design_Notes.md) ("Who the system serves, and which photos it reads"), decided on 30 Nov;
- C is your own website proposal of 30 Nov. H5 step 3 comes first; this brief comes right after it. Read it all once before you start. Your first step is a plan, not a run (section 5).

## In short

- **Why:** our system reads satellite photos taken straight down. Rescue teams in the field often fly drones, whose photos also look straight down but are far sharper. Some disasters also have no before-photo at all.
**Dates changed on 30 Nov, night: everything is final on 8 Dec (section 5).**

- **Task A, drone photos (due Sat 5 Dec for the score):** score R9, our after-photo-only U-Net, on RescueNet's labelled drone photos. If it does badly, propose a short fine-tune on RescueNet's training split.
- **Task B, after-photo-only mode on "Try it" (6–7 Dec):** a switch on the website's "Try it" page that runs R9 on one after-photo, for disasters with no before-photo. The site already has R9's 8-bit file and the code path.
- **Task C, your own website ideas (now to 7 Dec), approved by Abrar on 30 Nov:**
  - **2:** "where the model was wrong" on the gallery pairs;
  - **4:** a "look here first" paragraph written by code on "Try it";
  - **5:** our system's own 12 reports beside their two test pairs;
  - **1:** your count ranges, after H5 step 3's freeze and its test.

  Ideas 3, 7 and 8 are for later, if time allows. Section 3b gives the details.
- **Task D, a ground-photo path (now a future-work note: three lines by 5 Dec, no run):** can our 7B describe a phone or ground photo of damaged buildings well enough for a report? It would give a description in words, never a map or counts. Section 3c gives the details.

## 1. Words used here

| Word | Meaning |
|---|---|
| R9 | Our U-Net (ResNet-50 encoder) that reads only the after-photo (3 channels) and colours every pixel background, intact, damaged or destroyed. Clean validation with 8-view TTA: mIoU 0.5402, destroyed IoU 0.2874 ([E5](../../Champion_Task/E5-results/E5/README.md)). Its 8-bit file is `T3_Website/public/model/r9_int8_static_keep1_3.onnx` (33,125,992 bytes, [L1b](../../Champion_Task/L1B-results/L1b/README.md)). |
| RescueNet | A public set of drone photos after Hurricane Michael (2018), with a label for every pixel, including four building-damage grades. Check its official page for the image count, the train / validation / test split and its licence before you use it. |
| Ground sample distance | How much ground one pixel covers. Our satellite photos are about 0.3–2.8 m per pixel. A drone photo is a few centimetres per pixel, so it must be shrunk before R9 can read buildings at the size it learned. |
| TTA | Test-time augmentation: R9 reads 8 flipped and rotated versions of a photo, and their answers are averaged. |

## 2. Task A: R9 on drone photos

**Step A0: the data (CPU, your PC).**
- Download RescueNet from its official source. Record the source link, the version, the licence and the counts in the README.
- Upload it as a private Kaggle dataset on your account, as you did with `h5-inputs`. Never put it in git.
- **The class mapping, fixed now,** the same as DisasterM3's. D5 found that DisasterM3 maps xBD's minor and major damage to "damaged" ([D5 mapping report](../../Champion_Task/D5-results/mapping_report.md)).

  | RescueNet label | Our class |
  |---|---|
  | building, no damage | intact (1) |
  | building, minor damage | damaged (2) |
  | building, major damage | damaged (2) |
  | building, total destruction | destroyed (3) |
  | everything else (roads, trees, water, vehicles, pools, background) | background (0) |

**Step A1: the score (Kaggle GPU, your account, about 1–2 h).**
- **Model:** R9's checkpoint, from Abrar's private Kaggle dataset `abrarmohammedtanzim/disasterm3-r11-r9-checkpoints`. It is shared with your account on request.
- **Evaluation:** E5 step 2's code, word for word: padded to a multiple of 32, 8-view TTA, one confusion matrix over the whole set. Copy it from [e5-step2-per-image-counts.ipynb](../../Champion_Task/e5-step2-per-image-counts.ipynb).
- **Photos:** RescueNet's **test split** only. Nothing is tuned on it.
- **Shrinking, fixed before the run:** each drone photo is resized so one pixel covers about **0.5 m**, the sharp end of our satellite photos (DisasterM3's copies of BRIGHT tiles are 0.30 m per pixel; xBD's are 1.25–2.82 m). Then it is cut into 1024 × 1024 tiles if it is larger. The labels are resized the same way, with nearest-neighbour, so no label is invented.
  - Take each photo's real ground sample distance from RescueNet's paper or metadata, and write the value you used in the first cell.
  - Report a second scale, 1.25 m per pixel (xBD's sharpest), beside it. It decides nothing.
- **Scores:** mIoU, destroyed IoU, building IoU, destroyed recall, plus the confusion matrix. The same three are given for R9's clean validation, for scale.

**The rule, fixed now:** R9 **transfers to drone photos** if, at 0.5 m per pixel on RescueNet's test split:
1. its building IoU is at least 0.47 (80% of its 0.5905 on clean validation, [L4](../../Champion_Task/L4-results/L4/README.md)), and
2. its destroyed IoU is at least 0.23 (80% of its 0.2874).

If it fails, write a one-page plan for **step A2**: a short fine-tune of R9 on RescueNet's training split (same recipe, about 3–6 GPU hours), scored once on the test split. Wait for Abrar's go before running it.

**Expectation:** write your own in the first cell before the run, with numbers. A fair guess: building IoU lower than on satellite photos, and destroyed IoU low, because a hurricane's damage looks different from the fires and earthquakes R9 learned most from.

## 3. Task B: the after-photo-only mode on "Try it"

**Who has the files:** Aryan is changing the website until **Sun 6 Dec** ([his brief](../../Aryan_Task/T3_App_Brief.md)), including "Try it". So:
- start Task B only after Aryan has pushed his part 2;
- agree with him which files you change;
- `git pull` before you begin.

**Build:**
- A switch on "Try it": "I have only an after-photo".
  - When it is on, the page asks for one photo and runs R9's 8-bit file (`/model/r9_int8_static_keep1_3.onnx`, `images: ['after']`) instead of R11's.
  - [src/core/modelConfig.ts](../../T3_Website/src/core/modelConfig.ts) says R9 "works the same way with one photo". Add a second config beside `FIELD_MODEL`, and don't change R11's.
- The result is labelled "After-photo-only model (R9), 8-bit". One plain line says that without a before-photo the map finds fewer buildings: on clean validation, mIoU 0.5402 against R11's 0.5805 ([E5](../../Champion_Task/E5-results/E5/README.md)).
- Keep the exact-size check: a file of any other size than 33,125,992 bytes is refused.
- It must also work offline in the installed app, which is Aryan's part 1, with R9's file stored as R11's is.

**Checks** (write each in a short README):
- The browser check passes with the switch on and off.
- R9's map in the browser matches the native run on at least 99.9% of pixels on the sample pair, as the T3 browser test measured for R11 ([T3 browser test](../../Champion_Task/T3-browser-test/README.md)).
- `npm run deploy:check` passes.
- No request leaves 127.0.0.1.

## 3b. Task C: your website ideas

The ideas are yours (your proposal of 30 Nov). The site's rules from [Aryan's handover §6](../../Aryan_Task/T3_Website_Handover.md) apply:
- no AI chatbot or online service;
- no real-world maps, GPS or metres;
- no rescue orders the system didn't produce.

**Files, to avoid clashes with Aryan's work until Sun 6 Dec:**
- put each idea in **new component files** under `T3_Website/src/components/`, which you can build and test on your own;
- wire them into the existing pages only after Aryan's push of 6 Dec, in files you have agreed with him.

| Idea | What to build | Rules it must keep |
|---|---|---|
| 2. Where the model was wrong | On gallery pairs, colour each building correct, missed or false alarm, by comparing the model's map with the true mask (both are in the gallery files, [DATA_CONTRACT.md](../../T3_Website/DATA_CONTRACT.md)) | Gallery pairs only (a visitor's photo has no true mask); the new colours pass `npm run palette` |
| 4. "Look here first" | On "Try it", a short paragraph from the visitor's own building table: counts per grade, the top hot spots, the safe areas, the limits. Every number comes straight from the table | It says it was written by code, not by an AI model, and it never gives orders ("send teams to…") |
| 5. Our own reports | Our chain's 12 reports of 20 Nov for two test pairs, shown beside those pairs' maps ([T2 step 5, run 4](../../Offline_RAG_KR2/results/t2_step5_c4_fix3/README.md): 0 wrong, unsourced or misused numbers of 178) | Labelled as our system's reports on those two pairs, with the date; DisasTeller's Wajima samples stay labelled as theirs |
| 1. Count ranges | "Destroyed buildings: 3 to 7", with the paired coverage numbers | Only after your step 3 freeze commit and the test; "none found" for 0 to 0; only on pairs made with the method the ranges were calibrated on |

**Checks:**
- `npm run deploy:check` and the browser check pass;
- Lighthouse stays at 94 or above for performance and 100 for accessibility on the pages you change;
- each idea gets one screenshot in your README.

## 3c. Task D: a ground-photo path (plan first)

[System_Design_Notes.md §4.8](../../System_Design_Notes.md), option 4: a rescuer's phone photo shows one building from the side, so it can't give a damage map or counts. A description in words could still help a report. Our 7B has never been tested on such photos. DisasTeller's original reports came from six ground photos of Wajima, Japan, written by Gemini.

**Write a one-page plan, and wait for Abrar's go before any run. It should cover:**
- **The photos:** a public set of ground or street-level disaster photos with damage labels, its licence and its size. Check, for example, whether CrisisMMD's damage-severity labels or another labelled set fit.
- **The question asked:** a fixed prompt, such as describing the damage and grading it as none, mild or severe.
- **How it is scored:** against the labels, by a rule fixed before the run; for example, the grading's accuracy against a majority-class baseline, with an exact McNemar test.
- **The model and its cost:** our 7B in fp16 on Kaggle's two T4s (L0 step 2's setting; in 4 bits it loses accuracy, [L3 step 7](../../Champion_Task/L3-results/step7/full/README.md)), and the GPU hours.
- **What it would change:** if it passes, the reports could take one ground photo's description, labelled as such. If not, the scope stays satellite and aerial photos only, as decided on 30 Nov.

## 4. Rules

1. Nothing is tuned on RescueNet's test split. The rule and your expectation are written in the first cell before the run, and not changed afterwards.
2. RescueNet's photos stay on your PC and in your private Kaggle dataset: never in git, never on the website.
3. Copy existing code word for word where this brief says so, and list every change in the first cell.
4. Every number in a README links to its file.
5. Commits carry your own name only: no AI tool names, no "Co-Authored-By" lines naming an AI, no temporary file paths of an AI assistant.
6. Push only `Essential_task_delegation/Tamanna_task_2/`, plus the website files you and Aryan agreed on for Task B.

## 5. Dates and how it goes through Abrar

**Changed 30 Nov, night:** every final deliverable (the paper, the presentation, the poster, the website and the app) is final on **Tue 8 Dec**, and the paper takes its numbers on 6 Dec ([Final_Deliverables_Plan.md](../../Final_Deliverables_Plan.md)). So the dates moved in:

| When | What |
|---|---|
| By Fri 4 Dec | **H5 step 3, its freeze commit and the test**, for the paper's counting section |
| After H5 step 3 | Send Abrar your plan for Task A: the source, the licence, the counts, the ground sample distance you'll use, and the notebook's first cell. Wait for his OK. |
| By Sat 5 Dec | A1 run, README with the rule's result, three lines to Abrar. A2 (a fine-tune) is future work now, unless A1 finishes early |
| Sun 6 – Mon 7 Dec | **Task B** (after Aryan's push of 6 Dec) |
| Now – Mon 7 Dec | **Task C:** ideas 2, 4 and 5, built in new files from now on and wired in on 6–7 Dec; idea 1 once H5 is frozen and tested |
| — | **Task D** becomes a future-work note in the paper: send Abrar three lines on a suitable labelled ground-photo set, by 5 Dec. No run |

If a date slips, tell Abrar that day.
