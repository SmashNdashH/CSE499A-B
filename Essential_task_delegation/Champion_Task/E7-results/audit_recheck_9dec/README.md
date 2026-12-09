# Audit re-checks for the paper (9 Dec 2026): ceiling, test twins, event-level intervals, unseen events

**What.** CPU re-checks of five items in the 8 Dec audit's fix plan (`../../Champion_Audit_8Dec/CHAMPION_AUDIT_FIX_PLAN.md`):
- A4, the "perfect grader" ceiling;
- A9, identical photos inside the test set;
- A2, intervals with pairs grouped by disaster event;
- A3, scores on the events with no training pairs;
- A13, a 0.0002 gap between two Table 1 rows.

**Why.** The paper quotes these numbers, and the fix plan says never to copy the audit's numbers unchecked.

**How.** One script, [`recheck_9dec.py`](recheck_9dec.py), run on the PC from `Essential_task_delegation/Champion_Task`. It trains and runs no model.
- **Inputs, all already on this PC:**
  - the true test masks (`E7-inputs/e7-inputs.zip`);
  - the U-Net's saved test maps (`E7-results/step2/r11_tta_maps.zip`);
  - every SAM 3 outline with the first graders' scores (`E7-results/step2/instances_test.csv`);
  - the final context graders' scores (`R16c-results/step9/step9/instances_test_step9.csv`);
  - the calibration files (`R16c-results/step5`, `step5b`, `step9/step9`);
  - E5 step 1's pixel hashes (`E5-results/step1/fingerprints_bench.csv`);
  - the local DisasterM3 training masks (`../../dataset/DisasterM3 Dataset/DisasterM3_Instruct/masks/`).
- **Map building:** the helpers are copied unchanged from `r16c-step9-compare.ipynb`, the notebook that built the published maps.
- **Stop rule:** the script stops unless it first reproduces the published scores.

**Expectation before the run** (from the fix plan):
- **A4:** the corrected ceiling near 0.6043 destroyed IoU and 0.6735 mIoU.
- **A2:** event-level 95% intervals near −0.0295 to +0.1101 for the first hybrid against the U-Net, and +0.0114 to +0.0854 against find-then-grade.
- **A3:** U-Net 0.4991 against hybrid 0.4930 on the unseen events, and 0.230 against 0.153 on the other sharper photos.
- **A9:** three twin pairs.
- **A13:** a rounding effect.

## Check first: the published scores reproduce ([`reproduction_check.csv`](reproduction_check.csv))

| Map | Destroyed IoU, all 2,007 | Published |
|---|---|---|
| U-Net with 8-view averaging (TTA), the "before-and-after U-Net" | 0.3984 (mIoU 0.5721) | 0.3984, 0.5721 |
| Find-then-grade, first graders (ResNet-18), seed 42 | 0.4055 | 0.4055 |
| First hybrid (E7 step 2c: U-Net on xBD file names, first graders per seed, mean of 3) | 0.4296 | 0.4296 |
| Hybrid with the first graders' probabilities averaged (E8, "E") | 0.4379 | 0.4379 |
| Final hybrid, three context graders averaged (R16c step 9, "E9") | 0.4477 (Turkey 0.3760) | 0.4477, 0.3760 |

## A4: the perfect-grader ceiling ([`ceiling.csv`](ceiling.csv))

A "perfect grader" gives every SAM 3 outline its true class. Pixels outside the outlines count as background. The published code (`e7-step2-chain-on-test-pairs.ipynb`, cell 8) forces every outline to a building class: `gt_px[present, 1:].argmax(1) + 1`. So an outline over pure background counts as intact.

| Ceiling rule | Destroyed IoU | mIoU | Turkey | Without Turkey |
|---|---|---|---|---|
| Published: every outline forced to its main building class | 0.5898 | 0.6648 | 0.6965 | 0.5626 |
| Outlines with no true building pixel become background (5,572 of 137,760 outlines) | 0.5898 | 0.6673 | 0.6965 | 0.5626 |
| **Each outline takes the true class most of its pixels have, background included** | **0.6043** | **0.6735** | **0.7026** | **0.5783** |

- **Use the last row.** It is the label the graders were trained to give: "each SAM 3 outline ... labelled with the true class most of its pixels have; mostly-background outlines become None" (`r16c-step5-grader-on-sam3-outlines.ipynb`, first cell). So it is the true ceiling for these graders.
- **The audit's numbers are right; its one-line description was not.** It says "assign class 0 to outlines with no building truth". That rule leaves destroyed IoU unchanged, because it only moves outlines that the published code called intact.
- **The ceiling is not the hybrid's ceiling.** It applies the perfect grader to every photo, xBD included. The hybrid uses the U-Net on xBD photos. With the U-Net on xBD and the perfect grader elsewhere, the ceiling is 0.5438 (majority rule).
- **On the sharper photos alone:**
  - perfect grader 0.4794, against 0.2752 for the final hybrid (`R16c-results/step9/compare/README.md`);
  - so grading is still the weak part there.
- **On xBD photos:** the perfect grader reaches 0.6927, against the U-Net's 0.5789.

## A9: identical photos inside the 2,007 clean test pairs ([`a9_test_twins.csv`](a9_test_twins.csv), [`a9_scores_without_twins.csv`](a9_scores_without_twins.csv))

- **Method:** E5 step 1's `pixel_md5` (the decoded pixels with the image size in front) of every clean pair's before- and after-photo.
- **No file name repeats.** E6's check looked at names only and found 0.
- **Three before-photos are pixel-identical across events:**
  - `socal_fire_00000161` and `woolsey_fire_00000714`;
  - `socal_fire_00000713` and `woolsey_fire_00000352`;
  - `socal_fire_00000585` and `woolsey_fire_00000067`.
- **No after-photo repeats.**
- **Effect:** dropping those 6 pairs changes no map's destroyed IoU by more than 0.0001 (U-Net 0.3983, first hybrid 0.4295, final 0.4477).
- **Recommendation:** disclose; there is no need to recompute.

## A2: intervals by pair and by event ([`resampling_pair_and_event.csv`](resampling_pair_and_event.csv))

- **Method:** 10,000 draws, seed 0, destroyed IoU, as in E7 step 2b.
  - "By pair" draws the 2,007 pairs with replacement.
  - "By event" draws the 28 events with replacement, each with all its pairs, because pairs from one event aren't independent.
- **Reproduction:** the by-pair rows reproduce the published intervals (step 2c, E8, step 9).

| Comparison | Observed | By pair, 95% | By event, 95% (share above 0) |
|---|---|---|---|
| First hybrid minus U-Net | +0.0312 | +0.0075 to +0.0569 | **−0.0295 to +0.1101 (67.4%)** |
| First hybrid minus find-then-grade | +0.0397 | +0.0265 to +0.0545 | +0.0114 to +0.0854 (100%) |
| Averaging the graders (E minus first hybrid) | +0.0084 | +0.0047 to +0.0124 | **−0.0010 to +0.0201 (78.9%)** |
| Context graders (E9 minus E) | +0.0098 | +0.0013 to +0.0195 | +0.0026 to +0.0195 (99.8%) |
| Final hybrid minus U-Net | +0.0494 | +0.0251 to +0.0760 | **−0.0194 to +0.1460 (83.2%)** |
| Final hybrid minus find-then-grade | +0.0579 | +0.0420 to +0.0751 | +0.0274 to +0.0969 (100%) |

- **Per-pair outputs:** the final hybrid's per-pair outputs exist locally. They are rebuilt from `instances_test_step9.csv`, so no Kaggle output is needed.
- **What holds by event:** the hybrid's lead over find-then-grade and the context graders' gain.
- **What doesn't:** the lead over the U-Net and the averaging gain hold only at pair level.

## A3: by event ([`per_event.csv`](per_event.csv), [`pooled_scopes.csv`](pooled_scopes.csv))

Events with no training pairs are found from the local training masks: mexico_earthquake (191 pairs), joplin_tornado (148), ian_hurricane (104), noto_earthquake (44) and guatemala_volcano (26), 513 pairs in all.

| Scope | U-Net | Find-then-grade | First hybrid | E | Final hybrid |
|---|---|---|---|---|---|
| 5 events with no training pairs (513) | 0.4991 | 0.4552 | 0.4930 | 0.4930 | **0.5008** |
| Ian (other source) | 0.0377 | 0.0622 | 0.0622 | 0.0464 | 0.0274 |
| Noto (other source) | 0.0000 | 0.0395 | 0.0395 | 0.0382 | 0.0324 |
| Sharper photos without Turkey (8 events, 325) | **0.2304** | 0.1532 | 0.1532 | 0.1537 | 0.1648 |
| Turkey (414) | 0.0867 | 0.3231 | 0.3231 | 0.3554 | **0.3760** |
| xBD photos (19 events, 1,268) | 0.5789 | 0.5182 | 0.5789 | 0.5789 | 0.5789 |

- **On the xBD unseen events** (Joplin, Mexico, Guatemala), every hybrid equals the U-Net by design.
- **Pooled over the five unseen events,** the final hybrid is slightly ahead of the U-Net (0.5008 against 0.4991). The first hybrid was slightly behind (0.4930).
- **Per event on the two non-xBD unseen events,** the final hybrid beats the U-Net on Noto (0.0324 against 0) but not on Ian (0.0274 against 0.0377). The first hybrid beat it on both.
- **Where the gain comes from:** the whole gain over the U-Net is from Turkey. On the 8 other sharper-photo events, routing to find-then-grade loses even with the final graders (0.1648 against 0.2304).

## A13: Turkey 0.3233 against 0.3231 ([`turkey_a13.csv`](turkey_a13.csv))

- **Where each number comes from:**
  - Table 1's find-then-grade rows come from E7 step 2's original maps (`map_scores.csv`: seeds 0.3446, 0.3299, 0.2954, mean 0.3233).
  - The hybrid row comes from E7 step 2c, which rebuilds the maps from `instances_test.csv`'s scores rounded to 6 decimals.
- **The cause:** seed 43's near-tied outlines flip on the rebuild (0.3293 against 0.3299). The mean becomes 0.3231.
- **Turkey in the first hybrid:** it is pure find-then-grade, so the two rows describe the same map.
- **What to write:** a footnote, or use the rebuilt 0.3231 in both rows.

## Against the expectation

- **A2, A3, A9 and A13:** met as expected.
- **A4:** met in value (0.6043, 0.6735), but by a different rule than the audit described.
- **New since the fix plan:**
  - event-level intervals for the later maps;
  - the final hybrid's unseen-event and Ian scores.

**Alternatives considered.**
- **A4:** the strict "no building pixel" rule (reported). It is not the graders' training target.
- **A9:** a name-only check. It is what E6 did, and it misses all three twins.
- **A2:** a per-pair mean of IoU instead of the pooled IoU. Rejected: every published number is pooled.
