"""C5: does damage follow shaking? 2017 Puebla earthquake, the 119 xBD Mexico City test tiles with coordinates.

Rule and expectation: README.md (fixed 20 Dec 2026, before the ShakeMap was downloaded).
Reads: the USGS ShakeMap grid (data/usgs_shakemap_puebla2017/grid.xml), the xBD label files, A4's tile list,
and the hybrid map's saved grades (Champion_Task/R16c-results/step9/step9/). Writes only under results/.
"""
import glob, json, math, os, re, sys
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "results"
GRID_XML = ROOT / "data/usgs_shakemap_puebla2017/grid.xml"
TILES_CSV = HERE.parent / "A4_coordinates_metres/results/test_xbd_tier1_matches.csv"
XBD = ROOT / "data/xView2 Challenge Dataset - train and test"
STEP9 = ROOT / "Essential_task_delegation/Champion_Task/R16c-results/step9/step9"
EPI = (18.5499, -98.4887)        # USGS us2000ar20 epicentre (lat, lon); depth 48 km in the preferred ShakeMap
DEPTH_KM = 48.0
DAMAGED = {"minor-damage", "major-damage", "destroyed"}
LABELS = ["intact", "damaged", "destroyed", "none"]   # the graders' output order (same as A3)
SEEDS = (42, 43, 44)
N_PERM, N_BOOT, SEED = 10_000, 10_000, 0


def read_grid(path):
    """ShakeMap grid.xml -> (lons ascending, lats ascending, {field: 2-D array [lat, lon]})."""
    root = ET.parse(path).getroot()
    ns = {"s": "http://earthquake.usgs.gov/eqcenter/shakemap"}
    spec = root.find("s:grid_specification", ns).attrib
    names = [f.attrib["name"] for f in sorted(root.findall("s:grid_field", ns), key=lambda f: int(f.attrib["index"]))]
    data = np.array(root.find("s:grid_data", ns).text.split(), dtype=np.float64).reshape(-1, len(names))
    nlon, nlat = int(spec["nlon"]), int(spec["nlat"])
    assert len(data) == nlon * nlat, (len(data), nlon, nlat)
    cube = data.reshape(nlat, nlon, len(names))[::-1]          # rows run north to south in the file; flip to ascending lat
    lons, lats = cube[0, :, names.index("LON")], cube[:, 0, names.index("LAT")]
    assert np.all(np.diff(lons) > 0) and np.all(np.diff(lats) > 0)
    return lons, lats, {n: cube[:, :, i] for i, n in enumerate(names) if n not in ("LON", "LAT")}


def bilinear(lons, lats, z, lon, lat):
    i = np.searchsorted(lons, lon) - 1
    j = np.searchsorted(lats, lat) - 1
    tx = (lon - lons[i]) / (lons[i + 1] - lons[i])
    ty = (lat - lats[j]) / (lats[j + 1] - lats[j])
    return ((1 - tx) * (1 - ty) * z[j, i] + tx * (1 - ty) * z[j, i + 1]
            + (1 - tx) * ty * z[j + 1, i] + tx * ty * z[j + 1, i + 1])


def km_between(lat1, lon1, lat2, lon2):
    p1, p2, dl = math.radians(lat1), math.radians(lat2), math.radians(lon2 - lon1)
    return 6371.0 * math.acos(min(1.0, math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl)))


def perm_p(x, y, rng, n=N_PERM):
    """Spearman rho and its one-sided permutation p-value (rho > 0)."""
    rho = spearmanr(x, y).statistic
    y = np.asarray(y, dtype=float)
    hits = sum(spearmanr(x, rng.permutation(y)).statistic >= rho for _ in range(n))
    return float(rho), (hits + 1) / (n + 1)


def map_labels(df):
    """Each outline's label: the highest of the three graders' calibrated probabilities averaged (A3's map_label)."""
    cal = json.loads((STEP9 / "calibration.json").read_text(encoding="utf-8"))
    probs = []
    for s in SEEDS:
        bias = np.array([cal[str(s)]["bias"][l.capitalize() if l != "none" else "None"] for l in LABELS])
        z = df[[f"logp_{l}_s{s}" for l in LABELS]].to_numpy(np.float64) + bias
        z -= z.max(1, keepdims=True)
        p = np.exp(z)
        probs.append(p / p.sum(1, keepdims=True))
    return np.mean(probs, 0).argmax(1)


# ---------- Self-checks on made-up data ----------
_lo, _la = np.array([0.0, 1.0, 2.0]), np.array([10.0, 11.0])
_z = np.array([[0.0, 1.0, 2.0], [10.0, 11.0, 12.0]])
assert bilinear(_lo, _la, _z, 1.0, 10.0) == 1.0 and abs(bilinear(_lo, _la, _z, 0.5, 10.5) - 5.5) < 1e-12
_r = np.random.default_rng(1)
_rho, _p = perm_p(np.arange(30), np.arange(30) + _r.normal(0, 3, 30), _r, 2000)
assert _rho > 0.8 and _p < 0.01
_rho, _p = perm_p(np.arange(30), -np.arange(30), _r, 2000)
assert _rho < 0 and _p > 0.9
assert abs(km_between(0, 0, 0, 1) - 111.19) < 0.1
if "--selfcheck" in sys.argv:
    print("self-checks passed")
    sys.exit(0)

# ---------- Data ----------
OUT.mkdir(exist_ok=True)
lons, lats, grid = read_grid(GRID_XML)
tiles = pd.read_csv(TILES_CSV)
tiles = tiles[tiles["pair"].str.startswith("mexico_earthquake") & (tiles["ok"].astype(str) == "True")].reset_index(drop=True)
assert len(tiles) == 119, len(tiles)
label_index = {os.path.basename(p): p for p in glob.glob(str(XBD / "**/labels/mexico-earthquake_*_post_disaster.json"), recursive=True)}

rows, buildings = [], []
for t in tiles.itertuples():
    feats = json.loads(Path(label_index[t.label_file]).read_text(encoding="utf-8"))["features"]["lng_lat"]
    pts = []
    for f in feats:
        xy = np.array([float(v) for v in re.findall(r"-?\d+\.\d+", f["wkt"])]).reshape(-1, 2)   # (lon, lat) pairs
        pts.append(xy)
        buildings.append({"pair": t.pair, "subtype": f["properties"].get("subtype")})
    allp = np.vstack(pts)
    lon_c = (allp[:, 0].min() + allp[:, 0].max()) / 2      # tile centre: midpoint of its buildings' extent
    lat_c = (allp[:, 1].min() + allp[:, 1].max()) / 2
    sub = pd.Series([f["properties"].get("subtype") for f in feats])
    n_dam, n_ok = int(sub.isin(DAMAGED).sum()), int((sub == "no-damage").sum())
    epi = km_between(lat_c, lon_c, *EPI)
    rows.append({"pair": t.pair, "lon": lon_c, "lat": lat_c, "graded": n_dam + n_ok, "damaged": n_dam,
                 "true_share": n_dam / (n_dam + n_ok) if n_dam + n_ok else np.nan,
                 "MMI": bilinear(lons, lats, grid["MMI"], lon_c, lat_c),
                 "PGA": bilinear(lons, lats, grid["PGA"], lon_c, lat_c),
                 "PGV": bilinear(lons, lats, grid["PGV"], lon_c, lat_c),
                 "SVEL": bilinear(lons, lats, grid["SVEL"], lon_c, lat_c),
                 "epi_km": epi, "hypo_km": math.hypot(epi, DEPTH_KM)})
T = pd.DataFrame(rows)

# Our hybrid map: the saved grades of the same test images
g = pd.read_csv(STEP9 / "instances_test_step9.csv")
g = g[g["image"].str.startswith("mexico_earthquake")].copy()
g["pair"] = g["image"].str.replace("_post_disaster.png", "", regex=False)
g["map"] = np.array(LABELS)[map_labels(g)]
m = g[g["map"] != "none"].groupby("pair")["map"].agg(
    map_buildings="size", map_damaged=lambda s: int(s.isin(["damaged", "destroyed"]).sum()))
T = T.merge(m, left_on="pair", right_index=True, how="left")
T["map_share"] = T["map_damaged"] / T["map_buildings"]

# ---------- The rule ----------
rng = np.random.default_rng(SEED)
ok = T["true_share"].notna()
rho, p = perm_p(T.loc[ok, "MMI"], T.loc[ok, "true_share"], rng)
res = {"tiles": int(ok.sum()), "graded_buildings": int(T["graded"].sum()), "damaged_buildings": int(T["damaged"].sum()),
       "tiles_with_any_damage": int((T["damaged"] > 0).sum()),
       "MMI_range": [round(float(T["MMI"].min()), 2), round(float(T["MMI"].max()), 2)],
       "epi_km_range": [round(float(T["epi_km"].min()), 1), round(float(T["epi_km"].max()), 1)],
       "rule": {"spearman_MMI_vs_true_share": round(rho, 4), "one_sided_perm_p": round(p, 4),
                "passes": bool(rho > 0 and p < 0.05)}}

# ---------- Reported, not gating ----------
rep = {}
for col in ["PGA", "PGV", "SVEL", "epi_km"]:
    r_, p_ = perm_p(T.loc[ok, col], T.loc[ok, "true_share"], rng)
    rep[f"spearman_{col}_vs_true_share"] = {"rho": round(r_, 4), "one_sided_perm_p_rho_gt_0": round(p_, 4)}

med = float(T["MMI"].median())
hi = T["MMI"] > med


def rates(tt, high):
    a, b = tt[high], tt[~high]
    return a["damaged"].sum() / a["graded"].sum(), b["damaged"].sum() / b["graded"].sum()


rh, rl = rates(T, hi)
boot = []
for _ in range(N_BOOT):
    idx = rng.integers(0, len(T), len(T))
    bh, bl = rates(T.iloc[idx], hi.iloc[idx].to_numpy())
    boot.append(bh - bl)
lo95, hi95 = np.percentile(boot, [2.5, 97.5])
rep["above_vs_below_median_MMI"] = {"median_MMI": round(med, 3), "damaged_rate_above_%": round(100 * rh, 3),
                                    "damaged_rate_below_%": round(100 * rl, 3),
                                    "difference_points": round(100 * (rh - rl), 3),
                                    "difference_95ci_tile_resampling": [round(100 * lo95, 3), round(100 * hi95, 3)]}

mk = T["map_share"].notna() & ok
r_, p_ = perm_p(T.loc[mk, "MMI"], T.loc[mk, "map_share"], rng)
r2, p2 = perm_p(T.loc[mk, "true_share"], T.loc[mk, "map_share"], rng)
rep["our_map"] = {"tiles": int(mk.sum()), "outlines_graded_as_buildings": int(T["map_buildings"].sum()),
                  "graded_damaged_or_destroyed": int(T["map_damaged"].sum()),
                  "map_share_overall_%": round(100 * T["map_damaged"].sum() / T["map_buildings"].sum(), 2),
                  "spearman_MMI_vs_map_share": {"rho": round(r_, 4), "one_sided_perm_p": round(p_, 4)},
                  "spearman_true_vs_map_share": {"rho": round(r2, 4), "one_sided_perm_p": round(p2, 4)}}
if T["MMI"].max() - T["MMI"].min() > 1:      # README: fit only if the range is wider than one intensity unit
    # P(damaged | MMI) = Phi((MMI - mu) / beta), the normal-CDF fragility form in intensity (lognormal in ground motion),
    # by maximum likelihood over the tiles' binomial counts. Only P inside the observed range is read off.
    from scipy.optimize import minimize
    from scipy.stats import norm
    k, n, x = T["damaged"].to_numpy(), T["graded"].to_numpy(), T["MMI"].to_numpy()

    def nll(th):
        q = np.clip(norm.cdf((x - th[0]) / math.exp(th[1])), 1e-12, 1 - 1e-12)
        return -(k * np.log(q) + (n - k) * np.log1p(-q)).sum()

    fit = minimize(nll, [9.0, 0.0], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-9, "maxiter": 20000})
    mu, beta = fit.x[0], math.exp(fit.x[1])
    rep["fragility_curve"] = {"form": "P(damaged) = Phi((MMI - mu) / beta)", "mu": round(mu, 3), "beta": round(beta, 3),
                              "converged": bool(fit.success),
                              "P_damaged_%_at_MMI": {str(v): round(100 * norm.cdf((v - mu) / beta), 3) for v in (6.0, 6.5, 7.0)},
                              "note": "mu lies beyond the observed MMI; read P only inside 5.7 to 7.1"}
else:
    rep["fragility_curve"] = "not fitted: MMI range is 1 unit or less (README)"
T["MMI_quarter"] = pd.qcut(T["MMI"], 4, labels=["Q1 weakest", "Q2", "Q3", "Q4 strongest"])
qt = T.groupby("MMI_quarter", observed=True).agg(tiles=("pair", "size"), MMI_from=("MMI", "min"), MMI_to=("MMI", "max"),
                                                 graded=("graded", "sum"), damaged=("damaged", "sum"),
                                                 map_buildings=("map_buildings", "sum"), map_damaged=("map_damaged", "sum"))
qt["true_damaged_%"] = 100 * qt["damaged"] / qt["graded"]
qt["map_damaged_%"] = 100 * qt["map_damaged"] / qt["map_buildings"]
qt.round(3).to_csv(OUT / "by_mmi_quarter.csv")
rep["by_mmi_quarter"] = {str(i): {"true_damaged_%": round(r["true_damaged_%"], 3), "map_damaged_%": round(r["map_damaged_%"], 2)}
                         for i, r in qt.iterrows()}
res["reported"] = rep
res["shakemap"] = {"event": "us2000ar20", "version": "atlas v1 (USGS preferred)", "file": str(GRID_XML.relative_to(ROOT))}

T.round(5).to_csv(OUT / "tiles.csv", index=False)
(OUT / "summary.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
