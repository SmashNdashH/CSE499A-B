# D1c: do the VLM-encoder graders beat E9?

From `d1c-compare.ipynb` on the PC (a copy of step 9's comparison), with D1c's grades from Kaggle. The rule and the expectation were fixed in the D1c notebook's first cell before the run.

**Verdict: E9 stays: neither D1c nor E9 + D1c beats it by 0.005 on validation.**

## On the 605 clean validation pairs, in the hybrid map

```
                                   map  graders  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  sharper_photos_destroyed_iou  gain_over_E9
D1c head seed 42 alone (reported only)        1         0.3178 0.5812        0.6817            0.4306               0.5482                        0.1873       -0.0727
D1c head seed 43 alone (reported only)        1         0.3170 0.5790        0.6824            0.4239               0.5570                        0.1820       -0.0735
D1c head seed 44 alone (reported only)        1         0.3170 0.5807        0.6821            0.4189               0.5658                        0.1784       -0.0735
                                    E9        3         0.3905 0.6008        0.6829            0.5533               0.5703                        0.3449        0.0000
                                   D1c        3         0.3164 0.5804        0.6823            0.4222               0.5580                        0.1799       -0.0741
                              E9 + D1c        6         0.3717 0.5959        0.6834            0.4979               0.5945                        0.2992       -0.0188
```

## Expectation

```
                                                expectation (fixed before the run)   met                 result
each head's held-out mean grade IoU within 0.01 of D1a's 0.5742 (0.5642 to 0.5842) False 0.5912, 0.5864, 0.5875
                                              D1c alone on validation 0.33 to 0.38 False                 0.3164
                                             E9 + D1c on validation 0.385 to 0.400 False                 0.3717
                          D1c alone within 0.02 of E9 (then D1b is likely to pass) False                -0.0741
```
