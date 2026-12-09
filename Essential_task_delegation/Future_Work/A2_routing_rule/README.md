# A2: a better routing rule for the hybrid map (chosen on validation only)

Future-work item A2 of `../../Future_Work_Implementation_Plan.md`. Run on Abrar's PC, CPU only, from saved files. No model is trained or run.

**Written on 9 Dec 2026, before any score was computed.** The sections from "What" to "Expectation before the run" were fixed before the run and were not changed after it. The result is added below them.

## What

The hybrid map (the final one, called "E9" in the project files) sends each before/after photo pair to one of two methods, by the source in the file name:
- **xBD file names** go to the before-and-after U-Net (called "R11", with 8-view averaging). It reads both photos and labels every pixel background, intact, damaged or destroyed.
- **All other names** go to find-then-grade. SAM 3 draws an outline around each building on the before-photo. Three graders then label each outline intact, damaged, destroyed or "not a building". The graders are Siamese ResNet-50 networks that see a 160 px crop with 96 px of surroundings (R16c step 9). Their calibrated probabilities are averaged. Everything outside the outlines is background.

This item looks for a rule that sends each photo, or each building, to the method that reads it better. The rule must be chosen on the 605 clean validation pairs only.

## Why

- On the 2,007 test pairs, the hybrid's gain over the U-Net comes from the Turkey earthquake alone.
- On the 8 other non-xBD events (325 test pairs), the U-Net scores destroyed IoU 0.2304. The first hybrid scores 0.1532 and the final hybrid 0.1648. Source: `../../Champion_Task/E7-results/audit_recheck_9dec/README.md`, section A3.
- Grouped by event, the final hybrid's lead over the U-Net is not significant: the 95% interval runs from -0.0194 to +0.1460 (same file, section A2).
- The 8 Dec audit calls the routing rule "the next thing to fix" (`../../Champion_Task/Champion_Audit_8Dec/CHAMPION_AUDIT_FIX_PLAN.md`, sections 1 and 3). Goal O1: the damage map.

"Destroyed IoU" is the overlap between the pixels called destroyed and the truly destroyed pixels, divided by their union, summed over all pairs of a set. Every published number uses it this way.

## What it improves

- If a rule passes: a better map on photos where today's rule picks the weaker method.
- If none passes: a measured limit for the paper, and a clear list of the data needed to fix it. It also keeps the test pairs from being used to tune the rule.

## How

**Notebook:** `e7-step2d-routing-rule.ipynb` in this folder. Its input cell and helpers are copied unchanged from `../../Champion_Task/e7-step2c-mix-choice.ipynb` and `../../Champion_Task/r16c-step9-compare.ipynb`, with the test part removed. It opens no test file.

**1. Data (all on this PC, validation only)**
- The 605 clean validation pairs: E5 step 2's per-photo pixel tables for the U-Net (`E5-results/step2/per_image_counts.csv`, model R11, TTA), minus the 40 pairs that leak from training (`E5-results/step1/val_train_leaks_hash.csv`).
- Every SAM 3 outline on those pairs: `R16c-results/step5/instances_val.csv` (outline area, the U-Net's pixels of each class under it, the true pixels of each class under it).
- The final graders' scores for the same outlines: `R16c-results/step9/step9/instances_val_step9.csv` (26,834 rows) and their label biases in `calibration.json`.

**2. Check first (the notebook stops if this fails).** Rebuilt from those files, the scores must match the published ones within 0.0005:
- E9 on validation: destroyed IoU 0.3905, mIoU 0.6008 (`R16c-results/step9/compare/candidates_validation.csv`);
- the U-Net alone: 0.2692 and 0.5805.

**3. Gate: does validation have enough non-xBD, non-Turkey pairs to choose on?** (plan step 3)
- Before writing this README I counted the clean validation pairs by event, from the file names only. No score was looked at.
- Result of the count: 85 non-xBD pairs, of which 64 are Turkey. The other 21 pairs come from 7 events: Bata explosion 3, Beirut explosion 4, Hawaii wildfire 1, Kalehe flooding 5, Libya flood 4, Morocco earthquake 3, Shovi landslide 1. All 605 photos are 1024 x 1024 px.
- The test set has 325 such pairs from 8 events. Ian hurricane and the Noto earthquake are not in validation at all.
- **Judgement, stated here:** "enough" would mean at least 60 pairs from at least 4 events with at least 10 pairs each. 21 pairs with at most 5 per event is not enough: one photo can decide an event. So the gate fails.
- **A score check backs the judgement up, fixed here before it is computed:** on those 21 pairs, the U-Net's destroyed IoU minus E9's, with the middle 95% of 10,000 redraws, by pair and by event. If the interval contains 0, validation cannot tell which method reads these events better.
- **What the failed gate means (plan step 3):** no rule is chosen for the 8 events, and **no test score is computed in this item**. The work stops at the analysis below.

**4. The analysis: three candidate rules, scored on validation only** (the plan's three, fixed here)

In all three, xBD file names still go to the U-Net: xBD's labels give 1.25 to 2.82 m per pixel, against about 0.30 m for the other source (E7 step 2c), so routing xBD by resolution is the same as routing it by name. They change only what happens to the other photos. None uses an event name or a hazard type.
- **A, by building size (a stand-in for ground resolution), per photo.** All photos are the same size, so photo size can't tell resolution apart. Instead, a non-xBD photo goes to find-then-grade only if the median area of its SAM 3 outlines is at least T px; otherwise to the U-Net. A photo with no outline goes to the U-Net. Grid for T: 0 (today's rule), the 10th to 90th percentiles of that median over the 85 non-xBD validation photos (steps of 10), and "infinite" (the U-Net on every photo).
- **B, small buildings to the U-Net, per building.** On non-xBD photos, an outline smaller than S px takes the U-Net's class; larger outlines keep the graders' class. "The U-Net's class" is the class it gives most of the outline's pixels, background included (E7 step 2c's C1). Grid for S: 0 (today), the 10th to 90th percentiles of outline area on non-xBD validation photos, and "infinite" (C1 on every non-xBD outline).
- **C, agreement with a fixed tie rule, per building.** On non-xBD photos, where the U-Net's class (as in B) and the graders' class differ, the graders' class stays if their averaged top probability is at least t; otherwise the U-Net's class is used. Where they agree, nothing changes. Grid for t: 0 (today), 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, and 1.01 (the U-Net wins every disagreement).

**5. Choosing the setting honestly: leave one event out.**
- For each candidate, the grid value with the highest destroyed IoU wins. Ties within 0.002 go to the smaller value, which is the one closer to today's rule.
- Picking the setting on the same pairs it is scored on flatters it. So each candidate's score is cross-validated: for each of the 24 validation events, the setting is picked on the other 23 events and applied to the left-out event. The left-out events' maps together make the cross-validated map.
- The candidate with the highest cross-validated destroyed IoU is the pick. Ties within 0.002 go to the simpler one, in the order A, B, C.
- The setting reported for future use is the one picked on all 605 pairs.

**6. Pass rule (fixed here, from the plan's step 4).** The pick passes if both hold:
- its cross-validated map beats E9 on validation destroyed IoU beyond noise: the middle 95% of 10,000 paired redraws of the 605 pairs (seed 0, as in E7 step 2b) lies above 0;
- its validation mIoU is at most 0.01 below E9's.

Also reported, not part of the rule: the interval with the 24 events redrawn instead of the pairs, and the scores on three parts of validation (Turkey 64 pairs, the 7 small non-xBD events 21 pairs, xBD 520 pairs).

**7. Test use.** None. The gate fails, so even a pick that passes is not run on the test pairs here. A pick that passes would be chosen mostly on Turkey's 64 pairs, so it could not speak for the 8 events either. A test confirmation would need Abrar's go and would be reported as one more use of the test set.

## Expectation before the run

- **Check:** the rebuilt E9 and U-Net scores match the published ones.
- **Gate check:** on the 21 small-event pairs, the U-Net minus E9 interval contains 0 and is wide (more than 0.2 from end to end), by pair and by event.
- **A:** the best T is 0 (today's rule) or the 10th percentile. Most non-xBD validation photos are Turkey, where find-then-grade wins. Cross-validated gain over E9 at most +0.01.
- **B:** no gain (cross-validated gain at most +0.002, the tie margin). The best S is 0. Grading outlines with the U-Net lost clearly in E7 step 2c (C1 0.2139 against find-then-grade's 0.3068).
- **C:** at most a small gain (+0.01 or less). The best t is low (0.5 or below).
- **Cross-validated scores** sit at or below the in-sample ones.
- **Verdict expected:** no candidate passes. The honest result is the plan's own expectation: "no rule chosen on validation fixes the 8 events".

## Result against the expectation (stopped early on 9 Dec, usage limit)

**Done:**
- The rule, the gate, the three candidates, the pass rule and the expectation are fixed above.
- The gate count (plan step 3) is done: only 21 non-xBD, non-Turkey clean validation pairs, from 7 events, at most 5 per event. **The gate fails.** So, as the plan says, no rule is chosen for the 8 events and no test score is computed. No test file was opened.
- The notebook `e7-step2d-routing-rule.ipynb` is built (cells 0 to 6, as described in "How"). **It has not been run.** No score in it has been seen.

**Not done yet:**
- The rebuild check, the gate's score check (U-Net minus E9 on the 21 pairs), and the three candidates on validation.
- So the expectation can't yet be marked met or not met, except the gate: the count fails it, as expected.

**What this means now:** today's rule (xBD names to the U-Net, all others to find-then-grade) stays. Validation can't choose a rule for the 8 events. The paper should state this limit with the per-event test numbers already in the audit re-check (`../../Champion_Task/E7-results/audit_recheck_9dec/per_event.csv`).

**Next steps:**
1. Run the notebook on the PC, CPU only, from this folder: `jupyter nbconvert --to notebook --execute --inplace e7-step2d-routing-rule.ipynb` (the `cse499` venv). It reads only validation files and takes a few minutes. Cell 2 stops it if the rebuild doesn't match.
2. Fill this section from its `expectation.csv`, `candidates_validation.csv` and `resampling.csv`.
3. If a candidate passes, it still needs Abrar's go before any test score, reported as one more use of the test set.

## Files

- `README.md`: this file.
- `e7-step2d-routing-rule.ipynb`: the analysis, validation only, not run yet. Its outputs will be `checks.csv`, `gate_per_event.csv`, `grid_validation.csv`, `loeo_choices.csv`, `candidates_validation.csv`, `resampling.csv`, `expectation.csv`.

## Alternatives considered and why not

- **Route by hazard type (earthquakes to find-then-grade):** the idea comes from the test table (Turkey and Noto). Validation has only Turkey and 3 Morocco earthquake pairs, so it can't be chosen on validation.
- **Route by event name:** doesn't carry over to a new disaster.
- **Route by photo size:** every photo is 1024 x 1024 px, so it tells nothing.
- **Mix the U-Net's pixels inside an outline:** the saved files hold the U-Net's and the true pixel counts per outline, but not which pixels match, so it can't be scored without the maps.
- **Choose on the test pairs:** not allowed by the project rules.

## What could still be done

- **A larger set to choose on:** BRIGHT tiles from the 8 events that are in none of DisasterM3's splits (hash-checked against all splits first). This needs a download and a GPU run of SAM 3, the graders and the U-Net, so Abrar's go.
- **Held-out training photos:** the graders kept 580 aside, but the U-Net trained on them, so they aren't clean for the U-Net.
