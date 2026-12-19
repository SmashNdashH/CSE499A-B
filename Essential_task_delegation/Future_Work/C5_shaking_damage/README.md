# C5. Does damage follow shaking? (2017 Puebla earthquake, Mexico City)

Future-work item C5 of [`Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md). CPU only, on this PC. Abrar approved the ShakeMap download on 20 Dec 2026. The rule and the expectation below were written on 20 Dec, before the shaking map was downloaded or looked at.

## What

- **ShakeMap:** the US Geological Survey's map of how strongly the ground shook in an earthquake. It's built from seismometer readings plus a model of soil and distance. Its grid gives, every ~1 km:
  - **MMI** (Modified Mercalli Intensity, the felt-shaking scale from I to X);
  - peak ground acceleration and peak ground velocity.
- **The test:** for the 119 xBD Mexico earthquake tiles with map coordinates (from A4), look up the shaking at each tile. Then ask whether tiles that shook harder have more damaged buildings, first by the true labels, then by our hybrid map's grades.

## Why

- It was a "future idea" on the site, and in `System_Design_Notes.md` §5.1.
- It's the first check of our labels and our map against an outside physical measurement, not against more labels. If damage follows shaking, the map can be read alongside the ShakeMap that responders already get. If it doesn't, the paper can say why.

## What it improves

- One measured sentence for the paper's limits section, either way.
- A test of whether our map's damage follows the shaking, which needs no extra labels.

## How

1. **Download:** the ShakeMap grid (`grid.xml`) for USGS event `us2000ar20` (M7.1, 19 Sep 2017, Puebla), into `data/usgs_shakemap_puebla2017/`. USGS data is public domain.
2. **Tiles:** the 119 Mexico rows of [`A4_coordinates_metres/results/test_xbd_tier1_matches.csv`](../A4_coordinates_metres/results/test_xbd_tier1_matches.csv). Each tile's xBD label file gives every building's outline in longitude and latitude.
3. **Shaking per tile:** MMI at the tile's centre, by bilinear interpolation of the grid. Peak ground acceleration and velocity are taken the same way.
4. **True damage per tile:** damaged buildings (minor, major or destroyed) divided by graded buildings (no-damage plus damaged). Unclassified buildings are left out. Minor and major count together because DisasterM3 merges them into one damaged class.
5. **Our map per tile:** the hybrid map's saved grades for the same test images ([`Champion_Task/R16c-results/step9/step9/instances_test_step9.csv`](../../Champion_Task/R16c-results/step9/step9/instances_test_step9.csv)). Each outline gets the label with the highest average probability over the three graders, the same rule as A3. The tile's share is (damaged + destroyed) / (intact + damaged + destroyed); outlines graded "not a building" are left out.

## Rule (fixed 20 Dec, before the download)

- **Pass:** across the 119 tiles, the Spearman rank correlation between MMI and the true damaged share is above 0, with a one-sided permutation p-value below 0.05 (10,000 shuffles, seed 0).
- **Reported, not gating:**
  - the damaged rate of buildings in tiles above the median MMI against those below, with a 95% interval from resampling whole tiles (buildings in one tile share one shaking value, so resampling single buildings would overstate certainty);
  - the same correlation using peak ground acceleration, peak ground velocity, and distance from the epicentre;
  - our map's tile shares, correlated with MMI and with the true shares.

## Expectation before the run

- **Damage is rare here:** 130 of 31,548 graded buildings are damaged (0.41%; 110 minor, 18 major, 2 destroyed). Most tiles will have none.
- **Distance barely varies:** the tiles cover about 19 by 9 km of southern Mexico City (latitude 19.25 to 19.42, longitude −99.23 to −99.14). That's roughly 110 km from the epicentre, with only a few km of difference across the patch. So "damage falls off with distance", the plan's first idea, can't be tested on this event. Any variation in shaking comes from the ground: the old lake bed in the east amplifies shaking, and the western hills don't.
- **Guess:** a positive but weak correlation for the true labels, ρ around 0.15 to 0.3. With 119 tiles, ρ near 0.15 sits right at p 0.05, so I give it **about an even chance of passing**.
- **Our map:** earthquakes are our weakest case, and with so few real damaged buildings, its false alarms will dominate the tile shares. I expect its correlation with MMI to be weaker than the truth's, and its correlation with the true shares to be weak (ρ under 0.3).

## Alternatives and why not

- **One row per building** (logistic regression of damaged against MMI): buildings in one tile share one shaking value, so this treats 31,548 rows as independent when there are only 119 shaking values. It overstates certainty, so tiles are the unit and the building view is reported with tile resampling.
- **A fragility curve** (probability of damage as a lognormal function of shaking, as in FEMA's HAZUS and USGS PAGER): it needs a wide range of shaking and many damaged buildings to fit its two parameters. Here there are 130 damaged buildings over a narrow MMI range. It gets fitted and reported only if the MMI range turns out wider than one intensity unit.
- **Damage against distance only:** distance is nearly constant over the patch (see the expectation).
- **All 189 Mexico test images:** 72 have no label file on this PC (A4, `tier3_test_summary.json`). They could join if xBD's test labels are downloaded.
- **Could still be used:** Palu 2018 (M7.5) in xBD is also an earthquake, with damage from the tsunami and from liquefaction. Its ShakeMap would give a second event, but shaking is only one of its causes, so a weak link there would be hard to read.

## Actual result against the expectation (20 Dec 2026, CPU, 30 s)

**Passes.** Across the 119 tiles, Spearman ρ between shaking (MMI) and the true damaged share is **0.284**, with a one-sided permutation p of **0.0011** (rule: ρ > 0, p < 0.05). That sits at the top of my guessed range (0.15 to 0.3); I gave it about an even chance.

**Damage by shaking quarter** (30 tiles each; [`results/by_mmi_quarter.csv`](results/by_mmi_quarter.csv)):

| Shaking quarter | MMI | Graded buildings | Truly damaged | True damaged % | Our map's damaged % |
|---|---|---|---|---|---|
| Weakest | 5.74 to 6.32 | 6,289 | 10 | 0.16% | 6.7% |
| Second | 6.32 to 6.45 | 6,494 | 18 | 0.28% | 8.3% |
| Third | 6.46 to 6.75 | 10,035 | 39 | 0.39% | 14.1% |
| Strongest | 6.75 to 7.10 | 8,659 | 63 | 0.73% | 16.3% |

**Reported, not gating** ([`results/summary.json`](results/summary.json)):
- **Other shaking measures:** peak ground acceleration ρ 0.292, peak ground velocity ρ 0.313. The ground's stiffness (the grid's Vs30, lower means softer soil) gives ρ −0.182: softer ground, more damage, as expected for the old lake bed.
- **Above against below the median MMI (6.45):** 0.55% against 0.22% of buildings damaged, a difference of 0.33 points (95% interval from resampling tiles: 0.02 to 0.66).
- **Distance:** ρ −0.242 (closer tiles, more damage). **My expectation was wrong here:** I said distance varies by only a few km, but it spans 104.7 to 123.4 km, about 19 km. That's still too narrow a band to fit a fall-off with distance, and distance and MMI move together, so it adds nothing beyond MMI.
- **Fragility curve** (the MMI range, 1.36 units, is over the README's 1-unit threshold): P(damaged) = Φ((MMI − 9.70) / 1.155) gives 0.07% at MMI 6, 0.28% at 6.5 and 0.97% at 7. That matches the quarters. The 9.70 centre lies beyond the observed range, so only values inside 5.7 to 7.1 should be read off.
- **Our hybrid map:** 117 tiles (2 have no outline graded as a building).
  - **Over-calls damage:** 10.5% of its 9,094 buildings are graded damaged or destroyed, about 25 times the true rate (0.41%).
  - **Fewer buildings:** its 9,094 are 29% as many as the 31,477 labelled ones, since SAM 3 finds fewer outlines in dense Mexico City blocks.
  - **Tile by tile:** its shares follow shaking weakly (ρ 0.128, p 0.086) and the true shares hardly at all (ρ 0.088, p 0.18), as expected (both under 0.3).
  - **Pooled by quarter:** its damaged rate does rise with shaking, from 6.7% to 16.3%. So the false alarms aren't random: they are more common where the ground shook harder, or where the same soft-ground districts look different in the photos.

**What it means:** the true labels follow an outside physical measurement, which supports them as a test. Damage is 4.6 times as common in the most-shaken quarter as in the least. Our map's damage share is far too high on this event, but it rises with shaking when pooled. For a responder, the map plus the ShakeMap would point to the same districts, but the map's per-tile damage counts can't be trusted on earthquakes.

**The sentence in the paper** (approved by Abrar and added 20 Dec, as the "Earthquakes" paragraph of Limits and Scope, citing the USGS ShakeMap Manual): "On the 119 Mexico City tiles of the 2017 Puebla earthquake, the share of truly damaged buildings rises with the US Geological Survey's shaking intensity (Spearman 0.28, permutation p = 0.001; 0.16% in the least-shaken quarter of tiles against 0.73% in the most-shaken). Our map's damaged share also rises with shaking (6.7% to 16.3%), but it is 25 times the true rate on this event, so its earthquake damage counts are not reliable."

## Files

- [`c5_shaking.py`](c5_shaking.py): the script, with self-checks (`python c5_shaking.py --selfcheck`).
- [`results/summary.json`](results/summary.json): the rule and everything reported.
- [`results/tiles.csv`](results/tiles.csv): one row per tile (centre, shaking measures, distance, true and map shares).
- [`results/by_mmi_quarter.csv`](results/by_mmi_quarter.csv): the quarter table.
- [`run_log.txt`](run_log.txt): the printed output.
- The ShakeMap download (`data/usgs_shakemap_puebla2017/`, git-ignored, 23.6 MB). To fetch it again: `https://earthquake.usgs.gov/product/shakemap/us2000ar20/atlas/1594399976203/download/grid.xml`. This is the 2020 ShakeMap Atlas version, which USGS marks as preferred (weight 324, against 233 for the 2018 "us" version 13).
