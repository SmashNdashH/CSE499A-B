// D6: the offline street map. MapLibre draws OpenStreetMap data stored with the site (public/basemap/<pair>.pmtiles, cut
// from Protomaps' build) under the damage outlines, which A4's pixel -> longitude-latitude transform puts in place.
// The whole file is fetched once (a normal response the service worker can keep), so the view works offline after one visit.
import { useEffect, useEffectEvent, useRef, useState } from 'react';
import type { FeatureCollection } from 'geojson';
import type { GeoJSONSource, Map as MlMap, StyleSpecification } from 'maplibre-gl';
import type { Building, PairEntry } from '../types/disaster.ts';
import { DAMAGE_COLOURS, type PaletteId } from '../core/palette.ts';
import type { Layers } from './OfflineCanvas.tsx';
import { tx, useLang } from '../core/i18n.ts';

const GROUND = {
  dark: { bg: '#101317', land: '#14181d', green: '#17201b', water: '#15263a', road: '#363c45', major: '#4f5661', osm: '#20252c' },
  light: { bg: '#f1efe9', land: '#ebe8e0', green: '#dfe8d6', water: '#c8d8e6', road: '#ffffff', major: '#f6d9a8', osm: '#dcd8cf' },
};
type Affine = [number, number, number, number, number, number];

function outlines(buildings: Building[], t: Affine): FeatureCollection {
  const at = ([x, y]: [number, number]) => [t[0] * x + t[1] * y + t[2], t[3] * x + t[4] * y + t[5]];
  return {
    type: 'FeatureCollection',
    features: buildings.map((b) => ({
      type: 'Feature', id: b.building_id, properties: { id: b.building_id, cls: b.class_id },
      geometry: { type: 'Polygon', coordinates: b.outline.map((ring) => { const r = ring.map(at); return [...r, r[0]]; }) },
    })),
  };
}

function style(file: string, palette: PaletteId): StyleSpecification {
  const g = GROUND[palette], d = DAMAGE_COLOURS[palette];
  const kinds = (k: string[]) => ['in', ['get', 'kind'], ['literal', k]] as const;
  return {
    version: 8,
    sources: {
      osm: { type: 'vector', url: `pmtiles://${file}`, attribution: '<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>, Protomaps' },
      damage: { type: 'geojson', data: { type: 'FeatureCollection', features: [] } },
    },
    layers: [
      { id: 'bg', type: 'background', paint: { 'background-color': g.bg } },
      { id: 'earth', type: 'fill', source: 'osm', 'source-layer': 'earth', paint: { 'fill-color': g.land } },
      { id: 'green', type: 'fill', source: 'osm', 'source-layer': 'landuse', filter: kinds(['park', 'forest', 'wood', 'grass', 'meadow', 'golf_course', 'nature_reserve']) as never, paint: { 'fill-color': g.green } },
      { id: 'water', type: 'fill', source: 'osm', 'source-layer': 'water', paint: { 'fill-color': g.water } },
      { id: 'roads', type: 'line', source: 'osm', 'source-layer': 'roads', filter: ['!', kinds(['highway', 'major_road'])] as never, paint: { 'line-color': g.road, 'line-width': ['interpolate', ['linear'], ['zoom'], 13, 0.5, 18, 6] } },
      { id: 'major', type: 'line', source: 'osm', 'source-layer': 'roads', filter: kinds(['highway', 'major_road']) as never, paint: { 'line-color': g.major, 'line-width': ['interpolate', ['linear'], ['zoom'], 13, 1.2, 18, 12] } },
      { id: 'osm-buildings', type: 'line', source: 'osm', 'source-layer': 'buildings', paint: { 'line-color': g.osm, 'line-width': 1 } },
      { id: 'dmg-fill', type: 'fill', source: 'damage', paint: { 'fill-color': ['match', ['get', 'cls'], 1, d[1], 2, d[2], d[3]], 'fill-opacity': 0.62 } },
      { id: 'dmg-line', type: 'line', source: 'damage', paint: { 'line-color': ['match', ['get', 'cls'], 1, d[1], 2, d[2], d[3]], 'line-width': 1 } },
      { id: 'dmg-sel', type: 'line', source: 'damage', filter: ['==', ['get', 'id'], -1], paint: { 'line-color': palette === 'dark' ? '#ffffff' : '#000000', 'line-width': 3 } },
    ],
  };
}

let registered: Promise<{ add: (file: string, blob: Blob) => void; Map: typeof MlMap }> | null = null;
function loadMapLibre() {   // MapLibre and pmtiles load only when the street map first opens
  registered ??= Promise.all([import('maplibre-gl'), import('pmtiles'), import('maplibre-gl/dist/maplibre-gl-worker.mjs?url'),
    import('maplibre-gl/dist/maplibre-gl.css')]).then(([ml, pm, worker]) => {
    ml.setWorkerUrl(worker.default);   // the bundle doesn't sit beside MapLibre's worker file, so give it the emitted copy
    const protocol = new pm.Protocol();
    ml.addProtocol('pmtiles', protocol.tile);
    return { Map: ml.Map, add: (file: string, blob: Blob) => protocol.add(new pm.PMTiles(new pm.FileSource(new File([blob], file)))) };
  });
  return registered;
}

interface StreetMapProps {
  pair: PairEntry;
  buildings: Building[] | null;
  layers: Layers;
  palette: PaletteId;
  selectedId: number | null;
  onSelect: (id: number) => void;
}

export function StreetMap({ pair, buildings, layers, palette, selectedId, onSelect }: StreetMapProps) {
  const lang = useLang();
  const box = useRef<HTMLDivElement>(null);
  const map = useRef<MlMap | null>(null);
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);
  const geo = pair.info.geo!;
  const pick = useEffectEvent((id: number) => onSelect(id));   // the latest onSelect, without rebuilding the map

  useEffect(() => {
    let gone = false;
    const file = `${pair.id}.pmtiles`;
    (async () => {
      try {
        const [lib, res] = await Promise.all([loadMapLibre(), fetch(`/basemap/${file}`)]);
        if (!res.ok) throw new Error(`basemap ${res.status}`);
        lib.add(file, await res.blob());
        if (gone || !box.current) return;
        const m = new lib.Map({ container: box.current, style: style(file, palette), center: [geo.lng, geo.lat], zoom: 16.2, minZoom: 13, maxZoom: 19,
          attributionControl: { compact: true } });
        m.on('click', 'dmg-fill', (e) => { const id = e.features?.[0]?.properties?.id; if (typeof id === 'number') pick(id); });
        m.on('mouseenter', 'dmg-fill', () => { m.getCanvas().style.cursor = 'pointer'; });
        m.on('mouseleave', 'dmg-fill', () => { m.getCanvas().style.cursor = ''; });
        m.on('load', () => { if (!gone) setReady(true); });
        map.current = m;
      } catch {
        if (!gone) setFailed(true);
      }
    })();
    return () => { gone = true; map.current?.remove(); map.current = null; setReady(false); };
  }, [pair.id, palette, geo.lng, geo.lat]);

  useEffect(() => {   // the outlines, the grades switched on, and the selected building
    const m = map.current;
    if (!ready || !m || !geo.affine) return;
    (m.getSource('damage') as GeoJSONSource).setData(outlines(buildings ?? [], geo.affine));
    const on = ([1, 2, 3] as const).filter((c) => layers.classes[c]);
    for (const id of ['dmg-fill', 'dmg-line']) m.setFilter(id, ['in', ['get', 'cls'], ['literal', on]]);
    m.setFilter('dmg-sel', ['==', ['get', 'id'], selectedId ?? -1]);
  }, [ready, buildings, layers.classes, selectedId, geo.affine]);

  return (
    <div className="oc street">
      <div className="oc-stage street-stage" ref={box} role="region"
        aria-label={tx(lang, 'Street map: the damage outlines on OpenStreetMap. The building list gives the same buildings as text.',
          'রাস্তার মানচিত্র: ওপেনস্ট্রিটম্যাপের উপর ক্ষতির রেখা। ভবনের তালিকায় একই ভবনগুলো লেখায় আছে।')}>
        {failed && <p className="ws-missing">{tx(lang, 'The street map could not be loaded. The flat map still shows every building.', 'রাস্তার মানচিত্র লোড হয়নি। সমতল মানচিত্রে সব ভবন দেখা যায়।')}</p>}
      </div>
      <p className="street-note">{tx(lang,
        'Street map stored with the site, so it works offline. Map data © OpenStreetMap contributors (ODbL), cut from Protomaps. The outlines are placed from the photo\'s own coordinates.',
        'রাস্তার মানচিত্রটি সাইটের সাথেই রাখা, তাই অফলাইনেও চলে। মানচিত্রের তথ্য © ওপেনস্ট্রিটম্যাপ অবদানকারীরা (ODbL), প্রোটোম্যাপস থেকে নেওয়া। রেখাগুলো ছবির নিজস্ব স্থানাঙ্ক থেকে বসানো।')}</p>
      {/* D6's 2 m check (12 Dec): OpenStreetMap shows today's, often rebuilt, buildings; no shift beyond about 3 m was seen */}
      <p className="street-note">{tx(lang,
        'Outlines are from the photo\'s date; OpenStreetMap shows today\'s buildings and can differ by a few metres.',
        'রেখাগুলো ছবি তোলার দিনের; ওপেনস্ট্রিটম্যাপে আজকের ভবন দেখায়, তাই কয়েক মিটার পার্থক্য থাকতে পারে।')}</p>
    </div>
  );
}
