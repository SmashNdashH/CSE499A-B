# L3 step 7: our 7B in 4 bits on the benchmark, part A (SMOKE TEST)

`AbrarAlam/disasterm3-qwen2.5vl7b-l0s2-mergedFP` in 4 bits (NF4, quantised as it loads), on the benchmark's optical questions of BDC, BBR, with L0 step 2's prompts and scorer, greedy, photos at full size (at most 12,845,056 pixels), 2 copies, one per T4. Answers that are only exclamation marks (an overflow): 0.

## Accuracy (%)

| task   |   questions |   3B_7b_nf4_% |   new_7B_full_% |   base_7B_paper_% |
|:-------|------------:|--------------:|----------------:|------------------:|
| DTR    |           0 |           nan |           76.77 |              66.6 |
| BBR    |           5 |             0 |           19.99 |               4.7 |
| BDC    |           5 |            20 |           30.31 |              34.2 |
| DRE    |           0 |           nan |           33.03 |              29.3 |
| DSR    |           0 |           nan |           40.46 |              28.3 |
| ORR    |           0 |           nan |           34.62 |              23.9 |

`new_7B_full_%` is the same 7B in fp16 at full size (L0 step 2). The base 7B's are the DisasterM3 paper's (Table 2). Tasks of the other part are empty.

## Building counting, beside accuracy

- our 7B in 4 bits (7b_nf4): accuracy 20.0%; median count error 19.8% (the chosen option's value against the true count), on the 100.0% answered with one option.
- The rule that never sees the image: 80.0%. Accuracy on these options can't show that a model counts well; `l2-step4b-clean-and-options-check.ipynb` tests it on the questions whose options don't give the answer away.

## Files

- `results.csv`, `per_question.csv`, `answers.jsonl` (every answer), `config.json`
