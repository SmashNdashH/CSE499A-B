# Plan 6 brief: two checks for the final deliverables, 8 Dec 2026 (deadline day)

From Abrar. **Owner: Tamanna.** Plan 5 is complete, and all your fixes are in: the drone section and table 5, the paired count-range coverage (paper and both websites), and the RescueNet wording in related work. Your licence check matched Abrar's. Two short checks today, both numbers only, same format as your Plan 5 paper check.

## 1. Check table 3 and figure 3, the counting audit (due today, 16:00)

- **Why:** this is the paper's counting evidence, and counting is your area. Your drone check caught real problems the same way.
- **Read:** the paper, [`others/CSE499B_Final_report.pdf`](../../../others/CSE499B_Final_report.pdf) (renamed from `CSE499B_Paper.pdf` on 8 Dec): table 3 ("Building-damage counting") and figure 3 ("The counting audit"), and the counting bullet of the introduction's contributions.
- **Check every number** against the files the table and figure are built from:
  - [`Champion_Task/E7-results/step3c/accuracy_by_subset.csv`](../../Champion_Task/E7-results/step3c/accuracy_by_subset.csv): accuracy on all 3,580, the 2,000 fair and the 1,580 pattern questions;
  - [`Champion_Task/E7-results/step3c/count_error.csv`](../../Champion_Task/E7-results/step3c/count_error.csv): the fair-question mean error;
  - [`Champion_Task/L2-step4-results/full/no-options/count_error.csv`](../../Champion_Task/L2-step4-results/full/no-options/count_error.csv) and [`tests.csv`](../../Champion_Task/L2-step4-results/full/no-options/tests.csv): counting with no options (exact, within 1, median and mean error, the snapped 35.6% against the rule's 40.9%);
  - [`Champion_Task/L2-step5-results/b-full/L2S5B/summary.json`](../../Champion_Task/L2-step5-results/b-full/L2S5B/summary.json): the reinforcement-learning row.
- **Check the words too:** does any sentence claim more than the files show? For example, the pattern questions are the ones whose largest option is above 20, and the claim is that the middle option is always right on those.
- **Send back:** one line per problem (place, what it says, what it should say, the file that shows it), or "no problems found". Don't edit the paper's files.

## 2. Check the slides' and posters' numbers (only if Abrar sends them today)

- The slides and posters may get their final update today, which would replace the "[Fine-tune: 5 Dec]" lines you found with the drone result.
- **If Abrar sends you the rebuilt files,** check every number on them against the paper, especially the drone (section 6, table 5) and counting (table 3) numbers, within an hour of getting them. Same format as above.
- If nothing comes, nothing to do.

## When Abrar sends a paper section

If Abrar sends you a new section, check the parts in your area within an hour: drone transfer (RescueNet) and counting, including the count ranges. Same format.
