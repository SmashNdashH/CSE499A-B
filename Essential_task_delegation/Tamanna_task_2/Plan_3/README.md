# H5 · Honest count ranges: results

**Owner:** Tamanna. **Plan:** [Plan_3_Honest_Count_Ranges.md](Plan_3_Honest_Count_Ranges.md) (approved by Abrar as H5, 24 Nov). **CPU only.**
**Where it stands:** done. The ranges were frozen on validation (commit `676fc00db`, 30 Nov) before any test file was opened, then tested once on 1 Dec. Destroyed covers 0.891 overall, with 0.811 on photos with destroyed buildings. Both classes pass the keep rule ("Step 4 results").

Abrar's rules for H5 (24 Nov), kept throughout:
- **Quote numbers in pairs:** overall coverage with coverage on photos that have destroyed buildings; the overall median width with the width on earthquake photos that have destroyed buildings; 3.15× with 1.56× on destroyed counts. Never quote the 5-photo column on its own.
- **A 0 to 0 range is worded "none found"**, and its miss rate is reported here.
- **Freeze before test:** `count_ranges.py`, `ranges.json` and `question_ranges.json` are committed before any test file is opened.

## The choosing rule (copied from the plan, section 6, before step 2 ran)

1. The centre is C4's count, so the range always contains the number the report prints. That rules out F and the 17 Nov variant E.
2. Among C0, C1, G, G2 and G3, keep the variants whose overall coverage is at least 0.88 and whose median width is at most 3.
3. Of those, take the one with the highest coverage on photos with 5 or more destroyed buildings.
4. If two are within 0.02 of each other, keep the one with fewer groups. Use only these five, nothing new.

**How it is applied, fixed before the run:**
- **Seed:** the choice uses grader seed 42, the one C4 uses. Seeds 43 and 44 are a robustness check only.
- **Damaged:** the same rule with "damaged" in place of "destroyed", so rule 3 uses photos with 5 or more damaged buildings.
- **Rule 4:** start from the variant rule 3 picks. Among the variants whose coverage is within 0.02 of it, take the one with the fewest groups; if several tie on groups, keep the highest coverage.
- **Groups** are the distinct groups among the 605 photos.
- **Numbers:** all are compared unrounded.

## Step 2: what runs

[step2_validation.py](step2_validation.py) runs everything below in about a minute. It imports both pilot scripts, so their numbers can't drift.

**It reads only validation files:**
- `Champion_Task/E1-results/E1/gt/`: the true masks;
- `Champion_Task/R16-results/R16/R11_tta/`: R11's maps;
- `Champion_Task/R16c-results/step5/instances_val.csv`: grader seeds 42 and 43;
- `Champion_Task/R16c-results/step5b/instances_val.csv`: grader seed 44, the same 57,991 outlines;
- `Champion_Task/E5-results/E5/leaked_pairs_40.csv`: the 40 leaked pairs, left out.

**Method:** the 605 clean validation photos, alpha 0.10, the same 300 random 50/50 splits as the pilot (random seed 0).

## Expectations, fixed before the run

| Check | What it is | Expectation |
|---|---|---|
| a. Reproduction | Destroyed, seed 42, the five rule variants | Matches the plan's section 5, Part 1, to 3 decimals. If not, stop. |
| b. Damaged | The same Part 1 table for damaged buildings (class 2) | No number predicted. |
| c. Seed check | Seeds 43 and 44, each run as if C4 used that grader | No number predicted. Record how far coverage moves, and whether the rule would choose differently. |
| d. Leave-one-event-out | Calibrate on 23 events, check on the one left out, for each of the 24 events | Turkey (64 of the 67 earthquake photos) drops, since the earthquake group then has only Morocco's 3 photos. Record by how much. |
| e. Zero case | For the chosen variant, on the check halves: the share of "0 to 0" ranges whose photo has buildings of that class, and those photos' share of all such buildings | Destroyed: close to Abrar's 12% and 3.7%, and 11 of 116 "0 to 0" photos when calibrated on all 605. Damaged: no number predicted. |
| f. The choice | The rule above, for destroyed and for damaged | Destroyed picks **G**. Damaged: no prediction. |

## Step 2 results (27 Nov, validation only)

**In short:**
- **Destroyed:** the rule picks **G** under all three grader seeds, and it is now frozen. Coverage is 0.920 overall and 0.776 on photos with destroyed buildings. The median width is 2.1 overall and 12 on quake photos with destroyed buildings.
- **When the photo's whole event is left out of calibration,** G still covers 0.917 overall and 0.765 on photos with destroyed buildings.
- **Damaged:** the rule picks **no variant**, because every median width is above 3. That is a question for Abrar (below).
- **"None found" misses:** 11.6% of "0 to 0" ranges hide destroyed buildings, which is 3.7% of them all, as Abrar measured. 9 of the 11 misses in-sample are wildfire photos.

All numbers below come from [step2_results/](step2_results/): `part1.csv`, `leave_one_event_out.csv`, `zero_case.csv`, `choice.json`, and the full printout in `run_log.txt`.

### a. Reproduction: met

The destroyed, seed 42 rows of all five variants match the plan's section 5, Part 1, to 3 decimals (largest difference 0.000). The script stops if they don't.

### b. Damaged buildings (seed 42)

270 of the 605 photos have damaged buildings, and 144 have 5 or more. On the 67 quake photos, the truth is 187, R11 says 17 and the grader 308.

| Variant | Groups | All 605 | ≥1 damaged (270) | Quake ≥1 | Quake ≥10 | ≥5 damaged (144) | Other source ≥1 | Median width |
|---|---|---|---|---|---|---|---|---|
| C0 | 1 | 0.910 | 0.837 | 0.706 | 0.340 | 0.756 | 0.702 | 3.2 |
| C1 | 10 | 0.920 | 0.847 | 0.711 | 0.353 | 0.816 | 0.733 | 3.1 |
| G | 10 | 0.933 | 0.867 | 0.887 | 0.821 | 0.862 | 0.893 | 4.5 |
| G2 | 4 | 0.931 | 0.865 | 0.873 | 0.789 | 0.854 | 0.880 | 3.9 |
| G3 | 15 | 0.931 | 0.867 | 0.887 | 0.821 | 0.861 | 0.879 | 4.5 |

The second opinion helps damaged counts too: C1 to G adds +0.046 on photos with 5 or more damaged and +0.160 on "other" photos. But it costs 1.4 buildings of median width. Damaged buildings are more common than destroyed ones, so even the plainest range (C0) has a median width of 3.2.

### c. Seed check: destroyed is stable, and the choice doesn't change

| Destroyed, G | All 605 | ≥1 destroyed | Quake ≥1 | Quake ≥10 | ≥5 destroyed | Other source ≥1 | Median width | Rule picks |
|---|---|---|---|---|---|---|---|---|
| Seed 42 (C4's) | 0.920 | 0.776 | 0.836 | 0.997 | 0.777 | 0.851 | 2.1 | G |
| Seed 43 | 0.915 | 0.775 | 0.871 | 1.000 | 0.748 | 0.880 | 2.3 | G |
| Seed 44 | 0.920 | 0.780 | 0.921 | 1.000 | 0.776 | 0.927 | 2.1 | G |

- **The seeds disagree a lot on counts but little on coverage.** On the quake photos, the grader says 496, 812 and 697 destroyed buildings for seeds 42, 43 and 44, against a truth of 144. Yet G's coverage moves by at most 0.005 overall and 0.029 on photos with 5 or more destroyed. The second opinion widens the range wherever the grader overcounts.
- **Damaged, G:** coverage 0.928–0.933 overall and 0.856–0.869 on photos with damaged buildings; median width 4.5–4.7. The rule picks no variant under seeds 42 and 44, and C0 under seed 43, whose C0 median width is 2.9.

### d. Leave one event out

Each event's photos are checked with ranges calibrated on the other 23 events only: a stand-in for a disaster the ranges have never seen. Destroyed buildings; each cell gives coverage on all the event's photos / on its photos with destroyed buildings.

| Left-out event | Hazard | Photos | With ≥1 | C0 | C1 | **G** | G median width, ≥1 |
|---|---|---|---|---|---|---|---|
| portugal_wildfire | fire | 105 | 25 | 1.000 / 1.000 | 0.990 / 0.960 | 0.943 / 0.840 | 7.0 |
| turkey_earthquake | quake | 64 | 20 | 0.797 / 0.600 | 0.797 / 0.600 | **0.969 / 0.900** | 14.0 |
| hurricane_florence | wind | 57 | 4 | 0.965 / 0.500 | 0.965 / 0.500 | 0.965 / 0.500 | 2.0 |
| nepal_flooding | water | 48 | 14 | 0.854 / 0.500 | 0.833 / 0.429 | 0.854 / 0.500 | 1.0 |
| hurricane_harvey | wind | 44 | 11 | 0.818 / 0.273 | 0.864 / 0.455 | 0.886 / 0.545 | 6.0 |
| hurricane_michael | wind | 42 | 23 | 0.833 / 0.696 | 0.881 / 0.783 | 0.857 / 0.783 | 3.0 |
| pinery_bushfire | fire | 40 | 9 | 0.950 / 0.778 | 0.775 / 0.222 | **0.750 / 0.333** | 0.0 |
| socal_fire | fire | 38 | 11 | 1.000 / 1.000 | 0.974 / 0.909 | 0.974 / 0.909 | 6.0 |
| midwest_flooding | water | 35 | 4 | 0.943 / 0.500 | 0.943 / 0.500 | 0.971 / 0.750 | 2.0 |
| hurricane_matthew | wind | 25 | 21 | 0.640 / 0.571 | 0.800 / 0.762 | 0.720 / 0.667 | 16.0 |
| tuscaloosa_tornado | wind | 23 | 3 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 12.0 |
| santa_rosa_wildfire | fire | 20 | 14 | 0.950 / 0.929 | 0.950 / 0.929 | 1.000 / 1.000 | 7.5 |
| moore_tornado | wind | 16 | 6 | 0.938 / 0.833 | 0.938 / 0.833 | 0.938 / 0.833 | 25.0 |
| lower_puna_volcano | other | 8 | 2 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 18.0 |
| woolsey_fire | fire | 8 | 8 | 1.000 / 1.000 | 0.750 / 0.750 | 0.875 / 0.875 | 2.0 |
| palu_tsunami | water | 7 | 6 | 0.571 / 0.500 | 0.571 / 0.500 | 0.857 / 0.833 | 22.5 |
| kalehe_flooding | water | 5 | 1 | 0.800 / 0.000 | 1.000 / 1.000 | 1.000 / 1.000 | 62.0 |
| hawaii_wildfire | fire | 1 | 1 | 0.000 / 0.000 | 0.000 / 0.000 | 1.000 / 1.000 | 264.0 |
| 6 events with no destroyed buildings | — | 19 | 0 | 0.895 / – | 0.895 / – | 1.000 / – | – |
| **All 605, each with its event left out** | | 605 | 183 | 0.902 / 0.716 | 0.898 / 0.710 | **0.917 / 0.765** | 7.0 |

The six events with no destroyed buildings are sunda_tsunami, beriut_explosion, libya_flood, morroco_earthquake, bata_explosion and shovi_landslide. C0 and C1 miss 2 of Beirut's 4 photos.

- **Overall:** with its event left out, G covers 0.917 / 0.765, against 0.920 / 0.776 with random splits. The ranges transfer to unseen events almost unchanged.
- **Turkey did not drop with G** (0.969 / 0.900), against the expectation. C0 and C1 do drop, to 0.797 / 0.600. With Turkey left out, the quake group has only Morocco's 3 photos, so the pooled `q` is used. On Turkey, R11 says 0 where the grader says many, so G's scale is large, and that is what carries the transfer. The price is width: a median of 14 on Turkey's destroyed photos, against 12 in-sample.
- **Where G is weak:**
  - pinery_bushfire: 0.333 on its 9 destroyed photos, with a median width of 0. Both models miss single burned buildings, so the range is "0 to 0". C0 covers 0.778 there.
  - hurricane_harvey: 0.545 on 11 photos.
  - nepal_flooding: 0.500 on 14.
  - hurricane_matthew: 0.667 on 21.

  Reported as found. Nothing is re-tuned.

Damaged, all 605 with each event left out: C0 0.911 / 0.841, C1 0.912 / 0.844, G 0.926 / 0.852 (`leave_one_event_out.csv`).

### e. Zero case: "none found" is the right wording

| Class (variant) | "0 to 0" photos per check half | Share that hide buildings of the class | Their share of all such buildings | Calibrated on all 605 |
|---|---|---|---|---|
| Destroyed (G) | 70 | **0.116** | **0.037** | 11 of 116 hide some; true counts 3, 2 and nine of 1 (14 of 1,374 buildings) |
| Damaged (G, information only) | 12 | 0.126 | 0.001 | 2 of 28 hide some; true counts 1 and 1 (2 of 4,348) |

- **This matches Abrar's check** (12% and 3.7%; 11 of 116, with counts 3, 2 and nine of 1). Expectation met.
- **The misses are mostly wildfires:** of the 11 photos that hide destroyed buildings in-sample, 9 are wildfire photos (5 pinery_bushfire, 3 portugal_wildfire, 1 woolsey_fire) and 2 are turkey_earthquake. Single burned buildings are missed by both models.

### f. The choice

| Class | Rule picks | Frozen? | Why |
|---|---|---|---|
| Destroyed | **G** | **Yes** | All five variants pass rule 2. G3 has the highest coverage on photos with 5 or more destroyed (0.781). G is within 0.02 (0.777) with fewer groups (10 against 15). The same pick holds under seeds 43 and 44. |
| Damaged | **None** | No | Rule 2 asks for a median width of at most 3. Every variant is above it: C1 3.1, C0 3.2, G2 3.9, G and G3 4.5. |

### What went against the expectations

1. **Turkey didn't drop under leave-one-event-out** with G (0.900 on its destroyed photos). It did with C0 and C1 (0.600).
2. **Damaged has no variant under the rule.** The width cap of 3 was written for destroyed counts, which are rarer. It was applied to damaged unchanged, as fixed before the run.

### Open question for Abrar: damaged counts

The rule as written gives damaged counts no range. The options:
- **(i) Ship destroyed only.** Damaged counts stay as they are now, with no range. This is what the rule says, and it changes nothing that was fixed before the run.
- **(ii) A wider cap for damaged**, for example at most 5. That would be decided after seeing these numbers, so it must be labelled that way. Rules 3 and 4 would then pick **G2**: G has 0.862 on photos with 5 or more damaged, and G2's 0.854 is within 0.02 with 4 groups against 10. G2's median width is 3.9.

Until Abrar decides, step 3 builds the function and `ranges.json` for destroyed buildings only.

**Answered 30 Nov: option (ii), G2 with a width limit of 5.** See "Step 3 results" below.

### What this means for step 3 (written 27 Nov, before Abrar's answer)

- `ranges.json` is built for destroyed buildings with G: seed 42 grader, hazard × busy groups, `q` from all 605 photos.
- Damaged waits for Abrar's answer.
- The function's note says "none found" for a 0 to 0 range. On wildfire photos, that is where most of the misses are.
- Still no test file is opened before the freeze commit.

## Step 3 results (30 Nov, validation only)

**In short:**
- **Abrar's answer on damaged (30 Nov): option (ii).** Damaged buildings use step 2's rule with a median-width limit of 5 instead of 3. The 0.88 coverage floor and rules 3 and 4 are unchanged. The limit was set after seeing step 2's numbers, so `ranges.json` marks it `"decided_after_seeing_the_numbers": true`, and the paper must say so. The rule then picks **G2** under all three grader seeds.
- **Frozen:** destroyed with **G** (hazard × busy), damaged with **G2** (source × busy), both calibrated on all 605 clean validation photos.
- **All 16 checks passed.** The function gives exactly the pilot's ranges, reproduces step 2's coverage, and passes the plan's five worked examples.
- **Still no test file opened.** Next: the freeze commit, then step 4's one test run.

### What runs

[step3_build.py](step3_build.py) takes about a minute on the laptop CPU. It reads the same validation files as step 2, plus `Champion_Task/E7-results/step1/e7_step1_per_question.csv` (the clean validation counting questions) and `step2_results/` to check against. Running it twice gives the same JSON files.

| File | What it is |
|---|---|
| [count_ranges.py](count_ranges.py) | The frozen function: `count_range()`, `sentence()`, `question_range()`, `blind_question_range()` and the self-test (`python count_ranges.py`). It fits nothing; every `q` comes from the two JSON files. |
| [ranges.json](ranges.json) | Per photo, the ranges that ship: the `q` of each calibration group, for destroyed (G) and damaged (G2). |
| [question_ranges.json](question_ranges.json) | Per benchmark question, for the O2 score only, never for reports (the benchmark's true answers are always at least 1). |
| [step3_results/](step3_results/) | `run_log.txt` (the full printout), `checks.json`, `summary.json` (zero case and widths), `ranges_val_per_photo.csv` (every validation photo's frozen ranges, in-sample). |

### The frozen ranges

| Class | Variant | Groups | Coverage: all 605 / photos with ≥1 of the class | Median width: all / quake photos with ≥1 of the class | Rule picks under seeds 42, 43, 44 |
|---|---|---|---|---|---|
| Destroyed | **G** | hazard × busy: 10 | 0.920 / 0.776 | 2.1 / 12 (20 photos) | G, G, G |
| Damaged | **G2** | source × busy: 4 | 0.931 / 0.865 | 3.9 / 7 (28 photos) | G2, G2, G2 |

- Coverage and the overall width are the mean over step 2's 300 random 50/50 splits ([part1.csv](step2_results/part1.csv)). The quake width is in-sample, from the frozen ranges ([summary.json](step3_results/summary.json)).
- Destroyed's `other|calm` group has 7 photos, below the 9 a 90% range needs, so it uses the pooled `q` of 0.845 ([ranges.json](ranges.json)).
- **Damaged under the other seeds:** G2 covers 0.929 / 0.859 (seed 43) and 0.933 / 0.869 (seed 44), with median widths 4.1 and 4.3 ([part1.csv](step2_results/part1.csv)).
- **Damaged with each event left out:** G2 covers 0.934 / 0.870, with a median width of 4.0 overall and 10.0 on photos with damaged buildings. It is weakest on hurricane_matthew (0.727 on 22 photos) ([leave_one_event_out.csv](step2_results/leave_one_event_out.csv)).

### Checks (all passed, [checks.json](step3_results/checks.json))

| Check | What it shows |
|---|---|
| Counts as step 2 | The 605 photos' counts equal `step2_results/counts_val.csv`. |
| Choice | Step 2's rule, rerun on `part1.csv`, picks G for destroyed (limit 3) and G2 for damaged (limit 5). The script stops otherwise. |
| A. Same as the pilot | For both classes, `count_range()` gives exactly the pilot's ranges on all 605 photos, and every range contains C4's count. |
| B. Reproduces step 2 | The function's own calibration over step 2's 300 splits gives step 2's coverage (largest difference 4.4e-16). |
| C. Zero case | Destroyed: the same as `step2_results/zero_case.csv`. |
| D. Question ranges | `question_range()` and `blind_question_range()` equal the pilot's on the 974 validation questions. |
| E. Part 2 | The plan's section 5, Part 2, at its printed rounding: 3.15× narrower than the blind rule overall, 1.56× on destroyed counts. |
| F. Self-test | The plan's five worked examples, "none found", the "check by eye" note, and four bad inputs refused. |

### Zero case for damaged

- On the check halves, G2 gives about 5 "0 to 0" ranges per half. 23% of them hide damaged buildings, but those are 0.1% of all damaged buildings ([summary.json](step3_results/summary.json)).
- **With the frozen ranges, damaged never says "none found":** every damaged group's `q` is at least 0.97, so a count of 0 always gets at least "0 to 1". Destroyed is unchanged from step 2: 11 of 116 "0 to 0" photos hide some (3.7% of all destroyed buildings).

### For the handover

`count_range(r11_count, grader_count, source, hazard, cls)` takes `cls="destroyed"` or `cls="damaged"`. Both counts are needed: the ranges were calibrated with R11 and the grader together.

## Step 4: the one test run (written 30 Nov, before the run)

**The freeze:** `count_ranges.py`, `ranges.json` and `question_ranges.json` were pushed in commit `676fc00db` before any test file was opened. [step4_test.py](step4_test.py) stops if any of the three differs from that commit.

**What runs:** [step4_test.py](step4_test.py), CPU only. It reads:
- the test files, downloaded from the private Kaggle dataset `tamannamou123/h5-inputs` into a folder outside the repository: `r11_tta_maps/` (R11's maps) and `test_masks_4class/` (the true masks);
- `Champion_Task/E6-results/E6/test_clean_pairs.csv`: the 2,007 clean test pairs, the only ones used;
- `Champion_Task/E7-results/step2/instances_test.csv`: the SAM 3 outlines on the test photos and the grader's log-probabilities (seed 42, the one C4 uses);
- `Champion_Task/E7-results/step3b/counting_per_question.csv`: the 3,514 clean test counting questions.

**Counting, the same as on validation:** 8-connected blobs of at least 20 pixels in R11's map and in the true mask; SAM 3 outlines that the seed-42 grader gives the class, at least 20 pixels. The source (xBD or other) comes from `test_clean_pairs.csv`. The hazard comes from the event name, as in calibration.

**Reproduce first. The script stops if any check fails:**

| Check | Expected |
|---|---|
| The frozen files | The same as commit `676fc00db` |
| Test files | All 2,007 clean pairs present in both folders, with the same size |
| R11's destroyed IoU, one confusion matrix over the 2,007 clean pairs | **0.3984** ([E7 step 2](../../Champion_Task/E7-results/step2/README.md)) |
| Nearest-option accuracy on the 3,514 clean questions | C4 blobs 34.89%, R11 32.53%, chain_s42 32.70% ([E7 step 3b](../../Champion_Task/E7-results/step3b/README.md), Check A) |
| Class codes in the question file (1 intact, 2 damaged, 3 destroyed) | `R11 \| count` equals the script's R11 blob count of that class on every clean question whose photo is a clean pair, as it does on validation |

**Then one run with the frozen ranges, unchanged.** Coverage and median width overall, on photos with at least 1 of the class, by hazard, by event and by source, and separately for the five events the segmenter never trained on: Mexico (191 pairs) and Noto (44), both earthquakes; Joplin (148, tornado); Ian (104, hurricane); Guatemala (26, volcano). Then Part 2's blind comparison on the 3,514 questions. C0, the plainest range (one group, no second opinion), is calibrated on the 605 validation photos for the comparison only.

**Expectations, copied from the plan's section 7 (fixed before the run):**

Destroyed (G), 2,007 clean test pairs:
1. Overall coverage 0.85 to 0.95.
2. Quake photos with at least 1 destroyed building: G beats C0 by at least 0.15.
3. Photos with 5 or more destroyed: G beats C0.
4. Median width at most 4 buildings.
5. The five unseen events: no number predicted.
6. The zero case: no number predicted; the share of "none found" photos that have destroyed buildings, and their share of all destroyed buildings, are reported (validation: 12% and 3.7%).
7. Coverage on photos with at least 1 destroyed building is reported beside the overall coverage.

Damaged (G2):
1. Overall coverage 0.85 to 0.95, with coverage on photos with at least 1 damaged building beside it.
2. Median width at most 5.
3. "None found" should not appear.

Question level, 3,514 clean test questions:
1. Our coverage 0.85 to 0.95.
2. Our median width at least 2× narrower than the blind rule's overall, and narrower on each class.

**Keep rule:** each class's ranges go into reports and the website only if its overall photo-level test coverage is at least 0.85. If not, that is the result, and nothing is re-tuned on the test pairs. The O2 score (question level) is reported either way.

## Step 4 results (1 Dec, the one test run)

**In short:**
- **Destroyed ranges (G) pass the keep rule and ship.** They cover 0.891 of the 2,007 clean test photos, and 0.811 of the 684 photos with destroyed buildings. The median width is 4 overall, and 22 on quake photos with destroyed buildings.
- **Damaged ranges (G2) pass the keep rule too**, at 0.888 overall and 0.839 on the 950 photos with damaged buildings. But they are wider than expected: a median of 8, against an expectation of at most 5.
- **The O2 score:** on the 3,514 clean test questions, our 90% ranges cover 0.887 and are 2.23× narrower than the blind rule's, which covers only 0.833. On destroyed counts the ranges are 1.29× narrower.
- **The second opinion earns its place where it was meant to.** On quake photos with destroyed buildings, G covers 0.732 against 0.475 for the plain range (C0). On photos with 5 or more destroyed, it covers 0.793 against 0.571.
- **The five unseen events:** destroyed 0.869 overall and 0.756 on photos with destroyed buildings. **Noto fails** (0.441 on its 34 photos with destroyed buildings). Joplin holds (0.877 on 81).
- **"None found"** appears on 219 photos, and 16 of them hide destroyed buildings (7.3%). That is 41 of 10,306 destroyed buildings (0.4%).

Every reproduction check passed before the run ([repro_log.txt](step4_results/repro_log.txt)):
- the frozen files are the same as commit `676fc00db` (30 Nov, 23:05);
- R11's destroyed IoU is 0.3984;
- the question accuracies are 34.89%, 32.53% and 32.70%;
- the class codes match on all 3,470 clean questions whose photo is a clean pair.

The run took about 10 minutes on the laptop CPU. The full printout is in [run_log.txt](step4_results/run_log.txt).

### Photo level, 2,007 clean test pairs

| | Destroyed (G) | Damaged (G2) | Destroyed, C0 (comparison) |
|---|---|---|---|
| Coverage, all photos | **0.891** | **0.888** | 0.823 |
| Photos with ≥1 of the class | **0.811** (684) | **0.839** (950) | 0.648 |
| Quake photos with ≥1 | 0.732 (179) | 0.817 (268) | 0.475 |
| Photos with ≥5 | 0.793 (347) | 0.783 (508) | 0.571 |
| "Other" source photos with ≥1 | 0.742 (233) | 0.763 (333) | 0.489 |
| Median width: all / ≥1 / quake ≥1 | **4 / 14 / 22** | **8 / 14 / 20.5** | 4 / 12 / 16 |
| "None found": photos (hiding some) | 219 (16) | 0 | – |

Source: [summary.json](step4_results/summary.json); by hazard, source and event in [coverage_destroyed.csv](step4_results/coverage_destroyed.csv) and [coverage_damaged.csv](step4_results/coverage_damaged.csv). C0 is calibrated on the 605 validation photos for this comparison only. Every photo's ranges are in [photo_ranges_test.csv](step4_results/photo_ranges_test.csv).

**The five unseen events** (coverage on all photos / on photos with ≥1 of the class, with the number of those photos; median width on photos with ≥1 destroyed):

| Event | Pairs | Destroyed (G) | Width, ≥1 | Damaged (G2) |
|---|---|---|---|---|
| mexico_earthquake | 191 | 0.859 / 1.000 (3) | 7 | 0.707 / 0.702 (47) |
| noto_earthquake | 44 | **0.477 / 0.441 (34)** | 47 | 0.750 / 0.690 (29) |
| joplin_tornado | 148 | 0.932 / 0.877 (81) | 24 | 0.966 / 0.956 (114) |
| ian_hurricane | 104 | 0.971 / 1.000 (9) | 23 | 0.798 / 0.632 (57) |
| guatemala_volcano | 26 | 0.846 / 0.500 (8) | 2 | 0.962 / 0.909 (11) |
| **All five** | 513 | **0.869 / 0.756 (135)** | 24 | 0.817 / 0.806 (258) |
| The other 19 events | 1,494 | 0.898 / 0.825 (549) | 12 | 0.913 / 0.851 (692) |

- **Do the earthquake ranges transfer?** Mostly not. Mexico has only 3 photos with destroyed buildings, so the answer rests on Noto, where G covers 0.441 even with a median width of 47. Calibrating on Turkey and Morocco did not carry over to Noto.
- **Turkey itself,** 414 test pairs, covers 0.821 / 0.796 (142). That is below the overall figure, but close to validation's 0.776 on photos with destroyed buildings.

### Question level (Part 2, the O2 score), 3,514 clean test questions

| Questions | n | Blind cover | Blind width | Our cover | Our width | Blind / ours |
|---|---|---|---|---|---|---|
| All | 3,514 | 0.833 | 67 | **0.887** | 30 | **2.23×** |
| Intact | 1,848 | 0.772 | 93 | 0.860 | 41 | 2.27× |
| Damaged | 961 | 0.940 | 54 | 0.900 | 19 | 2.84× |
| Destroyed | 705 | 0.845 | 27 | 0.940 | 21 | **1.29×** |
| Truth ≥ 20 | 1,569 | 0.634 | 93 | 0.842 | 68 | 1.37× |

Source: [questions_test.csv](step4_results/questions_test.csv). For the O2 score only, never for reports. Validation gave 3.15× and 1.56×.

### The expectations, marked

| Part | Expectation (plan section 7) | Result | |
|---|---|---|---|
| Destroyed | 1. Overall coverage 0.85 to 0.95 | 0.891 | met |
| Destroyed | 2. Quake ≥1: G beats C0 by at least 0.15 | 0.732 against 0.475 (+0.257) | met |
| Destroyed | 3. ≥5 destroyed: G beats C0 | 0.793 against 0.571 | met |
| Destroyed | 4. Median width at most 4 | 4 | met |
| Destroyed | 5. The five unseen events | 0.869 / 0.756; Noto 0.441 | reported |
| Destroyed | 6. The zero case | 16 of 219 hide some (7.3%); 0.4% of destroyed buildings | reported |
| Destroyed | 7. Coverage on photos with ≥1 | 0.811 (684 photos) | reported |
| Damaged | 1. Overall coverage 0.85 to 0.95 | 0.888 (≥1: 0.839) | met |
| Damaged | 2. Median width at most 5 | 8 | **not met** |
| Damaged | 3. "None found" does not appear | 0 photos | met |
| Questions | 1. Our coverage 0.85 to 0.95 | 0.887 | met |
| Questions | 2. At least 2× narrower overall, narrower on each class | 2.23×; intact 2.27×, damaged 2.84×, destroyed 1.29× | met |
| Keep rule | Each class's overall coverage at least 0.85 | destroyed 0.891, damaged 0.888 | **both ship** |

Source: [expectations.csv](step4_results/expectations.csv).

### What went against the expectations

1. **Damaged ranges are wider on test:** a median of 8 against 3.9 on validation. They are widest on the unseen events (18) and on quake photos (13). The limit of 5 was set on validation, and the ranges were not re-tuned.
2. **Noto, an unseen earthquake, fails:** 0.477 overall and 0.441 on its 34 photos with destroyed buildings. That is the clearest limit of the ranges.
3. **The question-level gain on destroyed counts is smaller:** 1.29× against 1.56× on validation. It still holds on every class.
4. **Better than expected:** coverage on photos with destroyed buildings rose from 0.776 on validation to 0.811 on test. "None found" hides fewer buildings: 7.3% of those photos, against 11.6% on validation.

### Honest limits (quote numbers in pairs)

- Overall coverage always goes with coverage on photos that have the class: destroyed **0.891 with 0.811**; damaged 0.888 with 0.839.
- The overall width goes with the width on quake photos that have destroyed buildings: **4 with 22**.
- The O2 gain goes with the destroyed gain: **2.23× with 1.29×**.
- The 90% holds on average over photos, not for every kind of photo: quake photos with destroyed buildings get 0.732, and Noto 0.441.
- On the sharper photos the unit is the benchmark's joined blobs (touching buildings merge into one), not single buildings.

## Handover (three lines each)

The call, for every user:
```python
from count_ranges import count_range, sentence
centre, low, high, note = count_range(r11_count, grader_count, source, hazard, cls="destroyed")   # or "damaged"
text = sentence(centre, low, high, note, source, cls="destroyed")  # "about 52 destroyed buildings (likely 9 to 95). ..."
```
- **Abrar (`fixed_flow_c4.py`):** put `low` and `high` in the facts beside C4's count, so the number guard accepts the two range numbers. Both models' counts are needed. Where the grader didn't run, show the bare count, since a range for one model alone is not frozen.
- **Ridita (T2):** use `text` in place of the bare count in the reports. A 0 to 0 range reads "No destroyed buildings found." Wide ranges carry "check this area by eye".
- **Aryan (website):** ranges only on gallery pairs that have both an R11 and a grader count. "Try it" runs one model in the browser, so it shows no range. Tamanna adds the ranges to the site as her Task C idea 1.
