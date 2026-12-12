// D6's 2 m check (method and rule in README, written before measuring). For each pair with a street map:
// the label's buildings, placed by pair.json's geo.affine exactly as the site places outlines, against OpenStreetMap's
// buildings in the shipped basemap file (zoom 15, layer "buildings"). The 5 largest label buildings with an
// OpenStreetMap centroid within 20 m are checked; the rule is all 5 within 2 m.
// Run from anywhere: node Essential_task_delegation/Future_Work/D6_offline_basemap/d6_2m_check.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..', '..');
const SITE = path.join(ROOT, 'Essential_task_delegation', 'T3_Website_v2');
const mod = (p) => import(pathToFileURL(path.join(SITE, 'node_modules', p)).href);
const { PMTiles } = await mod('pmtiles/dist/esm/index.js');
const { VectorTile } = await mod('@mapbox/vector-tile/index.js');
const { PbfReader: Pbf } = await mod('pbf/index.js');

const TRAIN = path.join(ROOT, 'data', 'xView2 Challenge Dataset - train and test', 'train', 'labels');
const TIER3 = path.join(ROOT, 'dataset', 'xView2 Challenge Dataset - Tier 3 Data', 'tier3', 'labels');
const PAIRS = {
  hurricane_harvey_00000472: path.join(TRAIN, 'hurricane-harvey_00000472_post_disaster.json'),
  palu_tsunami_00000122: path.join(TRAIN, 'palu-tsunami_00000122_post_disaster.json'),
  santa_rosa_wildfire_00000058: path.join(TRAIN, 'santa-rosa-wildfire_00000058_post_disaster.json'),
  moore_tornado_00000120: path.join(TIER3, 'moore-tornado_00000120_post_disaster.json'),
};
const Z = 15, MATCH_M = 20, CHECK_N = 5, RULE_M = 2;

class FileSource {                       // pmtiles Source over a local file
  constructor(p) { this.p = p; this.fd = fs.openSync(p, 'r'); }
  getKey() { return this.p; }
  async getBytes(offset, length) {
    const b = Buffer.alloc(length);
    const n = fs.readSync(this.fd, b, 0, length, offset);
    return { data: b.buffer.slice(b.byteOffset, b.byteOffset + n) };
  }
}

function ringCentroid(ring) {           // area-weighted centroid and area of one ring, in the ring's own units
  let a = 0, cx = 0, cy = 0;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const k = ring[j][0] * ring[i][1] - ring[i][0] * ring[j][1];
    a += k; cx += (ring[j][0] + ring[i][0]) * k; cy += (ring[j][1] + ring[i][1]) * k;
  }
  return a ? { x: cx / (3 * a), y: cy / (3 * a), area: Math.abs(a / 2) } : { x: ring[0][0], y: ring[0][1], area: 0 };
}

const lng2tile = (lng) => Math.floor((lng + 180) / 360 * 2 ** Z);
const lat2tile = (lat) => Math.floor((1 - Math.log(Math.tan(lat * Math.PI / 180) + 1 / Math.cos(lat * Math.PI / 180)) / Math.PI) / 2 * 2 ** Z);

const results = {};
for (const [pair, labelPath] of Object.entries(PAIRS)) {
  const geo = JSON.parse(fs.readFileSync(path.join(SITE, 'public', 'data', pair, 'pair.json'), 'utf8')).geo;
  const [a, b, c, d, e, f] = geo.affine;
  const mx = 111320 * Math.cos(geo.lat * Math.PI / 180), my = 110540;          // metres per degree
  const toLL = ([x, y]) => [a * x + b * y + c, d * x + e * y + f];
  // The label's buildings (pixel outlines), placed by the site's transform
  const label = JSON.parse(fs.readFileSync(labelPath, 'utf8'));
  const blds = label.features.xy.map((ft) => {
    const pts = [...ft.wkt.matchAll(/(-?[\d.]+(?:e-?\d+)?) (-?[\d.]+(?:e-?\d+)?)/gi)].map((m) => toLL([+m[1], +m[2]]));
    const cen = ringCentroid(pts.map(([lng, lat]) => [lng * mx, lat * my]));
    return { uid: ft.properties.uid, x: cen.x, y: cen.y, area_m2: cen.area };
  });
  // OpenStreetMap's buildings from the basemap file the site ships
  const pm = new PMTiles(new FileSource(path.join(SITE, 'public', 'basemap', `${pair}.pmtiles`)));
  const corners = [[0, 0], [1024, 0], [0, 1024], [1024, 1024]].map(toLL);
  const xs = corners.map(([lng]) => lng2tile(lng)), ys = corners.map(([, lat]) => lat2tile(lat));
  const osm = [];
  const layers = new Set();
  for (let tx = Math.min(...xs); tx <= Math.max(...xs); tx++) {
    for (let ty = Math.min(...ys); ty <= Math.max(...ys); ty++) {
      const t = await pm.getZxy(Z, tx, ty);
      if (!t) continue;
      const vt = new VectorTile(new Pbf(new Uint8Array(t.data)));
      Object.keys(vt.layers).forEach((l) => layers.add(l));
      const L = vt.layers.buildings;
      for (let i = 0; L && i < L.length; i++) {
        const g = L.feature(i).toGeoJSON(tx, ty, Z).geometry;
        const polys = g.type === 'Polygon' ? [g.coordinates] : g.type === 'MultiPolygon' ? g.coordinates : [];
        for (const poly of polys) {
          const cen = ringCentroid(poly[0].map(([lng, lat]) => [lng * mx, lat * my]));
          osm.push({ x: cen.x, y: cen.y, area_m2: cen.area });
        }
      }
    }
  }
  // Match each label building to its nearest OpenStreetMap building
  const matched = blds.map((bd) => {
    let best = null;
    for (const o of osm) {
      const dist = Math.hypot(o.x - bd.x, o.y - bd.y);
      if (!best || dist < best.dist) best = { dist, east: o.x - bd.x, north: o.y - bd.y, osm_area_m2: o.area_m2 };
    }
    return { ...bd, ...best };
  }).filter((m) => m.dist !== undefined && m.dist <= MATCH_M);
  const checked = [...matched].sort((p, q) => q.area_m2 - p.area_m2).slice(0, CHECK_N);
  const med = (v) => { const s = [...v].sort((p, q) => p - q); return s.length ? s[Math.floor(s.length / 2)] : null; };
  results[pair] = {
    basemap_layers: [...layers], label_buildings: blds.length, osm_buildings: osm.length, matched_within_20m: matched.length,
    checked: checked.map((m) => ({ uid: m.uid, area_m2: +m.area_m2.toFixed(0), osm_area_m2: +m.osm_area_m2.toFixed(0),
      offset_m: +m.dist.toFixed(2), east_m: +m.east.toFixed(2), north_m: +m.north.toFixed(2) })),
    median_offset_all_matched_m: med(matched.map((m) => m.dist))?.toFixed(2),
    median_east_m: med(matched.map((m) => m.east))?.toFixed(2), median_north_m: med(matched.map((m) => m.north))?.toFixed(2),
    passes: checked.length === CHECK_N && checked.every((m) => m.dist <= RULE_M),
  };
  console.log(pair, JSON.stringify({ ...results[pair], checked: results[pair].checked.map((m) => m.offset_m) }));
}
fs.mkdirSync(path.join(HERE, 'results'), { recursive: true });
fs.writeFileSync(path.join(HERE, 'results', 'd6_2m_check.json'), JSON.stringify(results, null, 1));
