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
Planned 11 Dec 2026. D5a (the export) can run on a free Kaggle account now.
