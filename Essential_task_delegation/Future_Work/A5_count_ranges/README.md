# A5: Fixing the count ranges (damaged width and the Noto earthquake failure)

Future-work item A5 of [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md). CPU only, on this PC, using **validation files only** (no test file opened or tuned on; Plan 3's original files stay untouched).

**Pre-registration note (9 Dec 2026):** The sections from "What" through "Expectation before the run" were fixed before running [study_count_ranges.py](study_count_ranges.py). Results are recorded below them.

## What

A validation-only study of split conformal building-count ranges on the 605 clean validation photos (`Tamanna_task_2/Plan_3/step2_results/counts_val.csv`), investigating two measured weaknesses of the frozen Plan 3 ranges:
1. **Damaged range width:** on the 2,007 test pairs, damaged ranges (`G2`) had median width 8 (exceeding the limit of 5, which itself was raised from 3 after seeing validation numbers).
2. **Noto earthquake failure:** on the 2,007 test pairs, destroyed ranges (`G`) covered only 44.1% of the Noto earthquake's 34 photos with destroyed buildings.

## Why

- Honest count ranges are a headline trust feature of Aftermap (89.1% overall destroyed coverage on the 2,007 test pairs; Goals O2 and O3).
- Narrowing damaged ranges without losing coverage and diagnosing whether validation can support a stronger sharper-earthquake group must be done strictly on validation so the held-out test set is not re-tuned.

## What it improves

- Tests whether source-aware scaling (not adding find-then-grade disagreement noise on xBD photos where the hybrid map uses the U-Net alone), dampened disagreement, asymmetric conformal bounds, resolution-by-hazard grouping, or calibrating on the final 3-grader ensemble (step 9) beats today's frozen `G` (destroyed) and `G2` (damaged) rules on validation.
- Quantifies the validation earthquake sample limit (Turkey + Morocco) honestly before deciding whether any new range deserves a second test look.

## How

1. **Inputs (validation only, all on this PC):**
   - `Tamanna_task_2/Plan_3/step2_results/counts_val.csv` (605 clean validation photos: true counts, U-Net `R11` counts, first-hybrid ResNet-18 grader counts seeds 42/43/44, event, hazard, source).
   - `Champion_Task/R16c-results/step9/step9/instances_val_step9.csv` and `calibration.json` (final hybrid E9 three-grader ResNet-50 ensemble counts on the same 605 validation photos, outlines `>= 20 px`).
2. **Reproduction gate (stops if not met):**
   - Reproduce Plan 3's published 300-split validation metrics (`seed 0`, 50/50 split, `alpha = 0.10`) for `C0`, `C1`, `G`, `G2`, `G3` on both destroyed and damaged (seed 42) to within `0.001`.
3. **Validation structural check for the Noto/earthquake question:**
   - Count earthquake photos by source (`xBD` vs `other`) and by event in the 605 validation pairs, recording how many have `>= 1` destroyed building.
4. **Candidate variants tested strictly on validation (300 random 50/50 splits AND 24-event leave-one-event-out):**
   - Baselines: `G` (frozen destroyed), `G2` (frozen damaged), `G3` (`hazard x busy x source`, second-opinion scale).
   - `src_scale_G` (`hazard x busy`) and `src_scale_G2` (`source x busy`) and `src_scale_G3` (`hazard x busy x source`): use plain scale `sqrt(r) + 1` on `xBD` (where C4 trusts U-Net alone, avoiding grader disagreement width bloat on xBD) and `sqrt(max(r,g)) + 1 + |r - g|` on non-xBD (`other`).
   - `half_disagree_G` (`hazard x busy`) and `half_disagree_G2` (`source x busy`): `sqrt(max(r,g)) + 1 + 0.5 * |r - g|`.
   - `asym_G` (`hazard x busy`) and `asym_G2` (`source x busy`): two-sided asymmetric split conformal bounds (`q_lo` and `q_hi` each at `alpha/2 = 0.05` on signed residuals `(centre - t)/scale` and `(t - centre)/scale`).
   - `E9_G` and `E9_G2` and `E9_src_G2`: same rules centered on the final hybrid E9's 3-grader ensemble counts (instead of the earlier seed-42 ResNet-18 grader) to test whether the better step-9 graders narrow ranges naturally.
5. **Pass rules (fixed before running):**
   - **Destroyed (to replace frozen `G`):** on 300 validation splits AND leave-one-event-out, overall coverage `>= 0.88`, median width `<= 3.0`, AND beats frozen `G` on **both** `>= 1` destroyed coverage (`+0.02` or more) and leave-one-event-out earthquake coverage without widening `>= 1` median width by more than 2 buildings.
   - **Damaged (to replace frozen `G2`):** on 300 validation splits AND leave-one-event-out, overall coverage `>= 0.88`, `>= 1` damaged coverage within `0.01` of `G2` (`>= 0.857`), AND strictly narrower median width than `G2` (`<= 3.5` on validation, targeting test median `<= 6`).
   - **Test-set rule:** NO test file is read here. Only if a candidate clearly passes on validation would Abrar be asked whether to run a single labelled second look on the 2,007 test pairs.

## Expectation before the run (fixed 9 Dec 2026)

- **Reproduction gate:** exact match to Plan 3's published numbers (`G` destroyed: `0.920 / 0.776 / 2.1`; `G2` damaged: `0.931 / 0.865 / 3.9`).
- **Earthquake validation gate:** all 67 validation earthquake photos are non-xBD (64 Turkey, 3 Morocco with 0 destroyed), so a "sharper earthquake" group is identical to today's `quake` group on validation and cannot separately diagnose Noto's undercounting failure.
- **Damaged width:** removing xBD grader disagreement from xBD's scale (`src_scale_G2`) or using `E9` counts may trim validation median width slightly (`~0.3 to 0.8`), but likely at the cost of lower `>= 1` / `>= 5` damaged coverage; narrowing damaged substantially without a better damaged counter is unlikely.
- **Destroyed / Noto:** no grouping rule on validation alone can safely fix Noto without widening ranges elsewhere, so keeping today's ranges (or switching only if `src_scale`/`E9` cleanly passes) is the likely outcome.

## Actual result against the expectation

**Run on 9 Dec 2026 (validation only; no test file opened). Verdict: no candidate strictly passes the pre-registered bar, so frozen `G` (destroyed) and `G2` (damaged) stay. One candidate (`src_scale_G2_c4busy`) reveals the exact cause of damaged width bloat and misses the strict LOEO bar by 0.0011.**

### 1. Reproduction gate (`results/reproduction_check.csv`)
**PASS (10 / 10).** All five Plan 3 baselines (`C0`, `C1`, `G`, `G2`, `G3`) reproduced published validation metrics on both destroyed and damaged counts to within `0.000` (largest coverage difference `0.000`, width difference `0.0`).

### 2. Validation earthquake gate for Noto (`results/validation_quake_gate.csv`)
| Event | Source | Photos | Photos with `>= 1` destroyed | True destroyed | U-Net (`R11`) | Grader seed 42 | Final 3-grader ensemble (`E9`) |
|---|---|---:|---:|---:|---:|---:|---:|
| `turkey_earthquake` | `other` | 64 | 20 | 144 | 0 | 495 | 194 |
| `morroco_earthquake` | `other` | 3 | 0 | 0 | 5 | 1 | 0 |

- Every earthquake photo in the 605 clean validation set is `other` (non-xBD), and only Turkey has destroyed buildings (`20` photos). Therefore, adding a `"sharper earthquake"` stratum (`source x hazard x busy`) is identical to `quake` on validation and cannot separately fix Noto's undercounting failure.
- Note that the final step-9 3-grader ensemble (`E9`) cuts Turkey overcounting dramatically (`194` vs `495` against truth `144`), though `E9_G` still does not beat frozen `G` on `>= 1` coverage (`0.766` vs `0.776`).

### 3. Candidate results on 605 validation photos (`results/candidates_validation.csv`)

#### Destroyed buildings (frozen baseline: `G`, `0.920 / 0.776 / med_w 2.06`, LOEO `0.917 / 0.765 / quake 0.900`)
| Variant | Groups | All (300 splits) | `>= 1` | Quake `>= 1` | `>= 5` | Med width | LOEO all | LOEO `>= 1` | LOEO quake `>= 1` | LOEO med width | Passes? |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`G` (frozen)** | 10 | 0.920 | 0.776 | 0.836 | 0.777 | 2.06 | 0.917 | 0.765 | 0.900 | 2.0 | baseline |
| `G3` (`hazard x busy x src`) | 15 | 0.921 | 0.778 | 0.836 | 0.781 | 2.12 | 0.917 | 0.765 | 0.900 | 2.0 | baseline |
| `src_scale_G` | 10 | 0.923 | 0.768 | 0.836 | 0.738 | 1.99 | 0.922 | 0.754 | 0.950 | 2.0 | No (`ge1` -0.008) |
| `src_scale_G2` | 4 | 0.923 | 0.762 | 0.841 | 0.703 | 0.98 | 0.922 | 0.770 | 0.900 | 1.0 | No (`ge1` -0.014) |
| `half_disagree_G` | 10 | 0.915 | 0.763 | 0.799 | 0.755 | 2.03 | 0.899 | 0.749 | 0.750 | 2.0 | No |
| `asym_G` | 10 | 0.930 | 0.869 | 0.789 | 0.802 | 4.44 | 0.912 | 0.836 | 0.750 | 4.0 | No (`med_w > 3.0`, LOEO quake drops) |
| `E9_G` | 10 | 0.924 | 0.766 | 0.822 | 0.748 | 1.82 | 0.922 | 0.754 | 0.900 | 2.0 | No (`ge1` -0.010) |

#### Damaged buildings (frozen baseline: `G2`, `0.931 / 0.865 / med_w 3.94`, LOEO `0.934 / 0.870 / quake 0.893`)
| Variant | Groups | All (300 splits) | `>= 1` | Quake `>= 1` | `>= 5` | Med width | LOEO all | LOEO `>= 1` | LOEO quake `>= 1` | LOEO med width | Passes? |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`G2` (frozen)** | 4 | 0.931 | 0.865 | 0.873 | 0.854 | 3.94 | 0.934 | 0.870 | 0.893 | 4.0 | baseline |
| `src_scale_G` | 10 | 0.932 | 0.865 | 0.887 | 0.848 | 3.11 | 0.916 | 0.841 | 0.714 | 3.0 | No (LOEO `ge1` -0.029) |
| `src_scale_G2` | 4 | 0.929 | 0.857 | 0.873 | 0.827 | 2.82 | 0.927 | 0.856 | 0.893 | 3.0 | No (LOEO `ge1` -0.014) |
| **`src_scale_G2_c4busy`** | **4** | **0.933** | **0.861** | **0.873** | **0.843** | **2.52** | **0.931** | **0.859** | **0.893** | **2.0** | **Near miss** (`loeo_ge1` 0.8593 vs bar 0.8604, -0.0011) |
| `half_disagree_G2` | 4 | 0.924 | 0.850 | 0.843 | 0.835 | 3.03 | 0.929 | 0.856 | 0.893 | 3.0 | No (`ge1` -0.015) |
| `asym_G2` | 4 | 0.921 | 0.876 | 0.905 | 0.839 | 5.41 | 0.909 | 0.852 | 0.679 | 4.0 | No (`med_w` widens to 5.41) |
| `E9_src_G2` | 4 | 0.930 | 0.853 | 0.846 | 0.820 | 3.07 | 0.931 | 0.856 | 0.929 | 3.0 | No (`ge1` -0.012) |

### 4. Key takeaway (honest diagnosis)
- **Why damaged ranges were wide in Plan 3:** `G2` added `|r - g|` (U-Net vs find-then-grade disagreement) into the scale even on **xBD photos**, where the hybrid map uses the U-Net alone (`r`). Removing that irrelevant disagreement on xBD (`src_scale_G2_c4busy`) cuts validation median width from **`3.94` to `2.52`** (and LOEO median width from `4.0` to `2.0`, under Plan 3's original `<= 3.0` cap!) while keeping overall coverage higher (`0.933` vs `0.931`) and earthquake coverage identical (`0.873` / `0.893`). Because its LOEO `>= 1` coverage (`0.8593`) fell `0.0011` below the strict pre-registered `-0.01` margin (`0.8604`), we do **not** move the goalpost or score the test set here.
- **Why Noto cannot be fixed from validation alone:** validation has only 20 earthquake photos with destroyed buildings, all from Turkey, where find-then-grade overcounts (`495` vs `144`), the opposite of Noto's undercounting.

## Files

- `README.md`: this report (pre-registered rules, expectations, and results).
- `study_count_ranges.py`: validation-only script (reproduces Plan 3 and evaluates all 16 variants across 300 splits and 24-event LOEO).
- `results/summary.json`: aggregate gate and pass-rule summary.
- `results/reproduction_check.csv`: 10/10 exact match against Plan 3 published numbers.
- `results/validation_quake_gate.csv`: earthquake counts in validation (Turkey and Morocco).
- `results/candidates_validation.csv`: full metrics for all 16 variants across both classes.

## Alternatives considered and why not

- **Tune a Noto-specific multiplier on test pairs:** forbidden by validation-only discipline.
- **Asymmetric conformal intervals (`asym_G`, `asym_G2`):** splits `alpha/2 = 0.05` on each side, which doubles quantile tail sensitivity in small groups and widens median width (`4.44` destroyed, `5.41` damaged) while hurting LOEO earthquake coverage.
- **Re-calibrating only on `E9` counts:** lowers Turkey overcount (`194` vs `495`) and shrinks width slightly (`1.82` destroyed, `3.65` damaged), but trims `>= 1` coverage below `G` and `G2`.

## What could still be done

1. Ask Abrar whether `src_scale_G2_c4busy` (the clean `2.52` median-width damaged candidate that missed the strict LOEO bar by `0.0011`) is worth one explicitly labelled second look on the 2,007 test pairs, or whether to keep frozen `G` and `G2` and state the `src_scale_G2_c4busy` validation finding as a future-work note.
2. Fixing the Noto failure genuinely requires non-Turkey earthquake calibration tiles outside DisasterM3's splits (hash-checked against all splits first, then mapped on a GPU).
