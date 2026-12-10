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
Planned 11 Dec 2026. Needs Abrar's OK for the downloads.
