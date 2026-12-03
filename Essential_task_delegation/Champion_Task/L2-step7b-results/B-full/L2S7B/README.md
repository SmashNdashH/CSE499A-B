# L2 step 7b, run B: no photo

7b_no_photo: each model answers the benchmark's 10,675 optical questions with L2 step 4's prompts and scorer, its photos taken out (L2 step 7's run 1), fp16, greedy. Mean of six: {'7b_no_photo': 17.62}. Fair building counting: {'7b_no_photo': 48.55, 'blind rule': 40.91}. Empty answers: {'7b_no_photo': 0}.

## Accuracy (%)

| task   |   questions |   7b_no_photo_% |
|:-------|------------:|----------------:|
| DTR    |         353 |           24.08 |
| BBR    |        2006 |            5.43 |
| BDC    |        3583 |           38.1  |
| DRE    |        1868 |           21.63 |
| DSR    |        2007 |           14.3  |
| ORR    |         858 |            2.21 |

The comparison with our 3B (c) without photos (L2 step 7) and the reading rule are on the PC.

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
