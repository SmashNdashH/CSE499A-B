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
- **The downsides, as weighed 11 Dec:** disk space (838 MB of D:'s 18 GB); footprint dates, which may be later than the disaster, so results are reported by event; and the ODbL terms above. None is a risk to the site or the data.
