# Final tasks, 8 Dec 2026 (deadline day)

From Abrar. **Owner: Ridita.** Thanks for the Layer 3 check: all four of your fixes, and your scope sentence, are in the paper (commit `c5fda426d`). One new task today, one check when sections arrive, and an update on the Bangla.

## 1. Review the marked errors in our 12 reports (due today, 16:00)

- **Why:** the Reports page now shows the 12 reports our offline chain wrote on 20 Nov (Turkey earthquake and Santa Rosa wildfire, six each), with wrong wording underlined and explained under each report. You wired DisasTeller to our model in the first place, so you know these reports better than anyone.
- **What is marked (32 phrases):**
  - **Turkey (22):** the 7B described the after-photo as a flood ("Roads appear inundated") and the reports carried that on; the 32 destroyed buildings placed "in the north-west" (the counts are for the whole photo); plans written as if already done ("shelters were established"); an invented hotline and website; "stay indoors"; cracks that can't be seen at this resolution; "ensuring safety" for areas that are only far from mapped damage.
  - **Santa Rosa (10):** the before-photo described as already burned; "no vegetation is visible" (the photo shows many trees); hospitals the map can't identify; "3 damaged structures" for 3 pixel patches; an invented hotline; "safe from the wildfire's impact".
- **Where to look:**
  - The list with every phrase and its note: `OUR_ERRORS` in [`T3_Website_v2/src/core/reportNotes.ts`](../T3_Website_v2/src/core/reportNotes.ts) (prototype 1's copy is the same).
  - The reports, word for word: `T3_Website_v2/public/reports/c4/<pair>/*.txt`.
  - What the reports were written from: [run 4's README](../Offline_RAG_KR2/results/t2_step5_c4_fix3/README.md), and our 7B's two photo descriptions at the start of each run's `llm_calls.jsonl` (the `"kind": "image"` lines).
  - Or open the site's Reports page (`npm run dev` in `T3_Website_v2`).
- **Check:** for each marked phrase, is it really wrong, and is its note right? Then read the 12 reports once more and list any wrong sentence that isn't marked: a fact no input gives, a plan stated as done, or a claim the photo or the map contradicts.
- **Send back:** one line per problem (pair, report, the sentence, why it's wrong or why the mark is wrong), or "no problems found". Don't edit the code; Abrar applies the changes.

## 2. When Abrar sends a paper section

The rest of the paper is being written today. If Abrar sends you a section, check the parts in your area within an hour: the report chain in Method (DisasTeller, the guideline search, the number check) and section 5's generated-before-photo item. Same format as your Layer 3 check. Don't edit the paper's files.

## 3. The Bangla (on hold)

The website's Bangla version hasn't been built yet, and today is the deadline. Abrar will decide today whether it is dropped or cut down to the short written summary. If it goes ahead, you'll get the file with every English line beside its Bangla draft, and the rules from your 7 Dec brief still apply. Until then, nothing to do on it.
