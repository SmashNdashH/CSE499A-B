# C6 + D9. Roads that may be blocked, open routes to the hot spots, and the nearest hospitals: street-level facts checked by code

Future-work items C6 (cleared access routes) and D9 (map + graph + reports: street-level relations checked by code) of [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md). Abrar's order (19 Dec): "C6 and C5 together with D9". CPU only, on this PC, no downloads: it reads data already stored.

## What
For the 4 gallery pairs placed on the map by A4 (Harvey flood, Moore tornado, Palu tsunami, Santa Rosa wildfire), with the OpenStreetMap data D6 stored with the site:
1. **Roads near destroyed buildings (C6):** every road in the photo, sampled every 2 m and placed on the photo by A4's transform, is marked "may be blocked" where it passes within 20 m of a building our map grades destroyed. Debris from a destroyed building can block the road beside it; a building map can say no more than that.
2. **Open routes (C6):** the road network as a graph; the shortest route from the edge of the photo to each of our map's hot spots that avoids the "may be blocked" stretches, with its length in metres, or "no open route".
3. **Street-level facts (D9):** the nearest hospital, clinic and shelter in OpenStreetMap to each hot spot: distance in metres and compass direction, as a fact block in the form the report flow already reads ("map reading made by the code"), so a later report run can state them as checked facts.

## Why
- The site's "future ideas" and the deck's "real coordinates": responders need to know which roads are likely blocked and how to reach the worst damage, not only where it is.
- D9 answers the supervisor's map-and-graph question (11 Dec): the reports may state street-level relations, but only ones the code has checked.

## How
- **Data, all stored on this PC:**
  - photo transform: A4, in `T3_Website_v2/public/data/<pair>/pair.json` ("geo");
  - our maps: `methods/<method>/mask.png`, with the hybrid map's method for xBD photos, the before-and-after U-Net, as the main one and find-then-grade reported beside it;
  - hot spots: `methods/<method>/hotspots.json`;
  - the true labels: `gt.png`;
  - OpenStreetMap roads and points of interest: `T3_Website_v2/public/basemap/<pair>.pmtiles` (Protomaps' build of 10 Dec, ODbL), read by `c6_extract_osm.mjs` with the map packages the site already has.
- **The test of item 1:** the same "may be blocked" marking made from the true labels (`gt.png`, destroyed pixels) instead of our map. Our map's marking is scored against it by road length: precision, recall and F1, pooled over the 4 pairs.

## The rule (fixed 19 Dec, before any code ran)
1. **Our map's "may be blocked" road stretches agree with those from the true labels: F1 at least 0.60**, by road length, pooled over the 4 pairs, with the hybrid map's method (the U-Net on xBD photos).
2. **Every street-level fact is computed by code** from the map and OpenStreetMap and carries its source (road, point of interest and photo), so none is written by a model.
- **Reported, not gating:**
  - F1 per pair and for find-then-grade;
  - the share of road length that may be blocked (ours and the truth's);
  - open routes to each hot spot;
  - the nearest hospital, clinic and shelter;
  - how many points of interest OpenStreetMap has in each area.
- **Why this rule:** there is no ground truth for blocked roads, but the true building labels give the marking a building map should produce if it were right, so the test isolates our map's error. 20 m is about a building's height plus a lane, how far collapse debris usually reaches. It is fixed now and not tuned.
- **Alternatives, and why not:** a road-damage model on the photos (no road labels to train or test it); OpenStreetMap closure tags (not in the data, and rarely tagged after disasters).

## Expectation (19 Dec, before any code ran)
- **Pooled F1 0.50 to 0.75, so rule 1 passes about 60% of the time.**
  - Santa Rosa (many destroyed homes; our U-Net's destroyed IoU there is high): F1 0.75 to 0.9.
  - Moore and Palu: 0.4 to 0.7.
  - **Harvey: about 0.** Our maps grade no building destroyed there, while the truth has some. A flood blocks roads with water, which a building map can't see (the plan's named risk).
- **Points of interest:** few in these suburban photos, perhaps 0 to 3 hospitals or clinics within 1 km of each photo, and most likely no tagged shelters.
- **Open routes:** most hot spots reachable; one or two only through stretches that may be blocked.

## Result (19 Dec, PC, seconds; [`results/summary.json`](results/summary.json))
- **Rule 1 passes: pooled F1 0.668** (rule at least 0.60; expected 0.50 to 0.75), by road length, our hybrid map's method (the U-Net on xBD photos) against the true labels. Find-then-grade: 0.656.

  | Pair | Road length in the photo | F1 | Precision | Recall | Marked "may be blocked": ours / truth's |
  |---|---|---|---|---|---|
  | Santa Rosa wildfire | 3,840 m | **0.968** | 0.973 | 0.962 | 28% / 28% |
  | Moore tornado | 1,855 m | **0.828** | 0.846 | 0.812 | 15% / 16% |
  | Palu tsunami | 6,232 m | **0.327** | 0.659 | 0.218 | 6% / 18% |
  | Harvey flood | 5,692 m | **0** | (none marked) | 0 | 0% / 6% |

- **Against the expectation:**
  - Santa Rosa 0.968 and Moore 0.828, both above the expected ranges (0.75 to 0.9; 0.4 to 0.7).
  - Palu 0.327, below its range: our map misses most of the destroyed buildings near Palu's roads (recall 0.22).
  - Harvey 0, as expected: our maps grade no building destroyed there.
  - The pooled score passes because Santa Rosa and Moore are right where it matters, while the map's misses cost recall on Palu and Harvey.
- **Rule 2 holds:** every fact is computed by the code from the map and OpenStreetMap and names its source ([the four fact blocks](results/)).
- **Open routes** (our map, avoiding the stretches it marks):
  - **Reachable at all:** every hot spot can be reached from the photo's edge when nothing is marked. Every road network reaches the edge (Moore's is in one piece; the others in 2 to 5, all reaching the edge).
  - **Open the whole way:** 5 of the 12 hot spots (Harvey's 3, Moore's 3rd, Palu's 3rd). The other 7 sit inside the destroyed area, so the last stretch to them passes a destroyed building.
  - **How close open roads get** to those 7: 34 to 118 m.
- **Facilities in OpenStreetMap within 1 km of each photo:**
  - Harvey: 1 clinic, 1 fire station, 6 schools, 2 community centres.
  - Moore: 2 schools.
  - Palu: 1 hospital, 1 clinic, 1 pharmacy, 2 police stations, 8 schools.
  - Santa Rosa: 1 fire station, 3 schools.
  - No tagged shelters, as expected. The facts say "school" or "community centre", never that a place is a shelter, since no input says so.
- **Fixes made while building, before reading any score:**
  - **Tile seams:** road points within 1 m are joined. The same road cut at map-tile edges carries slightly different coordinates in each tile, and the first build left hot spots unreachable even with nothing marked. The scores didn't change.
  - **Duplicate places:** a place near a tile edge came once per tile, so duplicates are removed.
  - **"How close open roads get":** added for hot spots inside the destroyed area.
- **An example fact block** (Palu, hot spot 2): "nearest road 17 m away; the roads that may be blocked surround it; open roads reach within about 37 m of it, about 178 m from the edge of the photo. Clinic (Puskesmas Lere): about 481 m to the south."
- **What it means:**
  - On photos where our map finds the destroyed buildings (Santa Rosa, Moore), its "may be blocked" roads match what the true labels give almost exactly. Where it misses them (Palu, and floods in general), it misses the blocked roads too.
  - The street-level facts are ready for the report flow in its "map reading made by the code" form.
- **Next, if wanted:**
  - **D9 in the reports:** add these 4 pairs to the report flow's scenes and give their fact blocks to the reports (a short report run on acc3), so the reports state street-level facts that the code checked. Checking those reports' new sentences is then a code check against the fact block.
  - **More photos:** the 433 test pairs A4 placed on the map need OpenStreetMap extracts for their areas (a download, Abrar's OK).

## Files
- [`c6_extract_osm.mjs`](c6_extract_osm.mjs): the stored map data for each pair → `results/<pair>_osm.geojson` (roads and points of interest), with the site's map packages; nothing installed or downloaded.
- [`c6_d9.py`](c6_d9.py): the marking, the scores, the routes and the facts → `results/summary.json`, `results/<pair>_facts.txt`, `results/<pair>_roads.csv` (every 2 m road sample with its marks). It has a built-in self-check.
