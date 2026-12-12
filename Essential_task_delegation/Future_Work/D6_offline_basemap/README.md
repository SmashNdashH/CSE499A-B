# D6. An offline basemap: MapLibre with OpenStreetMap data in one stored file

Part of the D-track (11 Dec 2026, the supervisor's Google Maps question). Website work. Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), section D.

## What
- **A "Map" view on Explore** for photos whose coordinates we know (xBD photos, through A4). The damage outlines sit on a real street map at their real place, with no internet.
- **The street map** is OpenStreetMap vector data, cut to each photo's area plus a margin and stored as one PMTiles file per area in the site (`public/basemap/<pair>.pmtiles`, a few MB each).
- **MapLibre GL JS** draws it, reading the file through the `pmtiles` protocol.
- **The outlines** are A4's GeoJSON (`../A4_coordinates_metres/results/geojson/`).
- **Style:** a small local style (roads, buildings, water, land use) without labels, or with a bundled glyph set, so no fonts load from another site.
- **Attribution:** "© OpenStreetMap contributors" (ODbL), shown on the map.

## Why
- The supervisor asked about Google Maps. Google's maps need the internet, an API key and billing, and its terms limit offline storage and deriving data from its imagery. The site's rule is that nothing loads from another site, so it runs offline at a booth or in the field. An OpenStreetMap basemap stored with the site does the same job offline.
- **Coordinators think in streets, not pixels.** A4 already gives every outline of three gallery pairs real coordinates (within 0.017 px on 21 checked buildings).

## What it improves
- **Goal O3:** an offline system a coordinator can use.
- It also unlocks D9 (roads, hospitals and shelters as facts the reports can use).

## How
1. **Packages (needs Abrar's OK):** `npm install maplibre-gl pmtiles` in `T3_Website_v2`. Load MapLibre only when the Map view opens (a lazy import), so the first page stays light.
2. **Data (needs Abrar's OK to download):** with the `pmtiles` command-line tool, `pmtiles extract` from a Protomaps OpenStreetMap build, the bounding box of each pair plus 1 km, zoom 10 to 16.
   - Pairs now: Harvey 472, Palu 122, Santa Rosa 58 (A4 verified).
   - Later: Midwest 287 and Moore 120, after A4 reads their xBD tier3 labels (on Kaggle).
3. **Site:**
   - a "Map" chip beside "Flat map" and "3D damage city" for pairs with coordinates;
   - outline colours from `src/core/palette.ts`;
   - a click opens the same building card;
   - a note for other pairs: "no coordinates for this photo".
4. **Checks:**
   - `npm run deploy:check`;
   - `node scripts/browser-check.ts` must still report 0 outside requests;
   - a phone check.

## The rule (acceptance, fixed before building)
- 0 outside requests, in the browser check, with the Map view open;
- outlines within 2 m of OpenStreetMap's buildings on 5 checked buildings per pair (OpenStreetMap's own accuracy is about that);
- the Map view's added download under 1.5 MB per pair, plus the library;
- works offline after one visit (the installed app).

## Compute and cost
About 1 day. No GPU.

## Risks and fallback
- **Labels need glyph files:** ship without labels first.
- **OpenStreetMap buildings missing in some areas:** the outlines still show on roads and land use.
- **Licence:** ODbL attribution on the map and in the About page.

## Feeds
The site (the revamp), the poster (a screenshot), the CVPR version (system figure).

## Related tools
MapLibre GL JS; PMTiles and Protomaps; OpenStreetMap (ODbL).

## Status
- **Built 11 Dec 2026 (Abrar's go for the packages and the extracts); live with the next push to `main`.**
- **Packages:** `maplibre-gl` 6.22.0 and `pmtiles` 4.5.0 (both BSD-3-Clause), loaded only when the street map opens. MapLibre is its own 1.1 MB chunk (309 KB compressed), plus its worker; the Explore chunk grew by about 6 KB.
- **Data:** [`d6_extract.py`](d6_extract.py) with the `pmtiles` command-line tool (v1.31.2) cut each pair's box out of Protomaps' build `20261210` (zoom up to 15). Each box is the photo's corners, from A4's transform, plus 1 km. The tool read only the tiles inside each box.
  - `public/basemap/hurricane_harvey_00000472.pmtiles` 1.40 MB;
  - `public/basemap/palu_tsunami_00000122.pmtiles` 0.76 MB;
  - `public/basemap/santa_rosa_wildfire_00000058.pmtiles` 1.18 MB;
  - `public/basemap/moore_tornado_00000120.pmtiles` 0.94 MB (added 11 Dec, evening, once A4 read Moore's tier-3 label on this PC).
- **Site:**
  - `geo.affine` (A4's six numbers) is in the three `pair.json` files; the validator checks the numbers, that they send the photo's centre to `geo`'s point, and that the basemap file exists.
  - [`src/components/StreetMap.tsx`](../../T3_Website_v2/src/components/StreetMap.tsx): a "Street map" chip beside "Flat map" and "3D damage city", only on those pairs. A pair without coordinates falls back to the flat map.
  - The whole basemap file is fetched once (a normal response the service worker keeps) and read from memory, so it works offline after one visit. Range requests can't be cached.
  - Outlines in the palette's colours, the grade switches apply, a click selects the building (the same card), and the selected building is outlined.
  - A label for screen readers; the building list gives the same buildings as text.
  - Attribution on the map, under it, and on About ("© OpenStreetMap contributors (ODbL)", Protomaps, MapLibre).
  - `vercel.json` no longer rewrites `/basemap/` to the app.
- **Against the acceptance rules:**
  - 0 outside requests with the street map open: met (`npm run browser-check`, 7 pages at 2 widths, and a street-map test on all three pairs).
  - Under 1.5 MB per pair: met (0.76 to 1.40 MB).
  - Works offline after one visit: by design (the service worker caches the whole file); not yet tested on a real phone (deferred, Abrar 11 Dec).
  - Outlines within 2 m of OpenStreetMap's buildings on 5 per pair: **not yet measured.** By eye, the outlines sit between OpenStreetMap's streets on all three pairs (Coffey Park's grid, Harvey's cul-de-sacs, Palu's coast road).
- **The 2 m check, method written before measuring (12 Dec, Abrar's go: item 4 of his list), [`d6_2m_check.mjs`](d6_2m_check.mjs):**
  - **What is compared:** each pair's buildings from its own xBD label, placed by the same transform the site uses (A4's, within 0.03 px of the label), against OpenStreetMap's buildings in the very basemap file the site ships (`public/basemap/<pair>.pmtiles`, zoom 15, the `buildings` layer). This measures whether the photo, and so every outline the site draws on it, lines up with the street map. No new download.
  - **Which buildings, fixed before measuring:** the 5 largest label buildings per pair whose nearest OpenStreetMap building centroid lies within 20 m.
  - **The measure:** the distance in metres between the two centroids; also the median over every matched building in the pair (information).
  - **The rule (unchanged):** all 5 within 2 m, per pair.
  - **Expectation:** D8 found Microsoft's footprints 2 to 5 m off these photos, and OpenStreetMap is traced from similar imagery, so offsets of 1 to 4 m are likely; some pairs may fail the 2 m rule. A pair that fails keeps its street map, with a note that outlines can sit a few metres off the streets.
- **The 2 m check, result (12 Dec, [`results/d6_2m_check.json`](results/d6_2m_check.json)): fails on all four pairs, as written.**

  | Pair | OSM buildings in the file's tiles | Label buildings matched within 20 m | The 5 checked (m) | Median over all matched (m) | Median shift east, north (m) |
  |---|---|---|---|---|---|
  | Harvey 472 | 51 | 0 of 108 | none to check | n/a | n/a |
  | Palu 122 | 1,171 | 185 of 218 | 1.2, 8.1, 11.0, 6.8, 5.6 | 5.7 | +1.0, -1.5 |
  | Santa Rosa 58 | 1,221 | 216 of 281 | 3.8, 15.1, 14.8, 11.0, 13.1 | 10.8 | -0.5, -0.3 |
  | Moore 120 | 426 | 10 of 20 | 6.5, 17.4, 7.1, 1.7, 2.9 | 7.1 | -1.6, +2.9 |

  - **Against the expectation:** worse than the 1 to 4 m expected, but for a reason the method didn't foresee. The signed shifts are small (east -1.6 to +1.0 m, north -1.5 to +2.9 m), while single buildings sit 5 to 17 m from their nearest OpenStreetMap building. A misregistered photo would move every building the same way; scattered distances with near-zero shifts mean many matches are different buildings.
  - **Why:** OpenStreetMap shows today's buildings. Santa Rosa's Coffey Park burned in 2017 and was rebuilt, Moore was rebuilt after its 2013 tornado, and Palu's coast after 2018; the labels outline the buildings in the photos. Harvey's neighbourhood has only 51 buildings mapped in OpenStreetMap, none within 20 m of a label building. Zoom 15 also simplifies the shapes a little.
  - **What it means for the site:** no evidence of a shift beyond about 3 m between the photos and the street map, but the 2 m rule can't be confirmed with OpenStreetMap's buildings. The street maps stay, with a line under them (Abrar's go, 12 Dec; in [`StreetMap.tsx`](../../T3_Website_v2/src/components/StreetMap.tsx), English and Bangla): "Outlines are from the photo's date; OpenStreetMap shows today's buildings and can differ by a few metres." `npm run deploy:check` and `npm run browser-check` pass (0 outside requests, no console errors); live with the next push.
  - **A better check, if wanted:** compare streets rather than buildings (roads change less than houses), by a shift search between the photo's road edges and OpenStreetMap's roads in the same file.
