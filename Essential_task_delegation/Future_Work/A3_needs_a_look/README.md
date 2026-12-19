# A3. "Needs a look": mark the buildings the three graders disagree on

Future-work item A3 of [`Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md). Run on this PC, CPU only, 9 Dec 2026. No model is trained or run; only saved outputs are read.

## What

In find-then-grade, SAM 3 draws an outline around each building it finds. Then three graders label each outline. Each grader is a Siamese ResNet-50 that compares the before and after crops (with 96 px of surroundings). Its labels are intact, damaged, destroyed or not a building. The final map averages the three graders' probabilities and takes the top label. That is the grading of the final hybrid map.

This item marks a building "needs a look" when the graders are unsure about it. It then measures how often marked ("unsure") and unmarked ("sure") buildings are graded right.

## Why

- It is a locked design pick that was never built: `T3_Website_v2/DESIGN_DECISIONS.md`, SDN-3, pick 3.1. An unsure building is drawn faded, with a dashed outline and a "needs a look" note. Diagonal stripes already mean "destroyed", so stripes are not used.
- People on the ground get a short list of buildings to check first, instead of one map that looks equally sure everywhere.
- Goals: the damage map (O1) and the one offline system (O3).

## What it improves

- The map shows its own doubt per building, not only per photo.
- The paper gets one measured sentence: how often sure and unsure buildings are graded right.

## How

Script: [`needs_a_look.py`](needs_a_look.py). Run from `Essential_task_delegation/Champion_Task`:

```
D:\CSE499AB_project\cse499\Scripts\python.exe ..\Future_Work\A3_needs_a_look\needs_a_look.py            (validation)
D:\CSE499AB_project\cse499\Scripts\python.exe ..\Future_Work\A3_needs_a_look\needs_a_look.py --test     (test, once)
```

**Inputs, all already on this PC:**
- The three graders' scores for every SAM 3 outline: `Champion_Task/R16c-results/step9/step9/instances_val_step9.csv` (26,834 validation outlines) and `instances_test_step9.csv` (137,760 test outlines).
- Their label biases: `R16c-results/step9/step9/calibration.json`.
- The true pixels under each outline, per class: `R16c-results/step5/instances_val.csv` (validation) and `E7-results/step2/instances_test.csv` (test). So no masks need fetching.
- The 605 clean validation pairs, built as in `r16c-step9-compare.ipynb`: the images of `E5-results/step2/per_image_counts.csv` minus the leaked ones in `E5-results/step1/val_train_leaks_hash.csv`.
- The 2,007 clean test pairs: `test_pairs.csv` inside `E7-inputs/e7-inputs.zip`.

**Steps:**
1. Each grader's probabilities: its saved log-probabilities plus its label biases, then softmax. This is the code of `r16c-step9-compare.ipynb`, cell 3.
2. Check first: the script rebuilds the final map's published validation score (destroyed IoU 0.3905 in the hybrid; 0.3449 on the sharper, non-xBD photos). It stops if either is off by more than 0.0005.
3. Per outline: each grader's top label; the averaged probabilities; the map's label (the averaged top label); the averaged top probability.
4. The true label of an outline: the class most of its true pixels have, background included; background means "not a building". This is the label the graders were trained to give (`r16c-step5-grader-on-sam3-outlines.ipynb`, first cell; the audit re-check of 9 Dec, A4).
5. "Graded right" = the map's label equals the true label.
6. **The marking rule.** An outline is unsure when the three graders' top labels are not all the same, or when the averaged top probability is below a threshold t.
7. **Choosing t, on validation only, without the true labels.** t is the largest value on the grid 0.40, 0.45, ..., 0.90 whose share of marked outlines, on all outlines of the 605 clean validation pairs, is at most 25%. If no grid value stays at or under 25%, there is no threshold: disagreement alone marks. The true labels are not read to choose t, so the validation numbers are not tuned to the answer. The 25% cap is a workload choice: at most about one building in four to check.
8. Report, on validation: share marked; accuracy of sure and of unsure outlines; the gap. Interval: 10,000 redraws of the 605 pairs with replacement (seed 0, as E7 step 2b), and 10,000 redraws of the events (pairs from one event are not independent; as in the audit re-check of 9 Dec).
9. Breakdowns, reported only: xBD photos, sharper (non-xBD) photos, the Turkey earthquake, and "drawn buildings" (outlines the map does not call "not a building", the only ones a site visitor sees). Also every grid value of t and disagreement alone, reported only.
10. Test, once, after this README froze the rule: the same rule and the same t on the 2,007 clean test pairs. Nothing is chosen on test.

## Expectation before the run

Fixed before the script ran.

**Pass rule** (the marking ships only if all hold):
1. On all SAM 3 outlines of the 605 clean validation pairs, the accuracy of sure outlines minus that of unsure outlines is above 0.
2. The low end (2.5%) of the gap over 10,000 redraws is above 0, both when redrawing pairs and when redrawing events.
3. At most one outline in three is marked.

If rule 1 or 2 fails, the marking is not shipped. If only rule 3 fails, the marking is not shipped as is; a stricter rule would need a new, written choice on validation.

**Expected numbers:**
- Disagreement alone marks 10% to 20% of outlines; the threshold takes the total to the 25% cap.
- The map's label is right on about 65% to 75% of outlines overall.
- Sure outlines: 75% to 85% right. Unsure outlines: 40% to 55% right. Gap: 20 to 40 points. All three rules pass.
- Sharper (non-xBD) photos: more marked (30% to 45%) and lower accuracy in both groups.
- Test, once: the gap within 5 points of validation's.

## Actual result against the expectation

**Verdict: the marking passes all three rules. Ship it.**

The check came first and passed: the rebuilt final map gives destroyed IoU 0.3905 on validation (published 0.3905) and 0.3449 on the sharper photos (published 0.3449).

**The rule, as chosen on validation:** a building needs a look when the three graders' top labels are not all the same, or when their averaged top probability is below **0.80**. The next grid value, 0.85, would mark 28.1%, over the 25% cap.

**Validation** (605 clean pairs; 26,175 SAM 3 outlines on the 539 pairs that have any. The 26,834 rows of the step 9 file include 40 pairs that leak from training.)

| Group | Outlines | Marked | Right overall | Right if sure | Right if unsure | Gap | 95% interval, pairs | 95% interval, events | Wrong ones marked |
|---|---|---|---|---|---|---|---|---|---|
| **All outlines** | 26,175 | **23.4%** | 84.0% | **91.8%** | **58.5%** | **33.3 points** | 31.5 to 35.2 | 31.3 to 35.3 (24 events) | 60.7% |
| Drawn buildings (map label not "not a building") | 25,286 | 21.6% | 84.8% | 91.9% | 59.2% | 32.7 | 30.5 to 34.8 | 30.5 to 35.3 | 58.0% |
| xBD photos | 19,740 | 24.6% | 83.7% | 91.8% | 58.8% | 33.1 | 31.0 to 35.1 | 31.0 to 35.5 | 62.2% |
| Sharper (non-xBD) photos | 6,435 | 19.8% | 84.8% | 91.6% | 57.2% | 34.4 | 29.8 to 39.1 | 10.3 to 35.8 (8 events) | 55.8% |
| Turkey earthquake | 5,588 | 17.5% | 89.3% | 95.1% | 61.8% | 33.4 | 28.0 to 38.7 | one event | 62.4% |
| Map says intact | 20,865 | 17.6% | 87.5% | 92.9% | 62.4% | 30.5 | 27.1 to 33.9 | 26.6 to 34.9 | 53.0% |
| Map says damaged | 3,369 | 40.5% | 76.4% | 89.2% | 57.5% | 31.7 | 26.1 to 37.1 | 25.2 to 39.4 | 72.9% |
| Map says destroyed | 1,052 | 39.0% | 59.0% | 73.7% | 36.1% | 37.6 | 22.9 to 51.8 | 20.0 to 51.3 | 60.8% |
| Map says not a building | 889 | 75.7% | 60.3% | 84.3% | 52.6% | 31.7 | 23.3 to 38.3 | 21.0 to 41.1 | 90.4% |

"Wrong ones marked": of the outlines the map grades wrong, the share the rule marks.

**Test, once, after the rule was frozen** (2,007 clean pairs, 137,760 outlines on 1,887 of them). This is one more use of the test set. Nothing was chosen on it; t = 0.80 came from validation. The script refuses a second test run.

| Group | Marked | Right if sure | Right if unsure | Gap | 95% interval, pairs | 95% interval, events | Wrong ones marked |
|---|---|---|---|---|---|---|---|
| **All outlines** | **26.7%** | **92.0%** | **62.8%** | **29.2 points** | 28.2 to 30.3 | 25.6 to 33.5 (28 events) | 62.8% |
| Drawn buildings | 25.1% | 92.1% | 64.2% | 27.9 | 26.7 to 29.0 | 24.0 to 33.5 | 60.3% |
| Sharper (non-xBD) photos | 26.2% | 89.4% | 60.2% | 29.2 | 27.4 to 31.0 | 11.2 to 34.3 (9 events) | 57.1% |
| Map says destroyed | 28.6% | 80.8% | 39.2% | 41.6 | 35.8 to 47.2 | 23.2 to 57.9 | 56.0% |

All rows: [`test_results.csv`](test_results.csv).

**Against the expectation:**

| Expected before the run | Result | Met |
|---|---|---|
| Pass rule 1: gap above 0 | 33.3 points | yes |
| Pass rule 2: low end of the interval above 0, by pairs and by events | 31.5 and 31.3 points | yes |
| Pass rule 3: at most one outline in three marked | 23.4% | yes |
| Disagreement alone marks 10% to 20% | 15.3% | yes |
| The threshold takes the total to the 25% cap | 23.4% at t = 0.80 (the grid step stops it short of 25%) | yes |
| The map is right on 65% to 75% of outlines | 84.0% | no, higher |
| Sure outlines 75% to 85% right | 91.8% | no, higher |
| Unsure outlines 40% to 55% right | 58.5% | no, higher |
| Gap of 20 to 40 points | 33.3 points | yes |
| Sharper photos: 30% to 45% marked, lower accuracy | 19.8% marked, 84.8% right | no: fewer marked, same accuracy |
| Test: gap within 5 points of validation's | 29.2 points, 4.1 lower | yes |

**Why the misses.** Four outlines in five are intact buildings, and the graders get those right most of the time. That lifts every accuracy above the guess. The sharper photos are mostly the Turkey earthquake, where the graders agree more often than on xBD photos. The gap itself, the number that matters, landed in the range.

**Limits.**
- "Graded right" judges the label, not the outline. A badly drawn SAM 3 outline can still be "right".
- The unit is the outline, not the pixel, so small and large buildings count the same.
- The sharper photos come from only 8 validation events (9 on test), so their event-level interval is wide (10.3 to 35.8 points). It stays above zero.
- On test, 26.7% are marked: above the 25% cap set on validation, still under one in three.

**A sentence for the paper** (the test number labelled as a further test use; approved by Abrar and added 20 Dec at the end of the paper's Damage maps section): "A building is marked 'needs a look' when the three graders disagree or their averaged confidence is below 0.80. On validation this marks 23% of buildings; marked buildings are graded right 58% of the time, against 92% for the rest. On the test pairs, measured once after the rule was fixed: 27% marked, 63% against 92%."

## Files

- [`needs_a_look.py`](needs_a_look.py): the script (self-checks, the check against the published scores, the choice of t, the numbers).
- [`rule.json`](rule.json): the chosen t, the cap and the share marked at every grid value (written by the validation run; the test run reads it).
- [`validation_results.csv`](validation_results.csv): every group of the validation table.
- [`validation_threshold_grid.csv`](validation_threshold_grid.csv): reported only, every t and disagreement alone.
- [`validation_outlines.csv`](validation_outlines.csv): one row per validation outline: `image`, `id`, each grader's top label (`top_s42`, `top_s43`, `top_s44`), `map_label`, `avg_top_prob`, `unsure` (0 or 1), `true_label`. This feeds the later site step.
- [`test_results.csv`](test_results.csv): the one test run.
- [`run_log_validation.txt`](run_log_validation.txt), [`run_log_test.txt`](run_log_test.txt): the printed output of both runs.

## Alternatives and why not

- **Disagreement alone, no threshold** (the plan's fallback): marks 15.3%, sure 89.0% against unsure 56.1% right, and marks only 41.9% of the wrong ones. The 0.80 threshold marks 8 points more and catches 60.7% of the wrong ones, at the same gap. Kept as the fallback.
- **A threshold chosen with the true labels** (for example, the largest gap: t = 0.70, gap 34.1 against 33.3): it would tune the reported number to the validation answers for a gain under 1 point. Not used.
- **Spread measures** (entropy of the averaged probabilities, the margin between the top two labels): one more number to explain, and mostly the same information as the top probability. Not tried.
- **A threshold per label** (stricter for destroyed): more choices on only 1,052 destroyed outlines. Left for later.
- **Pixel-weighted accuracy:** the site marks buildings, so buildings are the right unit.
- **The published ceiling's truth rule** (every outline forced to a building class): the graders were trained to call mostly-background outlines "not a building", so the majority label with background is the fair one (audit re-check of 9 Dec, A4).
- **Stripes or a new colour for "unsure":** stripes mean destroyed, and colour alone fails colour-blind readers. The dashed outline with a note is the locked pick.
- **Spread over flipped and rotated copies of each crop** (R16c step 10): needs a GPU rerun. The three graders' disagreement is already saved.

## What could still be done

### The site change (a later step; nothing on the site was edited now)

1. **Switch the gallery's find-then-grade map to the final graders first.** Today's gallery map uses one ResNet-18 grader, seed 42, from 17 Nov (each pair's `methods/find-then-grade/source.json`). The "unsure" flag comes from the three final graders, so the drawn labels must come from them too, or the flag won't match. All inputs are on this PC:
   - SAM 3's outlines: `Champion_Task/E3-results/E3/masks/pre_grid2/<image>.png` (16-bit instance maps). Their ids match `validation_outlines.csv`: checked on two gallery pairs, 60 of 60 and 290 of 290 ids with equal areas.
   - The labels and flags: `validation_outlines.csv` (`map_label`, `unsure`).
   - Then `mask.png`, `buildings.json`, hot spots and heatmaps are made as now.
2. **The data field.** In `buildings.json` of the `find-then-grade` method only: `"unsure": true | false` per building. A building there is an 8-connected region of one class, which can hold several SAM 3 outlines; `unsure` is true when any outline in the region is unsure. The `before-after-unet` method has no graders, so the field is absent there.
3. **`DATA_CONTRACT.md`**, the `buildings.json` table, a new row: "`unsure` | Optional; find-then-grade only. `true` when the three graders' top labels differ for an outline in this building, or their averaged top probability is below 0.80 (`Future_Work/A3_needs_a_look/`). Absent means not measured."
4. **`src/types/disaster.ts`**: `unsure?: boolean;` in `Building`.
5. **`scripts/validate-data.ts`**: when present, `unsure` must be a boolean; it must be absent in `before-after-unet`.
6. **`src/components/OfflineCanvas.tsx`**, `BuildingLayer`: add `is-unsure` to the building's `<g>` class when `b.unsure`. In the site's CSS: `.oc-b.is-unsure path { fill-opacity: 0.35; stroke-dasharray: 4 3; }`. The destroyed hatch stays as is.
7. **The building card** (`src/components/BuildingTip.tsx` and `src/components/SplineInspectorPanel.tsx`): one line when `unsure`: "Needs a look: the three graders disagree or aren't sure. On validation, buildings like this were graded right 58% of the time, against 92% for the rest." The two numbers go through `src/data/facts.json`, with this README as the source.
8. **The legend:** one entry for the dashed outline, "needs a look".

What the gallery would show with the final graders (outlines the map draws, before merging into regions): Hurricane Harvey 6 of 105 marked, Moore tornado 5 of 20, Palu tsunami 53 of 156, Santa Rosa wildfire 24 of 287, Turkey earthquake 12 of 58, Midwest flooding 0 of 1.

### Other next steps

- **The helper's full map:** `T3_Website_v2/helper/ftg.py` already runs the three final graders, but keeps only their average. Keeping each grader's top label gives the same flag for visitors' own photos. Try it's browser model has one model and no graders, so it gets no flag.
- **Outlines graded "not a building"** aren't drawn today, and 75.7% of them are marked. A faint dashed outline could show "maybe a building". That is a design choice.
- **The paper and the poster:** the sentence above.
- **A threshold per label** for damaged and destroyed, chosen on validation.
