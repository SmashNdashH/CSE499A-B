# The local helper (updated 9 Dec 2026)

A small server on this computer only (`127.0.0.1:8765` by default) that the website calls for what a browser cannot run. It answers only the site's own addresses (`config.json`), takes only PNG and JPEG photos up to 20 MB, and holds one heavy model at a time so it fits a 16 GB laptop. Start it with `start-helper.cmd` (it uses the repository's `cse499` environment, which has SAM 3, PyTorch, and Flask).

Plan and specifications: [System_Architecture_Plan.md](../../System_Architecture_Plan.md), [DESIGN_DECISIONS.md](../DESIGN_DECISIONS.md) (SDN-5), and [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md) (A7, A8, A9, A11, A12).

## Endpoints

| Request | What it does | Implementation |
|---|---|---|
| `GET /status` | Which model files are found (`config.json`), capabilities (`can.map`, `can.ask`, `can.report`, `can.report_summary`), `active_report_job`, loaded model, busy state, LAN pairing status, tiling config, free RAM | [helper.py](helper.py) |
| `POST /map` (`before`, `after`) | Full find-then-grade (C4 on sharper photos): SAM 3 outlines every building on the before-photo; three step-9 ResNet-50 graders grade each, calibrated probabilities averaged. Images larger than 1024 px are tiled at 1024 px with 64 px overlap, center-tile preference, and seam-crossing stitching (A8) | [ftg.py](ftg.py), [tiling.py](tiling.py) |
| `POST /ask` (`before`, `after`, `question`, optional `options`) | Our 3B (c), 4-bit, through llama.cpp's `llama-server`, with the benchmark prompt when options are given; free answers labelled untested | [helper.py](helper.py) |
| `POST /report` + `GET /report/<job_id>` | One background report job at a time (409 while busy); writes a scene folder in `disasteller_offline` format under `tmp/jobs/<job_id>/`; frees heavy models between stages; tracks `"report N of 6"` with disk-persisted resumable state; runs `number_check.py` on every report; falls back cleanly to a clearly labelled code-written summary when 7B GGUF or `flow-venv` is missing (A7) | [report_job.py](report_job.py) |
| `POST /pair`, `GET /phone/reports`, `GET /phone/reports/<job_id>` | Off by default (`403`). Enabled only with `python helper.py --lan` (A11): serves the built static site + read-only phone endpoints on the laptop Wi-Fi IP with a fresh 6-digit pairing code and session token; automatically off when the helper closes | [helper.py](helper.py) |

## Two-environment setup (A9)

The helper uses two small Python environments so SAM 3 / PyTorch and CrewAI 1.15.2 never conflict:

1. **Helper environment (`cse499`):** runs `helper.py`, SAM 3 on CPU, the three step-9 ResNet-50 graders, and launches `llama-server`.
   - Core packages: `flask`, `torch`, `torchvision`, `opencv-python`, `numpy`, `scipy`, `pillow`, `psutil`, `sam3`.
2. **Report flow environment (`flow-venv`):** runs `Offline_RAG_KR2/disasteller_offline/run_with_netlog.py` against the 4-bit 7B in `llama-server` (`config.json -> report_flow.flow_python`).
   - Core packages: CrewAI 1.15.2, PyTorch CPU, sentence-transformers / numpy guideline index (`Offline_RAG_KR2/disasteller_offline/t2b_scenes/pip_constraints.txt`).
   - If `flow-venv` or the 7B GGUF files are not installed, `POST /report` still works and returns a clearly labelled deterministic code-written summary.

## Portable folder & model verification (A9)

- [models.manifest.json](models.manifest.json): exact byte sizes and SHA-256 hashes for all local helper models and `llama.cpp` b12237.
  - **SAM 3 (`facebook/sam3`) stays gated** under Meta's SAM Licence. It is never mirrored; each user requests access on Hugging Face and uses their own read token.
  - **Qwen 3B (`3b-c-Q4_K_M.gguf`, `mmproj-3b-c-f16.gguf`)**: check the Qwen Research Licence before placing these files in a public Hugging Face repository.
- [get-models.ps1](get-models.ps1): downloads non-gated models once while online and checks every file's SHA-256 hash. Use `-VerifyOnly` to verify an offline USB copy with zero network calls.
- [pack-portable.ps1](pack-portable.ps1): builds a small code-only zip (`aftermap-helper-portable.zip`) with no model weights.

## Wi-Fi phone pairing mode & real-phone verification steps for Abrar (A11)

Wi-Fi pairing is **strictly off by default**. Phones get **read-only** access (viewing status and reports); all heavy models stay on the laptop.

1. Build the site once if `T3_Website_v2/dist/` is stale (`npm run build` inside `T3_Website_v2/`).
2. Connect the laptop and phone to the same local Wi-Fi network (or the laptop's mobile hotspot, internet off).
3. On the laptop, start the helper in LAN pairing mode:
   ```powershell
   & "D:\CSE499AB_project\cse499\Scripts\python.exe" helper.py --lan
   ```
   Read the printed LAN URL (for example `http://192.168.1.25:8765`) and the **6-digit pairing code** shown only in the laptop terminal.
4. On the phone browser, verify **unauthenticated block**: open `http://<laptop-ip>:8765/phone/reports` -> should return `401` ("Pairing required").
5. Verify **wrong-code refusal**: send an incorrect 6-digit code to `POST /pair` -> should return `403`.
6. Verify **valid pairing**: send the exact 6-digit code printed on the laptop to `POST /pair` -> returns `200` with a session token and cookie; `GET /phone/reports` and `GET /` (the built site) now load cleanly on the phone.
7. Verify **read-only lock**: attempting `POST /map`, `POST /ask`, or `POST /report` from the phone returns `403`.
8. Press `Ctrl+C` in the laptop terminal and verify the phone can no longer connect (pairing code and tokens existed in RAM only and are cleared on exit).

## Hosting beyond Vercel (A12)

See [hosting/README_HF_SPACE.md](hosting/README_HF_SPACE.md), [hosting/Dockerfile](hosting/Dockerfile), and [hosting/start_space.sh](hosting/start_space.sh) for CPU-first Hugging Face Space, Cloudflare Tunnel booth demo, and Cloud Run container setups. Nothing is deployed by default.

## Checks

### Hardware checks (3 Dec, Abrar's PC: i9-13900H, 15.6 GB, no NVIDIA GPU)

| Check | Rule | Result |
|---|---|---|
| The grading, against the scored notebooks (`check_grading.py`) | Fed the GPU's SAM 3 outlines of the laptop test's 8 pairs, every outline gets the grade in [the reference](../../Champion_Task/R16c-results/step9/helper_check/README.md) | **249 of 249**, in 63 s for the 8 pairs |
| `GET /status` from the site's address, and from another | the site gets its answer; anything else is refused | 200 with CORS for `127.0.0.1:3005`; **403** for another origin |
| `POST /ask`, Turkey earthquake pair 357, "How many buildings are destroyed?" with options 0, 1, 2, 5, 10 | an answer from the 3B | "A" (0), 104.9 s for the answer, 178 s with the server's start; the step-9 graders also find no destroyed building there |
| `POST /map`, the same pair | the laptop test's outline count, and the reference grades | **26 outlines: 25 intact, 0 damaged, 0 destroyed, 1 not a building**, as the reference; 254 s (SAM 3 203.5 s, graders 10.2 s, loading 39.3 s) |

### Automated CPU test suite (`tests/test_helper.py`, 9 Dec)

Run offline on CPU using fakes and synthetic fixtures only (never loads SAM 3, ResNet graders, 3B, or 7B):

```powershell
& "D:\CSE499AB_project\cse499\Scripts\python.exe" -m unittest discover -s tests -v
```
