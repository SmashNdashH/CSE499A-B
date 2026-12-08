# Task C: Tamanna's website ideas 1, 2, 4 and 5 (done 7 Dec 2026)

Built by Abrar for Tamanna's Plan 4 ([brief, section 3b](Plan_4_Brief.md)), in both prototypes of the website: [T3_Website](../../T3_Website/) and [T3_Website_v2](../../T3_Website_v2/). Each idea follows the rules the brief fixed for it on 1 Dec. Ideas 3, 7 and 8 were for later and were not built.

| Idea | Where it shows | The brief's rule | Kept? |
|---|---|---|---|
| 2. Where the model was wrong | Explore, gallery pairs: a switch in the layers panel | Gallery pairs only; the new colours pass `npm run palette` | Yes |
| 4. Written summary ("Look here first") | Explore and Try it: a panel under the map | Says it was written by code, not by an AI model; gives no orders; every number from the table | Yes |
| 5. Our own reports | Reports page, first section | Labelled as our system's reports on those two pairs, with the date; DisasTeller's samples stay labelled as theirs | Yes |
| 1. Count ranges | Explore: inside the written summary, on five gallery pairs | Only after H5's freeze and test; "none found" for 0 to 0; only with the method the ranges were calibrated on | Yes |

## Idea 2: where the model was wrong

![The Santa Rosa wildfire gallery pair with the mistake layer on](results/TaskC/idea2_where_wrong_v2.png)

- **What it shows:** each pixel of the model's map compared with the true mask, in four colours: right grade (white, faint), wrong grade (magenta), missed building (blue), false alarm (yellow). The four colours were picked to stay apart for colour-blind readers and pass the palette check.
- **How:** the page reads the method's `mask.png` and the pair's `gt.png` (both already in the gallery files) and paints each pixel from a 4×4 table: model class (0 to 3) against true class (0 to 3). While the layer is on, the damage colours are hidden so the two don't mix.
- **Rule kept:** the switch exists only on gallery pairs. A visitor's photo on Try it has no true mask, so the switch is not offered there.
- **Check:** the layer's pixel counts on the Santa Rosa pair (the gallery's first pair) equal a Python count of the same two files exactly (none 686,065; right 284,695; wrong grade 2,088; missed 17,547; false alarm 58,181). The 4×4 table is asserted in `scripts/selfcheck.ts`.
- **Files:** `src/core/buildings.ts` (`mistakeKind`), `src/core/palette.ts` (`MISTAKE_COLOURS`), `src/core/gallery.ts` (`paintPngPair`), `src/components/OfflineCanvas.tsx`, `src/components/SplineLayersPanel.tsx`, `src/index.css`, `scripts/check-palette.ts`, `scripts/selfcheck.ts`.

## Idea 4: the written summary

![The written summary under the Santa Rosa gallery map](results/TaskC/idea4_written_summary_v1.png)

- **What it shows:** under the map, a few sentences: how many buildings the map finds per grade, each hot spot with the number of destroyed buildings within 100 px of it, the safe areas with their distance from damage, and the limits ("A model's estimate, to be checked by people on the ground", pixels not metres, merged patches on pixel maps).
- **How:** `src/core/summary.ts` builds the sentences from the building table and `hotspots.json`. The wording is fixed in code, so it works with the browser model alone on Try it, and no language model is involved.
- **Rule kept:** its first line says "Written by code from this map's building table, not by an AI model." It names places and counts and never tells anyone where to send teams.
- **Check:** `scripts/selfcheck.ts` builds a summary from a test table and asserts the counts, the destroyed buildings near a hot spot, the safe-area line and the extra caveat on pixel maps.
- **Files:** `src/core/summary.ts`, `src/components/WrittenSummary.tsx`, `src/components/Workspace.tsx`, `src/site/site.css`, `scripts/selfcheck.ts`.

## Idea 5: our system's own reports

![The Reports page: the Turkey pair's labelled map beside its Expert team report](results/TaskC/idea5_our_reports_v2.png)

- **What it shows:** the 12 reports our offline chain wrote on 20 Nov for two unseen test pairs (Turkey earthquake and Santa Rosa wildfire; six reports each), word for word from [run 4](../../Offline_RAG_KR2/results/t2_step5_c4_fix3/README.md). Beside each pair's reports sits the labelled map that run saved (hot spots H1 to H3, safe areas S1 to S3), with a switch to lay C4's damage map on top.
- **Rule kept:** the section is titled "Our system's reports on two unseen test pairs", and the date is given. DisasTeller's run on its own sample photos moves below, titled "The first offline run (11 Nov), on DisasTeller's sample photos", with its known errors still marked.
- **Number check:** the panel cites the site fact `report_number_check` (0 wrong, unsourced or misused numbers in the 12 reports), linked to its source.
- **On a phone** the map sits above the report tabs ([screenshot](results/TaskC/idea5_our_reports_v1_phone.png)).
- **Wrong words marked (7 Dec):** as on the 11 Nov run, wrong phrases are underlined in place and explained in numbered notes under the report; the text is never edited. Every number had passed the number check, so all the marks are wording, checked against the photos, the damage map and the two photo descriptions our 7B wrote at the start of the run (`llm_calls.jsonl`):
  - **Turkey (22 phrases, 46 marks over the six reports):** the 7B described the after-photo as a flood ("Roads appear inundated"), and the reports carried that on; "32 buildings ... in the north-west" (the counts are for the whole photo, and only about one in five destroyed regions on the map is in the north-west); plans written as if done ("shelters were established"); an invented hotline and website; "stay indoors"; cracks that can't be seen at this resolution; "ensuring safety" for areas that are only far from mapped damage.
  - **Santa Rosa (10 phrases, 14 marks):** the before-photo described as already burned; "no vegetation is visible" (the after-photo shows many trees); hospitals the map can't identify; "3 damaged structures" for 3 pixel patches; an invented hotline; "safe from the wildfire's impact".
  - The list is `OUR_ERRORS` in `src/core/reportNotes.ts`; the marking function moved to `src/core/flag.tsx`, shared with the 11 Nov run. `scripts/selfcheck.ts` checks that every phrase is still in its pair's reports and that no two marks overlap.
- **Files:** `src/components/OurReports.tsx`, `src/pages/Reports.tsx`, `src/site/site.css`, and `public/reports/c4/` (the 12 text files, `map.webp` and `c4_map.png` for each pair).

## Idea 1: count ranges

![The written summary with the likely counts for the Santa Rosa gallery pair](results/TaskC/idea1_count_ranges_v2.png)

- **What it shows:** in the written summary, a "Likely counts" list, for example "About 39 destroyed areas (likely 8 to 70). Our two models disagree here; check this area by eye." Under it: on the 2,007 unseen test photos the true count fell inside the range for 89.1% of photos for destroyed buildings (81.1% of the 684 that have some) and 88.8% for damaged ones (83.9% of the 950 that have some), all four linked to [H5's README](../Plan_3/README.md). The pairs were added on 8 Dec, after Tamanna's check: H5's rule is to always give the overall coverage together with the coverage on photos that have the class.
- **Where the ranges come from:** H5 (Tamanna's Plan 3) froze the rule on the 605 clean validation photos on 30 Nov and tested it once on 1 Dec. Each range is that frozen rule's output for the photo, copied from [`ranges_val_per_photo.csv`](../Plan_3/step3_results/ranges_val_per_photo.csv) into `src/data/count_ranges.json`. The wording is H5's own `sentence()` from [`count_ranges.py`](../Plan_3/count_ranges.py): "areas" on xBD photos, whose counts are patches of pixels; "No ... found" for a 0 to 0 range.
- **Rule kept (the right method only):** the ranges are centred on C4's count, which is R11's (the before-and-after U-Net) on xBD photos. So they show only with the before-and-after map, and only when the table's counts equal the centres H5 used. The self-check asserts that for every pair in the file.
- **Not shown on:** the Turkey gallery pair (its find-then-grade table counts 2 destroyed buildings, where H5's grader count is 6, so the range would not belong to the shown count), the find-then-grade map of any pair, and visitors' photos.
- **Said plainly on the page:** the six gallery pairs are among the 605 photos the ranges were set on, so a range holding there is no test; the test is the 2,007 unseen photos.
- **Files:** `src/data/count_ranges.json`, `src/core/summary.ts` (`rangeSentence`), `src/components/WrittenSummary.tsx`, `src/data/facts.json` (facts `count_range_cover_destroyed` and `count_range_cover_damaged`), `scripts/selfcheck.ts`.

## Checks (7 Dec, this PC)

| Check | Prototype 2 | Prototype 1 |
|---|---|---|
| `scripts/selfcheck.ts` (in the build) | passed, including the summary, the ranges and the mistake table | passed |
| Facts check | 51 facts, 21 anchors; passes except one warning: the ten-events README (`t2_step8_ten`) is not committed yet | same |
| `typecheck`, `lint`, `build` | pass | pass |
| Headless Chrome, desktop and phone | no console errors on Explore and Reports | no console errors on Explore and Reports |
| `npm run deploy:check` (strict) | stops only at the uncommitted ten-events README; passes once it is committed | same |
| Lighthouse 12 (performance at least 94, accessibility 100), local preview build, after the speed fixes of 7 Dec | **Accessibility 100**, best practices 100, on Explore and Reports, mobile and desktop. **Performance:** desktop Explore 100, Reports 99 (pass); mobile Explore 90, Reports 92 (**2 to 4 below the bar**; before the fixes 83 and 68) | **Accessibility 100**, best practices 100. **Performance:** desktop Explore 100, Reports 100 (pass); mobile Explore 90 to 92, Reports 93 (**1 to 4 below**; before 91 and 75) |
| The browser model check | not rerun: Task C does not touch the model or Try it's runner | not rerun |

## Open

- **Mobile speed, 7 Dec fixes:** three changes, in both prototypes unless noted.
  - Painting a map layer (the damage overlay on Reports; the truth, mistake and heat layers on Explore) used `canvas.toDataURL()`, which encodes the PNG on the page's only thread, and a `Map` lookup per pixel. It now uses a typed colour table and `canvas.toBlob()` (`src/core/gallery.ts`). The mistake layer's pixel counts are unchanged (686,065 / 284,695 / 2,088 / 17,547 / 58,181). Reports' blocking time fell from 530 ms to 20 ms.
  - Prototype 2: the home page imported a small WebGL test from `HeroScene3D.tsx`, which pulled the whole 3D library into every page. The test moved to `src/core/webgl.ts`; the main script fell from 849 KB to 309 KB, and the 3D scene now loads only on Home (checked: it still draws, with no console errors).
  - Lighthouse's one accessibility finding, `<article role="tabpanel">` on Reports, is fixed (a `div` now).
  - Tried and reverted: fetching Explore's first photo early from the page shell. It competed with the scripts on the simulated slow connection and dropped Explore from 90 to 86.
- **Still 1 to 4 points under 94 on mobile.** What's left: the 20 KB stylesheet blocks the first paint (about 0.3 s), and the page draws only after its scripts run, so Explore's photo is found late. Closing that gap needs pre-rendered HTML or inlined CSS, a larger change. Desktop passes everywhere.
- **The Turkey pair's count (checked 7 Dec):** the site's find-then-grade table shows 2 destroyed buildings and H5's grader count is 6, on the same 60 SAM 3 outlines graded by the same seed-42 grader. Two differences explain it:
  - **Label offsets.** The hybrid map and the site's export add the grader's calibrated offsets to its log-probabilities before picking a class (intact 0, damaged -1.75, destroyed -4.0, not a building -1.25; [calibration.json](../../Champion_Task/R16c-results/step5/calibration.json)). H5 took the grader's raw top choice ([step2_validation.py](../Plan_3/step2_validation.py), line 71). On this photo, raw: 36 intact, 6 destroyed, 18 not a building; with the offsets: 47 intact, 3 destroyed, 10 not a building.
  - **Joined outlines.** The site's table joins touching outlines of the same class into one region: 3 destroyed outlines become 2 regions, and 47 intact become 32.
  - **What it means:** on xBD photos H5's centre is the hybrid map's count exactly (the U-Net's). On the sharper photos it is the grader's raw count, not the count the hybrid map shows. H5's coverage (89.1% and 88.8%) holds for its own centre, so the site shows ranges only on the xBD pairs, and the fact's description now says how the centre is made.
- **Other wording errors may be unmarked** in our 12 reports: the marks cover what was checked on 7 Dec against the photos, the damage map and the 7B's photo descriptions.
