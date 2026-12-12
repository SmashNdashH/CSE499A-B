# A4: Real coordinates and metres for xBD photos

Future-work item A4 of [Future_Work_Implementation_Plan.md](../../Future_Work_Implementation_Plan.md). CPU only, on this PC, using local files only (no downloads, no edits to the website or `DATA_CONTRACT.md` yet).

**Pre-registration note (9 Dec 2026):** The sections from "What" through "Expectation before the run" were written before running `geo_from_xbd.py`. Results are recorded below them.

## What

A standalone Python tool ([geo_from_xbd.py](geo_from_xbd.py)) that matches xBD-sourced satellite pairs (the website gallery and the held-out test split) to their original xView2/xBD label JSON files on this PC, verifies that each photo aligns pixel-for-pixel with the original 1024 x 1024 xBD tile (no crop or resize shift), fits a 6-parameter affine pixel-to-coordinate transform `(x, y) <-> (lng, lat)` from the paired `xy` and `lng_lat` building polygons, converts each mapped building's area and nearest-destroyed distance from pixels to square metres and metres, and exports standard RFC 7946 GeoJSON files ready for QGIS or Google Earth.

Pairs without local xBD label files (non-xBD sources like Turkey, and xBD Tier-3 pairs not stored on this PC) remain explicitly pixel-only. No real-world map tiles are added to the website (preserving the site's offline, tile-free rule).

## Why

- Today every building area, distance, and safe-area offset on Aftermap is reported in pixels because DisasterM3's masks carry no ground scale.
- Responders using QGIS or field GIS tools need metres and WGS84 coordinates where the imagery source supplies them.
- Addresses Goal O3 (an offline system coordinators can act on) and unlocks longer-term spatial bets C5 (shake-map attenuation) and C6 (road access).

## What it improves

- Turns pixel areas and pixel distances into physical square metres and metres for every verified xBD pair.
- Produces valid, importable GeoJSON building damage layers for both mapping methods (`before-after-unet` and `find-then-grade`) without needing internet or map tiles.
- Measures both the nominal xBD metadata ground sample distance (`gsd`) and the true ground metres-per-pixel from the affine transform Jacobian so any difference is transparent.

## How

1. **Data on this PC:**
   - Gallery pairs (6 pairs): `T3_Website_v2/public/data/<pair>/` (`pair.json`, `before.webp`, `after.webp`, `methods/*/buildings.json`).
   - Local xBD Tier-1 images and labels (2,799 post-disaster tiles): `data/xView2 Challenge Dataset - train and test/train/images/` and `train/labels/`.
   - Clean test split list (2,007 pairs): `Champion_Task/E7-results/step2b/per_pair_destroyed.csv`.
2. **Alignment verification (fallback guard):**
   - Gallery photos are stored as lossy WebP (`before.webp`, `after.webp`), while local xBD tiles are PNG. Rather than assuming file names guarantee alignment, every matched gallery pair is checked for exact `1024 x 1024` dimensions and pixel-level agreement (mean absolute difference `<= 5.0 / 255` and Pearson correlation `>= 0.99` on both before and after photos against the xBD PNGs; any shifted/cropped image fails).
3. **Transform fitting and ground scale:**
   - Parse every building polygon's paired `xy` and `lng_lat` vertices by matching feature `uid`.
   - Solve ordinary least squares for the forward affine map `(x, y) -> (lng, lat)` and inverse `(lng, lat) -> (x, y)`.
   - Compute physical scale in metres per pixel at the tile's center latitude using WGS84 local meridian/parallel radii (`m_per_deg_lat`, `m_per_deg_lng = 111319.49 * cos(lat)`), giving `m_per_px_x`, `m_per_px_y`, and `area_m2_per_px2 = |det(J_m)|`, alongside `metadata.gsd`.
4. **Conversion and GeoJSON export:**
   - For each verified gallery pair and method, convert `area_px -> area_m2` and `dist_to_nearest_destroyed_px -> dist_to_nearest_destroyed_m`, transform every outline ring from `(x, y)` to `[lng, lat]` (closed RFC 7946 polygons), and write `results/geojson/<pair>_<method>.geojson`.
   - Repeat the affine fit and corner-error check across all locally matched clean test pairs (`test_xbd_tier1_matches.csv`) to verify accuracy beyond the gallery.

## Expectation before the run (fixed 9 Dec 2026)

**Pass rules:**
1. Every locally matched xBD gallery pair passes the pixel alignment check (`1024 x 1024`, MAD `<= 5.0` RGB levels, correlation `>= 0.99`) so no cropped/resized tile receives wrong coordinates.
2. Across a 20-building spot check (and across all matched gallery vertices), the fitted affine transform has **max inverse corner error `<= 1.0` pixel** (and median well below `0.1` px).
3. Every exported GeoJSON passes structural validation (valid RFC 7946 `FeatureCollection`, closed rings, valid `lng` in `[-180, 180]`, `lat` in `[-90, 90]`, non-negative `area_m2`).

**Expected:**
- 3 of the 6 gallery pairs (`hurricane_harvey_00000472`, `palu_tsunami_00000122`, `santa_rosa_wildfire_00000058`) match local Tier-1 xBD labels and receive verified coordinates, metres, and GeoJSON exports.
- 2 gallery pairs (`midwest_flooding_00000287`, `moore_tornado_00000120`) are xBD Tier-3 (not stored on this PC) and stay pixel-only until run against Kaggle Tier-3 labels.
- 1 gallery pair (`turkey_earthquake0_post_380`) is non-xBD and stays pixel-only.
- Among the 433 locally matched Tier-1 test pairs, nearly all tiles with `>= 3` buildings achieve sub-pixel (`<= 1.0` px) affine error.

## Actual result against the expectation

**All 3 pass rules met (run on 9 Dec 2026).**

*(Implementation note: the first run caught a parser bug where xBD border coordinates in scientific notation such as `-4.206e-06` split across the exponent; adding `(?:[eE][+-]?\d+)?` to `COORD_PAIR_RE` eliminated the parser error and dropped every tile's worst corner error below `0.024 px`.)*

### 1. Gallery pairs (`results/gallery_geo_summary.csv`, `results/geojson_validation.csv`)

| Gallery pair | Source | Local xBD Tier-1 match | Before / After MAD (RGB) | Before / After Pearson `r` | Label buildings | xBD `metadata.gsd` (m) | True tile scale (m/px) | Max / Median corner error (px) | Status |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `hurricane_harvey_00000472` | xBD | Yes | 2.48 / 2.19 | 0.9939 / 0.9952 | 108 | 3.025 | **0.4669** | 0.0087 / 0.0017 | Verified & exported (2 GeoJSONs: 52 + 78 features) |
| `palu_tsunami_00000122` | xBD | Yes | 2.56 / 2.53 | 0.9946 / 0.9962 | 218 | 2.825 | **0.4979** | 0.0012 / 0.0003 | Verified & exported (2 GeoJSONs: 107 + 106 features) |
| `santa_rosa_wildfire_00000058` | xBD | Yes | 2.49 / 2.69 | 0.9925 / 0.9914 | 281 | 1.877 | **0.4481** | 0.0169 / 0.0038 | Verified & exported (2 GeoJSONs: 144 + 245 features) |
| `midwest_flooding_00000287` | xBD | No (Tier-3) | n/a | n/a | n/a | n/a | n/a | n/a | Pixel-only until run against Kaggle xBD Tier-3 labels |
| `moore_tornado_00000120` | xBD | No (Tier-3) | n/a | n/a | n/a | n/a | n/a | n/a | Pixel-only until run against Kaggle xBD Tier-3 labels |
| `turkey_earthquake0_post_380` | other | No | n/a | n/a | n/a | n/a | n/a | n/a | Pixel-only (non-xBD source) |

### 2. Critical ground-scale finding (`metadata.gsd` vs affine Jacobian)
- xBD's `metadata.gsd` (`1.88 to 3.02 m/px`) records the raw multispectral sensor resolution **before** pan-sharpening, NOT the actual ground spacing of the `1024 x 1024` RGB tiles (`0.448 to 0.498 m/px`, directly measured from the paired `xy` and `lng_lat` polygons on the WGS84 ellipsoid).
- Using `metadata.gsd` naively to compute building areas would inflate square metres by **17x to 42x**. Our script therefore uses the affine Jacobian scale (`effective_m_per_px` and `area_m2_per_px2`) for all metric conversions while recording `xbd_metadata_gsd_m` alongside it for full traceability.

### 3. Pass-rule verification (`results/corner_check_20_buildings.csv`, `results/test_xbd_tier1_matches.csv`)
1. **Pixel alignment:** **PASS** (all 3 matched gallery pairs match `1024 x 1024`, MAD `2.19 to 2.69`, Pearson `r >= 0.991`, proving zero crop or resize shift).
2. **21-building spot check & 433-tile test sweep:** **PASS** (`21 / 21` spot-checked gallery buildings within `1.0 px`, worst `0.0142 px`; and across all **433 / 433** locally matched clean xBD Tier-1 test tiles, **100% pass `<= 1.0 px`**, worst corner error `0.0239 px`).
3. **GeoJSON validity:** **PASS** (`6 / 6` exported `FeatureCollection` files have `0` invalid rings, closed WGS84 rings, and both pixel and metric attributes).

## Files

- `README.md`: this report.
- `geo_from_xbd.py`: standalone Python script (standard library + numpy + Pillow).
- `results/summary.json`: aggregate verification counters.
- `results/gallery_geo_summary.csv`: alignment, scale, and corner error for all 6 gallery pairs.
- `results/gallery_pair_geo_fields.json`: ready-to-merge optional `geo` blocks for each verified gallery `pair.json`.
- `results/corner_check_20_buildings.csv`: 21-building corner error spot check.
- `results/geojson_validation.csv` and `results/geojson/*.geojson`: 6 validated RFC 7946 GeoJSON exports (QGIS / Google Earth ready).
- `results/test_xbd_tier1_matches.csv`: affine verification across all 433 locally matched xBD Tier-1 clean test tiles.

## Exact website changes queued for the site revamp (not edited yet)

1. **`T3_Website_v2/DATA_CONTRACT.md` & `src/core/disaster.ts`:** add optional `geo` object to `pair.json` (`crs`, `effective_m_per_px`, `area_m2_per_px2`, `center_lng_lat`, `affine_xy_to_lnglat`, `max_corner_err_px`, `source_label`).
2. **`T3_Website_v2/public/data/<pair>/pair.json`:** merge the 3 verified blocks from `results/gallery_pair_geo_fields.json` (plus the 2 Tier-3 gallery pairs once run on Kaggle Tier-3 labels).
3. **`T3_Website_v2/src/core/exportMap.ts` & `Explore.tsx`:** when `pair.geo` is present, show `m²` and `m` beside `px²` and `px` in building cards and add a `"Download GeoJSON"` button (file download only; zero map tiles added). When `pair.geo` is absent, keep pixels and display `"Pixels only (no ground coordinates in source)"`.

## Alternatives considered and why not

- **Use `metadata.gsd` directly:** rejected because it reports raw multispectral GSD (~1.9 to 3.0 m) rather than the pan-sharpened tile GSD (~0.45 to 0.50 m), causing 17x to 42x area errors.
- **Fit a projective homography (8 DOF) instead of affine (6 DOF):** unnecessary for these orthorectified 1024 x 1024 tiles where 6-parameter affine already achieves `<= 0.024 px` max error across all 433 tiles.
- **Embed Leaflet/Mapbox web tiles:** prohibited by the site's offline, zero-external-request design rules.

## What could still be done

1. Run `geo_from_xbd.py` against Kaggle's xBD Tier-3 label folder (`/kaggle/input/.../tier3/labels/`) to add verified `geo` blocks for the 2 Tier-3 gallery pairs (`midwest_flooding_00000287` and `moore_tornado_00000120`) and the remaining 835 xBD test pairs.
   - **11 Dec update:** the tier-3 labels and images are on this PC (`dataset/xView2 Challenge Dataset - Tier 3 Data/tier3/`, 12,738 files each), so no Kaggle run is needed. [`a4_tier3_moore.py`](a4_tier3_moore.py) did Moore 120 with this script's own functions ([`results/tier3_moore.json`](results/tier3_moore.json)): 20 buildings, largest corner error 0.008 px, photos aligned (correlation 0.994), centre 35.318, -97.541. Moore now has `geo` on the site (D6, D7).
   - **Midwest 287** is in neither folder on this PC; it is likely in xBD's "hold" split, which Kaggle's copies don't have either. It stays pixel-only.
   - **The other 835 test pairs (done 12 Dec):** [`a4_tier3_test.py`](a4_tier3_test.py) ran this script's own functions over them ([`results/test_xbd_tier3_matches.csv`](results/test_xbd_tier3_matches.csv), [`results/tier3_test_summary.json`](results/tier3_test_summary.json)).
     - **545 found in tier 3, all 545 fitted, all within 1 px** (largest corner error 0.026 px), from 9 events: Joplin tornado 148, Nepal flooding 60, Moore tornado 59, Portugal wildfire 59, Tuscaloosa tornado 56, Lower Puna volcano 55, Pinery bushfire 51, Sunda tsunami 40, Woolsey fire 17.
     - **290 have no label on this PC.** They are in xBD's own test split, which this PC holds as images only: Mexico earthquake 72, Palu 50, Midwest flooding 29, Florence 26, Santa Rosa 26, Michael 24, Matthew 21, Harvey 19, SoCal fire 14, Guatemala 9.
     - **So 978 of the 1,268 xBD test pairs now have coordinates and metres** (433 from tier 1, 545 from tier 3). The 739 test pairs from other sources carry no coordinates at all.
     - **For D8:** the 9 tier-3 events are new ground for the footprint test (D8 covered the 10 tier-1 events). Their footprints are not downloaded yet.
2. Open one exported GeoJSON from `results/geojson/` in QGIS on this PC over satellite basemap imagery to visually confirm alignment (screenshot kept local).
3. Add GeoTIFF world-file/header reading in `helper/ftg.py` so visitors uploading their own georeferenced satellite tiles get metres too.
