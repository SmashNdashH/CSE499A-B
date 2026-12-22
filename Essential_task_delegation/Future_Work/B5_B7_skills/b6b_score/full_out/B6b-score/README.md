# B6: the two-skill 3B (b6b-two-skill) and today's 3B (c) on the benchmark

`Qwen/Qwen2.5-VL-3B-Instruct` with each adapter (`AbrarAlam/disasterm3-qwen25vl3b-l2/<3B>/final`) merged in, on the benchmark's optical questions of the six tasks, with L0 step 2's prompts and scorer, greedy, images at most 602,112 pixels. Step 3's reason for the winner: B6b's pre-registered score (17 Dec): the two-skill 3B beside today's 3B (c). The runner-up was scored after the choice, so it couldn't change it.

**The overflow fix (23 Nov):** `visual.blocks.31.mlp.down_proj` runs in fp32 and the vision part under fp16 autocast, as in training. Overflowed answers: B6, two skills 0, today's 3B 0 (the first full run, without the fix: 327 for (c)).

## Accuracy (%)

| task   |   questions |   3B_b6b-two-skill_% |   3B_c_% |   new_7B_full_% |   base_7B_paper_% |
|:-------|------------:|---------------------:|---------:|----------------:|------------------:|
| DTR    |         353 |                62.61 |    62.04 |           76.77 |              66.6 |
| BBR    |        2006 |                17.15 |    16.65 |           19.99 |               4.7 |
| BDC    |        3583 |                52.53 |    49.79 |           30.31 |              34.2 |
| DRE    |        1868 |                47.86 |    46.63 |           33.03 |              29.3 |
| DSR    |        2007 |                34.78 |    35.38 |           40.46 |              28.3 |
| ORR    |         858 |                54.2  |    51.98 |           34.62 |              23.9 |

The new 7B's numbers are at full size (1036 px); the 3Bs read their training size. The base 7B's are the DisasterM3 paper's (Table 2).

## Building counting, beside accuracy

- B6, two skills (b6b-two-skill): accuracy 52.53%; median count error 0.0% (the chosen option's value against the true count), on the 99.9% answered with one option.
- today's 3B (c): accuracy 49.79%; median count error 5.4% (the chosen option's value against the true count), on the 99.9% answered with one option.
- The rule that never sees the image: 66.98%. Accuracy on these options can't show that a model counts well; `l2-step4b-clean-and-options-check.ipynb` tests it on the questions whose options don't give the answer away.

## Files

- `results.csv`, `per_question.csv`, `answers.jsonl` (every answer), `config.json`

## B6b rule

```json
{
 "part1": {
  "six_task_mean_%": {
   "b6b-two-skill": 44.85,
   "c": 43.74
  },
  "stored_3b_c_%": 43.74,
  "pooled_correct": {
   "b6b-two-skill": 4504,
   "c": 4364
  },
  "questions": 10675,
  "only_b6_right": 475,
  "only_c_right": 335,
  "mcnemar_p": 9.802166189989888e-07,
  "passes": true,
  "mean_answer_words": {
   "b6b-two-skill": 1.79,
   "c": 1.71
  },
  "answers_over_5_words": {
   "b6b-two-skill": 67,
   "c": 39
  }
 },
 "part2": {
  "explanations": 50,
  "image_missing": 0,
  "fact_check_passed": 31,
  "by_task": {
   "Building Damage Counting": "0 of 10",
   "Disaster Bearing Bodies Recognition": "8 of 10",
   "Disaster Scene Recognition": "10 of 10",
   "Disaster Type Recognition": "6 of 10",
   "relational reasoning": "7 of 10"
  },
  "teacher_7b_pass_rate_%": 79.7,
  "names_hidden_source": 0,
  "rule_hidden_source_at_most_2": true,
  "b6_named_hidden_source": 23
 }
}
```

Part 2's human check: read `explanations_review.csv` and fill `human_faithful`.
