# D8. Open building footprints as the "find" step when no before-photo exists

Part of the D-track (11 Dec 2026, the research link in the supervisor's Google Maps question). Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), section D.

## What
- **Today, without a before-photo,** the system falls back to the after-only U-Net: 0.540 mIoU on the clean validation pairs, against 0.581 for the before-and-after U-Net. Generating a before-photo failed (Layer 3: 0.4216 with pix2pix and 0.3816 with InstructPix2Pix, against a bar of 0.5604).
- **D8 takes the building outlines from open footprint datasets instead,** placed on the photo through its coordinates (xBD photos, A4), then grades each outline with a grader that sees the after-crop:
  - **Google Open Buildings v3:** Africa, South and South-East Asia, Latin America and the Caribbean;
  - **Microsoft's Global ML Building Footprints:** worldwide, including the United States.
- **Two experiments:**
  - **(a) Finding:** footprint outlines against the true building pixels on xBD validation and test pairs with coordinates (A4 matched 433 tier-1 test tiles). Compared with SAM 3 on the before-photo (building IoU 0.630, E3).
  - **(b) Mapping without a before-photo:** footprints + an after-only grader against the after-only U-Net, on the same pairs.

## Why
- The supervisor's Google Maps question has a research side: maps of buildings already exist for most of the world.
- "Find on the before-photo" is our method's core idea, and footprints are a before-photo's outlines without the photo.
- This is the cheap answer to our failed Layer 3.

## What it improves
- **Goal O1** for the after-photo-only case, which is common in a real disaster.

## How
1. **Licences first (needs Abrar's OK before any download):**
   - Open Buildings is CC BY 4.0 and ODbL;
   - Microsoft's footprints are ODbL.

   Record the attribution text in this README.
2. **Coverage check (no download):** which of our events each dataset covers, and the imagery date of the footprints there. A footprint mapped after the disaster may miss a collapsed building.
3. **Download** only the tiles that cover the events' areas. Keep them outside git under `data/footprints/` (large); write the list of files and their sizes here.
4. **(a) Finding:** a CPU script rasterises the footprints on each pair's pixel grid (A4's transform) and scores building IoU against the true mask, by event.
5. **(b) Mapping:** a copy of step 9's notebook with the before-crop removed (an after-only grader), trained on footprints of training images with coordinates. Scored as the hybrid map's find-then-grade path, against the after-only U-Net.

## The rule, fixed before scoring
- **(a)** footprints beat SAM 3's building IoU on the same pairs, or come within 0.05 of it with no before-photo used;
- **(b)** destroyed IoU above the after-only U-Net's on the same pairs, by more than 0.013 (the seed noise), with mIoU not lower by more than 0.005.

## Expectation
- (a) footprints are good on intact areas, but miss buildings built after the footprint's imagery and include buildings already gone.
- (b) likely below the before-and-after map, possibly above the after-only U-Net on destroyed buildings, since a collapsed building's footprint still marks where to look.

## Compute and cost
2 to 3 days of CPU work. About 3 GPU h for (b)'s grader.

## Risks and fallback
- **Coordinates only for xBD photos,** so Turkey and the other DisasterM3 sources can't be tested. Say so.
- **Footprint dates:** report by event.

## Feeds
The CVPR version (a "no before-photo" experiment), the site (an option in Try it for photos with coordinates).

## Related work
- **Continental-scale building detection from high resolution satellite imagery**, Google Open Buildings (Sirko et al., 2021, arXiv).
- **Microsoft Global ML Building Footprints** (GitHub, microsoft/GlobalMLBuildingFootprints).
- **xBD** (Gupta et al., CVPRW 2019).

## Status
- **Go 11 Dec 2026 (Abrar).** Steps 1 to 3 done; (a) and (b) are next.
- **Licence and attribution (step 1):**
  - Microsoft's Global ML Building Footprints are ODbL. Attribution: "Building footprints © Microsoft, ODbL".
  - Our scores and maps made with them can be published with that attribution. ODbL's share-alike applies only if we published a database built from the footprints themselves, which we won't.
  - Google Open Buildings (CC BY 4.0 or ODbL) covers only 4 of our 10 events, so it isn't downloaded for now.
- **Coverage (step 2, [`d8_coverage.py`](d8_coverage.py), [`results/coverage_tiles.csv`](results/coverage_tiles.csv)):**
  - 436 pairs with coordinates (A4's 433 test tiles and the 3 gallery pairs) over 10 events;
  - 22 zoom-9 map tiles, all covered by Microsoft: 30 files ([`results/microsoft_files.csv`](results/microsoft_files.csv)).
- **Download (step 3, [`d8_download.py`](d8_download.py)):** 30 files, 838 MB compressed, in `data/footprints/microsoft/` (git-ignored). Each file's size was checked against Microsoft's index, and its MD5 is recorded in `results/microsoft_downloaded.csv`.
- **(a) result (11 Dec, PC, 5 min; [`d8a_finding.py`](d8a_finding.py), [`results/d8a_summary.json`](results/d8a_summary.json), [`results/d8a_by_event.csv`](results/d8a_by_event.csv)): fails.**
  - **How:** on the 433 clean test pairs A4 located, each tile's transform is fitted from its own xBD label (A4's function), its Microsoft footprints are drawn on the 1024 x 1024 grid, and building IoU is scored against the true mask. SAM 3's building IoU on the same pairs comes from its saved outlines (E7 step 2).
  - **Overall:** footprints 0.438, against SAM 3's 0.507 on the same pairs (-0.068; the rule allowed -0.05). The footprints cover 54% of the true building pixels, and 70% of what they mark is building.
  - **By event:** footprints win only on Mexico City (0.420 against 0.402, 119 pairs) and come close on the Midwest (0.579 against 0.604). They lose most on Santa Rosa (0.468 against 0.757), Florence (0.410 against 0.726) and Haiti (0.269 against 0.553).
  - **Diagnostic, after the verdict, deciding nothing ([`d8a_shift_check.py`](d8a_shift_check.py), [`results/d8a_shift_check.csv`](results/d8a_shift_check.csv)):** moving the footprints by up to 6 px raises every event's IoU, by 0.02 (Midwest) to 0.15 (SoCal). The best shift differs by event (for example Harvey +6, +4 px; Florence -4, -6 px), and several sit at the edge of the ±6 px tested, so the offset can be larger. The footprints were traced from other imagery and are misregistered by about 2 to 3 m or more against these photos; that, not only missing buildings, explains much of the gap.
  - **Against the expectation:** good on intact areas and worse where buildings changed, as expected. Mexico City, dense and mostly standing, is the one win; Santa Rosa, where whole streets burned, is among the worst.
  - **What could still be tried (not planned):** align each photo's footprints to its before-photo (a shift found from the photo's building edges, never from the truth), then re-run (a); only then build (b).
- **(a2) Footprints aligned to each photo before scoring (Abrar's go 12 Dec, item 4 of his list). Written before the run:**
  - **Question:** how much of (a)'s gap to SAM 3 is the footprints' misregistration?
  - **How ([`d8a2_aligned.py`](d8a2_aligned.py)):** for each of the same 433 pairs, the footprint mask is moved by every whole-pixel shift from -10 to +10 px in x and y, and the shift kept is chosen without the truth:
    - **Primary, aligned to SAM 3:** the shift with the highest overlap (IoU) between the footprints and SAM 3's outlines on the before-photo (E7 step 2's `sam3_pre_grid2.zip`). This needs a before-photo, so it measures registration; it is not a finder for photos without one.
    - **Information, aligned to the after-photo:** the shift that puts the most footprint edge pixels on strong edges of the after-photo (Canny), a target that needs no before-photo and no model.
  - **Scored** as in (a): building IoU against the true mask over the 433 pairs, beside SAM 3's 0.5065 on the same pairs.
  - **The rule (same as (a)):** aligned footprints beat SAM 3, or come within 0.05 of it (at least 0.4565). The primary row decides; the after-photo row is information.
  - **Expectation:** (a)'s shift check, which picked each event's shift by the truth, reached 0.47 to 0.50 overall. A per-pair shift picked from SAM 3 should land near that, about 0.46 to 0.49, so a narrow pass is likely; the after-photo alignment weaker, about 0.44 to 0.47. If the primary row passes, (b) becomes worth building with an alignment step; if it fails, footprints stay out.
- **(a2) result (12 Dec, PC, 14 min; [`results/d8a2_summary.json`](results/d8a2_summary.json), [`results/d8a2_by_event.csv`](results/d8a2_by_event.csv), [`results/d8a2_per_pair.csv`](results/d8a2_per_pair.csv)): passes.**
  - **Aligned to SAM 3's before-photo outlines (decides): building IoU 0.548**, against SAM 3's 0.507 on the same 433 pairs (+0.041; unaligned 0.438). Above the expectation (0.46 to 0.49).
  - **Aligned to the after-photo's edges (information): 0.490**, also above the bar (0.4565) and the expectation (0.44 to 0.47). This version needs no before-photo and no model.
  - **By event (SAM 3-aligned):** better than SAM 3 on Mexico City (0.501 against 0.402), Palu (0.613 against 0.550) and the Midwest (0.654 against 0.604); still below it where whole streets burned or flooded: Santa Rosa (0.571 against 0.757), Florence (0.560 against 0.726), Haiti (0.384 against 0.553).
  - **The shifts are large:** the medians run up to 10 px (about 5 m), and 192 of the 433 SAM 3-chosen shifts sit at the ±10 px edge of the search (79 of the edge-chosen ones), so a wider search could gain more. The footprints are drawn from other, often later imagery.
  - **What it means:** most of (a)'s gap was registration, not missing buildings. Footprints shifted onto the photo find buildings at least as well as SAM 3 overall, though not where the disaster removed them.
  - **Next, for Abrar's go:** (b), footprints aligned to the after-photo plus an after-only grader, against the after-only U-Net (about 3 GPU h for the grader). A wider shift search (±20 px) is a free CPU check first.
- **(a3) A wider shift search, ±20 px (Abrar's go 12 Dec, with (b)). Written before the run:**
  - **How:** [`d8a2_aligned.py`](d8a2_aligned.py) unchanged except the search radius (`python d8a2_aligned.py 20`); outputs carry `_r20`.
  - **What it decides:** only the search radius (b) uses. (b) aligns to the after-photo's edges, since it is for photos without a before-photo; the SAM 3 row is reported beside it.
  - **Choice, fixed now:** ±20 px if the edge-aligned building IoU rises by more than 0.005 over ±10 px (0.490); otherwise ±10 px, the smaller search, which risks fewer wrong matches.
  - **Expectation:** with 192 SAM 3 shifts and 79 edge shifts at the ±10 px edge, a small gain: edges about 0.49 to 0.51, SAM 3 about 0.55 to 0.57.
  - **Result ([`results/d8a2_summary_r20.json`](results/d8a2_summary_r20.json)):** edge-aligned 0.488 (±10 px: 0.490), SAM 3-aligned 0.552 (±10 px: 0.548); at the search edge now 5 and 19 tiles. The edge alignment gains nothing, so **(b) uses ±10 px**, as fixed. Against the expectation: the SAM 3 row as expected, the edge row just below it. The largest shifts are Harvey's (+13, +5 px) and Palu's (-5, -10 px).
- **(b) Mapping without a before-photo (Abrar's go 12 Dec). Plan, rule and expectation written before any (b) run:**
  - **Tiles with coordinates ([`d8b_coverage.py`](d8b_coverage.py), [`results/d8b_tiles.csv`](results/d8b_tiles.csv)):** 4,566 DisasterM3 xBD training images whose label is on this PC (16 events), 375 of the 605 clean validation pairs, and A4's 978 test pairs. They need 16 more Microsoft files (273 MiB) beside the 30 already here.
  - **Finding:** each tile's footprints, shifted onto its after-photo's edges with the search radius (a3) picks; each footprint polygon is one outline (no SAM 3, no before-photo).
  - **Grading:** step 9's grader (ResNet-50, 160 px crops with 96 px of surroundings, the same labels including "none", the same per-class offsets chosen on held-out training tiles), with the before-crop removed: it sees the after-crop only. Trained on the footprint outlines of the training tiles, each labelled from the true mask as step 9 labels SAM 3's outlines; 10% of the training tiles held out for the epoch and offsets. Three seeds, averaged, as in the hybrid map.
  - **The map:** each outline painted with its grade. The reference is the after-only U-Net with TTA (today's fallback without a before-photo) on the same pairs.
  - **The rule (README's, made exact):** decided on the 375 clean validation pairs: destroyed IoU above the after-only U-Net's by more than 0.013, and mIoU not lower by more than 0.005. Only if it passes, the 978 test pairs once.
  - **Expectation:** the footprints' building IoU after edge alignment (0.49) is below the after-only U-Net's (0.59 on clean validation), so mIoU is likely lower by more than 0.005 and (b) likely fails on mIoU. Destroyed IoU could come close to or above the U-Net's (about 0.25 to 0.32 against its 0.29), because a destroyed building's footprint still marks where it stood.
  - **Progress (12 Dec):**
    - 16 more Microsoft files downloaded (46 in all, 1.1 GB, sizes checked against the index; [`d8_download.py`](d8_download.py) now takes the file list as an argument).
    - The outlines ([`d8b_instances.py`](d8b_instances.py), 101 min on the PC, ±10 px): 5,919 tiles, 288,000 footprints (training 178,809 on 4,566 tiles, validation 19,734 on 375, test 89,177 on 978); 16% of the shifts sit at the ±10 px edge. **Cross-check:** on (a)'s 433 test pairs these maps give building IoU 0.4898, exactly (a2)'s edge-aligned figure. The maps are git-ignored (regenerable).
    - Uploaded as the private dataset `abrarmohammedtanzim/d8b-footprint-outlines` (with E6's test list and masks and E5's 40 leaked pairs). Kaggle unpacked the zips into folders, so the notebook reads either.
    - The notebook ([`build_d8b_notebook.py`](build_d8b_notebook.py) builds [`d8b/d8b-footprint-after-grader.ipynb`](d8b/d8b-footprint-after-grader.ipynb) from step 9's; its environment and data cells verbatim): smoke test passed end to end, full run on acc1 17:22 to 19:00.
- **(b) result (12 Dec, acc1, 1.6 GPU h; [`d8b/full_out/d8b/summary.json`](d8b/full_out/d8b/summary.json), [`README`](d8b/full_out/d8b/README.md), [`val_per_pair.csv`](d8b/full_out/d8b/val_per_pair.csv)): fails. The test pairs were not used.**
  - **Self-check passed:** R9 with TTA on the 605 clean validation pairs gave mIoU 0.5402 and destroyed IoU 0.2874, exactly its published scores, so the reference is loaded and fed as before.
  - **Graders:** trained on 52,662 footprint outlines of 3,588 tiles (383 held out); held-out mean grade IoU 0.589, 0.593 and 0.598 for seeds 42, 43, 44 (step 9's two-photo graders: 0.626 to 0.631). All three pushed to Hugging Face (`d8b/`); local copies deleted.

    | 375 clean validation pairs | mIoU | Destroyed IoU | Building IoU |
    |---|---|---|---|
    | Footprints + after-only grader | 0.5362 | 0.2647 | 0.5704 |
    | After-only U-Net (R9) with TTA | **0.5872** | **0.3645** | **0.6282** |

  - **Against the rule:** destroyed -0.100 (needed above +0.013), mIoU -0.051 (allowed -0.005). Fails on both.
  - **Against the expectation:** mIoU failed as expected; destroyed IoU (0.265) landed inside the expected 0.25 to 0.32, but R9 scores 0.365 on these 375 pairs (0.287 on all 605), so the gap is much larger than expected.
  - **Where it loses (destroyed IoU, footprints against R9):** the wildfires, Portugal (94 pairs) 0.035 against 0.279, Pinery 0.000 against 0.277, Santa Rosa 0.275 against 0.579, Woolsey 0.420 against 0.665. The footprints were traced from imagery taken after these fires, so burned houses often have no footprint and can't be found. It wins only on Lower Puna (0.461 against 0.000) and Michael (0.131 against 0.081).
  - **What it means:** footprints line up with the photos once shifted ((a2)), but as the only "find" step without a before-photo they miss exactly the buildings that matter most, those the disaster removed. The after-only U-Net stays the fallback. Footprints could still help where they predate the disaster (their imagery dates aren't in Microsoft's files), or as a check beside the U-Net; neither is planned.
- **The downsides, as weighed 11 Dec:** disk space (838 MB of D:'s 18 GB); footprint dates, which may be later than the disaster, so results are reported by event; and the ODbL terms above. None is a risk to the site or the data.
