"""C6 + D9 (19 Dec): roads that may be blocked, open routes to the hot spots, and street-level facts, all by code.
Rule and expectation: README.md (fixed before any code ran). Run after c6_extract_osm.mjs: python c6_d9.py
Writes results/summary.json, results/<pair>_facts.txt and results/<pair>_roads.csv.

For each of the 4 located gallery pairs:
- roads from OpenStreetMap (results/<pair>_osm.geojson), placed on the photo with A4's transform, sampled every 2 m;
- a sample "may be blocked" when a destroyed pixel lies within 20 m, on our map (the hybrid's method for xBD photos,
  the before-and-after U-Net; find-then-grade beside it) and on the true labels (gt.png); scored by road length;
- the road graph without the stretches our map marks: the shortest route from the photo's edge to each hot spot;
- the nearest facilities in OpenStreetMap to each hot spot, with distance and compass direction, as a fact block.
"""
import csv
import heapq
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "T3_Website_v2" / "public" / "data"
PAIRS = ["hurricane_harvey_00000472", "moore_tornado_00000120", "palu_tsunami_00000122", "santa_rosa_wildfire_00000058"]
METHODS = ["before-after-unet", "find-then-grade"]
MAIN = "before-after-unet"                     # the hybrid map's method on xBD photos
SIZE, STEP_M, BLOCK_M, SNAP_M = 1024, 2.0, 20.0, 1.0
GROUPS = {"medical": ["hospital", "clinic", "doctors", "pharmacy"], "emergency": ["fire_station", "police"],
          "gathering": ["school", "community_centre"]}
FACILITIES = [k for g in GROUPS.values() for k in g]
COMPASS = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]


class Geo:
    def __init__(self, affine):
        a, b, c, d, e, f = affine                    # lng = a x + b y + c; lat = d x + e y + f
        self.a, self.b, self.c, self.d, self.e, self.f = a, b, c, d, e, f
        det = a * e - b * d
        self.inv = (e / det, -b / det, -d / det, a / det)
        self.lat0 = d * SIZE / 2 + e * SIZE / 2 + f
        self.m_lng, self.m_lat = 111320 * math.cos(math.radians(self.lat0)), 111320.0

    def to_px(self, lng, lat):
        u, v = lng - self.c, lat - self.f
        i0, i1, i2, i3 = self.inv
        return i0 * u + i1 * v, i2 * u + i3 * v

    def to_lnglat(self, x, y):
        return self.a * x + self.b * y + self.c, self.d * x + self.e * y + self.f

    def metres(self, p, q):                          # between two lng-lat points
        return math.hypot((q[0] - p[0]) * self.m_lng, (q[1] - p[1]) * self.m_lat)

    def m_per_px(self):
        return self.metres(self.to_lnglat(0, 0), self.to_lnglat(1, 0))

    def compass(self, p, q):
        ang = math.degrees(math.atan2((q[0] - p[0]) * self.m_lng, (q[1] - p[1]) * self.m_lat)) % 360
        return COMPASS[int((ang + 22.5) // 45) % 8]


def lines(geom):
    if geom["type"] == "LineString":
        return [geom["coordinates"]]
    if geom["type"] == "MultiLineString":
        return geom["coordinates"]
    return []


def blocked_map(mask, mpp):
    """True where a destroyed pixel (class 3) lies within BLOCK_M metres."""
    dist = ndimage.distance_transform_edt(mask != 3)
    return dist * mpp <= BLOCK_M


def analyse(pair):
    pj = json.loads((DATA / pair / "pair.json").read_text(encoding="utf-8"))
    geo = Geo(pj["geo"]["affine"])
    mpp = geo.m_per_px()
    osm = json.loads((HERE / "results" / f"{pair}_osm.geojson").read_text(encoding="utf-8"))
    truth = np.array(Image.open(DATA / pair / "gt.png"))
    blocked = {"truth": blocked_map(truth, mpp)}
    for m in METHODS:
        blocked[m] = blocked_map(np.array(Image.open(DATA / pair / "methods" / m / "mask.png")), mpp)
    # road samples every STEP_M, inside the photo; graph nodes at samples, joined along each road piece
    samples, edges = [], []                         # samples: (x, y, kind); edges: (i, j, metres)
    cells = {}                                      # 2 px grid -> sample ids, to join points within SNAP_PX
    snap_px = SNAP_M / mpp

    def node(x, y, kind):
        """A road point; joined to an existing one within SNAP_M (the same road cut at map-tile edges carries
        slightly different coordinates in each tile, and crossing roads share a point)."""
        cx, cy = int(x // 2), int(y // 2)
        for gx in (cx - 1, cx, cx + 1):
            for gy in (cy - 1, cy, cy + 1):
                for k in cells.get((gx, gy), []):
                    if math.hypot(samples[k][0] - x, samples[k][1] - y) <= snap_px:
                        return k
        samples.append((x, y, kind))
        cells.setdefault((cx, cy), []).append(len(samples) - 1)
        return len(samples) - 1

    for ft in osm["features"]:
        if ft["properties"]["layer"] != "roads":
            continue
        kind = ft["properties"].get("kind") or "road"
        for coords in lines(ft["geometry"]):
            pts = [geo.to_px(*c) for c in coords]
            prev = None
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                seg_m = math.hypot(x1 - x0, y1 - y0) * mpp
                n = max(1, int(seg_m // STEP_M))
                for k in range(n + 1):
                    t = k / n
                    x, y = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
                    inside = 0 <= x < SIZE and 0 <= y < SIZE
                    cur = node(x, y, kind) if inside else None
                    if cur is not None and prev is not None and cur != prev:
                        px, py, _ = samples[prev]
                        edges.append((prev, cur, math.hypot(x - px, y - py) * mpp))
                    prev = cur
    xy = np.array([[s[0], s[1]] for s in samples])
    ix, iy = np.clip(xy[:, 0].astype(int), 0, SIZE - 1), np.clip(xy[:, 1].astype(int), 0, SIZE - 1)
    flags = {name: b[iy, ix] for name, b in blocked.items()}
    # scores by road length: each sample stands for the half-edges around it; edge length assigned to both ends
    length = np.zeros(len(samples))
    for i, j, w in edges:
        length[i] += w / 2
        length[j] += w / 2
    score = {}
    for m in METHODS:
        tp = float(length[flags[m] & flags["truth"]].sum())
        fp = float(length[flags[m] & ~flags["truth"]].sum())
        fn = float(length[~flags[m] & flags["truth"]].sum())
        score[m] = {"tp_m": round(tp), "fp_m": round(fp), "fn_m": round(fn),
                    "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                    "recall": round(tp / (tp + fn), 3) if tp + fn else None,
                    "f1": round(2 * tp / (2 * tp + fp + fn), 3) if 2 * tp + fp + fn else None,
                    "share_may_be_blocked": round(float(length[flags[m]].sum() / length.sum()), 3)}
    score["truth_share_may_be_blocked"] = round(float(length[flags["truth"]].sum() / length.sum()), 3)
    # routes on our map (MAIN): from the edge to each hot spot, avoiding marked stretches; also ignoring them
    adj_all, adj_open = {}, {}
    for i, j, w in edges:
        for a, b in ((i, j), (j, i)):
            adj_all.setdefault(a, []).append((b, w))
            if not flags[MAIN][i] and not flags[MAIN][j]:
                adj_open.setdefault(a, []).append((b, w))
    border = [k for k, (x, y, _) in enumerate(samples) if min(x, y, SIZE - 1 - x, SIZE - 1 - y) <= 5]

    def dijkstra(adj, sources):
        dist = {s: 0.0 for s in sources}
        heap = [(0.0, s) for s in sources]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist.get(u, math.inf):
                continue
            for v, w in adj.get(u, []):
                nd = d + w
                if nd < dist.get(v, math.inf):
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        return dist

    # how joined-up the network is: components, the largest one's share of road length, and whether it reaches the edge
    comp, ncomp = {}, 0
    for s in range(len(samples)):
        if s in comp:
            continue
        stack, comp[s] = [s], ncomp
        while stack:
            u = stack.pop()
            for v, _ in adj_all.get(u, []):
                if v not in comp:
                    comp[v] = ncomp
                    stack.append(v)
        ncomp += 1
    comp_len = {}
    for s, cpt in comp.items():
        comp_len[cpt] = comp_len.get(cpt, 0.0) + float(length[s])
    border_comps = {comp[b] for b in border}
    network = {"components": ncomp, "largest_share_of_road_length": round(max(comp_len.values()) / float(length.sum()), 3),
               "share_of_road_length_reaching_the_edge": round(sum(v for c, v in comp_len.items() if c in border_comps)
                                                              / float(length.sum()), 3)}
    d_all = dijkstra(adj_all, [b for b in border if b in adj_all])
    d_open = dijkstra(adj_open, [b for b in border if b in adj_open and not flags[MAIN][b]])
    hot = json.loads((DATA / pair / "methods" / MAIN / "hotspots.json").read_text(encoding="utf-8"))["hot_spots"]
    pois = [ft for ft in osm["features"] if ft["properties"]["layer"] == "pois" and ft["properties"].get("kind") in FACILITIES]
    pois_u = []                                     # one per place: a point near a tile edge comes once per tile
    for ft in pois:
        p = ft["geometry"]["coordinates"]
        if not any(o["properties"]["kind"] == ft["properties"]["kind"] and o["properties"].get("name") == ft["properties"].get("name")
                   and geo.metres(p, o["geometry"]["coordinates"]) < 150 for o in pois_u):
            pois_u.append(ft)
    routes, facts_hot = [], []
    for h in hot:
        hx, hy = h["point_xy"]
        k = int(np.argmin((xy[:, 0] - hx) ** 2 + (xy[:, 1] - hy) ** 2))
        to_road = math.hypot(xy[k, 0] - hx, xy[k, 1] - hy) * mpp
        # how close the open roads get: the reachable point (avoiding marked stretches) nearest the hot spot
        reach = min(d_open, key=lambda s: (xy[s, 0] - hx) ** 2 + (xy[s, 1] - hy) ** 2) if d_open else None
        r = {"rank": h["rank"], "where": h.get("where"), "nearest_road_m": round(to_road),
             "route_any_m": round(d_all[k]) if k in d_all else None,
             "route_open_m": round(d_open[k]) if k in d_open else None,
             "road_at_hot_spot_may_be_blocked": bool(flags[MAIN][k]),
             "open_roads_get_within_m": round(math.hypot(xy[reach, 0] - hx, xy[reach, 1] - hy) * mpp) if reach is not None else None,
             "open_route_to_that_point_m": round(d_open[reach]) if reach is not None else None}
        routes.append(r)
        hp = geo.to_lnglat(hx, hy)
        near = []
        for group in GROUPS.values():                   # the nearest of each group: medical, emergency, gathering
            cands = sorted(((geo.metres(hp, ft["geometry"]["coordinates"]), ft) for ft in pois_u
                            if ft["properties"]["kind"] in group), key=lambda t: t[0])
            if cands:
                dm, ft = cands[0]
                near.append((round(dm), ft["properties"]["kind"], ft["properties"].get("name"),
                             geo.compass(hp, ft["geometry"]["coordinates"])))
        facts_hot.append((h, r, near))
    # the fact block, in the report flow's "map reading made by the code" form
    lines_out = [f"Street-level facts made by the code from OpenStreetMap (ODbL, Protomaps build of 10 Dec) and the damage "
                 f"map's hot spots (estimates; distances in metres on the ground, to be checked before use):",
                 f"- Roads that may be blocked: {round(100 * score[MAIN]['share_may_be_blocked'])}% of the road length in the photo "
                 f"passes within {int(BLOCK_M)} m of a building the map grades destroyed."]
    for h, r, near in facts_hot:
        if r["route_open_m"] is not None:
            route = f"an open road route from the edge of the photo of about {r['route_open_m']} m"
        elif r["open_roads_get_within_m"] is not None:
            route = (f"the roads that may be blocked surround it; open roads reach within about {r['open_roads_get_within_m']} m "
                     f"of it, about {r['open_route_to_that_point_m']} m from the edge of the photo")
        else:
            route = "no road from the edge of the photo avoids the roads that may be blocked"
        lines_out.append(f"- Hot spot {h['rank']} ({h.get('where')} of the photo): nearest road {r['nearest_road_m']} m away; {route}.")
        for dm, kind, name, comp in near[:3]:
            label = kind.replace("_", " ") + (f" ({name})" if name else "")
            lines_out.append(f"  - {label}: about {dm} m to the {comp}.")
    if not pois:
        lines_out.append("- No hospital, clinic, fire station, police station, school or community centre is mapped in "
                         "OpenStreetMap within 1 km of the photo.")
    (HERE / "results" / f"{pair}_facts.txt").write_text("\n".join(lines_out) + "\n", encoding="utf-8")
    with (HERE / "results" / f"{pair}_roads.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["x_px", "y_px", "road_kind", "length_m"] + [f"may_be_blocked_{n}" for n in flags])
        for k, (x, y, kind) in enumerate(samples):
            w.writerow([round(x, 1), round(y, 1), kind, round(float(length[k]), 2)] + [int(flags[n][k]) for n in flags])
    return {"m_per_px": round(mpp, 3), "road_length_m": round(float(length.sum())), "network": network,
            "scores": score, "routes": routes,
            "facilities_within_1km": {k: sum(1 for ft in pois_u if ft["properties"]["kind"] == k) for k in FACILITIES},
            "facts_file": f"results/{pair}_facts.txt"}, length, flags


def self_check():
    g = Geo([5.135e-06, -1.37e-08, -122.757, -1.08e-08, -4.037e-06, 38.4756])
    x, y = g.to_px(*g.to_lnglat(300.0, 700.0))
    assert abs(x - 300) < 1e-6 and abs(y - 700) < 1e-6
    assert 0.3 < g.m_per_px() < 0.6
    p = g.to_lnglat(512, 512)
    assert g.compass(p, (p[0], p[1] + 0.001)) == "north" and g.compass(p, (p[0] + 0.001, p[1])) == "east"
    m = np.zeros((50, 50), np.uint8)
    m[25, 25] = 3
    b = blocked_map(m, 1.0)
    assert b[25, 44] and not b[25, 46]


def main():
    self_check()
    out, pooled = {}, {m: [0.0, 0.0, 0.0] for m in METHODS}
    for pair in PAIRS:
        res, length, flags = analyse(pair)
        out[pair] = res
        for m in METHODS:
            s = res["scores"][m]
            pooled[m][0] += s["tp_m"]
            pooled[m][1] += s["fp_m"]
            pooled[m][2] += s["fn_m"]
    pooled_f1 = {m: round(2 * tp / (2 * tp + fp + fn), 3) for m, (tp, fp, fn) in pooled.items()}
    summary = {"pairs": out, "pooled_f1": pooled_f1,
               "rule_1_f1_at_least_0.60": {"method": MAIN, "value": pooled_f1[MAIN], "passes": pooled_f1[MAIN] >= 0.60},
               "settings": {"step_m": STEP_M, "block_m": BLOCK_M, "main_method": MAIN}}
    (HERE / "results" / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
