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

- **Training done:** step 239 of 239 (six sessions; last losses about 0.56). The last push was refused because Hugging Face's private storage was full (cleared 15 Dec; see "B3's adapter, 15 Dec" below), so `b3-exact-count/final` is **not** on Hugging Face yet. checkpoint-239 came back in the session's output (`b3_train_acc2/session6_out/`; every tensor present, size matches its header). Its adapter is the trained model: training ended at that step.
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
- **Against today's 3B (a second look, not part of the rule):** on the 2,000 questions both answered, B3 is better on all three measures and none of the gains is noise. Exact: 99 questions only B3 got right, 64 only c, `p = 0.008`. Snapped: 147 against 94, `p = 0.0008`. Distance to the truth: B3 closer on 386, c closer on 273, Wilcoxon `p = 2e-7`. Script: [`b3_eval/compare_with_today_3b.py`](b3_eval/compare_with_today_3b.py); output: [`full_out/comparison_with_today_3b.txt`](b3_eval/full_out/comparison_with_today_3b.txt). **Seed noise checked (15 Dec, seed-7 run below):** without options the two seeds of today's recipe are level, so B3's gains in snapped accuracy and mean error are its training, not the seed; its exact-count gain is not beyond seed 7.
- **Where the gain is:** mostly on photos with 11 to 20 buildings (snapped 7.5% → 17.4%, mean error 9.6 → 7.3). On 1 to 5 buildings (1,221 questions) B3 barely moves (snapped 52.3% → 52.9%) and stays below the blind rule there (56.3%).
- **Why it can't beat the rule:** B3 still answers "1" to 1,365 of 2,002 questions (today's 3B: 1,323; its seed 7: 1,401, so the habit is the recipe's), and only 411 of those are right. It undercounts 1,172 times and overcounts 355 times (mean signed error −1.97). Exact-count training sharpened large counts but kept the habit of saying "1" when unsure, which the rule beats by simply picking from the options.
- **Why this rule and not another:** the blind rule is the honest floor: a model that can't beat a rule that never sees the photo isn't counting from the photo. Mean error alone would reward cautious small guesses. The comparison with today's 3B shows real progress but wasn't the bar we set, so it can't turn the verdict.
- **Not measured:** B3's six-task benchmark score (the plan's risk: training on counts could lower the other tasks). Needed only if B3 were adopted.
- **What could still be used:** B3's numbers are closer than today's 3B on crowded photos; the site's counts come from the building table anyway. A next try (not planned) would need the "1" habit fixed: count-balanced training (fewer 1-building targets) or counting from the map's building table, as in C4.
- **B4:** the plan reruns B4 on B3's model only if B3 passes, so a B4 rerun stays on today's 3B or is dropped. (Hugging Face's private storage, full on 14 Dec, was cleared on 15 Dec.)
- **Seed-7 reference run (Abrar's go, 15 Dec):** [`cs7_eval/cs7-eval-no-options.ipynb`](cs7_eval/cs7-eval-no-options.ipynb), a copy of B3's evaluation with one change: the model is today's recipe retrained with seed 7 (`c-s7/final`, from Hugging Face; downloads only). It answers the same 2,002 questions the same way, to show how far the training seed alone moves these numbers. Its last cell lists the Hugging Face account's repo sizes (read only) for the storage clean-up.
  - **Expectation, before the run (15 Dec, 00:50; pushed 00:52 on acc1):** on the six tasks seed 7 scored 3.07 points above seed 42, +4.33 on counting with options. Without options I expect seed 7 at about 21 to 26% exact, 35 to 40% snapped and a mean error of 3.7 to 4.3. If it lands near B3 (23.6%, 38.2%, 3.52), B3's gain over seed 42 is seed noise; if it stays near seed 42 (21.9%, 35.6%, 4.12), the gain is B3's training.
  - **Result (15 Dec, about 02:05; 59 min on one T4):** seed 7 stays near seed 42. Outputs: [`cs7_eval/full_out/`](cs7_eval/full_out/).

    | 2,002 fair questions, no options | Seed 42 (today's 3B) | Seed 7 | B3 |
    |---|---:|---:|---:|
    | Exact | 21.90% | 22.63% | 23.63% |
    | Within 1 | 40.20% | 40.41% | 41.86% |
    | Snapped | 35.60% | 35.46% | 38.21% |
    | Mean error | 4.12 | 4.07 | 3.52 |
    | Answers "1" | 1,323 | 1,401 | 1,365 |

    - **Seed 7 against seed 42** (the seed's own effect, paired): exact `p = 0.058`, snapped `p = 0.90`, error Wilcoxon `p = 0.50`. Level. ([comparison_seed7_vs_seed42.txt](cs7_eval/full_out/comparison_seed7_vs_seed42.txt))
    - **B3 against seed 7:** snapped 148 against 93, `p = 0.0005`; error B3 closer on 374, seed 7 on 262, `p = 2e-8`; exact 87 against 67, `p = 0.13`. ([comparison_b3_vs_seed7.txt](cs7_eval/full_out/comparison_b3_vs_seed7.txt))
    - **Reading:** B3's better snapped accuracy and mean error come from its training; they hold against both seeds. Its exact-count gain doesn't clear seed 7. B3 still fails its rule: neither seed nor B3 beats the blind rule (seed 7: 35.46% against 40.91%, `p = 0.002`).
    - **Against the expectation:** exact 21 to 26% (hit, 22.63), snapped 35 to 40% (hit, 35.46), error 3.7 to 4.3 (hit, 4.07); the "stays near seed 42" branch.
    - **Why it differs from the six-task result:** with options, seed 7 gained 4.33 points in counting by reading the options better; without options there is nothing to read, and the two seeds count the same.
    - **Hugging Face (the run's last cell, [hf_storage.csv](cs7_eval/full_out/CS7-eval-no-options/hf_storage.csv)):** after the clean-up only `disasterm3-qwen25vl3b-l2` is private (9.69 GB of 100 GB); every other repo of the account is public.
- **B3's adapter, 15 Dec:** on Hugging Face as `b3-exact-count/final` (uploaded from the Kaggle copy after the storage clean-up; SHA-256 matches the PC's, `b3_upload/out/b3_upload.json`). The PC's large copies (`checkpoint-239`'s weights and optimizer, `b3_final_dataset/adapter_model.safetensors`) are deleted; the Kaggle dataset `abrarmohammedtanzim/b3-exact-count-final` stays as a second copy. Re-checked 21 Dec (CPU notebook on acc1, prompted by a stale line in the plan): both files are there and the SHA-256 on Hugging Face matches; nothing was uploaded again.
- **B3's adapter, 14 Dec (before the clean-up):** it lived on the PC (`b3_train_acc2/b3_final_dataset/`) and as the private Kaggle dataset `abrarmohammedtanzim/b3-exact-count-final`. It is not on Hugging Face (storage full).

## B3b: count-balanced exact-count training (Abrar's "start these", 17 Dec; runs after the 19 Dec reset)

- **Why:** B3 still answered "1" to 1,365 of 2,002 questions; "1" was 1,662 of its 7,103 exact-count targets (23%; then 2: 993, 3: 684, 4: 517, 5: 456; 6 to 20: 101 to 313 each). The other next step named above, counting from the map's building table, is already measured: the hybrid map's raw counts have a mean error of 3.78 on these questions, and the site's counts come from that table.
- **What:** B3's training with the exact-count examples capped at **300 per count** (a seeded draw): 4,278 examples, "1" at 7%. Everything else is B3's. Built by [`build_b3b_notebook.py`](build_b3b_notebook.py) from `b3_train/` (untouched) into `b3b_train/`; Hugging Face folders `b3b-balanced-count/`. About 50 to 60 GPU h, like B3 (fewer exact-count examples, the same option (c) mix).
- **Alternatives, and why not:** weighting the loss per count (one more setting to tune and explain); oversampling large counts to keep 7,103 examples (repeats the same photos); dropping counts 1 to 5 (the test has 1,221 of its 2,002 questions there).
- **Rule (fixed 17 Dec, before any run):** B3's: snapped accuracy above the blind rule's 40.9% with exact McNemar `p < 0.05`, and mean error below 4.12, on the same 2,002 fair questions with no options. B3b against B3 and today's 3B (both seeds) reported beside it.
- **Expectation (17 Dec):** "1" answers fall from 1,365 to about 600 to 900; exact answers on 1 to 5 buildings fall a little, on 6 to 20 rise; snapped 37 to 41%, mean error 3.3 to 3.8. Test 1 (beating the blind rule) is still unlikely, about one chance in four: the rule is strongest on 1 to 5 buildings, where B3b gives up some of the prior B3 leaned on.
- **Training (19 to 22 Dec):** all 228 of 228 steps over six sessions on four accounts. The sessions ran acc1 (to step 41), acc3 (84), acc4 (129), acc4 (171), acc5 (210) and acc4 (228); the acc4 and acc5 copies attach a private copy of the two input files, with the same cells. Final loss 0.591, and the final adapter is on Hugging Face (`b3b-balanced-count/final`).
- **Score:** [`build_b3b_eval_notebook.py`](build_b3b_eval_notebook.py) → `b3b_eval/`, the seed-7 evaluation (`cs7_eval/`, unchanged) with B3b's adapter, whose `pass_rule_for_reference` block is exactly this rule. It ran on 22 Dec, 03:08 to about 04:05, on acc5 (55 min on one T4).

### B3b result (22 Dec): fails, and does worse than B3

| No options, 2,002 fair questions | B3b | B3 | Today's 3B (seed 42) | Rule / expectation |
|---|---|---|---|---|
| Snapped to the nearest option | **32.52%** | 38.21% | 35.56% | above the blind rule's 40.91%: **fails** (only B3b 511, only the rule 679; expected 37 to 41%) |
| Mean error | **3.84** | 3.52 | 4.13 | below 4.12: passes (expected 3.3 to 3.8) |
| Exact | 18.18% | 23.63% | 21.88% | |
| Answers of "1" | **694** | 1,365 | 1,323 | expected 600 to 900: hit |

Paired ([`compare_b3b.py`](compare_b3b.py) → [`b3b_eval/full_out/comparison_b3b.txt`](b3b_eval/full_out/comparison_b3b.txt)):
- **Against B3:** worse on all three measures (exact p = 3e-13, snapped p = 7e-10, error Wilcoxon p = 0.0001).
- **Against seed 42:** worse on exact (p = 1e-5) and snapped (p = 0.004); level on error (p = 0.75).

**By true count (snapped):**

| True count | Questions | B3b | B3 | Seed 42 |
|---|---|---|---|---|
| 1 to 5 | 1,223 | **36.7%** | 52.8% | 52.2% |
| 6 to 10 | 406 | **29.8%** | 13.3% | 11.3% |
| 11 to 20 | 373 | **21.7%** | 17.4% | 7.5% |

- **What the cap did:**
  - **Expected part:** answers of "1" halved, and 6 to 20 buildings got much better (6 to 10: exact 9.9% against B3's 3.9%, mean error 3.71 against 5.42).
  - **Cost:** it gave up far more than expected on 1 to 5 buildings, the 61% of questions where the blind rule is strongest. Its mean error there doubled (3.50 against 1.73).
  - **New default:** it traded one default for another. It now answers "10" to 876 questions (B3: 290), and its signed error flipped from under-counting (−1.97) to slight over-counting (+0.73).
- **What it means:** reweighting the count targets moves the model's default answer but doesn't teach it to count. Neither B3 nor B3b beats the blind rule, and B3 stays the better of the two. Today's 3B stays for questions.
- **Against the expectation:**
  - **Hits:** the "1" count and the 6 to 20 gain.
  - **Misses:** snapped accuracy (32.5% against 37 to 41%), because the 1 to 5 loss was much bigger than "a little".
  - **Mean error:** just above the expected range (3.84 against 3.3 to 3.8).
  - **Test 1:** failing it was the likelier outcome, as written (one chance in four of passing).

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
