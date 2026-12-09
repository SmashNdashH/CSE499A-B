# B5, B6, & B7: Bangla Report Probe, "Why?" Second Skill, and Free-Form SQL Gate (GPU packages ready to run)

Future-work items B5, B6 (roadmap L2b), and B7 (roadmap H2c) of [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md). All CPU preparation, deterministic fact-checking, SQL execution verification, and 5-sample agreement gate self-tests completed on Abrar's PC; all five Kaggle kernel folders are copied from untouched originals, AST-validated, and ready to push on Abrar's go (nothing pushed or launched yet).

## 1. B5: Bangla Phase 2 report probe

- **What:** Probes whether our fine-tuned 7B can write an accurate Bangla Expert Team Overview section directly from C4's damage facts on 2 scenes (`turkey_earthquake4_post_327.png` and `santa_rosa_wildfire_00000155_post_disaster.png`), with internet OFF and `Offline_RAG_KR2/disasteller_offline/number_check.py` (rule version 2) run after normalizing Bengali digits (`০১২৩৪৫৬৭৮৯` -> `0123456789`).
- **Base notebook copied (untouched):** `Offline_RAG_KR2/t2_step8_ten_scenes_run.ipynb` -> `b5_bangla_probe/b5-bangla-report-probe.ipynb`.
- **Pre-registered pass rule (fixed 9 Dec 2026):** **0 wrong and 0 misused numbers** across both scenes under `number_check.py` rule version 2, plus human Bangla fluency check using A1's wording labels.
- **Fallback:** If direct Bangla writing fails, test English-to-Bangla translation with the 7B + `number_check.py`; if that fails, ship A10's deterministic code-written Bangla summary only.
- **Account & compute:** `acc3` (`redwannewaz`, **28.86 GPU h remaining**, owns `offline-rag-kr2`, `disasteller-offline-ten`, `t2-prep-model`, `t2-prep-packages`); ~0.5 GPU h total (`SMOKE_TEST = True` runs Turkey 327 only first).

## 2. B6: "Why?" explanations as a second skill of the 3B (Roadmap L2b)

- **What:** Teaches Qwen2.5-VL-3B to stay brief and fast on normal prompts while producing 2 to 3 sentence grounded explanations when the user appends `"Explain your answer."`.
- **CPU work completed (`b6_why_prompts_and_factcheck.py`):**
  - Built **2,000** perfectly stratified "Why?" explanation generation prompts (`b6_why_prompts_sample.jsonl`: **400** each across Building Damage Counting, Disaster Bearing Bodies Recognition, Disaster Scene Recognition, Disaster Type Recognition, and relational reasoning; **0 held-out leaks** under L2 step 2's MD5 modulo-20 split).
  - Implemented and verified deterministic code fact-checker (`fact_check_explanation`): **5 of 5** self-tests passed (`b6_factcheck_selftest.json`), accepting grounded explanations and rejecting planted wrong counts (`99 buildings`), planted wrong hazards (flood/wildfire on earthquake), missing verified answer counts, and under-length replies.
- **Notebooks copied (originals untouched):**
  1. `b6_gen_7b/b6-gen-why-explanations-7b.ipynb` (from `Champion_Task/l2-step1-new-teacher.ipynb`): uses **base `Qwen/Qwen2.5-VL-7B-Instruct`** (because our fine-tuned 7B writes one-sentence answers and does not explain), filters every generated explanation through the deterministic code fact-checker, and pushes checked explanations to HF (`AbrarAlam/disasterm3-qwen25vl3b-l2` under `b6-why-explanations/`) BEFORE 3B training.
  2. `b6_train_3b/b6-train-3b-two-skill.ipynb` (from `Champion_Task/l2-step2-train-3b.ipynb`): adds checked `"Explain your answer."` examples as `kind = "why_explain"` alongside option (c)'s normal short-answer mix, keeps step 2b's fp32 vision fix, and pushes `b6-two-skill/final` to HF BEFORE scoring.
- **Pre-registered pass rule (fixed 9 Dec 2026):** six-task accuracy on DisasterM3 stays within noise of today's 3B (`43.74%`), and explanations pass the deterministic code fact-checker plus a 50-sample human faithfulness check.
- **Account & compute:** `acc5` (`torshaalam`, **28.19 GPU h remaining**); ~3 to 5 GPU h on 2 x T4 (`SMOKE_TEST = True` on both notebooks first).
  - *Note on `acc5` attachments:* attach `l2-step1-new-teacher`, `l2-step1c-options-rerun`, and `l2-hf-write-token` (or `HF_TOKEN` secret) before pushing `b6_train_3b/` on `acc5`.

## 3. B7: Free-form questions over the building table, second try (Roadmap H2c)

- **What:** Trains a separate lightweight text-to-SQL LoRA adapter (`r=16, alpha=32`) on 4-bit `Qwen/Qwen2.5-VL-3B-Instruct` (language layers only, keeping the main VLM untouched) and evaluates it with TrustSQL's **5-sample agreement gate** on H2b's 5-table test suite.
- **CPU work completed (`b7_sql_pairs_and_gate.py`):**
  - Built **1,760** verified pairs (`b7_sql_train_pairs.jsonl`: **1,440** answerable across all 12 H2b question groups + **320** calibrated `REFUSE` pairs across 8 unanswerable question categories) over 40 diverse scenes (20 with destroyed buildings, 20 without for NULL-distance coverage) from `Champion_Task/H2-results/H2/buildings.sqlite`.
  - Executed all **480** distinct reference SQL queries read-only against `buildings.sqlite` on CPU: **480 / 480 (100%) executed cleanly**.
  - Implemented and self-tested TrustSQL's 5-sample agreement gate (`five_sample_agreement_gate`, read-only SQL guard, RS(0)/RS(5)/RS(10), RC-AUC): **100% pass** (`b7_gate_selftest.json`: 5/5 equivalent SQL rewrites -> `ANSWER`, 3/2 split -> `REFUSE`, unsafe `DROP TABLE` -> `REFUSE`).
- **Notebooks prepared:**
  1. `b7_train/b7-train-sql-adapter.ipynb`: trains separate LoRA adapter on disjoint training images (excluding the last 600 images reserved for eval) and pushes `b7-sql-adapter/final` to HF BEFORE evaluation.
  2. `b7_eval/b7-eval-sql-gate.ipynb` (copied from `Champion_Task/h2b-sql-agent-graded-test.ipynb`, original untouched): loads `b7-sql-adapter/final`, samples 5 SQL queries per item (`temperature = 0.4`), applies the 5/5 agreement gate on `DBS["real"]`, grades on all 5 test-suite tables (Zhong et al. 2020), and reports answerable test-suite accuracy, RS(0), RS(5), RS(10), and RC-AUC.
- **Pre-registered 24 Oct pass rule:** answerable test-suite accuracy **>= 90.0%** AND **RS(10) > 0.0**. If it fails, fixed queries stay and the adapter is dropped.
- **Account & compute:** `acc2` (`abrar2222864642`, **25.96 GPU h remaining**); ~5 to 10 GPU h total (`SMOKE_TEST = True` first).

## Numbered run steps (after Abrar's go)

1. **B5 (Bangla probe on `acc3`, `redwannewaz`):**
   - Push `b5_bangla_probe/` with `SMOKE_TEST = True` (Turkey 327 only, internet OFF, ~5 min).
   - Flip `SMOKE_TEST = False` for both Turkey 327 and Santa Rosa 155 (~8 min); check `b5_bangla_probe_summary.json` for `total_wrong == 0` and read `overview_bn.txt` with a Bangla-reading teammate.
2. **B6 (Why? second skill on `acc5`, `torshaalam`):**
   - Push `b6_gen_7b/` with `SMOKE_TEST = True` (~5 min), inspect generated & fact-checked explanations, then flip `SMOKE_TEST = False` (~2 to 3 GPU h) to push `b6-why-explanations/full/b6_checked_why_explanations.jsonl` to HF.
   - Push `b6_train_3b/` with `SMOKE_TEST = True` (~2 min), then `SMOKE_TEST = False` until `b6-two-skill/final` pushes to HF, then score on DisasterM3 six tasks + 50-sample explanation review.
3. **B7 (Free-form SQL gate on `acc2`, `abrar2222864642`):**
   - Push `b7_train/` with `SMOKE_TEST = True` (~2 min), then `SMOKE_TEST = False` (~30 to 40 min) so `b7-sql-adapter/final` pushes to HF BEFORE evaluation.
   - Push `b7_eval/` with `SMOKE_TEST = True` (~3 min), then `SMOKE_TEST = False` (~1 GPU h). Check `B7-sql-eval/summary.csv` for `ts_acc_% >= 90.0` and `RS10 > 0`.

## Files in this folder

- `b6_why_prompts_and_factcheck.py`, `b6_why_prompts_sample.jsonl`, `b6_factcheck_selftest.json`
- `b7_sql_pairs_and_gate.py`, `b7_sql_train_pairs.jsonl`, `b7_sql_pairs_summary.csv`, `b7_gate_selftest.json`
- `build_b5_b7_notebooks.py`
- `b5_bangla_probe/b5-bangla-report-probe.ipynb` + `kernel-metadata.json`
- `b6_gen_7b/b6-gen-why-explanations-7b.ipynb` + `kernel-metadata.json`
- `b6_train_3b/b6-train-3b-two-skill.ipynb` + `kernel-metadata.json`
- `b7_train/b7-train-sql-adapter.ipynb` + `kernel-metadata.json`
- `b7_eval/b7-eval-sql-gate.ipynb` + `kernel-metadata.json`
