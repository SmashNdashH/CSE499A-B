# The local helper (3 Dec 2026)

A small server on this computer only (`127.0.0.1:8765`) that the website calls for what a browser can't run. It answers only the site's own addresses (`config.json`), takes only PNG and JPEG photos up to 20 MB, and holds one heavy model at a time, so it fits a 16 GB laptop. Start it with `start-helper.cmd` (it uses the repository's `cse499` environment, which has SAM 3, PyTorch and Flask). The plan it follows: [System_Architecture_Plan.md](../../System_Architecture_Plan.md); what it must do and how it is checked: [Aryan's brief, section 4](../../Aryan_Task/T3_App_Brief.md).

| Request | What it does | Code it copies, word for word |
|---|---|---|
| `GET /status` | Which model files it finds (paths in `config.json`), what it can do, what is loaded, free memory | n/a |
| `POST /map` (`before`, `after`) | C4's find-then-grade for sharper photos: SAM 3 outlines every building on the before-photo; three step-9 graders grade each, their calibrated probabilities averaged. Returns the 4-class mask (PNG, base64), the counts and the timings | [ftg.py](ftg.py): SAM 3 on the CPU from `l3-step8-c4-cpu-timing.ipynb`; the graders and crops from `r16c-step9-grader-sees-more.ipynb`; the averaging from `r16c-step9-compare.ipynb` |
| `POST /ask` (`before`, `after`, `question`, optional `options`, one per line) | Our 3B (c), 4-bit, through llama.cpp's `llama-server`, with the benchmark's prompt when options are given; a free answer otherwise, labelled untested | The prompt and the photo sizing from `l3-step6-laptop-cpu.ipynb` |
| Reports | Next: the six reports as a background job (the report flow in its own environment, the 4-bit 7B), about 45–50 min per pair | [build/](build/README.md) shows the flow passing on this PC |

## Checks (3 Dec, Abrar's PC: i9-13900H, 15.6 GB, no NVIDIA GPU)

| Check | Rule | Result |
|---|---|---|
| The grading, against the scored notebooks (`check_grading.py`) | Fed the GPU's SAM 3 outlines of the laptop test's 8 pairs, every outline gets the grade in [the reference](../../Champion_Task/R16c-results/step9/helper_check/README.md) | **249 of 249**, in 63 s for the 8 pairs |
| `GET /status` from the site's address, and from another | the site gets its answer; anything else is refused | 200 with CORS for `127.0.0.1:3005`; **403** for another origin |
| `POST /ask`, Turkey earthquake pair 357, "How many buildings are destroyed?" with options 0, 1, 2, 5, 10 | an answer from the 3B | "A" (0), 104.9 s for the answer, 178 s with the server's start; the step-9 graders also find no destroyed building there |
| `POST /map`, the same pair | the laptop test's outline count, and the reference grades | **26 outlines: 25 intact, 0 damaged, 0 destroyed, 1 not a building**, as the reference; 254 s (SAM 3 203.5 s, graders 10.2 s, loading 39.3 s) |

The model files stay outside git: the graders and the 3B's files are in the team's Kaggle dataset `t3-helper-models` (version 2), the 7B's files are made by the scripts in [build/](build/README.md), and SAM 3 comes from its gated Hugging Face page.
