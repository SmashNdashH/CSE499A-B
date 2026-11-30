# L3 step 7: our 7B in 4 bits on the benchmark's six tasks, against fp16

From `l3-step7-compare.ipynb` on the PC, from the two parts' saved answers (accounts 3 and 4, 30 Nov) and L0 step 2's fp16 answers. The rule and the expectation were fixed in `l3-step7-7b-4bit-benchmark.ipynb`'s first cell before the run.

**By the rule: not level with fp16.** Mean of six: fp16 39.20%, 4 bits 37.56% (-1.64 points); within 1 point: False; question by question over all six tasks, p = 3.5e-12 (beyond chance). Clean: 38.99% and 37.43%.

## By task

```
   task  questions  fp16_%  nf4_%  change_points  only_nf4_right  only_fp16_right      p  same_answer_%
    DTR        353   76.77  75.07          -1.70               4               10 0.1796           95.8
    BBR       2006   19.99  12.86          -7.13              68              211 0.0000           52.4
    BDC       3583   30.31  29.50          -0.81              92              121 0.0548           87.5
    DRE       1868   33.03  30.78          -2.25              36               78 0.0001           91.0
    DSR       2007   40.46  39.61          -0.85             112              129 0.3027           72.1
    ORR        858   34.62  37.53           2.91              46               21 0.0031           86.7
all six      10675   32.64  30.65          -1.99             358              570 0.0000           78.8
```

## Expectation against result

| expectation (30 Nov) | result | met |
|---|---|---|
| mean of six within 1 point of 39.20 | 37.56 (-1.64) | False |
| the same answer as fp16 on 80-90% of questions | 78.8% | False |
| no answer that is only exclamation marks | 0 | True |
| about 3-5 h per part with two copies | part A 4.59 h, part B 3.02 h | True |

Files: `by_task.csv`, `per_question.csv`, `summary.json`; each part's run in `../full-A/` and `../full-B/`.
