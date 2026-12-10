# L0b step 2: the grader and L0b together

Made by [l0b-step2-grader-combination.ipynb](../../l0b-step2-grader-combination.ipynb), on your PC, from L0b's saved answers. The rules, the scoring, the criteria and the expectation were fixed in its first cell before scoring.

> **Note 10 Dec (audit fix D1):** the notebook's first cell calls L0b the 7B "with its upper vision blocks trained"; L0b's adapter covers all 32 vision blocks (0 to 31). The notebook is left as it ran.

> **Corrected 10 Dec (audit fix C4, recounted on the PC from `per_building.csv`):** Cell 2 turned 11 of the grader's 16 "not a building" answers into "destroyed", though Cell 0 says they stay as they are (wrong) under both rules. Following Cell 0, rule A gets **201** right (intact 76, damaged 40, destroyed 85), accuracy at real shares 70.4%, destroyed recall 0.85, F1 0.34, McNemar 19 against 30 (p = 0.15). The verdict is unchanged. `scores.csv` and the line below keep the run's original numbers.

- **Rule A: doesn't earn a confirmation run.** 207 right of 300 (grader 212; McNemar p = 0.5901); at real shares, accuracy 70.8% (grader 83.9%) and destroyed F1 0.35 (grader 0.61).
- **Rule B: doesn't earn a confirmation run.** 211 right of 300 (grader 212; McNemar p = 1.0); at real shares, accuracy 82.3% (grader 83.9%) and destroyed F1 0.59 (grader 0.61).

## Scores

```
method  right  intact_right  damaged_right  destroyed_right  accuracy_real_shares  destroyed_recall  destroyed_precision_real_shares  destroyed_f1_real_shares  only_rule_right  only_grader_right  mcnemar_p
grader    212            92             54               66                0.8389              0.66                            0.567                     0.610              NaN                NaN        NaN
   l0b    176            40             50               86                0.4458              0.86                            0.231                     0.364              NaN                NaN        NaN
rule_A    207            76             40               91                0.7079              0.91                            0.217                     0.350             25.0               30.0     0.5901
rule_B    211            92             40               79                0.8231              0.79                            0.471                     0.590             13.0               14.0     1.0000
```

Real class shares used: Intact 76.7%, Damaged 17.1%, Destroyed 6.3% (25,594 validation buildings).

Files: `per_building.csv` (each building's true class and the four answers), `scores.csv`.
