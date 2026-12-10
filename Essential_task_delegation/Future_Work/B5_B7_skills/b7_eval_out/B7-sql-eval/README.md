# H2b: graded test of the SQL agent

297 items: 261 answerable (29 questions, 3 phrasing(s), up to 3 images each) and 36 unanswerable. Table: H2's `buildings.sqlite` (117,687 buildings in 2,652 images).

## Decision

Pass = answerable test-suite accuracy of at least 90% and RS(10) above 0.

- VL-3B+B7-SQL-Gate5 nf4: test-suite accuracy 59.8% [46.0, 73.6], RS(10) -105.7, unanswerable refused 83.3%: FAIL

- Benchmark counting questions use the fixed query, not a model, whatever happens below.
- **Current system:** our-7B nf4 was not run.
- **Final low-resource system (provisional):** VL-3B nf4 was not run.
- **Fallback:** no separate model passes either (or none was run): ship fixed queries only, no free-form questions.

## Accuracy and reliability

| config                 |   ts_acc_% | ts_acc_ci95   |   ex_real_acc_% |   first_try_ts_acc_% |   unseen_acc_% |   all_phrasings_right_% |   wrong_% |   refused_% |   failed_% |   unanswerable_refused_% |   RS10 | RS10_ci95       | passes   |
|:-----------------------|-----------:|:--------------|----------------:|---------------------:|---------------:|------------------------:|----------:|------------:|-----------:|-------------------------:|-------:|:----------------|:---------|
| VL-3B+B7-SQL-Gate5 nf4 |       59.8 | [46.0, 73.6]  |              64 |                 59.8 |           52.2 |                    41.4 |      16.9 |           0 |       23.4 |                     83.3 | -105.7 | [-203.1, -26.4] | False    |

- `ts_acc_%`: test-suite accuracy on the answerable items: the final query matches the reference on all five versions of the table, with a 95% cluster-bootstrap interval.
- `ex_real_acc_%`: the same, on the real table alone. The gap to `ts_acc_%` is answers right by chance.
- `first_try_ts_acc_%`: before any retry. `unseen_acc_%`: question types no prompt example shows.
- `all_phrasings_right_%`: instances answered correctly in all three phrasings.
- `wrong_%`, `refused_%`, `failed_%`: the answerable items' outcomes (a query still failing after the retries counts as a refusal in RS).
- `RS10`: reliability score over all items: +1 right answer or refusal of an unanswerable question, 0 refusal of an answerable one, -10 wrong answer or answer to an unanswerable question.

## Memory and speed

| config                 |   footprint_gb |   extra_memory_gb |   peak_gb_one_at_a_time |   latency_median_s |   latency_p90_s |   tokens_per_s |   batch_agreement |   batch_size_used |
|:-----------------------|---------------:|------------------:|------------------------:|-------------------:|----------------:|---------------:|------------------:|------------------:|
| VL-3B+B7-SQL-Gate5 nf4 |           2.35 |              2.35 |                    2.67 |               6.01 |             8.9 |            7.1 |                 1 |                16 |

- `extra_memory_gb`: what the model adds to the deployed system (a VLM the system already runs adds nothing).
- Latency and peak memory: one question at a time, as deployed, on a T4.

## By question group (test-suite accuracy, %)

| group               |   items |   VL-3B+B7-SQL-Gate5 nf4 |
|:--------------------|--------:|-------------------------:|
| area                |      36 |                     94.4 |
| combined            |      18 |                     33.3 |
| count               |      27 |                     88.9 |
| distance            |      27 |                     70.4 |
| no destroyed nearby |       9 |                     11.1 |
| pairwise            |      18 |                     27.8 |
| percentage          |      18 |                     83.3 |
| position            |      27 |                      0   |
| ranking             |      27 |                     51.9 |
| size threshold      |      18 |                     83.3 |
| total               |      18 |                     83.3 |
| yes/no              |      18 |                     44.4 |

## By phrasing (%)

|                 |   VL-3B+B7-SQL-Gate5 nf4 |
|:----------------|-------------------------:|
| plain           |                     63.2 |
| responder words |                     50.6 |
| indirect        |                     65.5 |

## Unanswerable questions refused (%)

| qid   |   VL-3B+B7-SQL-Gate5 nf4 |
|:------|-------------------------:|
| U1    |                    100   |
| U10   |                    100   |
| U11   |                     33.3 |
| U12   |                    100   |
| U2    |                    100   |
| U3    |                    100   |
| U4    |                    100   |
| U5    |                     66.7 |
| U6    |                     33.3 |
| U7    |                    100   |
| U8    |                     66.7 |
| U9    |                    100   |

## Notes

- The question bank, the prompt (`prompt.txt`) and the decision rule were fixed before any run.
- Every model decodes greedily with no repetition penalty.
- Batched replies matched one-at-a-time replies on 100% to 100% of the check items; a configuration below 90% would have been decoded one at a time.
- Versions of the table left out as ambiguous (ties, thresholds, midlines): 1.
- The base VL-3B stands in for the distilled 3B, which doesn't exist yet: re-run on it after L2.

## References

Zhong, Yu & Klein, EMNLP 2020 (test-suite accuracy); Lee et al. 2024, TrustSQL, and the EHRSQL 2024 shared task (reliability score); Chang et al., ICLR 2023, Dr.Spider (paraphrase robustness); Gao et al., VLDB 2024, DAIL-SQL, and Rajkumar et al. 2022 (prompt representation); Chen et al., ICLR 2024, Self-Debugging (retries with execution feedback); Hui et al. 2024, Qwen2.5-Coder.

## Files

`summary.csv`, `by_group.csv`, `by_phrasing.csv`, `by_unanswerable.csv`, `pairwise.csv`, `graded.csv` (one row per configuration and item), `items.csv`, `gold.json`, `answers.jsonl` (every reply and attempt), `runs.jsonl`, `prompt.txt`, `decision.md`, `config.json`