# System architecture and deployment plan (3 Dec 2026)

How the whole system works, where each part runs, what works with and without the internet, and what is built before 8 Dec. Decided with Abrar on 2–3 Dec (the decisions are in the [ledger](Task_Ledger.md)); the build is tracked in the [progress tracker](Progress_Tracker.md).

## 1. The system in one picture

```text
Before + after satellite photos (or aerial photos taken straight down)
   │
   ├─ Damage map ("C4")
   │    xBD-style photos (1.25–2.8 m per pixel): the before-and-after U-Net labels every pixel
   │    Sharper photos (about 0.3 m): SAM 3 outlines each building on the before-photo, then
   │    three graders that see each building's surroundings rate it, and their judgements are averaged
   ▼
Building table (one row per building) ─► counts with likely ranges, danger heatmap with hot spots and safe areas
   │
   ├─► the 3B model: answers questions about the photo pair
   └─► guideline search (EMS-98, INSARAG, Sphere) ─► the 7B writes six reports ─► every number checked
```

The damage map scores a destroyed-building IoU of **0.4477** on 2,007 unseen test pairs ([R16c step 9](Champion_Task/R16c-results/step9/compare/README.md)). Counts never come from a language model; they are fixed queries on the building table.

## 2. Who uses it, and where

The system is for the planning level of search and rescue: coordinators who need, within hours, which buildings collapsed, how many, and where to search first ([System_Design_Notes §4.8](System_Design_Notes.md)).

| Mode | Who | Internet | What runs where |
|---|---|---|---|
| **A. Browser only** (the website, or the installed app) | Anyone, on any device, phones included | Needed for the first visit only; then none | In the browser: the fast map (the 8-bit before-and-after U-Net, 33 MB), the building table, counts, heatmap, fixed questions, 3D view, gallery |
| **B. Laptop with the local helper** | A coordinator at a field command post | None | On the laptop: everything in A, plus the full map with SAM 3, the 3B's answers and the 7B's six reports |
| **B+. The laptop shares to phones** (decided 3 Dec: yes, after the helper works) | Search teams near the command post | None (the laptop's own Wi-Fi) | Phones only view the results; every model runs on the laptop. A pairing code keeps strangers out. Over plain `http://` a phone can't install the app or run a model itself, and doesn't need to here |
| **C. Online extras** | Headquarters, the public | Yes | The public showcase site (Vercel, after 8 Dec); model updates; links for downloading free post-disaster satellite photos; sending the report pack. Web search inside reports stays off by default ([System_Design_Notes §2](System_Design_Notes.md)) |

The internet is used for getting photos in, sending results out, and updates. The analysis itself never needs it.

## 3. Every model the system needs

| Model | Job | Size | Where it lives | Runs on |
|---|---|---|---|---|
| Before-and-after U-Net, 8-bit ONNX | Fast map | 33 MB | Hugging Face `AbrarAlam/disasterm3-c4-grader-and-field-model` (public) | Browser; helper |
| SAM 3 (Meta's, not trained by us) | Outlines buildings on sharper photos | 3.45 GB | Meta's gated Hugging Face page `facebook/sam3` (each user requests access) | Helper (164 s per photo on a laptop processor, 6.85 GB at peak; [L3 step 8](Champion_Task/L3-results/step8/README.md)) |
| Three graders (Siamese ResNet-50, 160 px crops with 96 px of surroundings) + their calibration | Rate each outline | 100 MB each | Hugging Face `AbrarAlam/disasterm3-qwen25vl3b-l2`, `r16c-step9/` (private); the team's Kaggle dataset `t3-helper-models` v2 | Helper (a few seconds per photo, to be measured) |
| The 3B (c), 4-bit GGUF (language part Q4_K_M + image part f16) | Answers questions | 3.27 GB | This PC (`D:\CSE499_laptop_test\gguf`) and `t3-helper-models`; to be put on Hugging Face | Helper via llama.cpp's `llama-server` (84 s per question, 4.67 GB at peak; [L3 step 6](Champion_Task/L3-results/laptop/README.md)) |
| The 7B report writer, 4-bit GGUF (`7b-l0s2-Q4_K_M.gguf`) + its image part (`mmproj-7b-l0s2-f16.gguf`) | Writes the six reports | 4.68 + 1.35 GB | Made on 3 Dec from `AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP` (public); on this PC in `D:\CSE499_laptop_test\gguf`, to be put on Hugging Face | Helper via `llama-server`, the report flow in its own environment (CrewAI 1.15.2). **Measured 3 Dec on a laptop processor:** both test pairs' 12 reports in 45–50 min per pair, 6.8 GB at peak, 244 numbers with 0 wrong, unsourced or misused ([laptop run](Offline_RAG_KR2/results/t2_laptop/t2_laptop/README.md)). The 8-bit version was 1.7 times slower at 8 GB, so the 4-bit is used |
| all-MiniLM-L6-v2 | Guideline search | 90 MB | In the repository ([Offline_RAG_KR2](Offline_RAG_KR2/README.md)) | Helper |
| Drone map (after-only U-Net fine-tuned on RescueNet) | Optional drone mode | about 130 MB | Kaggle (`tamannamou123/taska-a3-1-finetune-r9-area`, private) | **Validated on unseen ground (A3, 6 Dec: building IoU 0.5343, destroyed IoU 0.4115, 0 overlap, same storm)**; kept optional outside the main satellite app ([A3](Tamanna_task_2/Plan_4/TaskA3_AreaSplit_README.md)) |

A laptop with 16 GB of memory holds one heavy model at a time, so the helper loads each when it's needed and frees it after. On a machine with an NVIDIA GPU the same helper would use it.

## 4. The website and the app

- **Prototype 1** (`T3_Website/`) stays as it is: seven pages, the installable offline app (part 1, Aryan, done 1 Dec).
- **Prototype 2** (`T3_Website_v2/`), built on a copy of it:
  - **the look first (decided 3 Dec):** a 3D night scene of a real pair's buildings from our building table (three.js, offline), audience tabs, a device showcase and a band of numbers;
  - **on "Try it", when the helper answers:** a status panel saying which models it found, a "Full map" switch, an "Ask a question" box, and a "Write the six reports" button with a progress bar;
  - **gaps that matter to real users:** large satellite scenes cut into 1024 px tiles and stitched back (today the middle square is cropped); our own 12 reports on the Reports page instead of DisasTeller's samples; a short written summary built by code from the user's own map, so even the browser-only mode gives text;
  - **later:** satellite files that carry coordinates (GeoTIFF), so maps show metres and GPS positions and export to QGIS or Google Earth.
- **The local helper** (built by Abrar; Aryan's part 2 is on hold): a small Python server on `127.0.0.1`, packaged as a portable folder with its own Python, llama.cpp and a `start.cmd`. A script downloads the models from Hugging Face once while online, or they're copied from a USB drive; after that it runs fully offline. Its checks are in [Aryan's brief §4](Aryan_Task/T3_App_Brief.md).

## 5. Order of work, to 8 Dec

| Day | Work |
|---|---|
| Thu 3 Dec | The docs with 0.448; this plan; prototype 2's look; the 7B converted to the laptop format |
| Fri 4 Dec | The helper: status, full map, questions, reports with the number check; the "Try it" switches |
| Sat 5 Dec | Tiling of large photos; sharing to phones; the portable folder and the model download script; every check with the network off |
| Sun 6 Dec | Our reports on the Reports page; the written summary; polish; the paper's numbers close |
| Mon 7 – Tue 8 Dec | The slides and posters with the final numbers; the deliverables |

## 6. Training

No paid training is planned. The one free run worth doing, the graders that see more, raised the map from 0.4379 to 0.4477. Layer 3's InstructPix2Pix diffusion fine-tune (step 3a) finished and failed the 0.5604 bar (R11 mIoU 0.3816, verified 6 Dec), so its rented-GPU step 3b (CraftX) stays on hold and is not run ([Layer3_Task/README.md](Layer3_Task/README.md)).
