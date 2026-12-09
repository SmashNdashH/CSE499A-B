"""
A4: Real coordinates, metres, and GeoJSON export from local xBD label files.

CPU only. Reads local gallery pairs, local xBD Tier-1 labels/images, and the
clean test pair list. Writes outputs strictly under Future_Work/A4_coordinates_metres/results/.
"""

from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
A4_DIR = Path(__file__).resolve().parent
RESULTS_DIR = A4_DIR / "results"
GEOJSON_DIR = RESULTS_DIR / "geojson"

GALLERY_DIR = REPO_ROOT / "Essential_task_delegation" / "T3_Website_v2" / "public" / "data"
XBD_LABELS_DIR = REPO_ROOT / "data" / "xView2 Challenge Dataset - train and test" / "train" / "labels"
XBD_IMAGES_DIR = REPO_ROOT / "data" / "xView2 Challenge Dataset - train and test" / "train" / "images"
TEST_CSV = REPO_ROOT / "Essential_task_delegation" / "Champion_Task" / "E7-results" / "step2b" / "per_pair_destroyed.csv"

COORD_PAIR_RE = re.compile(r"(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)\s+(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)")


def parse_wkt_polygon_exterior(wkt: str) -> list[tuple[float, float]]:
    """Extract exterior ring (first parenthesised ring) coordinates from a WKT POLYGON."""
    m = re.search(r"POLYGON\s*\(\(([^)]+)\)", wkt)
    if not m:
        return []
    pts = [(float(a), float(b)) for a, b in COORD_PAIR_RE.findall(m.group(1))]
    return pts


def build_local_xbd_index() -> dict[str, Path]:
    """Map normalized underscore stem (e.g. hurricane_harvey_00000472) -> post_disaster label JSON path."""
    idx: dict[str, Path] = {}
    for p in XBD_LABELS_DIR.glob("*_post_disaster.json"):
        norm = p.name.replace("_post_disaster.json", "").replace("-", "_")
        idx[norm] = p
    return idx


def fit_affine_from_xbd_label(label_path: Path) -> dict[str, Any]:
    """Fit 6-parameter affine transform (x, y) <-> (lng, lat) from paired xy and lng_lat polygons."""
    data = json.loads(label_path.read_text(encoding="utf-8"))
    meta = data.get("metadata", {})
    feats = data.get("features", {})
    xy_by_uid = {f["properties"]["uid"]: f["wkt"] for f in feats.get("xy", []) if f.get("properties", {}).get("uid")}
    ll_by_uid = {f["properties"]["uid"]: f["wkt"] for f in feats.get("lng_lat", []) if f.get("properties", {}).get("uid")}

    xs: list[float] = []
    ys: list[float] = []
    lngs: list[float] = []
    lats: list[float] = []
    building_records: list[dict[str, Any]] = []

    for uid, xy_wkt in xy_by_uid.items():
        if uid not in ll_by_uid:
            continue
        p_xy = parse_wkt_polygon_exterior(xy_wkt)
        p_ll = parse_wkt_polygon_exterior(ll_by_uid[uid])
        if len(p_xy) < 3 or len(p_xy) != len(p_ll):
            continue
        # Drop closing duplicate vertex for fitting balance
        if p_xy[0] == p_xy[-1] and len(p_xy) > 3:
            p_xy = p_xy[:-1]
            p_ll = p_ll[:-1]
        for (x, y), (lng, lat) in zip(p_xy, p_ll):
            xs.append(x)
            ys.append(y)
            lngs.append(lng)
            lats.append(lat)
        building_records.append({"uid": uid, "xy": p_xy, "ll": p_ll})

    n_pts = len(xs)
    n_bld = len(building_records)
    if n_pts < 3:
        return {
            "ok": False,
            "reason": f"too_few_vertices ({n_pts})",
            "n_buildings": n_bld,
            "n_vertices": n_pts,
            "gsd_metadata": meta.get("gsd"),
        }

    A = np.column_stack([np.array(xs), np.array(ys), np.ones(n_pts)])
    # Check numerical rank (collinear points cannot define a 2D affine map)
    if np.linalg.matrix_rank(A) < 3:
        return {
            "ok": False,
            "reason": "collinear_vertices",
            "n_buildings": n_bld,
            "n_vertices": n_pts,
            "gsd_metadata": meta.get("gsd"),
        }

    ll_arr = np.column_stack([np.array(lngs), np.array(lats)])
    # Forward: [x, y, 1] @ M_fwd = [lng, lat]
    M_fwd, _, _, _ = np.linalg.lstsq(A, ll_arr, rcond=None)
    # Inverse: [lng, lat, 1] @ M_inv = [x, y]
    B = np.column_stack([np.array(lngs), np.array(lats), np.ones(n_pts)])
    xy_arr = np.column_stack([np.array(xs), np.array(ys)])
    M_inv, _, _, _ = np.linalg.lstsq(B, xy_arr, rcond=None)

    pred_xy = B @ M_inv
    err_px = np.hypot(pred_xy[:, 0] - xy_arr[:, 0], pred_xy[:, 1] - xy_arr[:, 1])

    # Local WGS84 metric scale at tile center (512, 512)
    center_lng, center_lat = (np.array([512.0, 512.0, 1.0]) @ M_fwd).tolist()
    lat_rad = math.radians(center_lat)
    # WGS84 ellipsoid meridian & parallel metres per degree
    m_per_deg_lat = 111132.92 - 559.82 * math.cos(2 * lat_rad) + 1.175 * math.cos(4 * lat_rad)
    m_per_deg_lng = 111412.84 * math.cos(lat_rad) - 93.5 * math.cos(3 * lat_rad)

    # Jacobian of (east_m, north_m) wrt (x, y)
    dlng_dx, dlat_dx = M_fwd[0, 0], M_fwd[0, 1]
    dlng_dy, dlat_dy = M_fwd[1, 0], M_fwd[1, 1]
    j_xx = dlng_dx * m_per_deg_lng
    j_yx = dlat_dx * m_per_deg_lat
    j_xy = dlng_dy * m_per_deg_lng
    j_yy = dlat_dy * m_per_deg_lat

    m_per_px_x = math.hypot(j_xx, j_yx)
    m_per_px_y = math.hypot(j_xy, j_yy)
    area_m2_per_px2 = abs(j_xx * j_yy - j_xy * j_yx)
    eff_m_per_px = math.sqrt(area_m2_per_px2)

    # Per-building max error for 20-building spot check
    per_bld_errors = []
    for rec in building_records:
        b_ll = np.array([[p[0], p[1], 1.0] for p in rec["ll"]])
        b_xy = np.array(rec["xy"])
        b_pred = b_ll @ M_inv
        e = np.hypot(b_pred[:, 0] - b_xy[:, 0], b_pred[:, 1] - b_xy[:, 1])
        per_bld_errors.append(
            {
                "uid": rec["uid"],
                "n_corners": len(rec["xy"]),
                "max_err_px": float(e.max()),
                "mean_err_px": float(e.mean()),
            }
        )

    return {
        "ok": True,
        "label_file": label_path.name,
        "n_buildings": n_bld,
        "n_vertices": n_pts,
        "gsd_metadata_m": float(meta["gsd"]) if meta.get("gsd") is not None else None,
        "sensor": meta.get("sensor"),
        "capture_date": meta.get("capture_date"),
        "center_lng": round(center_lng, 7),
        "center_lat": round(center_lat, 7),
        "affine_xy_to_lnglat": {
            # lng = a*x + b*y + c; lat = d*x + e*y + f
            "a": float(M_fwd[0, 0]),
            "b": float(M_fwd[1, 0]),
            "c": float(M_fwd[2, 0]),
            "d": float(M_fwd[0, 1]),
            "e": float(M_fwd[1, 1]),
            "f": float(M_fwd[2, 1]),
        },
        "m_per_px_x": round(m_per_px_x, 5),
        "m_per_px_y": round(m_per_px_y, 5),
        "effective_m_per_px": round(eff_m_per_px, 5),
        "area_m2_per_px2": round(area_m2_per_px2, 6),
        "max_corner_err_px": float(err_px.max()),
        "median_corner_err_px": float(np.median(err_px)),
        "per_bld_errors": per_bld_errors,
    }


def check_image_alignment(gallery_img: Path, xbd_img: Path) -> dict[str, Any]:
    """Compare gallery WebP against local xBD PNG to prove zero crop/resize shift."""
    if not xbd_img.exists():
        return {"checked": False, "aligned": False, "reason": "xbd_image_missing"}
    im_g = Image.open(gallery_img).convert("RGB")
    im_x = Image.open(xbd_img).convert("RGB")
    if im_g.size != im_x.size or im_g.size != (1024, 1024):
        return {
            "checked": True,
            "aligned": False,
            "reason": f"size_mismatch {im_g.size} vs {im_x.size}",
        }
    arr_g = np.asarray(im_g, dtype=np.float32)
    arr_x = np.asarray(im_x, dtype=np.float32)
    mad = float(np.mean(np.abs(arr_g - arr_x)))
    corr = float(np.corrcoef(arr_g.ravel(), arr_x.ravel())[0, 1])
    aligned = (mad <= 5.0) and (corr >= 0.99)
    return {
        "checked": True,
        "aligned": aligned,
        "mad_rgb": round(mad, 4),
        "pearson_r": round(corr, 6),
    }


def xy_to_lnglat(x: float, y: float, aff: dict[str, float]) -> list[float]:
    lng = aff["a"] * x + aff["b"] * y + aff["c"]
    lat = aff["d"] * x + aff["e"] * y + aff["f"]
    return [round(lng, 7), round(lat, 7)]


def export_buildings_geojson(
    pair_name: str,
    method: str,
    buildings_path: Path,
    fit: dict[str, Any],
    out_path: Path,
) -> dict[str, Any]:
    rows = json.loads(buildings_path.read_text(encoding="utf-8"))
    aff = fit["affine_xy_to_lnglat"]
    eff_m = fit["effective_m_per_px"]
    area_factor = fit["area_m2_per_px2"]

    features: list[dict[str, Any]] = []
    valid_rings = 0
    invalid_rings = 0

    for b in rows:
        outline = b.get("outline") or []
        geo_rings: list[list[list[float]]] = []
        for ring in outline:
            if len(ring) < 3:
                continue
            coords = [xy_to_lnglat(float(pt[0]), float(pt[1]), aff) for pt in ring]
            if coords[0] != coords[-1]:
                coords.append(coords[0])
            if len(coords) >= 4 and all(-180.0 <= c[0] <= 180.0 and -90.0 <= c[1] <= 90.0 for c in coords):
                geo_rings.append(coords)
                valid_rings += 1
            else:
                invalid_rings += 1
        if not geo_rings:
            continue

        area_px = float(b["area_px"])
        area_m2 = round(area_px * area_factor, 2)
        dist_px = b.get("dist_to_nearest_destroyed_px")
        dist_m = round(float(dist_px) * eff_m, 2) if dist_px is not None else None
        cent_ll = xy_to_lnglat(float(b["centroid_x"]), float(b["centroid_y"]), aff)

        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": geo_rings},
                "properties": {
                    "pair": pair_name,
                    "method": method,
                    "building_id": b["building_id"],
                    "class_id": b["class_id"],
                    "class_name": b["class_name"],
                    "area_px": b["area_px"],
                    "area_m2": area_m2,
                    "centroid_lng": cent_ll[0],
                    "centroid_lat": cent_ll[1],
                    "dist_to_nearest_destroyed_px": dist_px,
                    "dist_to_nearest_destroyed_m": dist_m,
                    "effective_m_per_px": fit["effective_m_per_px"],
                    "xbd_metadata_gsd_m": fit["gsd_metadata_m"],
                    "note": "Model estimate, to be checked by people on the ground.",
                },
            }
        )

    fc = {
        "type": "FeatureCollection",
        "name": f"{pair_name}_{method}",
        "properties": {
            "pair": pair_name,
            "method": method,
            "crs": "OGC:CRS84",
            "xbd_label_file": fit["label_file"],
            "effective_m_per_px": fit["effective_m_per_px"],
            "xbd_metadata_gsd_m": fit["gsd_metadata_m"],
            "max_corner_err_px": round(fit["max_corner_err_px"], 6),
        },
        "features": features,
    }
    out_path.write_text(json.dumps(fc, indent=2), encoding="utf-8")
    return {
        "pair": pair_name,
        "method": method,
        "features": len(features),
        "valid_rings": valid_rings,
        "invalid_rings": invalid_rings,
        "file": out_path.name,
    }


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    GEOJSON_DIR.mkdir(parents=True, exist_ok=True)

    xbd_index = build_local_xbd_index()

    # 1. Process all 6 gallery pairs
    gallery_summary: list[dict[str, Any]] = []
    pair_geo_fields: dict[str, Any] = {}
    spot_check_rows: list[dict[str, Any]] = []
    geojson_checks: list[dict[str, Any]] = []

    gallery_dirs = sorted(p for p in GALLERY_DIR.iterdir() if p.is_dir())
    for gdir in gallery_dirs:
        pname = gdir.name
        pair_meta = json.loads((gdir / "pair.json").read_text(encoding="utf-8"))
        lbl_path = xbd_index.get(pname)
        if not lbl_path:
            reason = (
                "non_xbd_source"
                if pair_meta.get("source") != "xBD"
                else "xbd_tier3_not_on_this_pc"
            )
            gallery_summary.append(
                {
                    "pair": pname,
                    "source": pair_meta.get("source"),
                    "matched_local_xbd": False,
                    "status": reason,
                    "before_mad_rgb": "",
                    "before_r": "",
                    "after_mad_rgb": "",
                    "after_r": "",
                    "n_label_buildings": "",
                    "gsd_metadata_m": "",
                    "effective_m_per_px": "",
                    "max_corner_err_px": "",
                    "median_corner_err_px": "",
                }
            )
            continue

        xbd_stem = lbl_path.name.replace("_post_disaster.json", "")
        al_pre = check_image_alignment(gdir / "before.webp", XBD_IMAGES_DIR / f"{xbd_stem}_pre_disaster.png")
        al_post = check_image_alignment(gdir / "after.webp", XBD_IMAGES_DIR / f"{xbd_stem}_post_disaster.png")
        fit = fit_affine_from_xbd_label(lbl_path)
        aligned_both = al_pre.get("aligned") and al_post.get("aligned") and fit.get("ok")

        gallery_summary.append(
            {
                "pair": pname,
                "source": pair_meta.get("source"),
                "matched_local_xbd": True,
                "status": "verified_and_exported" if aligned_both else "alignment_or_fit_failed",
                "before_mad_rgb": al_pre.get("mad_rgb", ""),
                "before_r": al_pre.get("pearson_r", ""),
                "after_mad_rgb": al_post.get("mad_rgb", ""),
                "after_r": al_post.get("pearson_r", ""),
                "n_label_buildings": fit.get("n_buildings", ""),
                "gsd_metadata_m": fit.get("gsd_metadata_m", ""),
                "effective_m_per_px": fit.get("effective_m_per_px", ""),
                "max_corner_err_px": round(fit["max_corner_err_px"], 6) if fit.get("ok") else "",
                "median_corner_err_px": round(fit["median_corner_err_px"], 6) if fit.get("ok") else "",
            }
        )

        if aligned_both:
            pair_geo_fields[pname] = {
                "crs": "OGC:CRS84",
                "source_label": fit["label_file"],
                "sensor": fit["sensor"],
                "capture_date": fit["capture_date"],
                "gsd_metadata_m": fit["gsd_metadata_m"],
                "m_per_px_x": fit["m_per_px_x"],
                "m_per_px_y": fit["m_per_px_y"],
                "effective_m_per_px": fit["effective_m_per_px"],
                "area_m2_per_px2": fit["area_m2_per_px2"],
                "center_lng_lat": [fit["center_lng"], fit["center_lat"]],
                "affine_xy_to_lnglat": fit["affine_xy_to_lnglat"],
                "max_corner_err_px": round(fit["max_corner_err_px"], 6),
            }
            # Take up to 7 evenly spaced buildings per gallery pair (21 total >= 20 required)
            blds = fit["per_bld_errors"]
            step = max(1, len(blds) // 7)
            for b in blds[::step][:7]:
                spot_check_rows.append(
                    {
                        "pair": pname,
                        "uid": b["uid"],
                        "n_corners": b["n_corners"],
                        "max_err_px": round(b["max_err_px"], 6),
                        "mean_err_px": round(b["mean_err_px"], 6),
                        "within_1px": b["max_err_px"] <= 1.0,
                    }
                )
            for method in ("before-after-unet", "find-then-grade"):
                bpath = gdir / "methods" / method / "buildings.json"
                if bpath.exists():
                    out_gj = GEOJSON_DIR / f"{pname}_{method}.geojson"
                    geojson_checks.append(export_buildings_geojson(pname, method, bpath, fit, out_gj))

    # 2. Check all locally matched clean test pairs (433 xBD Tier-1 test pairs)
    test_rows_out: list[dict[str, Any]] = []
    if TEST_CSV.exists():
        trows = list(csv.DictReader(TEST_CSV.open(encoding="utf-8")))
        col = next(c for c in trows[0] if any(k in c.lower() for k in ("image", "pair", "name", "file")))
        for r in trows:
            fname = r[col]
            if "_post_disaster" not in fname:
                continue
            stem = fname.replace("_post_disaster.png", "").replace("-", "_")
            lbl_path = xbd_index.get(stem)
            if not lbl_path:
                continue
            fit = fit_affine_from_xbd_label(lbl_path)
            test_rows_out.append(
                {
                    "pair": stem,
                    "label_file": lbl_path.name,
                    "ok": fit["ok"],
                    "reason": fit.get("reason", ""),
                    "n_buildings": fit.get("n_buildings", 0),
                    "n_vertices": fit.get("n_vertices", 0),
                    "gsd_metadata_m": fit.get("gsd_metadata_m", ""),
                    "effective_m_per_px": fit.get("effective_m_per_px", ""),
                    "max_corner_err_px": round(fit["max_corner_err_px"], 6) if fit["ok"] else "",
                    "median_corner_err_px": round(fit["median_corner_err_px"], 6) if fit["ok"] else "",
                    "within_1px": (fit["max_corner_err_px"] <= 1.0) if fit["ok"] else False,
                }
            )

    def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)

    write_csv(
        RESULTS_DIR / "gallery_geo_summary.csv",
        gallery_summary,
        list(gallery_summary[0].keys()),
    )
    write_csv(
        RESULTS_DIR / "corner_check_20_buildings.csv",
        spot_check_rows,
        ["pair", "uid", "n_corners", "max_err_px", "mean_err_px", "within_1px"],
    )
    write_csv(
        RESULTS_DIR / "geojson_validation.csv",
        geojson_checks,
        ["pair", "method", "features", "valid_rings", "invalid_rings", "file"],
    )
    if test_rows_out:
        write_csv(
            RESULTS_DIR / "test_xbd_tier1_matches.csv",
            test_rows_out,
            list(test_rows_out[0].keys()),
        )
    (RESULTS_DIR / "gallery_pair_geo_fields.json").write_text(
        json.dumps(pair_geo_fields, indent=2), encoding="utf-8"
    )

    ok_tests = [r for r in test_rows_out if r["ok"]]
    within_1px_tests = [r for r in ok_tests if r["within_1px"]]
    summary = {
        "gallery_total": len(gallery_summary),
        "gallery_verified": sum(1 for r in gallery_summary if r["status"] == "verified_and_exported"),
        "gallery_tier3_missing_local": sum(1 for r in gallery_summary if r["status"] == "xbd_tier3_not_on_this_pc"),
        "gallery_non_xbd": sum(1 for r in gallery_summary if r["status"] == "non_xbd_source"),
        "spot_check_buildings": len(spot_check_rows),
        "spot_check_all_within_1px": all(r["within_1px"] for r in spot_check_rows),
        "spot_check_max_err_px": max((r["max_err_px"] for r in spot_check_rows), default=None),
        "geojson_files_exported": len(geojson_checks),
        "geojson_invalid_rings_total": sum(r["invalid_rings"] for r in geojson_checks),
        "test_tier1_matched": len(test_rows_out),
        "test_tier1_fittable": len(ok_tests),
        "test_tier1_within_1px": len(within_1px_tests),
        "test_tier1_max_err_px": max((r["max_corner_err_px"] for r in ok_tests), default=None),
    }
    (RESULTS_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
