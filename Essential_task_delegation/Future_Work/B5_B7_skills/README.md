# B5, B6, & B7: Bangla Report Probe, "Why?" Second Skill, and Free-Form SQL Gate (GPU packages ready to run)

Future-work items B5, B6 (roadmap L2b), and B7 (roadmap H2c) of [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md). All CPU preparation, deterministic fact-checking, SQL execution verification, and 5-sample agreement gate self-tests completed on Abrar's PC; all five Kaggle kernel folders are copied from untouched originals, AST-validated, and ready to push on Abrar's go (nothing pushed or launched yet).

## 1. B5: Bangla Phase 2 report probe

- **What:** Probes whether our fine-tuned 7B can write an accurate Bangla Expert Team Overview section directly from C4's damage facts on 2 scenes (`turkey_earthquake4_post_327.png` and `santa_rosa_wildfire_00000155_post_disaster.png`), with internet OFF and `Offline_RAG_KR2/disasteller_offline/number_check.py` (rule version 2) run after normalizing Bengali digits (`০১২৩৪৫৬৭৮৯` -> `0123456789`).
- **Base notebook copied (untouched):** `Offline_RAG_KR2/t2_step8_ten_scenes_run.ipynb` -> `b5_bangla_probe/b5-bangla-report-probe.ipynb`.
- **Pre-registered pass rule (fixed 9 Dec 2026):** **0 wrong and 0 misused numbers** across both scenes under `number_check.py` rule version 2, plus human Bangla fluency check using A1's wording labels.
- **Fallback:** If direct Bangla writing fails, test English-to-Bangla translation with the 7B + `number_check.py`; if that fails, ship A10's deterministic code-written Bangla summary only.
- **Account & compute:** `acc3` (`redwannewaz`, **28.86 GPU h remaining**, owns `offline-rag-kr2`, `disasteller-offline-ten`, `t2-prep-model`, `t2-prep-packages`); ~0.5 GPU h total (`SMOKE_TEST = True` runs Turkey 327 only first).

### B5 full run: all 60 reports of the ten held-out test pairs, translated into Bangla (Abrar's "start these", 17 Dec)

- **What:** the probe's working route, scaled up. Our fine-tuned 7B (the report writer) translates every paragraph of the 60 checked English reports of the ten-scene run (7 Dec, `Offline_RAG_KR2/results/t2_step8_ten/t2_step8_ten_internet_off/`, 6 reports for each of 10 test pairs, one per disaster event): 430 paragraphs, 31,452 words, 1,446 numbers, 280 guideline citation IDs. Same model, prompt and 1-shot example as the translate probe, plus "keep text in square brackets and file names unchanged"; internet off; 8 paragraphs at a time to the vLLM server.
- **Why translate, not write in Bangla:** the probe showed the 7B, fine-tuned on English only, answers in English when asked to write Bangla (0 Bengali letters), but translates its own checked English into Bangla script (99% Bengali letters, 0 wrong numbers on 2 overviews).
- **Pass rule (fixed 17 Dec, before the run):**
  1. **No new numbers:** 0 numbers in a Bangla paragraph (Bengali digits read as digits) that are not in its English paragraph. A changed or invented number counts here.
  2. **Bangla script:** every paragraph with at least 40 letters is at least 50% Bengali letters, citation IDs and file names excluded (the probe's bar).
  3. **Citations kept:** every guideline citation ID (`[...]`) of an English paragraph appears unchanged in its Bangla paragraph.
  - **Reported, not gating:** numbers dropped (an incomplete translation loses information but states nothing false), minutes, and a Bangla reader's fluency check later (Tamanna, by hand, as the site review).
  - **Why these rules:** they are the probe's rules (0 wrong numbers, Bangla script) made exact for whole reports; the English reports already passed the number check against the facts, so any number not in the English paragraph is one the translation added. Citation IDs are what the ID guard of the report flow protects.
- **Expectation (17 Dec, before the run):** rule 2 passes (the 7B stayed in Bangla on both probe overviews), with perhaps 1 to 3 list-like paragraphs left mostly English. Rule 1 is the risk: across 1,446 numbers I expect 0 to 5 added or changed (coordinates and percentages are where a translation slips). Rule 3: 0 to 10 of 280 IDs altered or dropped. Numbers dropped: 1 to 5%. Overall, about even odds of passing all three.
- **Run:** `b5_bangla_full/` (built by `build_b5_full_notebook.py` from `b5_bangla_translate/b5-bangla-translate-probe.ipynb`, untouched), on acc3 (owns the report chain's model, packages and data; 2.7 GPU h left this week). The 60 English reports travel inside the notebook. Outputs: the Bangla reports, `b5_full_summary.json`, `b5_full_paragraphs.csv`.
- **Result (17 Dec, 05:44; [summary](b5_bangla_full/full_out/t2_step8_ten/b5_full_summary.json), [per paragraph](b5_bangla_full/full_out/t2_step8_ten/b5_full_paragraphs.csv), [Bangla reports](b5_bangla_full/full_out/t2_step8_ten/bangla_reports/)): fails all three rules.** 430 paragraphs in 42.7 minutes.

  | Rule | Expected | Result |
  |---|---|---|
  | 1. No new numbers | 0 to 5 | **78**, in 8 of 430 paragraphs |
  | 2. Bangla script | 1 to 3 paragraphs short | **6** paragraphs under 50% Bengali (median paragraph 100%) |
  | 3. Citation IDs kept | 0 to 10 of 280 lost | **85** lost, in 33 paragraphs |
  | Numbers dropped (reported) | 1 to 5% | **18.7%** (271 of 1,446) |

  - **Where it breaks:**
    - **Rule 1, looping:** 68 of the 78 added numbers are in two paragraphs where the 7B repeated one phrase until it hit its length limit. Beirut's Reconstruction plan, paragraph 3, contributes 49: "soil coordinate 5 and soil coordinate 2 to 4 ... 98", over and over.
    - **Wrong meaning, which no rule catches:** in that paragraph "EMS-98 grade" became "মাটির স্থানাংক" ("soil coordinate") and "Beirut" became a meaningless phrase. So the number check alone can't vouch for a translation.
    - **Rule 2:** 5 of the 6 misses are the same paragraph, the Emergency team report's paragraph 4, left in English (5% Bengali) in five scenes. The sixth is Hawaii's Reconstruction plan, paragraph 5, at 49.7%.
    - **Rule 3:** the lost IDs are mostly in the Public community report (26), the Reconstruction plan (26) and the staff allocation report (25). The Emergency team and Expert reports lose 1 each.
  - **Against the expectation:** I expected rule 1 to be the risk, with even odds overall. It failed far worse than expected, and so did rule 3. The probe's 2 short overviews (0 wrong numbers) didn't show the looping or the lost citations, which appear only in long, citation-heavy paragraphs.
  - **What it means:** the 7B, fine-tuned on English reports only, can translate short checked text, but not whole reports reliably. The website's Bangla summary stays the code-written one (A10), the fallback named in the plan.
  - **What could fix it (a second version, if Abrar wants it; about 1 GPU h on acc3):**
    1. Stop the looping: cap each paragraph's output at about twice the English length and add a repetition penalty.
    2. Swap citation IDs and numbers for placeholders before translating and put them back after, so the model can't drop or change them.
    3. Keep the English paragraph wherever a paragraph still breaks a rule.
    - Rules 1 and 3 would then hold by construction. The test becomes rule 2 plus the share of paragraphs kept in English. Meaning errors still need a Bangla reader (Tamanna).
  - **Correction, from the run's own log (17 Dec, before the second version was built):** the main cause was the opposite of looping. **107 of the 430 paragraphs hit the output cap** (12 tokens per English word + 200; Bangla took a median 8.3 tokens per English word in this tokenizer, up to about 16) and were cut off mid-translation. The cut-off paragraphs hold 200 of the 271 dropped numbers, 64 of the 85 lost IDs and 70 of the 78 added numbers (the looping paragraphs also ran until the cap). Of the 323 paragraphs that finished, 40 (12%) had a problem: 30 dropped numbers, 7 lost IDs, 4 added numbers, 6 stayed English. So fix 1 above (a tighter cap) was wrong; the second version raises the cap.

### B5 second version: line by line, with placeholders (Abrar's go, 17 Dec)

- **What:** the same 60 English reports and the same 7B, translated again with four changes ([`build_b5_v2_notebook.py`](build_b5_v2_notebook.py) builds `b5_bangla_v2/` from the probe notebook, untouched; the full run's notebook stays as it ran):
  1. **Line by line:** each line of a paragraph is translated on its own, and a line over 60 words sentence by sentence: 1,756 pieces, 1,671 with words to translate (the probe's 2 short overviews passed; long paragraphs are where content went missing).
  2. **Placeholders:** numbers, citation IDs and file names become `{1}`, `{2}`, ... before translating and are put back after, so the model can't change them.
  3. **No cut-offs:** the cap is 32 tokens per English word + 64, about twice the longest Bangla seen; a piece that still hits it counts as failed.
  4. **English where it fails:** a piece that is cut off, loses, changes or repeats a placeholder, contains any number that isn't a placeholder, or isn't mostly Bangla (50%, for pieces of 40+ letters) stays in English in the final report.
  - Also: 16 requests at a time to the server (was 8; its cache holds 198k tokens).
- **Checked on the PC first** (`python build_b5_v2_notebook.py --selftest`): the run cell, run against a fake model, catches each injected fault and keeps that piece in English (2 lost placeholders, 2 added numbers, 2 cut off, 1 left in English; placeholders written with Bengali digits are read correctly), leaves 0 added numbers, 0 lost IDs and 0 dropped numbers, and rebuilds all 60 reports exactly when handed the English back. This caught one bug before any GPU time: masking in two passes put placeholders inside placeholders.
- **Rule (fixed 17 Dec, before the run):** **at most 5% of the 1,671 translated pieces stay in English**, and the final reports add 0 numbers and lose 0 citation IDs (true by construction; checked anyway, a non-zero means a bug). Reported, not gating: paragraphs entirely in Bangla, why pieces stayed English, by report, minutes.
- **Expectation (17 Dec, before the run):** 2 to 7% of pieces stay in English, so about even odds on the 5% rule. Reasoning: 12% of the finished paragraphs had a problem, which is about 3 to 4% per piece at about 4 pieces per paragraph, plus some placeholders lost or changed. The six "Emergency team report, paragraph 4" pieces that stayed English before may stay English again. Paragraphs entirely in Bangla: 75 to 90%. About 40 to 55 minutes in all on acc3 (1.62 GPU h left before the 19 Dec reset).
- **What it can't show:** whether the Bangla means what the English says ("EMS-98 grade" became "soil coordinate" in the full run). That still needs a Bangla reader.
- **Result (17 Dec, about 23:35; [summary](b5_bangla_v2/full_out/t2_step8_ten/b5_v2_summary.json), [every piece](b5_bangla_v2/full_out/t2_step8_ten/b5_v2_units.csv), [Bangla reports](b5_bangla_v2/full_out/t2_step8_ten/bangla_reports_v2/)): fails the 5% rule.**
  - **Kept in English:** **209 of 1,671 translated pieces (12.5%)**; expected 2 to 7%. 272 of 430 paragraphs (63.3%) are entirely in Bangla; expected 75 to 90%.
  - **The guarantees hold:** 0 numbers added, 0 citation IDs lost, 0 numbers dropped. Every number and ID in the final Bangla reports is the English one.
  - **Time:** 22.3 minutes at 16 requests at a time (the full run took 42.7 at 8), 326,384 output tokens.
  - **Why pieces stayed English:**
    - **Looping (139, "cut off"):** 138 of the 139 cut-off pieces repeat a 6-word run 4 or more times ("সম্পর্কিত পরিবর্তন সম্পর্কিত পরিবর্তন ..."), on ordinary sentences of 15 to 30 words (97 of them). So, contrary to the correction above, the cut-offs here are the 7B looping, not a short cap; many of the full run's cut-offs were probably the same.
    - **Placeholders lost (29) or changed or repeated (35):** often the 7B copied the instruction into its answer ("...প্রতিবেদনের অংশটি শুধুমাত্র বাংলায় ... অনুবাদ করুন") or wrote a note about translating instead of the translation.
    - **New number (6).**
  - **By report:** staff allocation 59, Reconstruction plan 49, Public community 40, Expert 30, Emergency team 20, Alerts 11.
  - **Against the expectation:** I expected the remaining failures to be the 12% of problem paragraphs spread thinner. Instead, the 7B loops or echoes its instructions on about 1 piece in 8, even short ones. That is a limit of the model, not of the harness.
  - **Meaning:** the pieces that passed still show the full run's kind of error. "hot spots" became "হটপটার্স" (a garbled word), and "international USAR teams" became "আমেরিকান" ("American") USAR teams in one piece. A Bangla reader would have to check every report.
- **What this means:** our fine-tuned 7B can't translate whole reports into Bangla reliably. The checks keep every number and ID right, but 1 piece in 8 stays English and the wording needs a reader. The site keeps the code-written Bangla summary (A10), as the plan's fallback says.
- **What could still work (not started; Abrar's call):**
  - **Best bet:** a dedicated offline translation model inside the same harness (placeholders, checks, English where a piece fails), for example IndicTrans2 (AI4Bharat, English to Bangla, about 1B parameters, runs offline on a T4 or a CPU). The harness is model-agnostic, so only the call changes. About 1 GPU h after the 19 Dec reset.
  - **Cheaper, weaker:** retry each looping piece once at temperature 0 with a repetition penalty. It treats the symptom and still needs a reader.

### B5 with IndicTrans2: a dedicated translator in the same harness (Abrar's "okay try this", 18 Dec)

- **What:** the same 60 English reports, translated by **IndicTrans2** instead of our 7B ([`build_b5_it2_notebook.py`](build_b5_it2_notebook.py) builds `b5_bangla_it2/`, a new 4-cell notebook, on acc2).
  - **The model:** AI4Bharat's English-to-Indic translation model (Gala et al., TMLR 2023), about 1B parameters, beam search 5, as its model card. Downloaded once; translation needs no network.
    - It loads `ai4bharat/indictrans2-en-indic-1B`, the published one. It is MIT-licensed but gated: Hugging Face auto-approves access, but the account behind our token has to have clicked "agree".
    - If that fails, it loads `prajdabre/rotary-indictrans2-en-indic-1B`, the authors' reproduction with rotary positions, same size and toolkit, not gated. The summary records which one ran.
  - **The harness:** the second version's, with three changes:
    1. placeholders are `<ID1>`, `<ID2>`, ..., the form the model's own toolkit uses, so the model was built to carry them through;
    2. a placeholder written back in the toolkit's known garbled forms (`[ID 1]`, `< id1 >`), or as Bengali "আইডি" with Bengali digits, counts as kept;
    3. a heading or list marker (`## `, `- `, `1. `) is kept out of the model and put back after.
  - **Settings:** transformers 4.51.3 is pinned, because the model's code predates transformers 5, which Kaggle now ships. Batches of 32, shortest first.
- **Checked on the PC first** (`python build_b5_it2_notebook.py --selftest`): with a fake translator, each injected fault is caught and that piece kept in English (2 lost placeholders, 2 added numbers, 2 cut off); a placeholder written back as `[আইডি ১]` is accepted; 0 added numbers, 0 lost IDs, 0 dropped numbers; all 60 reports rebuild exactly when handed the English back.
- **Rule (fixed 18 Dec, before the run):** the same as the second version. **At most 5% of the 1,671 translated pieces stay in English**, and the final reports add 0 numbers and lose 0 citation IDs.
- **Expectation (18 Dec, before the run):** **1 to 5% stay in English, so it passes, about 3 chances in 4.**
  - A translation model with beam search shouldn't loop or echo instructions, the two causes of the second version's 12.5%.
  - The remaining risk is placeholders. The toolkit's long list of garbled forms shows the model sometimes mangles them, and our pieces carry up to a dozen.
  - Paragraphs entirely in Bangla: 85 to 97%. Time: 10 to 25 minutes on one T4 after a 3 to 6 minute setup.
  - Domain terms (USAR, EMS-98, INSARAG) will probably come out transliterated, not translated, which is acceptable.
  - The wording still needs a Bangla reader; a code check can't vouch for meaning.
- **Try 1 (18 Dec, 00:07; [log](b5_bangla_it2/try1_out/b5-bangla-indictrans2.log)): crashed on its second batch, so no result.**
  - **Token:** the Kaggle secret couldn't be read, because secrets don't attach to notebooks pushed from the command line. So the gated official model was skipped and the rotary copy loaded.
  - **It translated:** the copy's two test sentences came back in Bangla with all four placeholders kept: "সমস্ত গণনা মডেল অনুমান এবং মাটিতে পরীক্ষা করা আবশ্যক।" and "<ID1> কাছাকাছি ভবন (<ID2>, <ID3>) ধ্বংস করা হয়েছে <ID4>।".
  - **Crash:** beam search ran out of GPU memory, with outputs allowed up to 1,024 tokens for 32 pieces × 5 beams.
  - **Fixes for try 2 (same rule):**
    - The token now comes from the private `l2-hf-write-token` dataset, as D3's notebook reads it (Abrar accepted the model's gate on 18 Dec).
    - Each batch's output is capped at 2.5 × its longest input + 16 tokens.
    - A batch that still runs out of memory is halved and retried.
- **Result, try 2 (18 Dec, about 01:00; [summary](b5_bangla_it2/full_out/b5_it2/b5_it2_summary.json), [every piece](b5_bangla_it2/full_out/b5_it2/b5_it2_units.csv), [Bangla reports](b5_bangla_it2/full_out/b5_it2/bangla_reports_it2/)): passes.**
  - **Translator:** `prajdabre/rotary-indictrans2-en-indic-1B` again. The token was found this time, but the official model still didn't load: "We couldn't connect to huggingface.co to load the files". The likely cause is that the token, a fine-grained write token, lacks the "read public gated repos" permission. The rotary copy is the IndicTrans2 authors' own reproduction (Raj Dabre is an IndicTrans2 author), so the result stands as "IndicTrans2 1B (rotary-position version)".
  - **Kept in English:** **52 of 1,671 pieces (3.11%; rule at most 5%; expected 1 to 5%).** 51 cut off and 1 not Bangla. 0 placeholders lost or changed and 0 new numbers, against 64 and 6 with the 7B.
  - **The guarantees:** 0 numbers added, 0 citation IDs lost, 0 numbers dropped.
  - **Paragraphs entirely in Bangla:** 381 of 430 (88.6%; expected 85 to 97%; the 7B managed 63.3%).
  - **Time:** **3.5 minutes** of translation on one T4 (the 7B took 22.3 on two), 51,882 output tokens, plus 1.6 minutes to load.
  - **By report:** Reconstruction plan 24 left in English, Public community 9, Expert 8, staff allocation 7, Alerts 2, Emergency team 2.
  - **The 51 cut-offs aren't loops** (only 1 repeats a 4-word run 3 times). They are long pieces (median 47 words, against 19 for all pieces), where the model either copied the English through untranslated or ended a complete translation with a long run of dots until the cap.
  - **The Bangla reads correctly in the pieces checked by eye** (Turkey's Expert report):
    - "The earthquake caused significant structural damage to 32 buildings, classified as EMS-98 Grade 5" became "ভূমিকম্পটি 32 ভবনগুলির উল্লেখযোগ্য কাঠামোগত ক্ষতি করেছে, যা EMS-98 গ্রেড 5 হিসাবে শ্রেণীবদ্ধ করা হয়েছে".
    - "## Overview" became "## সংক্ষিপ্ত বিবরণ".
    - There are small grammar slips: "32 ভবনগুলির" where "32টি ভবনের" is natural. The 7B's meaning errors ("soil coordinate" for "grade") don't appear in these pieces. A Bangla reader (Tamanna) should still check a sample before anything is shown to users.
- **Against the expectation:** within it on every count. The two causes of the 7B's failures, looping and echoing the instruction, are gone; what remains is long pieces copied through in English.
- **What it means:** a dedicated translator in the checked harness gives Bangla reports with every number and citation exactly as in the English, 97% of pieces translated, in under 4 minutes on one GPU, offline once downloaded. This is the route for O3's Bangla reports; our 7B is not.
- **Closed (Abrar, 18 Dec):** B5 ends at one sentence in the paper's Conclusion (main.tex, "DRAFT 18 Dec: Bangla reports", citing IndicTrans2, Gala et al., TMLR 2023). There is no site change, no Bangla reader's check and no further runs. The files stay as the record.
- **What could still improve it (not run; for anyone who reopens it):**
  - Split multi-sentence lines over about 30 words (now 60) into sentences, since the copied-through pieces are the long ones.
  - Trim a trailing run of dots before checking, which would rescue complete translations that only trailed off.
  - Rerun with the official model once the token can read gated repos.
  - Show the Bangla reports on the site's Reports page, after Tamanna's check.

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

### B6 progress and score (14 Dec)

- **Training done (14 Dec, 18:57):** six sessions on acc1, step 217 of 217. The mix was 53,032 normal examples, 806 options examples and 1,650 checked explanations (of the 7B's 1,724 that passed the fact-check). Loss fell from 1.72 to about 0.6. `b6-two-skill/final` is on Hugging Face; outputs in `b6_train_3b/session6_out/`.
- **Score notebook:** `b6_score/b6-score-six-tasks.ipynb`, built by `build_b6_score_notebook.py` from `Champion_Task/l2-step4-winner-benchmark.ipynb` (untouched), on acc1, T4 x2.
  - **Part 1:** B6 and today's 3B (c) answer the same 10,675 benchmark questions, one per T4. Running (c) again in the same session controls for library changes since 23 Nov (transformers 5.16 then, 5.20 now).
  - **Part 2:** B6 explains 50 held-out training questions (10 per task, after-photos held out of its training by the MD5 rule). Each explanation goes through the same code fact-checker; `explanations_review.csv` has a `human_faithful` column for the 50-sample human check.
- **How "within noise" is read (written 14 Dec, before the run):** pooled over all questions, B6 is not worse than the (c) rerun by an exact McNemar test at p < 0.05. Why this test: the two models answer the same questions, so a paired test is the fair one; the six-task means are reported beside it. Alternative not used: a fixed margin on the mean (for example 0.5 points), because the rule named no margin and the McNemar test also uses the per-question pairing.
- **Part 2 has no number in the rule.** The fact-check pass rate is reported against the 7B teacher's 86.2% (1,724 of 2,000); Abrar's human check decides the rest.
- **Expectation, before the run (14 Dec):**
  - (c) rerun: within about 0.5 points of 43.74% on each task (same code; only library versions differ).
  - B6: six-task mean within about 1 point of (c), McNemar p ≥ 0.05, since explanations are 3% of the mix and use a different prompt ending.
  - Normal answers stay short: mean answer length about 1 word for both, almost no answers over 5 words.
  - Explanations: fact-check pass rate below the teacher's 86%, roughly 50 to 80%, with counting the hardest (every number must match the mask facts).

### B6 result (15 Dec, 00:30): accuracy passes, and B6 beats today's 3B; explanations wait for the human check

- **What ran:** `b6_score/b6-score-six-tasks.ipynb` on acc1 (T4 x2, 19:50 to about 00:30). Outputs: [`b6_score/full_out/`](b6_score/full_out/) (`B6-score/b6_verdict.json`, `results.csv`, `per_question.csv`, `answers.jsonl`, `explanations_review.csv`, the log and the executed notebook).

**Part 1: the six benchmark tasks (10,675 questions, same session, one model per T4)**

| Task | Questions | B6 | Today's 3B (c), rerun | B6 alone right / c alone right | Paired p |
|---|---:|---:|---:|---|---:|
| Disaster type (DTR) | 353 | 62.32% | 62.04% | 5 / 4 | 1.0 |
| Bearing bodies (BBR) | 2,006 | 19.74% | 16.65% | 128 / 66 | 1e-5 |
| Damage counting (BDC) | 3,583 | 51.35% | 49.79% | 116 / 60 | 3e-5 |
| Damage report (DRE) | 1,868 | 45.72% | 46.63% | 26 / 43 | 0.053 |
| Scene (DSR) | 2,007 | 35.58% | 35.38% | 117 / 113 | 0.84 |
| Relations (ORR) | 858 | 58.28% | 51.98% | 70 / 16 | 3e-9 |
| **Mean of six** | | **45.50%** | **43.74%** | pooled 462 / 302 | **8e-9** |

- **Part 1 passes:** B6 is not worse than today's 3B; it is better (exact McNemar pooled, `p = 8e-9`). The rerun of today's 3B landed on its stored 43.74% exactly, so the library change since 23 Nov moved nothing.
- **"Better" is within seed noise:** today's recipe retrained with seed 7 scored 46.81% (2 Dec, [Model_Comparison_Report §4.12](../../Model_Comparison_Report.md)), 3.07 points above seed 42's 43.74%, with the gain in the same tasks (counting, relations, damage reports). B6's 45.50% sits between the two seeds, next to their mean (45.28%). So B6 is better than the seed-42 model we compared it with, but not better than the recipe: the explanations cost nothing and add nothing to accuracy. The only task that dropped (damage reports, −0.9) is not significant.
- **Normal answers stay short:** mean 1.80 words (c 1.71); 58 answers over 5 words (c 39) out of 10,675.

**Part 2: 50 explanations of held-out training questions**

| Task | Passed the code fact-check |
|---|---:|
| Damage counting | 1 of 10 |
| Bearing bodies | 9 of 10 |
| Scene | 9 of 10 |
| Disaster type | 7 of 10 |
| Relations | 6 of 10 |
| **All** | **32 of 50 (64%)**, against the 7B teacher's 86.2% |

- **Counting fails** because B6 names a count that differs from the answer's verified count (for example "40 buildings" when the mask says 53), or leaves the count out.
- **A faithfulness problem the code check can't see:** 23 of the 50 explanations say things like "the verified mask facts confirm…". The 7B teacher was given the mask facts in its prompt; B6 never sees them, so it copied the teacher's wording and claims a check it didn't make. The human check should mark these unfaithful.
- **Still to do (Abrar):** fill the `human_faithful` column of `full_out/B6-score/explanations_review.csv` (yes/no per row; question, correct answer, mask facts and the code check's reasons are beside each explanation). B6's verdict waits on it.

**Against the expectation:** the (c) rerun hit (43.74% exactly). B6 within about 1 point with `p ≥ 0.05`: missed, B6 came in 1.76 points higher with `p = 8e-9`. Short answers: hit (1.8 words, 0.5% over 5 words). Explanations 50 to 80% with counting hardest: hit (64%, counting 1 of 10).

**What it could change:** accuracy alone is no reason to switch (B6 is level with the recipe's two-seed mean). The reason would be the explanations, and they need two things first: Abrar's human check, and the "verified mask" wording gone (for example by removing that phrase from the teacher's examples and retraining). A switch would also need B6's 4-bit (NF4) and laptop (GGUF) versions re-made and re-measured, since today's 44.49% (NF4) and 39.72% (laptop) are for (c).

### B6b: the "why?" skill again, without naming hidden sources (Abrar's "start these", 17 Dec)

- **Why:** B6's 3B wrote "the verified mask facts confirm..." in 23 of 50 held-out explanations. The cause is in its training data: **942 of the 1,724** teacher explanations it learnt from name the masks or the verified facts (the 7B was shown the true mask counts, to get its numbers right, and said so). The new check below rejects 947 of them.
- **Step 1, the teacher's explanations again (this week, acc1, about 4.2 GPU h):** `b6b_gen_7b/` (built by [`build_b6b_gen_notebook.py`](build_b6b_gen_notebook.py) from `b6_gen_7b/`, untouched). Same 2,000 prompts, model and settings, with two changes: one more prompt rule ("write only about what the two photos show; never mention masks, facts, metadata, ground truth or verification"; the 7B still sees the counts, so its numbers stay right), and the code fact-check also rejects an explanation that names such a hidden source. Outputs to Hugging Face `b6b-why-explanations/`.
- **Step 2, the 3B trained again (after the 19 Dec reset, about 58 GPU h, like B6):** B6's training notebook with step 1's explanations in place of B6's.
- **Rule (fixed 17 Dec, before step 1 ran):** B6's rule (six-task accuracy not worse than today's 3B by the paired test; explanations through the code fact-check and a 50-sample human check), plus **at most 2 of the 50 held-out explanations name a hidden source** (B6: 23).
- **Expectation (17 Dec):** step 1: the new rule cuts hidden-source wording to about 5 to 20% of raw explanations, so about 65 to 80% are kept (B6: 86.2%). Step 2: 0 to 3 of 50 name a hidden source; 30 to 40 of 50 pass the code fact-check (B6: 32); six-task accuracy level with B6's 45.50%.
- **Step 1 result (17 Dec, about 08:30, acc1; [log](b6b_gen_7b/full_out/b6b-gen-why-explanations-7b.log), [explanations](b6b_gen_7b/full_out/B6-why-7b/b6_checked_why_explanations.jsonl); on Hugging Face `b6b-why-explanations/full/`): as expected.**
  - **Kept:** 1,593 of 2,000 pass the code fact-check (79.7%; expected 65 to 80%, B6 86.2%).

    | Task | Kept, of 400 |
    |---|---|
    | Disaster bearing bodies | 365 |
    | Disaster scene | 359 |
    | Relational reasoning | 322 |
    | Building damage counting | 293 |
    | Disaster type | 254 |

  - **Hidden sources:** 136 of the 2,000 raw explanations (6.8%) still named masks, facts, verification, metadata or ground truth despite the prompt rule (expected 5 to 20%). The check rejected all of them, so **0 of the 1,593 kept** name a hidden source, against B6's 942 of 1,724.
  - **Next:** step 2, the 3B retrained on these (about 58 GPU h), after the 19 Dec reset. Step 2 carries the rule above.
- **Step 2 result: training complete (21 Dec, about 21:05).** All 217 of 217 steps; final training loss 0.593. The final adapter is on Hugging Face (`b6b-two-skill/final`); every checkpoint went up as well, and the local copies were deleted.

  | Session | Account | When | Steps |
  |---|---|---|---|
  | 1 | acc1 | 19 Dec | 1 to 45 |
  | 2 | acc1 | 19 Dec 22:41 to 20 Dec 09:18 | 45 to 87 |
  | 3 | acc1 | 20 Dec 09:24 to 20:09 | 87 to 132 |
  | 4 | acc1 | 21 Dec 00:34 (after about 4 h in Kaggle's queue) to about 11:05 | 132 to 175 |
  | 5 | acc5, from `b6b_train_acc5/` (same cells, a private copy of the two input files) | 21 Dec 11:18 to about 21:05 | 175 to 217 |

- **Step 3, the score (built 21 Dec):** [`build_b6b_score_notebook.py`](build_b6b_score_notebook.py) → `b6b_score/`. It is B6's score notebook (`b6_score/`, unchanged) with three changes:
  - B6b's adapter in place of B6's;
  - rule part 2's extra count: explanations naming a hidden source, by step 1's pattern. On B6's 50 explanations the pattern finds exactly the 23 recorded;
  - acc2.

  The smoke test was pushed at 21:08; the full run (about 4 to 6 h) follows.
- **Step 3 result (22 Dec, 23:00 to about 03:30, acc2; [`b6b_score/full_out/B6b-score/`](b6b_score/full_out/B6b-score/): `b6b_verdict.json`, `results.csv`, `explanations_review.csv`): everything code can check passes; the human check remains.**

  | | B6b | B6 | Rule / expectation (17 Dec) |
  |---|---|---|---|
  | Six tasks, mean of six | **44.85%** (today's 3B, rerun in the same session: 43.74%) | 45.50% | not worse than today's 3B (paired McNemar): passes, 475 only B6b against 335 only today's 3B, p = 1e-6, within the two seeds' 43.74 to 46.81% |
  | Explanations naming a hidden source | **0 of 50** | 23 of 50 | at most 2: **passes** (expected 0 to 3) |
  | Explanations passing the code fact-check | 31 of 50 | 32 of 50 | reported; expected 30 to 40 |

  - **By task:**

    | Task | Six-task accuracy, B6b | Today's 3B | Explanations passing the fact-check |
    |---|---|---|---|
    | Disaster type | 62.61 | 62.04 | 6 of 10 |
    | Damaged objects | 17.15 | 16.65 | 8 of 10 |
    | Building counting | 52.53 | 49.79 | **0 of 10** |
    | Road damage | 47.86 | 46.63 | not in the explanation sample |
    | Scene | 34.78 | 35.38 | 10 of 10 |
    | Relations | 54.20 | 51.98 | 7 of 10 |
  - **Why the 19 explanations fail:**
    - **Answer missing:** the explanation doesn't state the verified answer (12).
    - **Wrong hazard word:** "submerged" (3).
    - **Invented counts:** the counting explanations make up round counts ("there are 100 buildings… 100 still present") instead of reasoning to the true number.

    Explaining a count is beyond this 3B, as counting itself is.
  - **Answers stay short:** 1.79 words on average (today's 3B 1.71); 67 of 10,675 run past 5 words (today's 3B 39).
  - **What the fix did:** training on explanations that name no hidden source removed the problem entirely (23 to 0) at no cost in accuracy or fact-check rate.
  - **Still to do:** Abrar's 50-sample human check, the last part of the rule, in `explanations_review.csv` (the same format as B6's sheet, with a `hidden_source_words` column). Then decide whether B6b replaces today's 3B. That would need its 4-bit and laptop versions re-made.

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
