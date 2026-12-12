# D1b: do the VLM-encoder graders beat E9?

From `d1b-compare.ipynb` on the PC (a copy of step 9's comparison), with D1b's grades from Kaggle. The rule and the expectation were fixed in the D1b notebook's first cell before the run.

**Verdict: E9 stays: neither D1b nor E9 + D1b beats it by 0.005 on validation.**

## On the 605 clean validation pairs, in the hybrid map

```
                                   map  graders  destroyed_iou   miou  building_iou  destroyed_recall  destroyed_precision  sharper_photos_destroyed_iou  gain_over_E9
D1b head seed 42 alone (reported only)        1         0.3288 0.5835        0.6821            0.4579               0.5385                        0.2170       -0.0617
D1b head seed 43 alone (reported only)        1         0.3373 0.5843        0.6830            0.4606               0.5575                        0.2302       -0.0532
D1b head seed 44 alone (reported only)        1         0.3404 0.5851        0.6823            0.4691               0.5536                        0.2386       -0.0501
                                    E9        3         0.3905 0.6008        0.6829            0.5533               0.5703                        0.3449        0.0000
                                   D1b        3         0.3380 0.5854        0.6832            0.4622               0.5572                        0.2320       -0.0525
                              E9 + D1b        6         0.3848 0.5998        0.6836            0.5263               0.5886                        0.3296       -0.0057
```

## Expectation

```
                      expectation (fixed before the run)   met                 result
        each head's held-out mean grade IoU 0.58 to 0.64  True 0.6213, 0.6254, 0.6179
                    D1b alone on validation 0.32 to 0.38  True                 0.3380
                   E9 + D1b on validation 0.375 to 0.395  True                 0.3848
D1b alone within 0.02 of E9 (then D1b is likely to pass) False                -0.0525
```
