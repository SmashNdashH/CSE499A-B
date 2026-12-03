# The local helper's grading check (reference, 3 Dec)

For the check in [Aryan's app brief](../../../../Aryan_Task/T3_App_Brief.md), section 4. The pairs are the 8 of L3 step 8 ([per_pair.csv](../../../L3-results/step8/per_pair.csv)), all from the 2,007 test pairs.

- `reference_grades.csv`: every SAM 3 outline of those pairs (the GPU's, from E7 step 2's `sam3_pre_grid2.zip`; 249 outlines), with its grade by the adopted rule. The rule is the three step-9 graders' log-probabilities from [instances_test_step9.csv](../step9/instances_test_step9.csv), plus each grader's biases from [calibration.json](../step9/calibration.json), softmax, averaged, and the largest of intact, damaged, destroyed and none ([r16c-step9-compare.ipynb](../../../r16c-step9-compare.ipynb), cell 3). `margin` is the gap between the two largest probabilities; the smallest is 0.0019.
- `reference_counts.csv`: the grades counted per pair, with the number of outlines SAM 3 found on the GPU and, in L3 step 8, on the CPU (equal on 6 of the 8).

The helper's grading, fed the GPU outlines, must give every outline this grade. The photos and the GPU outlines are in the private Kaggle dataset `abrarmohammedtanzim/t3-helper-models` (version 2, `helper_check_8_photos.zip`).
