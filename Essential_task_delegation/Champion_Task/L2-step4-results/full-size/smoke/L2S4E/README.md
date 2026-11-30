# L2 step 4e: the 3B (c) at full photo size, in fp16 and in 4 bits (SMOKE TEST)

`Qwen/Qwen2.5-VL-3B-Instruct` with the adapter `AbrarAlam/disasterm3-qwen25vl3b-l2/c/final` merged in, on the benchmark's optical questions of the six tasks, with L0 step 2's prompts and scorer, greedy, images at most 12,845,056 pixels (a 1024 px photo at 1036 px, as the 7Bs read it; the 3B was trained at most 602,112). Two copies at once, one per T4: fp16, and 4 bits (NF4) quantised from the same merged weights.

**The overflow fix (23 Nov):** `visual.blocks.31.mlp.down_proj` runs in fp32 and the vision part under fp16 autocast, as in training. Overflowed answers: the 3B (c) in fp16 0, the 3B (c) in 4 bits 0 (the first full run, without the fix: 327 for (c)).

## Accuracy (%)

| task   |   questions |   3B_c_fp16_% |   3B_c_nf4_% |   new_7B_full_% |   base_7B_paper_% |
|:-------|------------:|--------------:|-------------:|----------------:|------------------:|
| DTR    |           7 |         14.29 |        14.29 |           76.77 |              66.6 |
| BBR    |           7 |         14.29 |         0    |           19.99 |               4.7 |
| BDC    |           7 |         28.57 |        28.57 |           30.31 |              34.2 |
| DRE    |           7 |         42.86 |        42.86 |           33.03 |              29.3 |
| DSR    |           7 |         57.14 |        42.86 |           40.46 |              28.3 |
| ORR    |           7 |         42.86 |        57.14 |           34.62 |              23.9 |

Every model here reads full-size photos: the new 7B (L0 step 2) and both copies of the 3B. The base 7B's are the DisasterM3 paper's (Table 2).

## Building counting, beside accuracy

- the 3B (c) in fp16 (c_fp16): accuracy 28.57%; median count error 17.2% (the chosen option's value against the true count), on the 100.0% answered with one option.
- the 3B (c) in 4 bits (c_nf4): accuracy 28.57%; median count error 17.2% (the chosen option's value against the true count), on the 100.0% answered with one option.
- The rule that never sees the image: 85.71%. Accuracy on these options can't show that a model counts well; `l2-step4b-clean-and-options-check.ipynb` tests it on the questions whose options don't give the answer away.

## Files

- `results.csv`, `per_question.csv`, `answers.jsonl` (every answer), `config.json`
