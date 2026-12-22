# B6: the two-skill 3B (b6b-two-skill) and today's 3B (c) on the benchmark (SMOKE TEST)

`Qwen/Qwen2.5-VL-3B-Instruct` with each adapter (`AbrarAlam/disasterm3-qwen25vl3b-l2/<3B>/final`) merged in, on the benchmark's optical questions of the six tasks, with L0 step 2's prompts and scorer, greedy, images at most 602,112 pixels. Step 3's reason for the winner: B6b's pre-registered score (17 Dec): the two-skill 3B beside today's 3B (c). The runner-up was scored after the choice, so it couldn't change it.

**The overflow fix (23 Nov):** `visual.blocks.31.mlp.down_proj` runs in fp32 and the vision part under fp16 autocast, as in training. Overflowed answers: B6, two skills 0, today's 3B 0 (the first full run, without the fix: 327 for (c)).

## Accuracy (%)

| task   |   questions |   3B_b6b-two-skill_% |   3B_c_% |   new_7B_full_% |   base_7B_paper_% |
|:-------|------------:|---------------------:|---------:|----------------:|------------------:|
| DTR    |           7 |                28.57 |    28.57 |           76.77 |              66.6 |
| BBR    |           7 |                14.29 |    14.29 |           19.99 |               4.7 |
| BDC    |           7 |                28.57 |    28.57 |           30.31 |              34.2 |
| DRE    |           7 |                42.86 |    42.86 |           33.03 |              29.3 |
| DSR    |           7 |                57.14 |    42.86 |           40.46 |              28.3 |
| ORR    |           7 |                28.57 |    42.86 |           34.62 |              23.9 |

The new 7B's numbers are at full size (1036 px); the 3Bs read their training size. The base 7B's are the DisasterM3 paper's (Table 2).

## Building counting, beside accuracy

- B6, two skills (b6b-two-skill): accuracy 28.57%; median count error 18.5% (the chosen option's value against the true count), on the 100.0% answered with one option.
- today's 3B (c): accuracy 28.57%; median count error 17.2% (the chosen option's value against the true count), on the 100.0% answered with one option.
- The rule that never sees the image: 85.71%. Accuracy on these options can't show that a model counts well; `l2-step4b-clean-and-options-check.ipynb` tests it on the questions whose options don't give the answer away.

## Files

- `results.csv`, `per_question.csv`, `answers.jsonl` (every answer), `config.json`

## B6b rule

```json
{
 "part1": {
  "six_task_mean_%": {
   "b6b-two-skill": 33.33,
   "c": 33.34
  },
  "stored_3b_c_%": 43.74,
  "pooled_correct": {
   "b6b-two-skill": 14,
   "c": 14
  },
  "questions": 42,
  "only_b6_right": 1,
  "only_c_right": 1,
  "mcnemar_p": 1.0,
  "passes": true,
  "mean_answer_words": {
   "b6b-two-skill": 1.57,
   "c": 1.5
  },
  "answers_over_5_words": {
   "b6b-two-skill": 0,
   "c": 0
  }
 },
 "part2": {
  "explanations": 5,
  "image_missing": 0,
  "fact_check_passed": 2,
  "by_task": {
   "Building Damage Counting": "0 of 1",
   "Disaster Bearing Bodies Recognition": "0 of 1",
   "Disaster Scene Recognition": "1 of 1",
   "Disaster Type Recognition": "0 of 1",
   "relational reasoning": "1 of 1"
  },
  "teacher_7b_pass_rate_%": 79.7,
  "names_hidden_source": 0,
  "rule_hidden_source_at_most_2": true,
  "b6_named_hidden_source": 23
 }
}
```

Part 2's human check: read `explanations_review.csv` and fill `human_faithful`.
