// C6 + D9 (19 Dec): the OpenStreetMap roads and points of interest of each located gallery pair, read from the file D6
// stored with the site (T3_Website_v2/public/basemap/<pair>.pmtiles; Protomaps' build of 10 Dec, OpenStreetMap, ODbL),
// with the map packages the site already has (pmtiles, @mapbox/vector-tile, pbf). Nothing is downloaded or installed.
// Writes results/<pair>_osm.geojson: the roads ("roads" layer: kind, kind_detail, name) and the points of interest
// ("pois" layer: kind, name) at zoom 15 inside the photo plus a 1 km margin, in longitude-latitude.
// Run: node c6_extract_osm.mjs
import { readFileSync, writeFileSync, mkdirSync, openSync, readSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SITE = join(HERE, "..", "..", "T3_Website_v2");
const NM = join(SITE, "node_modules");
const { PMTiles } = await import(pathToFileURL(join(NM, "pmtiles", "dist", "esm", "index.js")));
const { VectorTile } = await import(pathToFileURL(join(NM, "@mapbox", "vector-tile", "index.js")));
const { PbfReader: Pbf } = await import(pathToFileURL(join(NM, "pbf", "index.js")));   // pbf 5: the reader class

const PAIRS = ["hurricane_harvey_00000472", "moore_tornado_00000120", "palu_tsunami_00000122", "santa_rosa_wildfire_00000058"];
const Z = 15, SIZE = 1024, MARGIN_M = 1000;

class FileSource {                       // pmtiles reads byte ranges; here from the stored file
  constructor(path) { this.path = path; this.fd = openSync(path, "r"); }
  getKey() { return this.path; }
  async getBytes(offset, length) {
    const buf = Buffer.alloc(length);
    const n = readSync(this.fd, buf, 0, length, offset);
    return { data: buf.buffer.slice(buf.byteOffset, buf.byteOffset + n) };
  }
}

const lon2x = (lon) => Math.floor(((lon + 180) / 360) * 2 ** Z);
const lat2y = (lat) => { const r = (lat * Math.PI) / 180; return Math.floor(((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2) * 2 ** Z); };

mkdirSync(join(HERE, "results"), { recursive: true });
for (const pair of PAIRS) {
  const geo = JSON.parse(readFileSync(join(SITE, "public", "data", pair, "pair.json"), "utf8")).geo;
  const [a, b, c, d, e, f] = geo.affine;                    // lng = a x + b y + c; lat = d x + e y + f
  const corners = [[0, 0], [SIZE, 0], [0, SIZE], [SIZE, SIZE]].map(([x, y]) => [a * x + b * y + c, d * x + e * y + f]);
  const lat0 = corners.reduce((s, p) => s + p[1], 0) / 4;
  const dlat = MARGIN_M / 111320, dlng = MARGIN_M / (111320 * Math.cos((lat0 * Math.PI) / 180));
  const box = [Math.min(...corners.map((p) => p[0])) - dlng, Math.min(...corners.map((p) => p[1])) - dlat,
               Math.max(...corners.map((p) => p[0])) + dlng, Math.max(...corners.map((p) => p[1])) + dlat];
  const pm = new PMTiles(new FileSource(join(SITE, "public", "basemap", `${pair}.pmtiles`)));
  const features = [], seen = new Set();
  let tiles = 0;
  for (let x = lon2x(box[0]); x <= lon2x(box[2]); x++) {
    for (let y = lat2y(box[3]); y <= lat2y(box[1]); y++) {
      const t = await pm.getZxy(Z, x, y);
      if (!t) continue;
      tiles++;
      const vt = new VectorTile(new Pbf(new Uint8Array(t.data)));
      for (const name of ["roads", "pois"]) {
        const layer = vt.layers[name];
        if (!layer) continue;
        for (let i = 0; i < layer.length; i++) {
          const ft = layer.feature(i).toGeoJSON(x, y, Z);
          const key = name + JSON.stringify(ft.geometry.coordinates).slice(0, 200);
          if (seen.has(key)) continue;                         // a feature cut across tiles appears in each
          seen.add(key);
          ft.properties = { layer: name, kind: ft.properties.kind, kind_detail: ft.properties.kind_detail,
                            name: ft.properties.name ?? ft.properties["name:en"] ?? null };
          features.push(ft);
        }
      }
    }
  }
  writeFileSync(join(HERE, "results", `${pair}_osm.geojson`), JSON.stringify({ type: "FeatureCollection", box, features }));
  const roads = features.filter((f) => f.properties.layer === "roads").length;
  const kinds = {};
  for (const ft of features.filter((f) => f.properties.layer === "pois")) kinds[ft.properties.kind] = (kinds[ft.properties.kind] || 0) + 1;
  console.log(`${pair}: ${tiles} tiles, ${roads} road pieces, points of interest ${JSON.stringify(kinds)}`);
}
