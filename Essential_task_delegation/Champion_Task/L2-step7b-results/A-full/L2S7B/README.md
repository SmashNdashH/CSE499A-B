# L2 step 7b, run A: no photo

3b_b_no_photo, 3b_untrained_no_photo: each model answers the benchmark's 10,675 optical questions with L2 step 4's prompts and scorer, its photos taken out (L2 step 7's run 1), fp16, greedy. Mean of six: {'3b_b_no_photo': 15.27, '3b_untrained_no_photo': 13.55}. Fair building counting: {'3b_b_no_photo': 30.22, '3b_untrained_no_photo': 34.67, 'blind rule': 40.91}. Empty answers: {'3b_b_no_photo': 0, '3b_untrained_no_photo': 0}.

## Accuracy (%)

| task   |   questions |   3b_b_no_photo_% |   3b_untrained_no_photo_% |
|:-------|------------:|------------------:|--------------------------:|
| DTR    |         353 |             22.95 |                     20.4  |
| BBR    |        2006 |              7.83 |                      1    |
| BDC    |        3583 |             20.51 |                     30.34 |
| DRE    |        1868 |             28.43 |                     21.84 |
| DSR    |        2007 |              6.88 |                      2.39 |
| ORR    |         858 |              5.01 |                      5.36 |

The comparison with our 3B (c) without photos (L2 step 7) and the reading rule are on the PC.

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
