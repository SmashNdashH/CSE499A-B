# A7, A8, A9, A11, A12: Local Helper Suite (Reports, Tiling, Portable Pack, Wi-Fi Pairing, Hosting Prep)

Future-work items A7, A8, A9, A11, and A12 of [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md) and locked design picks SDN-5 (pieces 1 to 5 and 5.4) of [DESIGN_DECISIONS.md](../../T3_Website_v2/DESIGN_DECISIONS.md). Built and tested on Abrar's PC (CPU only, no downloads, no uploads, no deployments).

## What

Extends the local helper server (`Essential_task_delegation/T3_Website_v2/helper/`) with all five planned helper pieces while preserving single-model laptop memory safety:

1. **A7 (Background report job + focused test suite):** `POST /report` and `GET /report/<job_id>` plus updated `GET /status` (`can.report`, `can.report_summary`, `active_report_job`), backed by `helper/report_job.py` and tested by 37 CPU-only unit tests in `helper/tests/test_helper.py`.
2. **A8 (Large-photo tiling and seam stitching):** `helper/tiling.py` imported by `helper/ftg.py` so images larger than 1024 px are tiled at 1024 px with 64 px overlap, center-tile preference, and seam-crossing connected-component stitching instead of center-cropping.
3. **A9 (Portable helper pack + model manifest and downloader):** `helper/models.manifest.json` (with verified SHA-256 digests and exact byte sizes from Abrar's local model files), `helper/get-models.ps1`, and `helper/pack-portable.ps1` with two-environment (`cse499` + `flow-venv`) documentation and gated/licence notices.
4. **A11 (Off-by-default Wi-Fi pairing mode for phones):** `python helper.py --lan` option (strictly off by default, cleared automatically when the helper exits) that serves the built static site (`dist/`) and read-only phone endpoints (`/phone/reports`, `/phone/reports/<job_id>`, `/status`, `/report/<job_id>`) on the laptop LAN IP behind a 6-digit pairing code (`POST /pair`) and session token, preserving strict origin validation and blocking mutating model POSTs from phones.
5. **A12 (Hosting prep beyond Vercel, no deploy):** `helper/hosting/Dockerfile`, `helper/hosting/start_space.sh`, and `helper/hosting/README_HF_SPACE.md` following [CHAMPION_AUDIT_FIX_PLAN.md](../../Champion_Task/Champion_Audit_8Dec/CHAMPION_AUDIT_FIX_PLAN.md) section 4b.

## Why

- **Goal O3 (one offline system):** Before this change, the local helper exposed only `/status`, `/map`, and `/ask`; it had no background report flow, no automated tests, no tiling for scenes larger than 1024 px, no portable model downloader with SHA-256 checks, no safe phone-sharing mode, and no container/Space hosting files.
- **Goal O4 (small hardware):** A 16 GB laptop holds one heavy model at a time, so background report generation must unload SAM 3 / graders / 3B before loading the 4-bit 7B, enforce a single-job lock (`409` while busy), persist resumable state to disk so closing a browser tab never loses a 45 to 50 minute report run, and fall back gracefully to a deterministic code-written summary when 7B files are not installed.

## What it improves

- **Reliable long-running reports (A7):** Reports run asynchronously with `"report N of 6"` progress stored atomically in `helper/tmp/jobs/<job_id>/state.json`, every report is verified by `Offline_RAG_KR2/disasteller_offline/number_check.py` (rule version 2: wrong, unsourced, and misused counts), and missing 7B files never crash the flow.
- **Full-scene coverage without split buildings (A8):** 2048 x 2048 (and up to 4096 x 4096) scenes are mapped completely instead of cropping the middle 1024 x 1024 square, while seam-crossing union-find stitching merges buildings cut by tile boundaries without merging distinct neighboring buildings inside a tile.
- **Repeatable offline setup (A9):** Every non-gated file has an exact verified SHA-256 digest in `models.manifest.json`, and `-VerifyOnly` confirms an offline USB copy with zero network access.
- **Safe command-post phone sharing (A11):** Phones stay read-only and cannot access APIs without the laptop's live 6-digit code; closing the helper clears all codes and tokens in RAM.
- **Online demo readiness (A12):** Ready-to-deploy CPU-first Hugging Face Space Docker config plus booth Cloudflare Tunnel commands, keeping browser-only Vercel mode as default.

## How

- **`helper/tiling.py` & `helper/ftg.py`:** `_axis_spans()` computes the minimum tile count guaranteeing at least 64 px overlap and partitions every pixel into the core region of its nearest tile center. `stitch_instance_tiles()` offsets per-tile IDs, collects 8-connected foreground touches across tile core seams into a disjoint-set union-find structure, and relabels densely. Images `<= 1024 px` run a single tile identically to the scored E3 / R16c step 9 pipeline.
- **`helper/report_job.py`:** `write_scene_folder()` creates the exact `disasteller_offline` layout (`c4_scenes/buildings_c4_scenes.sqlite`, `hotspots_c4_scenes.json`, `scenes.json`, and `Disaster_image/Local_image/1_before_...` + `2_after_...`). `ReportJobManager` acquires `helper.BUSY` before launching a daemon thread, unloads earlier models via `cleanup_7b_fn`, runs either the copied `fixed_flow_c4.py` via `flow-venv` + 7B `llama-server` or `build_code_written_reports()` (labelled `"Mode: offline, code-written summary (7B report writer not installed)"`), checks all 6 reports with `number_check.py`, frees models and releases the single-job lock before marking `status="done"`, and persists every state transition atomically to disk.
- **`helper/helper.py` & `helper/config.json`:** Adds `POST /report`, `GET /report/<job_id>`, `POST /pair`, `GET /phone/reports`, `GET /phone/reports/<job_id>`, static serving under `--lan`, `HELPER_EXTRA_ORIGINS` / `HELPER_CONFIG` / `HELPER_PORT` / `HELPER_HOST` environment hooks, and clean `parse_args()`.
- **`helper/tests/test_helper.py`:** 37 tests across 7 classes using Flask's test client, synthetic 64 x 64 / 1200 x 1200 / 2048 x 2048 images, and stub runners (never loading real heavy weights).

## Expectation before the run

1. All 25 to 40 helper unit tests pass on CPU in under 15 seconds with zero warnings and zero heavy model loads.
2. Synthetic 2048 x 2048 4-tile mosaics with buildings straddling vertical seams, horizontal seams, and 4-way corners produce exact building counts (0 split-building duplications) and 100% exact class preservation after grading.
3. Code-written fallback reports pass `number_check.py` (0 wrong, 0 unsourced, 0 misused across all 6 reports), while a planted wrong count (`999`) and misused count (`3 medical personnel`) are caught.
4. Wi-Fi pairing is strictly off by default (`403`), rejects wrong codes (`403`) and missing/bad tokens (`401`), preserves disallowed-origin refusal (`403`), blocks phone POSTs to `/map`, `/ask`, and `/report` (`403`), and invalidates all tokens when turned off.
5. `get-models.ps1 -VerifyOnly` verifies all 9 local non-gated files in `D:\CSE499_laptop_test\` offline against `models.manifest.json`.

## Actual result against the expectation

| Check | Expected | Actual | Met? |
|---|---|---|---|
| Focused helper test suite (`test_helper.py`) | 25 to 40 tests, 100% pass on CPU, no heavy models | **37 of 37 tests passed in 4.474 s**, zero warnings, zero tracebacks (`test_results.txt`) | **Met** |
| 2048 x 2048 mosaic tiling & seam stitching (A8) | Zero split-building duplication; exact class preservation | 10 of 10 buildings (4 quadrant + 4 edge-seam + 2 4-way corner) stitched to exact count 10, exact class per pixel, intra-tile touching neighbors kept distinct | **Met** |
| Background report job, lock, number check, fallback, disk resume (A7) | 409 lock, `"report N of 6"`, 0 wrong numbers on fallback, planted errors caught, state restored after cache clear | All 7 report tests passed; note: initial test run caught a real lock-release race where `status="done"` published before `BUSY.release()`; fixed in `report_job.py` so cleanup and lock release finish before `status="done"` | **Met** |
| Off-by-default Wi-Fi pairing & read-only phone gate (A11) | Off by default, 6-digit code, 403/401 guards, origin check preserved, read-only enforced | All 6 pairing tests passed | **Met** |
| Offline SHA-256 verification (`get-models.ps1 -VerifyOnly`, A9) | All 9 non-gated local files match manifest hashes | **9 of 9 non-gated files verified** against SHA-256 and byte size in `D:\CSE499_laptop_test\`; SAM 3 properly skipped as gated | **Met** |

## Files changed or added

### Under `Essential_task_delegation/T3_Website_v2/helper/`
- `tiling.py` (new): 1024 px tiling with 64 px overlap, center-tile core partition, seam-crossing union-find instance stitching, and class-mask seam stitching.
- `ftg.py` (updated): imports `tiling`, routes `> 1024 px` images through `segment_tiled()` while preserving exact `<= 1024 px` behavior, adds `gc.collect()` in `unload_sam3()`.
- `report_job.py` (new): `ReportJobManager`, `disasteller_offline` scene folder builder, real 7B flow subprocess runner, labelled code-written summary fallback, and `number_check.py` integration.
- `helper.py` (updated): adds `POST /report`, `GET /report/<job_id>`, updated `GET /status`, A8 tile metadata on `POST /map`, A11 `--lan` pairing mode (`/pair`, `/phone/reports`, `/phone/reports/<job_id>`, static site serving), and A12 environment hooks.
- `config.json` (updated): adds `5173` local Vite origins, `max_image_px: 4096`, and `report_flow` paths.
- `models.manifest.json` (new): exact byte sizes and SHA-256 digests for all helper models + `llama.cpp` b12237, with SAM 3 gated notice and Qwen 3B licence check notice.
- `get-models.ps1` (new): PowerShell downloader and offline SHA-256 verifier (`-VerifyOnly`, `-WriteConfig`, `-IncludeSam3`).
- `pack-portable.ps1` (new): creates a small code-only portable helper zip without weights.
- `hosting/Dockerfile`, `hosting/start_space.sh`, `hosting/README_HF_SPACE.md` (new): A12 hosting prep for Hugging Face Spaces, Cloudflare Tunnel, and Cloud Run.
- `tests/test_helper.py` (new): 37 CPU-only unit tests covering A7, A8, A9 manifest, and A11.
- `README.md` (updated): full endpoint table, two-venv setup, portable pack notes, and real-phone verification steps.

### Under `Essential_task_delegation/Future_Work/A7_A12_helper/`
- `README.md` (this file).
- `test_results.txt`: full verbose output of the 37-test run.

## Full test output summary

- `TestStatusAndOrigins` (6 tests): status fields, CORS allow/refuse (`403`), OPTIONS preflight, `HELPER_EXTRA_ORIGINS`, pairing-code non-leakage.
- `TestPhotoValidation` (5 tests): PNG/JPEG decode, non-image rejection (`400`), max dimension cap, mismatched pair sizes (`400`), missing file (`400`) and oversized upload (`413`).
- `TestMapEndpoint` (3 tests): fake `/map` path + base64 PNG decode, tiled metadata for 1200 x 1200, busy lock (`409`).
- `TestAskEndpoint` (4 tests): multiple-choice prompt formatting, untested free-answer note, missing/empty question (`400`), busy lock (`409`).
- `TestLargePhotoTiling` (6 tests): 1024 single-tile identity, 2048 overlap + core partition, 2048 mosaic seam-crossing zero duplication, intra-tile distinct building preservation, end-to-end `ftg.segment` + `ftg.grade` exact class preservation, `stitch_class_masks`.
- `TestReportJobEndpoint` (7 tests): code-written fallback + SQLite scene verification + 0-error number check, 7B runner progress `"report 1..6 of 6"` + planted wrong/misused number catching, single-job `409` lock + live `active_report_job` tracking, disk-backed resume after memory clear, malformed JSON (`400`) / missing job (`404`), heavy-model cleanup calls, manifest SHA-256 & licence checks.
- `TestLanWifiPairing` (6 tests): off by default (`403`), valid 6-digit code -> token + read-only phone access + static site serving, wrong code (`403`), missing/bad token (`401`), origin check preserved + mutating phone POSTs blocked (`403`), shutdown invalidates all tokens.

## Exact site wiring needed later in `T3_Website_v2/src/`

(Not edited here to preserve file ownership; ready to wire into `TryItRunner.tsx` and a new `src/core/useHelper.ts` hook.)

1. **`src/core/useHelper.ts` (new hook):**
   - Poll `GET http://127.0.0.1:8765/status` (configurable base URL for `--lan` or hosted Space) on mount and every 5 s while `busy` or `active_report_job` is non-null.
   - Expose `{ online, status, activeJob }` where `status.can` drives UI visibility (`map`, `ask`, `report`, `report_summary`).
2. **`src/components/TryItRunner.tsx` switches (shown only when `online === true`):**
   - **Full map switch** (visible when `status.can.map`): calls `POST /map` with `FormData(before, after)`, decodes `mask_png`, shows `tiled` / `tiles` note if `data.tiled === true`.
   - **Ask a question box** (visible when `status.can.ask`): calls `POST /ask` with `FormData(before, after, question, options)` and renders `data.answer` + `data.note`.
   - **Write the six reports button** (visible when `status.can.report || status.can.report_summary`): calls `POST /report` with `FormData(before, after, buildings: JSON.stringify(buildings), hotspots: JSON.stringify(hotspots), event, disaster)`, stores returned `job_id` in `localStorage`, and polls `GET /report/<job_id>` every 3 s displaying `progress.label` (`"report 3 of 6"`) and a `<progress value={completed} max={6}>` bar. On page reopen, resume polling from `localStorage` or `status.active_report_job.job_id`. Display a clear banner whenever `is_code_written_fallback === true` and surface `number_check_passed` / `number_checks`.
   - **Busy lock UX:** disable helper action buttons whenever `status.busy === true` and handle `409` cleanly with `"The helper is busy with another job."`

## Manual steps for Abrar (not executed automatically)

1. **Model hosting & downloads (A9):**
   - Check Hugging Face `usedStorage` and verify the Qwen2.5-VL-3B Research Licence terms before uploading `3b-c-Q4_K_M.gguf` and `mmproj-3b-c-f16.gguf` to a public repo.
   - Upload `7b-l0s2-Q4_K_M.gguf` and `mmproj-7b-l0s2-f16.gguf` (plus approved files) to `AbrarAlam/aftermap-helper-gguf`, update `source_kind` in `models.manifest.json`, and test `pack-portable.ps1` + `get-models.ps1` on a second Windows account.
   - Keep `facebook/sam3` gated; never mirror SAM 3 weights.
2. **Real-phone Wi-Fi pairing test (A11):**
   - Run `npm run build` inside `T3_Website_v2/`, start `python helper.py --lan`, and walk through the 8 verification steps in `T3_Website_v2/helper/README.md` on a real phone over the laptop's Wi-Fi hotspot.
3. **Optional online demo deploy (A12):**
   - Follow `T3_Website_v2/helper/hosting/README_HF_SPACE.md` for either a temporary booth Cloudflare Tunnel (`HELPER_EXTRA_ORIGINS=https://aftermap.vercel.app`) or a CPU-first Docker Hugging Face Space with `HF_TOKEN` configured as a Space secret.
