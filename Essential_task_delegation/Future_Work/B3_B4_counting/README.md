# B3 & B4: Exact Counting Without Options (SFT + GRPO v2, GPU packages ready to run)

Future-work items B3 and B4 of [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md). **Status (14 Dec):** B4 failed (10 to 11 Dec). B3 trained to step 239 of 239 and, scored with no options, **fails its rule**: mean error passes (3.52 against 4.12), snapped accuracy doesn't (38.21% against the blind rule's 40.91%, `p = 0.135`). See "Result" below.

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

## B3 progress and evaluation (14 Dec)

- **Training done:** step 239 of 239 (six sessions; last losses about 0.56). The last push was refused because Hugging Face's private storage is full, so `b3-exact-count/final` is **not** on Hugging Face yet. checkpoint-239 came back in the session's output (`b3_train_acc2/session6_out/`; every tensor present, size matches its header). Its adapter is the trained model: training ended at that step.
- **Evaluation input:** the adapter went up as the private Kaggle dataset `abrarmohammedtanzim/b3-exact-count-final`. `b3_eval/b3-eval-no-options.ipynb` reads it from there and checks its SHA-256 against the PC's copy (`51fb3905…`). Nothing else in the evaluation changed.
- **Smoke test (16 questions, 21:19):** every answer a number, none overflowed, the hash matched. Its numbers are too few to read.
- **Expectation, before the full run (14 Dec, 21:20):** today's 3B (c) gets 21.9% exact, 35.6% snapped and 4.12 mean error on these 2,002 questions. Training on exact counts without options should help on all three: exact about 25 to 35%, mean error about 3 to 4 buildings (test 2 likely passes). Snapped about 38 to 45%. Beating the blind rule's 40.9% with p < 0.05 needs a clear margin on 2,002 questions, so test 1 is about even odds.

### Result (14 Dec, 22:26): B3 fails its rule; the mean-error test passes

- **What ran:** B3's adapter (checkpoint-239, hash checked) answered all 2,002 fair counting questions with no options, on one T4 in 60 minutes (acc1). Outputs: [`b3_eval/full_out/`](b3_eval/full_out/) (`B3-eval-no-options/summary.json`, `per_question.csv`, `answers.jsonl`, the log and the executed notebook).

| Measure | Today's 3B (c) | B3 | Blind rule (no photo) | Expectation before the run |
|---|---:|---:|---:|---|
| Exact | 21.90% | **23.63%** | n/a | 25 to 35% (B3 came in below) |
| Within 1 | 40.20% | 41.86% | n/a | not set |
| Snapped to the nearest option | 35.60% | **38.21%** | 40.91% | 38 to 45% (low edge) |
| Mean absolute error | 4.12 | **3.52** | n/a | 3 to 4 (inside) |
| Median absolute error | 2.0 | 2.0 | n/a | not set |

- **Test 1 fails:** snapped 38.21% is below the blind rule's 40.91%. Exact McNemar on the same questions: B3 alone right on 602, the rule alone right on 656, `p = 0.135`. B3 is level with a rule that never looks at the photo, not above it.
- **Test 2 passes:** mean error 3.52 against 4.12, and also below the hybrid map's raw count (C4, 3.78).
- **Verdict:** the rule needs both tests, so **B3 fails**. Today's 3B (c) stays the question-answering model.
- **Against today's 3B (a second look, not part of the rule):** on the 2,000 questions both answered, B3 is better on all three measures and none of the gains is noise. Exact: 99 questions only B3 got right, 64 only c, `p = 0.008`. Snapped: 147 against 94, `p = 0.0008`. Distance to the truth: B3 closer on 386, c closer on 273, Wilcoxon `p = 2e-7`. Script: [`b3_eval/compare_with_today_3b.py`](b3_eval/compare_with_today_3b.py); output: [`full_out/comparison_with_today_3b.txt`](b3_eval/full_out/comparison_with_today_3b.txt). **Caveat:** each model is one training run, and seed noise for the 3B is large. Today's recipe retrained with seed 7 moved building counting with options by +4.33 points (2 Dec, [Model_Comparison_Report §4.12](../../Model_Comparison_Report.md)); seed 7 was never scored without options. So part of B3's gain over seed 42 may be seed noise.
- **Where the gain is:** mostly on photos with 11 to 20 buildings (snapped 7.5% → 17.4%, mean error 9.6 → 7.3). On 1 to 5 buildings (1,221 questions) B3 barely moves (snapped 52.3% → 52.9%) and stays below the blind rule there (56.3%).
- **Why it can't beat the rule:** B3 still answers "1" to 1,365 of 2,002 questions (today's 3B: 1,323), and only 411 of those are right. It undercounts 1,172 times and overcounts 355 times (mean signed error −1.97). Exact-count training sharpened large counts but kept the habit of saying "1" when unsure, which the rule beats by simply picking from the options.
- **Why this rule and not another:** the blind rule is the honest floor: a model that can't beat a rule that never sees the photo isn't counting from the photo. Mean error alone would reward cautious small guesses. The comparison with today's 3B shows real progress but wasn't the bar we set, so it can't turn the verdict.
- **Not measured:** B3's six-task benchmark score (the plan's risk: training on counts could lower the other tasks). Needed only if B3 were adopted.
- **What could still be used:** B3's numbers are closer than today's 3B on crowded photos; the site's counts come from the building table anyway. A next try (not planned) would need the "1" habit fixed: count-balanced training (fewer 1-building targets) or counting from the map's building table, as in C4.
- **B4:** the plan reruns B4 on B3's model only if B3 passes, so a B4 rerun stays on today's 3B or is dropped. B4 also pushes to Hugging Face, whose private storage is full.
- **Seed-7 reference run (Abrar's go, 15 Dec):** [`cs7_eval/cs7-eval-no-options.ipynb`](cs7_eval/cs7-eval-no-options.ipynb), a copy of B3's evaluation with one change: the model is today's recipe retrained with seed 7 (`c-s7/final`, from Hugging Face; downloads only). It answers the same 2,002 questions the same way, to show how far the training seed alone moves these numbers. Its last cell lists the Hugging Face account's repo sizes (read only) for the storage clean-up.
  - **Expectation, before the run (15 Dec, 00:50; pushed 00:52 on acc1):** on the six tasks seed 7 scored 3.07 points above seed 42, +4.33 on counting with options. Without options I expect seed 7 at about 21 to 26% exact, 35 to 40% snapped and a mean error of 3.7 to 4.3. If it lands near B3 (23.6%, 38.2%, 3.52), B3's gain over seed 42 is seed noise; if it stays near seed 42 (21.9%, 35.6%, 4.12), the gain is B3's training.
- **B3's adapter:** it lives on the PC (`b3_train_acc2/b3_final_dataset/`) and as the private Kaggle dataset `abrarmohammedtanzim/b3-exact-count-final`. It is not on Hugging Face (storage full).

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
