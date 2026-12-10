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
Planned 11 Dec 2026. Needs Abrar's OK for the two packages and the downloads. Whether it goes to the live site now or with the merge is Abrar's call.
