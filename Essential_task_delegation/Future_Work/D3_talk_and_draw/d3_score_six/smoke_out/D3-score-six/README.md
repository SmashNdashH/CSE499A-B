# D3: the 3B that answers and draws (d3-talk-draw) and today's 3B (c) on the benchmark (SMOKE TEST)

`Qwen/Qwen2.5-VL-3B-Instruct` with each adapter (`AbrarAlam/disasterm3-qwen25vl3b-l2/<3B>/final`) merged in, on the benchmark's optical questions of the six tasks, with L0 step 2's prompts and scorer, greedy, images at most 602,112 pixels. Step 3's reason for the winner: D3's rule 1 (17 Dec): the 3B that answers and draws, beside today's 3B (c). The runner-up was scored after the choice, so it couldn't change it.

**The overflow fix (23 Nov):** `visual.blocks.31.mlp.down_proj` runs in fp32 and the vision part under fp16 autocast, as in training. Overflowed answers: D3, answers and draws 0, today's 3B 0 (the first full run, without the fix: 327 for (c)).

## Accuracy (%)

| task   |   questions |   3B_d3-talk-draw_% |   3B_c_% |   new_7B_full_% |   base_7B_paper_% |
|:-------|------------:|--------------------:|---------:|----------------:|------------------:|
| DTR    |           7 |               28.57 |    28.57 |           76.77 |              66.6 |
| BBR    |           7 |                0    |    14.29 |           19.99 |               4.7 |
| BDC    |           7 |               28.57 |    28.57 |           30.31 |              34.2 |
| DRE    |           7 |               42.86 |    42.86 |           33.03 |              29.3 |
| DSR    |           7 |               42.86 |    42.86 |           40.46 |              28.3 |
| ORR    |           7 |               14.29 |    42.86 |           34.62 |              23.9 |

The new 7B's numbers are at full size (1036 px); the 3Bs read their training size. The base 7B's are the DisasterM3 paper's (Table 2).

## Building counting, beside accuracy

- D3, answers and draws (d3-talk-draw): accuracy 28.57%; median count error 17.2% (the chosen option's value against the true count), on the 100.0% answered with one option.
- today's 3B (c): accuracy 28.57%; median count error 17.2% (the chosen option's value against the true count), on the 100.0% answered with one option.
- The rule that never sees the image: 85.71%. Accuracy on these options can't show that a model counts well; `l2-step4b-clean-and-options-check.ipynb` tests it on the questions whose options don't give the answer away.

## Files

- `results.csv`, `per_question.csv`, `answers.jsonl` (every answer), `config.json`
