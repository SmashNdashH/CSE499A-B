# B3 & B4: Exact Counting Without Options (SFT + GRPO v2, GPU packages ready to run)

Future-work items B3 and B4 of [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md). CPU exact-count target generation and local mask cross-verification completed on Abrar's PC; all three Kaggle notebooks are copied from untouched originals, AST-verified, and ready to launch on Abrar's go (nothing pushed or launched yet).

## What

1. **B3 (Supervised fine-tuning for exact counts without options):**
   - `build_exact_count_targets.py`: CPU script building exact integer-answer counting targets (no options) from non-held-out optical training scenes (`D:\CSE499AB_project\train_release.json`, with `--kaggle-masks-root` mode for computing 8-connected components directly on Kaggle's `DisasterM3_Instruct/masks/`).
   - `b3_train/b3-train-3b-exact-counts.ipynb`: copy of `Champion_Task/l2-step2-train-3b.ipynb` (`MODE = "c"`) adding the 7,103 exact number-answer count questions (counts 1 to 20, no options, 0 held-out leaks) into option (c)'s training mix, with `SMOKE_TEST = True`, step 2b's fp32 vision-layer overflow fix, rank-0 DDP stop broadcast (audit C5), and HF checkpoint + final adapter pushes (`b3-exact-count/final`) BEFORE scoring.
   - `b3_eval/b3-eval-no-options.ipynb`: copy of `Champion_Task/l2-step4d-counts-without-options.ipynb` evaluating `b3-exact-count/final` on all 2,002 fair building-counting questions with no options and computing exact McNemar + mean absolute error against the pre-registered pass rule.
2. **B4 (Reinforcement learning with GRPO, second design):**
   - `b4_grpo/b4-grpo-counting-v2.ipynb`: copy of `Champion_Task/l2-step5b-grpo-counting.ipynb` with configurable `BASE_ADAPTER_SUBDIR` (`"c/final"` by default, or `"b3-exact-count/final"` to stack on B3 if B3 passes) and the three fixes from `Research_Directions_Beyond_Finetuning.md` section 8.8:
     1. **Strict exact / within-1 reward:** `1.0` exact, `0.5` within 1, `0.0` otherwise (eliminates the smooth partial-credit plateau that caused step 5b to collapse onto `2` and `9`).
     2. **Few-buildings-first ordering:** training questions sorted ascending by true count (`1..20`, deterministic tie-break).
     3. **Rolling flat-group early stop:** stops cleanly (and still pushes `b4-grpo-v2/final` BEFORE scoring) if `>= 75%` of the last 64 groups have zero reward variance after 80 seen questions.

## Why

- **Goal O2 (counting and questions):** Without answer options, today's 3B (c) gets 21.9% exact (22.58% in 4-bit), 35.6% snapped to nearest option (below the blind no-image rule's 40.9%, `p = 0.002`), and 4.12 mean absolute error (`Champion_Task/L2-step4-results/full/no-options/README.md`).
- **Why B4 needs a second design:** Step 5b's smooth linear reward collapsed into answering only `2` (1,594 times) or `9` (406 times), dropping exact accuracy from 22.58% to 13.74%, with 501 of 935 groups having zero advantage signal.

## CPU target build & local mask verification (`build_exact_count_targets.py`)

Run on Abrar's PC (CPU only, 0 downloads):
- **Source verified:** `D:\CSE499AB_project\train_release.json` (92,968 total entries; 14,531 Building Damage Counting; 10,667 optical; 507 held-out excluded by the exact MD5 modulo-20 rule of L2 step 2).
- **Exact-count training targets built (`exact_count_targets_train.jsonl`):**
  - **10,160** total non-held-out optical targets across **6,134** unique training scenes (**0** held-out leaks).
  - **7,103** targets in the fair `1..20` range (4,312 with 1 to 5 buildings; 2,791 with 6 to 20 buildings), matching `l2-step5b-grpo-counting.ipynb`'s verified `7,103` count identically!
  - **3,057** targets with `> 20` buildings (max 388, median 8).
- **Missing local data note:** DisasterM3's raw training mask PNGs (`masks/train_building_*_mask/`) live only on Kaggle (`/kaggle/input/datasets/abrarmohammedtanzim/disasterm3-mirror/DisasterM3_Instruct/masks/`); `train_release.json` already provides exact integer counts for all 7,103 non-zero fair optical questions locally, and `--kaggle-masks-root` computes 8-connected components directly on Kaggle if zero-count rows are added later.
- **Sample verification on local xBD polygon labels (`sample_mask_verification.csv`):**
  On 10 overlapping `hurricane_florence` training scenes rasterized at 1024 x 1024 with 8-connected components (`>= 20 px`), our counter matched `train_release.json` **exactly** on intact and destroyed counts across all 10 scenes (e.g., scene `00000001`: 86 intact and 2 damaged from 88 raw polygons because 2 touching polygons merge, confirming DisasterM3's ground truth is 8-connected mask components).

## Pre-registered pass rules (fixed 9 Dec 2026 before any GPU run)

| Item | Benchmark | Pass rule |
|---|---|---|
| **B3 (3B exact-count SFT)** | 2,002 fair building-counting questions, no options | Snapped accuracy **> 40.9%** (exact McNemar `p < 0.05` vs blind rule) **AND** mean absolute error **< 4.12** buildings (also compared vs C4 raw count `3.78`) |
| **B4 (GRPO v2 RL)** | 2,002 fair building-counting questions, no options | Exact count accuracy **> 22.6%** **AND** snapped accuracy **> 40.9%** (exact McNemar `p < 0.05` vs blind rule) |

## Account assignment & GPU budget (live 9 Dec quotas)

| Kernel folder | Account slot | Kaggle username | Live remaining GPU h | Estimated compute |
|---|---|---|---:|---|
| `b3_train/` | `acc1` | `abrarmohammedtanzim` | **43.09 h** | ~10 to 20 GPU h (2 x T4, resumable across 10.5 h sessions via HF) |
| `b3_eval/` | `acc1` | `abrarmohammedtanzim` | **43.09 h** | ~1 GPU h (2,002 questions on 1 x T4) |
| `b4_grpo/` | `acc3` | `redwannewaz` | **28.86 h** | ~9 to 10 GPU h (187+ updates or earlier on flat-group stop) |

## Numbered run steps (after Abrar's go)

1. **B3 smoke test (`b3_train/`, `SMOKE_TEST = True`, ~2 min on `acc1`):**
   Push `b3_train/` on `acc1` (`abrarmohammedtanzim`). Verify exact-count examples load (`0` held-out leaks), fp32 vision fix is active, peak GPU memory `< 14 GB`, and losses are finite.
2. **B3 full training (`b3_train/`, `SMOKE_TEST = False`, `acc1`):**
   Flip `SMOKE_TEST = False` and run across resumable 10.5 h sessions until `b3-exact-count/final` is pushed to `AbrarAlam/disasterm3-qwen25vl3b-l2`.
3. **B3 evaluation (`b3_eval/`, `acc1`):**
   Run with `SMOKE_TEST = True` (16 questions, ~1 min), then `SMOKE_TEST = False` (all 2,002 fair questions, ~1 h). Check `B3-eval-no-options/summary.json` -> `b3_pass_rule.passes`.
4. **B4 smoke test (`b4_grpo/`, `SMOKE_TEST = True`, ~5 min on `acc3`):**
   Keep `BASE_ADAPTER_SUBDIR = "c/final"` (or set `"b3-exact-count/final"` if B3 passed!). Push `b4_grpo/` on `acc3` (`redwannewaz`). Verify the unreadable photo `tuscaloosa_tornado_00000278_pre_disaster.png` is skipped safely and checkpoint pushes to HF.
5. **B4 full run (`b4_grpo/`, `SMOKE_TEST = False`, `acc3`):**
   Flip `SMOKE_TEST = False` and run (~9 h). Check `B4-GRPO-v2/summary.json` for `passes`, `stopped_flat_early`, and exact/snapped metrics.

## Files in this folder

- `build_exact_count_targets.py`: CPU target generator & local mask cross-verifier.
- `exact_count_targets_train.jsonl`: 10,160 exact-count training targets (0 held-out leaks).
- `exact_count_targets_summary.csv` & `sample_mask_verification.csv`: CPU summary and 10-scene xBD component check.
- `build_b3_b4_notebooks.py`: reproducible builder for all 3 Kaggle kernel folders.
- `b3_train/b3-train-3b-exact-counts.ipynb` + `kernel-metadata.json`
- `b3_eval/b3-eval-no-options.ipynb` + `kernel-metadata.json`
- `b4_grpo/b4-grpo-counting-v2.ipynb` + `kernel-metadata.json`
