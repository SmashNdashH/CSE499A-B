# R16c steps 10 and 11: grading in 8 views, and a ConvNeXt grader, against today's grading (E9)

From `r16c-step10-11-compare.ipynb` on the PC (a copy of step 9's comparison), from saved files only: step 9's grades (`../../step9/step9/`), step 10's validation grades (`../../step10/step10/`; its test grading crashed, "Kernel died" in cell 9 after about 3 h, so it has no test file, and its label biases come from its cell 7's printed output), and step 11's three ConvNeXt-Tiny graders' grades (`../s42/`, `../s43/`, `../s44/`). The rules and expectations were fixed in each run's first cell before the run.

**Step 10 (8 views): E9 stays: E9-TTA does not beat it by 0.005 on validation.**

**Step 11 (ConvNeXt): E9 stays: neither E11 nor E9+E11 beats it by 0.005 on validation.**

## On the 605 clean validation pairs, in C4 (the U-Net on xBD photos, find-then-grade on the others)

E9: step 9's three ResNet-50 graders averaged (today). E9-TTA: the same three, each crop in 8 flips and turns, with new biases. E11: the three ConvNeXt graders averaged. E9+E11: all six averaged.

```
                                          map  graders  destroyed_iou   miou  building_iou  sharper_photos_destroyed_iou  gain_over_E9
ConvNeXt grader seed 42 alone (reported only)        1         0.3497 0.5910        0.6831                        0.2486       -0.0408
ConvNeXt grader seed 43 alone (reported only)        1         0.3608 0.5951        0.6830                        0.2793       -0.0297
ConvNeXt grader seed 44 alone (reported only)        1         0.3668 0.5941        0.6825                        0.2894       -0.0237
                                           E9        3         0.3905 0.6008        0.6829                        0.3449        0.0000
                                       E9-TTA        3         0.3865 0.6005        0.6831                        0.3330       -0.0040
                                          E11        3         0.3727 0.5975        0.6834                        0.2971       -0.0178
                                       E9+E11        6         0.3851 0.6013        0.6836                        0.3289       -0.0054
```

## The expectations, against the results

```
step                                      expectation (fixed before the run)   met                    result
both cell 2 reproduces every published score; E9 rebuilds to 0.3905 / 0.6008  True  checked in cells 2 and 4
  10 each grader's held-out grade IoU rises by 0.005 to 0.015 with the views False +0.0131, +0.0197, +0.0191
  10                         E9-TTA beats E9 on validation by 0.000 to 0.010 False                   -0.0040
  11                  each ConvNeXt grader's held-out grade IoU 0.62 to 0.65 False    0.6598, 0.6522, 0.6507
  11                                    E11 within ±0.01 of E9 on validation False                   -0.0178
  11                   E9+E11 beats E9 by 0.005 to 0.015 (the likelier pick) False                   -0.0054
```

Files: `candidates_validation.csv`, `expectation.csv`.
