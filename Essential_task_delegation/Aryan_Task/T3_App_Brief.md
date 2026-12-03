# Brief: the installable app and the local helper (T3), 30 Nov 2026

From Abrar. **Owner: Aryan. Due: Sun 6 Dec**, six days, so it can be tested before the showcase (about 15 Dec). Read it all once before you change anything. Your first step is a plan, not code (section 7).

> **Updated 3 Dec: the graders changed.** Find-then-grade no longer uses one grader. Each building is graded by **three graders whose calibrated probabilities are averaged**: the three of R16c step 9, a Siamese ResNet-50 that sees each building in a 160 px crop with 96 px of its surroundings. It was picked on validation and confirmed once on the 2,007 unseen test pairs by the rule fixed before the run: destroyed IoU 0.4477, against 0.4296 for the one-grader map this brief first described ([results](../Champion_Task/R16c-results/step9/compare/README.md)). Sections 1, 2, 4 and 8 below say what that changes. The model dataset is at version 2 with the new files.
>
> **Also 3 Dec: part 2 (the local helper) is now built by Abrar,** in the second prototype of the website, together with the "Try it" switches it needs. Don't start part 2 unless Abrar asks you to; part 1 stays yours. Sections 4 and 8 stay as the record of what part 2 must do and how it is checked.

## In short

- **The goal:** our showcase website, installed on a laptop like an app. It works with no internet, and it runs our heavier models when their files are on that laptop.
- **Part 1 (days 1–2): make the website installable** (a "progressive web app", PWA).
  - Chrome and Edge then offer "Install app"; the site opens in its own window and keeps working offline.
  - Everything that runs in the browser today keeps working offline: the damage map from R11, the building list, the hot spots, the 3D view and the fixed questions.
- **Part 2 (days 3–6): a small local helper program** that the site talks to on the laptop itself.
  - When the site finds the helper, it switches on what a browser can't run:
    - C4's full damage map, which needs SAM 3 (3.45 GB);
    - answers to questions from our 3B (3.27 GB).
  - When the helper isn't there, the site behaves exactly as in part 1.
- **What makes this realistic:** every heavy model has already run on Abrar's laptop with no GPU. The numbers and notebooks are in section 2. Your work is the packaging, the glue and the site's switch, not new models.

## 1. Words used here

| Word | Meaning |
|---|---|
| PWA (progressive web app) | A website that a browser can install. It needs a manifest (a small JSON file with the app's name and icons) and a service worker (a script that keeps copies of the site's files so it works offline). |
| Service worker | A script the browser runs in the background for one site. It answers the site's own requests from its stored copies when there is no internet. |
| Local helper | A program running on the same laptop, listening only on `127.0.0.1` (the laptop itself, never the network). The website sends it photos and gets results back. |
| R11 | Our before-and-after damage-map model, a U-Net. Its 8-bit file (33 MB) already runs in the browser on "Try it". |
| Find-then-grade | Our other damage-map method. SAM 3 (Meta's model, 3.45 GB) outlines each building on the before-photo. Three graders (networks of 100 MB each) each give every outlined building four probabilities (intact, damaged, destroyed, not a building) after adding their own fixed label biases; the three are averaged and the largest wins. |
| C4 | Our chosen damage map: R11 on xBD-style photos (about 1.25–2.8 m per pixel), find-then-grade on sharper photos (about 0.3 m per pixel, such as Turkey). |
| The 3B (c) | Our distilled vision-language model. It answers questions about a photo pair. On a laptop it runs through llama.cpp, a program that runs language models on a processor. |
| GGUF | llama.cpp's file format for a model. Our 3B is two files: the language part (1.93 GB, 4-bit Q4_K_M) and the image part (1.34 GB). |

## 2. What already exists (measured, with the files)

| Piece | Where it runs today | Measured | Where to read it |
|---|---|---|---|
| The website, 7 pages | Vite + React, `T3_Website/` | Lighthouse 94–99 performance, 100 accessibility; no request leaves 127.0.0.1 | [T3_Website/README.md](../T3_Website/README.md), [your handover](T3_Website_Handover.md) |
| R11, 8-bit, in the browser ("Try it") | ONNX Runtime Web, WebAssembly | 2.1–5.5 s per pair in Chrome and Edge (R9's file; R11's is the same size) | [T3 browser test](../Champion_Task/T3-browser-test/README.md), [src/core/modelConfig.ts](../T3_Website/src/core/modelConfig.ts) |
| Find-then-grade on a laptop CPU | Python (cse499 environment), SAM 3 in fp32 | **163 s per photo, 0.5 s for the grader, 6.85 GB peak memory**; the same outlines as the GPU run on 7 of 8 photos. *That run used one step-5 grader (ResNet-18, 128 px crops). The three step-9 graders are larger and have not been timed on a CPU: expect a few seconds per photo, still small next to SAM 3. Measure it.* | [L3 step 8](../Champion_Task/L3-results/step8/README.md), notebook [l3-step8-c4-cpu-timing.ipynb](../Champion_Task/l3-step8-c4-cpu-timing.ipynb) |
| The 3B (c) on a laptop CPU | llama.cpp b12237, `llama-server` | **84 s per question, 4.67 GB peak**; the same accuracy as on a GPU (39.72% against 40.83% on 360 questions) | [L3 step 6](../Champion_Task/L3-results/laptop/README.md), notebook [l3-step6-laptop-cpu.ipynb](../Champion_Task/l3-step6-laptop-cpu.ipynb) |
| The report writer (our 7B) | vLLM on Kaggle's two GPUs, fp16 | 6.2 min per scene on GPUs; no laptop version yet. In 4 bits it loses 1.6 points on the benchmark | [T2b](../Offline_RAG_KR2/results/t2b/README.md), [L3 step 7](../Champion_Task/L3-results/step7/full/README.md) |

Two things in the L3 step 8 notebook you will reuse as they are:
- **SAM 3 on a CPU needs four run-time redirections**, because SAM 3's code names the GPU in four places. They are in its Cell 2, each explained: a video-only module stood in for, two set-up caches moved to the CPU, and memory pinning turned off. Copy them; don't edit SAM 3's installed files.
- **The find-then-grade code, from three notebooks, word for word,** so the helper's maps are the ones we scored:
  - **SAM 3's outlines** (`segment`): from L3 step 8, as above.
  - **The crops and the grader:** from [r16c-step9-grader-sees-more.ipynb](../Champion_Task/r16c-step9-grader-sees-more.ipynb). That's `square_box` and `building_crops` with `CROP = 160` and `MARGIN = 96`, and the Siamese ResNet-50 (`resnet50`, head `nn.Linear(3 * 2048, 256)`). **Don't reuse L3 step 8's crop settings (128 and 32) or its ResNet-18:** they belong to the old grader.
  - **The grade:** from [r16c-step9-compare.ipynb](../Champion_Task/r16c-step9-compare.ipynb), cell 3. That's `grader_probs_new` (log-probabilities plus that grader's biases from `calibration_step9.json`, then softmax), the mean of the three (`PROBS["E9"]`) and `classes` (the largest of the four; "not a building" is dropped).

## 3. Part 1: the installable website (days 1–2)

**Build:**
1. **A web app manifest** (`public/manifest.webmanifest`), linked from `index.html`. It needs:
   - a name (the project's name is still open, NOTES.md §3, so use the placeholder "Aftermap" and say so in the README);
   - icons at 192 and 512 px, plus a maskable one, in the site's look;
   - `display: standalone` and a start URL of `/`.
2. **A service worker, written by hand** (`public/sw.js`, registered in `src/main.tsx`). Don't add an npm package for it unless Abrar agrees first; a short file is enough.
   - On install, store: the built app (`index.html`, `/assets/*`), `/ort/*` (the model runtime's WebAssembly), `/model/r11_int8_static_keep1_3.onnx` (33 MB), `/data/*` (the gallery), `/reports/*` and `/guidelines/*`.
   - Answer from the stored copies when the network fails.
   - Tie the stored copies to the build, so a new build replaces them. Tell the visitor when a new version is ready ("Reload to update").
   - The model file must keep its exact-size check (`FIELD_MODEL.bytes`): a stored copy of any other size is refused, as a download is today.
3. **Keep cross-origin isolation.**
   - Today the server sends two headers (`Cross-Origin-Opener-Policy`, `Cross-Origin-Embedder-Policy`; see `vite.config.ts` and `vercel.json`). They let the model use several processor threads.
   - Responses from the service worker must carry the same headers, or "Try it" silently becomes slower.
   - **Check:** `crossOriginIsolated` is `true` in the installed app, also offline.
4. **State the scope plainly** (decided by Abrar, 30 Nov; [System_Design_Notes.md §4.8](../System_Design_Notes.md)).
   - On "Try it" and on About, one plain sentence: the app reads satellite photos, or aerial photos taken straight down, as a before-and-after pair of the same place.
   - It is built for rescue coordinators planning across an area. It doesn't read ground or phone photos of a single building.
5. **Optional:** an "Install app" button that appears when the browser offers it (the `beforeinstallprompt` event). Otherwise the browser's own install icon is enough.

**Checks for part 1** (write each result into the README):
- Chrome's DevTools shows the app as installable.
- After one visit online, with the network off (DevTools → Network → Offline), every one of the 7 pages loads, and "Try it" runs on the sample pair with the model taken from the stored copy.
- `crossOriginIsolated` is `true` online and offline. "Try it" takes no longer than before; write down both times.
- `npm run deploy:check` and the browser check still pass. The browser check gets an offline pass added.
- Nothing is fetched from outside the site (the existing "no request leaves 127.0.0.1" check).

## 4. Part 2: the local helper (days 3–6)

**What it is:** a small Python program in `T3_Website/helper/`, started by double-clicking `start-helper.cmd`. It listens only on `127.0.0.1:8765`.
- **Framework:** use Flask, which is already in our cse499 environment (Flask 3.1.3), or Python's own `http.server`.
- **One model at a time:** it loads one heavy model at a time and frees it before loading the next. SAM 3 needs about 6.9 GB and the 3B about 4.7 GB, and the booth laptop may have 16 GB.

**What it answers:**

| Request | What it does | Built from |
|---|---|---|
| `GET /status` | Which models it found (from `helper/config.json`, which lists each file's path), their sizes, and free memory | — |
| `POST /map` with the before-photo and the after-photo, and the visitor's choice "sharper than about 0.5 m per pixel?" | C4's rule. Sharper photos: find-then-grade (SAM 3 + the three step-9 graders, their calibrated probabilities averaged; section 2). Coarser ones: R11, which the browser already runs, so the site needn't send them here. It returns the 4-class mask as a PNG, plus the building table in the same format the site's gallery uses ([DATA_CONTRACT.md](../T3_Website/DATA_CONTRACT.md)) | [l3-step8-c4-cpu-timing.ipynb](../Champion_Task/l3-step8-c4-cpu-timing.ipynb), Cells 2–3 |
| `POST /ask` with a question, the photos and optionally the options | Starts `llama-server` with the 3B (c) once, with L3 step 6's command, and asks it with the benchmark's prompt (or "respond with ONLY the number" when there are no options). It returns the answer and the seconds it took | [l3-step6-laptop-cpu.ipynb](../Champion_Task/l3-step6-laptop-cpu.ipynb), Cells 5–6 |
| `POST /report` | **Not in this brief.** It needs a laptop version of the 7B writer, which isn't made yet; Abrar decides later. Until then the site keeps showing our system's sample reports | — |

**On the site:**
- On "Try it", the site asks `GET /status`. When the helper answers, it shows:
  - a "Full damage map (C4)" switch, with the sharpness question;
  - an "Ask a question" box.
- When the helper doesn't answer, nothing changes from part 1.
- Every result says which model made it, how long it took, and the site's line that it is a model's estimate, to be checked on the ground.

**Safety:**
- The helper listens on `127.0.0.1` only.
- It accepts requests only from the site's own addresses: the built site and the installed app.
- It takes only PNG and JPEG images up to 20 MB, and writes only inside `helper/tmp/`, emptied on start.

**The model files never go into git.** Write `helper/GET_MODELS.md`, saying where each one comes from:
- **SAM 3:** it is gated, so request access to `facebook/sam3` with your own Hugging Face account, and log in on the laptop.
- **From Abrar, by a private Kaggle dataset shared with your account:**
  - the three graders (`grader_step9_seed42.pth`, `grader_step9_seed43.pth`, `grader_step9_seed44.pth`, 100 MB each), with `calibration_step9.json` (their biases) and `config_step9.json` (dataset version 2, 3 Dec; `grader_seed42.pth` from version 1 is no longer used);
  - the two GGUF files of the 3B (c);
  - llama.cpp b12237 for Windows.
  - R11's 8-bit file is already in `public/model/` on Abrar's PC, and git-ignored.
- **Licences:**
  - SAM 3 is under Meta's SAM licence;
  - the 3B's base model, Qwen2.5-VL-3B, is under the Qwen research licence.
  - So the helper never ships the files. It finds them where `config.json` says, and `GET /status` names any that are missing.

**Checks for part 2** (write each result into `helper/README.md`, with its numbers):
- **The same maps as the notebooks,** on the 8 pairs of L3 step 8, in two parts (`helper_check_8_photos.zip` in the dataset holds both photos of each pair, their GPU outlines and the reference):
  - **Outlines:** the helper's SAM 3 on the CPU gives the number of outlines in L3 step 8's `per_pair.csv`, column `outlines_cpu`.
  - **Grades:** fed the GPU outlines in `sam3_gpu_outlines/` (16-bit PNGs, each pixel an outline's id), the helper's grading gives every outline the grade in `reference_grades.csv` (249 outlines). Counts per photo are in `reference_counts.csv`. All must match. The closest call between two grades there is 0.0019 in probability, so any mismatch is a code difference, not rounding.
- **The same answers as the laptop test:** on 10 of L3 step 6's questions, the helper's answers equal those in its `per_question.csv`.
- **Time and memory per request** on the laptop, against L3 steps 6 and 8.
- **The site with the helper off** works exactly as part 1; with it on, the new switches appear and work.
- **Nothing leaves the laptop:** run with the network off.

## 5. Rules that must not break

1. **Nothing invented.**
   - Every map, count and answer comes from our models, labelled as an estimate.
   - No example result is shown as if it were a visitor's.
   - No feature is described that the app doesn't have (your handover, §3.1).
2. **The site's checks keep passing:** the facts check, type check, lint, both builds, the browser check and Lighthouse.
3. **No model files, tokens or photos of visitors in git.**
4. **Push only `Essential_task_delegation/T3_Website/` and `Essential_task_delegation/Aryan_Task/`.**
5. **Commits carry your own name only:** no AI tool names, no "Co-Authored-By" lines naming an AI, and no temporary file paths of an AI assistant in any file.
6. **Every number in a README links to the file it came from.**

## 6. Dates

| Day | Date | What |
|---|---|---|
| 1 | Mon 30 Nov | The plan (section 7), sent to Abrar; then the manifest and icons |
| 2 | Tue 1 Dec | The service worker and part 1's checks; push part 1 |
| 3 | Wed 2 Dec | The helper's skeleton, `GET /status`, and `POST /ask` with llama-server |
| 4 | Thu 3 Dec | `POST /map` (find-then-grade, copied from L3 step 8) |
| 5 | Fri 4 Dec | The site's switch on "Try it"; part 2's checks |
| 6 | Sat 5 – Sun 6 Dec | `start-helper.cmd`, both READMEs, and a run on Abrar's laptop with him; push part 2 |

If a day slips, tell Abrar on that day, not on 6 Dec. Part 1 finished and pushed is worth more than both parts half done.

## 7. How it goes through Abrar

1. **Before any code:** send Abrar the list of files you will add or change, and what each change does. Wait for his OK.
2. **After each part:** send him the README's path and three lines (what works, the checks, anything that failed). Push only after his OK.
3. **Model files:** ask Abrar for the private Kaggle dataset when you start part 2. Never ask for or use his tokens.

## 8. Instruction for your AI assistant (paste everything in the box)

```text
I am working on our CSE499B project (NSU, Section 13, Group 5), in the repository folder Essential_task_delegation/T3_Website/.
My brief is Essential_task_delegation/Aryan_Task/T3_App_Brief.md. Read it fully before doing anything; it is the authority for
this task. Also read Essential_task_delegation/Aryan_Task/T3_Website_Handover.md and T3_Website/README.md.

Goal: (1) make the existing Vite + React site an installable, offline progressive web app, keeping cross-origin isolation;
(2) add a local helper (Python, Flask, 127.0.0.1:8765) that runs SAM 3 + our three step-9 graders, averaged (find-then-grade), and our 3B through
llama-server when their files are present, and make the "Try it" page use it when it answers.

Rules:
1. Work only inside Essential_task_delegation/T3_Website/ and Essential_task_delegation/Aryan_Task/. Read anything else, but
   don't edit it.
2. Copy word for word: SAM 3's code and its four CPU redirections from
   Essential_task_delegation/Champion_Task/l3-step8-c4-cpu-timing.ipynb; the crops (CROP = 160, MARGIN = 96) and the
   ResNet-50 grader from r16c-step9-grader-sees-more.ipynb; the averaging of the three graders from
   r16c-step9-compare.ipynb, cell 3; and the llama-server command from l3-step6-laptop-cpu.ipynb. Don't change the
   models, their settings or their thresholds.
3. No new npm dependency without asking me first. No model files, tokens or visitors' photos in git.
4. Nothing invented: every result comes from a model, says which one, and is labelled as an estimate.
5. Keep every existing check passing (npm run deploy:check, the browser check), and add the checks in sections 3 and 4.
6. No AI tool names, no "Co-Authored-By" lines naming an AI, and no temporary file paths of yours in any file or commit message.

Start with section 7, step 1: list the files you will add or change and what each change does, and wait for my OK.
```
