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
