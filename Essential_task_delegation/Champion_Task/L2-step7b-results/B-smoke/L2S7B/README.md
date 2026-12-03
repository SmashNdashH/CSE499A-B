# L2 step 7b, run B: no photo (SMOKE TEST)

7b_no_photo: each model answers the benchmark's 35 optical questions with L2 step 4's prompts and scorer, its photos taken out (L2 step 7's run 1), fp16, greedy. Mean of six: {'7b_no_photo': 10.32}. Fair building counting: {'7b_no_photo': np.float64(66.67), 'blind rule': np.float64(33.33)}. Empty answers: {'7b_no_photo': 0}.

## Accuracy (%)

| task   |   questions |   7b_no_photo_% |
|:-------|------------:|----------------:|
| DTR    |           5 |            0    |
| BBR    |           6 |            0    |
| BDC    |           7 |           28.57 |
| DRE    |           6 |           16.67 |
| DSR    |           6 |           16.67 |
| ORR    |           5 |            0    |

The comparison with our 3B (c) without photos (L2 step 7) and the reading rule are on the PC.

Files: `results.csv`, `per_question.csv`, `answers.jsonl`, `speed.json`.
