# D5. A grader that looks at its neighbours (a graph network over buildings)

Part of the D-track (11 Dec 2026, the supervisor's knowledge-graph question, second place it does real work). Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), section D.

## What
Each photo becomes a graph:
- **Nodes:** SAM 3's building outlines.
- **Node features:**
  - the three E9 graders' log-probabilities (or D1's features, if D1 passes);
  - area, shape (extent, elongation);
  - position.
- **Edges:** each outline's 8 nearest neighbours, and every pair within 64 px, with the distance and the direction as edge features.
- **Model:** a two-layer graph network (GraphSAGE-style mean aggregation, or attention as in GAT), written in plain PyTorch with `index_add_`, so no new package.
- **Output:** a correction added to each building's grader scores, so a building can borrow evidence from its neighbours.

## Why
- **Destroyed buildings cluster:** fire spreads, a quake's strongest shaking covers a district, a surge floods a strip.
- **Our graders that see more surroundings gained +0.010 destroyed IoU** on the test pairs (+0.0098; 95% interval +0.0013 to +0.0195), so context helps. A graph gives each building its neighbours' evidence at any distance, not only the 96 px around its crop.
- The supervisor asked about knowledge graphs. This is the spatial graph: it changes the map, not only the text.

## What it improves
- **Goal O1:** grading, the map's weak part (perfect grader 0.544 against 0.448).

## How
1. **D5a, export (Kaggle, about 2 GPU h):** a copy of step 9's notebook with the training removed.
   - Load E9's three graders from Hugging Face (`AbrarAlam/disasterm3-qwen25vl3b-l2/r16c-step9/grader_seed{42,43,44}.pth`).
   - Grade every SAM 3 outline of the 580 held-out training images (the graph network's training set; the graders never trained on them).
   - Write, for held-out, validation and test outlines: image, outline id, the three graders' log-probabilities, centroid (x, y), area, bounding box, the outline's main true class (held-out and validation), and the true pixels per class.
2. **D5b, the graph network (PC or Kaggle):**
   - train on the held-out graphs;
   - choose the epoch and the label biases on the validation graphs, as step 9 chose them on held-out buildings;
   - write `instances_val_d5.csv` and `instances_test_d5.csv` in step 9's format.
3. **Score:** with a copy of `Champion_Task/r16c-step9-compare.ipynb`, the candidate "E9 + D5".

## The rule, fixed before the run
Step 9's rule: on the 605 clean validation pairs, "E9 + D5" must beat E9's 0.3905 by at least 0.005 with mIoU at most 0.01 lower. Then the test pairs once (0.4477, redraw interval above 0; event interval and Turkey reported).

**Alternatives, and why not:**
- smoothing the grades by a majority of neighbours (E8 tried "the neighbours" without training; not adopted);
- a conditional random field: fixed pairwise weights where a network learns them.

## Expectation
- A small gain: +0.003 to +0.015 on validation, mostly on Turkey and wildfire photos.
- A risk of over-smoothing isolated destroyed buildings (watch destroyed recall).

## Compute and cost
| Stage | Estimate |
|---|---|
| D5a | about 2 GPU h |
| D5b | CPU (minutes per epoch: about 23,000 held-out buildings) |

## Risks and fallback
- **Leakage:** the graders must never have trained on the graph's training images. The 580 held-out images satisfy this (step 9's split); assert it in D5a.
- **Too few destroyed buildings in held-out images** (1,420): add class weights. If still unstable, report it and stop.

## Feeds
The CVPR version (a graph-based refinement, with its ablation), the paper's "what didn't work" if it fails.

## Related work
- **BLDNet:** a graph-network, semi-supervised building damage framework (Ismail and Awad, 2022, arXiv).
- **GraphSAGE** (Hamilton et al., NeurIPS 2017).
- **GAT** (Veličković et al., ICLR 2018).

## Status
- **D5a done (11 Dec, acc4, [`d5a_full_out/`](d5a_full_out/)):**
  - held-out: 23,645 outlines on 521 of the 580 held-out images;
  - validation: 26,834 outlines; E9's grades reproduce step 9's file exactly (26,834 of 26,834, largest difference 0.0);
  - test: 137,760 outline positions, every one matching a row of step 9's test file;
  - all outline maps are 1024 x 1024, so positions share one scale.
- **D5b built (11 Dec, PC), [`build_d5b_notebooks.py`](build_d5b_notebooks.py):**
  - [`d5b-graph-grader.ipynb`](d5b-graph-grader.ipynb) trains three seeds and a no-edges ablation. Node features: E9's calibrated log-probabilities, size and shape, and the photo's average grade. Edges: 8 nearest neighbours plus every outline within 64 px.
  - [`d5-compare.ipynb`](d5-compare.ipynb) is step 9's comparison, copied with its first two cells unchanged; it applies the rule above.
  - **One change from "How" step 2, in the safer direction:** each seed's epoch and biases are picked on 20% of the held-out images, not on the validation graphs. Validation stays a fair comparison, because E9's biases also came from held-out images.
- **D5b result (11 Dec, PC; [`d5b_out/`](d5b_out/), [`d5_compare_out/README.md`](d5_compare_out/README.md)): fails, E9 stays; the test pairs were not used.**
  - **Training:** 417 photos (18,851 outlines: 13,359 intact, 2,818 damaged, 1,214 destroyed, 1,460 none), 6 networks in 6.1 min on the CPU. On the 104 pick photos the mean grade IoU rose from E9's 0.654 to 0.698, 0.706 and 0.708 (seeds 42, 43, 44). That is optimistic: each seed's epoch and biases were chosen on those photos.
  - **Before scoring:** the comparison rebuilt all 13 published scores (cell 2) and E9's 0.3905.
  - **On the 605 clean validation pairs, in C4:**

    | Map | Destroyed IoU | mIoU | Destroyed recall | Destroyed precision | Sharper photos | Turkey |
    |---|---|---|---|---|---|---|
    | E9 | 0.3905 | 0.6008 | 0.553 | 0.570 | 0.3449 | 0.3954 |
    | E9 + D5 | 0.3722 (-0.018) | 0.5962 | 0.490 | 0.607 | 0.2976 | 0.3457 |
    | D5 without edges (reported only) | 0.3745 (-0.016) | 0.5973 | 0.487 | 0.619 | 0.3006 | 0.3493 |

  - **Against the expectation** (+0.003 to +0.015, mostly on Turkey and wildfire): not met. The change is -0.018, and Turkey falls most (-0.050).
  - **What it shows:**
    - the network calls fewer buildings destroyed (recall -0.063, precision +0.037): the over-smoothing risk named above;
    - the version without edges does about the same, so the neighbours add nothing beyond the photo's average grade;
    - the gain on held-out training photos doesn't carry over to the validation events (a shift between events, as in the dataset limits of [Research_Directions §9b](../../Research_Directions_Beyond_Finetuning.md)).
  - **What could still be tried (not planned):** train on graphs from more events (the graders would need cross-fitting on the training images so every image gets an unbiased grade), or add the graph only as an input to the grader rather than as a correction after it. **For the paper:** a negative result for spatial graph refinement on top of strong per-building graders.
