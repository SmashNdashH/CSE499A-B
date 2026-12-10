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
Planned 11 Dec 2026. Ready to build. Waiting on Abrar's call: the live site now, or with the merge.
