# D7. "Open in Google Maps" for photos with coordinates

Part of the D-track (11 Dec 2026, the supervisor's Google Maps question). The smallest map item. Plan: [`../../Future_Work_Implementation_Plan.md`](../../Future_Work_Implementation_Plan.md), section D.

## What
A plain link on Explore, for each gallery pair whose coordinates we know, that opens the photo's place in Google Maps in a new tab:
- **The address:** Google's documented Maps URL, `https://www.google.com/maps/search/?api=1&query=<lat>,<lng>`. It needs no API key and no account.
- **The coordinates:** the pair's centre, from A4 (`../A4_coordinates_metres/results/gallery_pair_geo_fields.json`, `center_lng_lat`; note the order is longitude, latitude).
- **Pairs now:** Harvey 472, Palu 122, Santa Rosa 58. Later: Midwest 287 and Moore 120, after A4 reads their tier3 labels.
- **Nothing loads until the visitor clicks**, so the site's no-outside-request rule still holds. The link says it needs the internet.

## Why
The supervisor asked about Google Maps. Embedding it would break the offline rule and needs an API key and billing (D6 is the offline answer). A link gives online visitors Google's satellite and street views of the same place at no cost and no risk.

## What it improves
- **Goal O3:** checking a map against the real place.
- Credibility at the showcase: "this is a real street in Santa Rosa".

## How
1. Add an optional `geo` field to each gallery pair's `pair.json` with the centre and the transform from A4, and record the field in `T3_Website_v2/DATA_CONTRACT.md`.
2. Add a link in `src/components/SplineTopBar.tsx` (beside the pair's name), shown only when `geo` exists. English and Bangla text, `rel="noopener"`, `target="_blank"`.
3. Run `npm run deploy:check` and `node scripts/browser-check.ts` (0 outside requests on load).

## Acceptance (fixed before building)
- The link opens the right place: the pair's centre, checked by eye against the photo for all three pairs.
- 0 outside requests on load.

## Compute and cost
1 to 2 hours. No GPU.

## Risks
None beyond a wrong coordinate order: A4 stores longitude first, Google wants latitude first. A self-check asserts the latitude is between -90 and 90 and matches the pair's known region.

## Status
- **Built 11 Dec 2026 for the live site (Abrar: "on the live site rn"); it goes live with the next push to `main`.**
  - `geo` (`{ lat, lng }`, latitude first) is set in Harvey 472's, Palu 122's and Santa Rosa 58's `pair.json`.
  - The validator refuses a latitude outside -90 to 90 or a longitude outside -180 to 180; `DATA_CONTRACT.md` has the field.
  - The link is in `src/components/SplineTopBar.tsx`, after the pair chips, in English and Bangla. It says "(online)" and, for screen readers, that it opens in a new tab (`rel="noopener noreferrer"`).
- **Checked on the local build:**
  - `npm run deploy:check` passes;
  - the link shows on those three pairs only, each with the right centre (Harvey 29.759, -95.589, Houston; Palu -0.886, 119.848, Sulawesi; Santa Rosa 38.473, -122.754, California);
  - 0 outside requests on load.
- **Moore 120 added 11 Dec** from its tier-3 label, which is on this PC (`dataset/xView2 Challenge Dataset - Tier 3 Data/`; [`../A4_coordinates_metres/a4_tier3_moore.py`](../A4_coordinates_metres/a4_tier3_moore.py)): centre 35.318, -97.541 (Moore, Oklahoma), largest corner error 0.008 px, photos match the tier-3 tiles (correlation 0.994).
- **Still open:** Midwest 287 is in neither the train nor the tier-3 labels on this PC; it is likely in xBD's "hold" split, which Kaggle's copies don't have either, so it stays without coordinates. Turkey has none.
