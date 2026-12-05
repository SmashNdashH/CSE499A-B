// The home page's opening scene: one real gallery pair at night, in 3D. The after-photo is the
// ground; every building the model mapped stands on it as a block in its damage colour; a
// searchlight moves between the heatmap's hot spots; beacons stand on the safe areas.
// It is a 3D view of our 2D results, not a reconstruction: the model measures no heights, so a
// block's height only repeats its class (intact tallest, destroyed almost flat), as in Explore's
// 3D view, and the panel beside it says so. Every count on the panel is read from the same files
// as the building map. three.js is bundled with the site, so the scene works offline.
// Motion: a slow turn of the view and the searchlight's sweep. Both stop for visitors who ask for
// reduced motion, and the drawing pauses when the scene is off screen or the tab is hidden.
import { useEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type { Building, ClassId, HotSpots, PairEntry } from '../types/disaster.ts';
import { CLASS_IDS, CLASS_NAMES } from '../types/disaster.ts';
import { DAMAGE_COLOURS, HEAT_COLOUR } from '../core/palette.ts';
import { pairUrl } from '../core/gallery.ts';
import { countsByClass } from '../core/queries.ts';
import { prettyEvent } from '../core/useGallery.ts';

/** Block heights as a share of the image's width, as in DamageCity.tsx: they show the class, nothing else. */
const HEIGHT: Record<ClassId, number> = { 1: 0.034, 2: 0.02, 3: 0.006 };
const UNIT = 1 / 100;                       // world units per image pixel
const SAFE_COLOUR = '#bfe9ff';

interface Props { pair: PairEntry; buildings: Building[]; hotspots: HotSpots | null }

export function webglAvailable(): boolean {
  try {
    const c = document.createElement('canvas');
    return !!(c.getContext('webgl2') ?? c.getContext('webgl'));
  } catch {
    return false;
  }
}

/** One class's blocks as a single merged geometry: few draw calls, so it stays light on a laptop. */
function classGeometry(buildings: Building[], cls: ClassId, w: number, h: number): THREE.BufferGeometry | null {
  const depth = HEIGHT[cls] * w * UNIT;
  const parts: THREE.BufferGeometry[] = [];
  for (const b of buildings) {
    if (b.class_id !== cls || !b.outline.length) continue;
    // Image (x, y) to the ground plane: x to the right, y down the image becomes z towards the viewer.
    const toV = ([x, y]: [number, number]) => new THREE.Vector2((x - w / 2) * UNIT, (y - h / 2) * UNIT);
    const shape = new THREE.Shape(b.outline[0].map(toV));
    for (const hole of b.outline.slice(1)) shape.holes.push(new THREE.Path(hole.map(toV)));
    const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false });
    g.rotateX(Math.PI / 2);                  // the extrusion goes up from the ground
    g.translate(0, depth, 0);
    parts.push(g);
  }
  if (!parts.length) return null;
  const merged = mergeGeometries(parts, false);
  parts.forEach((p) => p.dispose());
  return merged;
}

export default function HeroScene3D({ pair, buildings, hotspots }: Props) {
  const host = useRef<HTMLDivElement>(null);
  const [ready, setReady] = useState(false);
  const counts = useMemo(() => countsByClass(buildings), [buildings]);

  useEffect(() => {
    const el = host.current;
    if (!el) return;
    const { width: w, height: h } = pair.info;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'low-power' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.setClearColor('#05070d');
    el.appendChild(renderer.domElement);
    renderer.domElement.setAttribute('aria-hidden', 'true');

    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2('#05070d', 0.055);
    const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 200);
    const span = w * UNIT;

    // Night light: a dim blue sky, a cool moon from one side.
    scene.add(new THREE.HemisphereLight('#41557a', '#0b0f18', 0.55));
    const moon = new THREE.DirectionalLight('#9fb4ff', 0.55);
    moon.position.set(-span, span * 1.4, -span * 0.6);
    scene.add(moon);

    // The ground: the pair's real after-photo, darkened to night.
    const disposables: { dispose: () => void }[] = [];
    const groundMat = new THREE.MeshStandardMaterial({ color: '#8d9cc0', roughness: 1, metalness: 0 });
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(span, h * UNIT), groundMat);
    ground.rotation.x = -Math.PI / 2;
    scene.add(ground);
    disposables.push(ground.geometry, groundMat);
    new THREE.TextureLoader().load(pairUrl(pair.id, 'after.webp'), (tex) => {
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.anisotropy = 4;
      groundMat.map = tex;
      groundMat.needsUpdate = true;
      disposables.push(tex);
    });

    // The buildings, one merged mesh per class, in the site's damage colours.
    const palette = DAMAGE_COLOURS.dark;
    for (const cls of CLASS_IDS) {
      const geo = classGeometry(buildings, cls, w, h);
      if (!geo) continue;
      const mat = new THREE.MeshStandardMaterial({ color: palette[cls], emissive: palette[cls], emissiveIntensity: cls === 3 ? 0.55 : 0.18, roughness: 0.7 });
      scene.add(new THREE.Mesh(geo, mat));
      disposables.push(geo, mat);
    }

    // Hot spots: violet rings on the ground (the heatmap's colour), and a searchlight that visits each.
    const toWorld = ([x, y]: [number, number]) => new THREE.Vector3((x - w / 2) * UNIT, 0.01, (y - h / 2) * UNIT);
    const spots = (hotspots?.hot_spots ?? []).map((s) => toWorld(s.point_xy));
    const ringGeo = new THREE.RingGeometry(0.52, 0.64, 64);
    ringGeo.rotateX(-Math.PI / 2);
    const ringMat = new THREE.MeshBasicMaterial({ color: HEAT_COLOUR.dark, transparent: true, opacity: 0.85 });
    disposables.push(ringGeo, ringMat);
    for (const p of spots) { const r = new THREE.Mesh(ringGeo, ringMat); r.position.copy(p); scene.add(r); }
    const search = new THREE.SpotLight('#fff1d6', 60, span * 2.2, Math.PI / 14, 0.45, 1.2);
    search.position.set(0, span * 0.9, span * 0.35);
    scene.add(search, search.target);
    if (spots[0]) search.target.position.copy(spots[0]);
    // The beam itself, so the searchlight reads at a glance: a faint open cone from the light to its target.
    const beamGeo = new THREE.ConeGeometry(0.62, 1, 40, 1, true);
    beamGeo.translate(0, -0.5, 0);           // tip at the origin (the light), base one unit below
    const beamMat = new THREE.MeshBasicMaterial({ color: '#ffe9c4', transparent: true, opacity: 0.09, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    const beam = new THREE.Mesh(beamGeo, beamMat);
    beam.visible = spots.length > 0;
    scene.add(beam);
    disposables.push(beamGeo, beamMat);
    const down = new THREE.Vector3(0, -1, 0), dir = new THREE.Vector3();
    const aimBeam = () => {
      dir.subVectors(search.target.position, search.position);
      beam.position.copy(search.position);
      beam.scale.set(1, dir.length(), 1);
      beam.quaternion.setFromUnitVectors(down, dir.normalize());
    };
    aimBeam();

    // Safe areas: thin columns of light.
    const beaconGeo = new THREE.CylinderGeometry(0.035, 0.035, 1.6, 12, 1, true);
    beaconGeo.translate(0, 0.8, 0);
    const beaconMat = new THREE.MeshBasicMaterial({ color: SAFE_COLOUR, transparent: true, opacity: 0.7, blending: THREE.AdditiveBlending, depthWrite: false });
    disposables.push(beaconGeo, beaconMat);
    for (const s of hotspots?.safe_areas ?? []) { const b = new THREE.Mesh(beaconGeo, beaconMat); b.position.copy(toWorld(s.xy)); scene.add(b); }

    const resize = () => {
      const { clientWidth: cw, clientHeight: ch } = el;
      if (!cw || !ch) return;
      renderer.setSize(cw, ch, false);
      camera.aspect = cw / ch;
      // On wide screens the headline card covers the left third, so the town is drawn right of centre.
      if (cw >= 900) camera.setViewOffset(cw, ch, -cw * 0.17, 0, cw, ch); else camera.clearViewOffset();
      camera.updateProjectionMatrix();
    };
    const ro = new ResizeObserver(resize);
    ro.observe(el);
    resize();

    let visible = true, frame = 0, last = performance.now(), angle = 0.65, t = 0;
    const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; });
    io.observe(el);
    const draw = (now: number) => {
      frame = requestAnimationFrame(draw);
      if (!visible || document.hidden) { last = now; return; }
      // The first frame's timestamp can fall just before `last` was taken: never step backwards.
      const dt = Math.min(Math.max((now - last) / 1000, 0), 0.1);
      last = now;
      if (!reduce) { angle += dt * 0.05; t += dt; }
      const r = span * 1.2;
      camera.position.set(Math.sin(angle) * r, span * 0.85, Math.cos(angle) * r);
      camera.lookAt(0, 0, 0);
      if (spots.length > 1 && !reduce) {
        // The searchlight rests on each hot spot for a moment, then glides to the next.
        const seg = 4.5, k = Math.floor(t / seg) % spots.length, f = Math.min(1, (t % seg) / 1.6);
        const ease = f * f * (3 - 2 * f);
        search.target.position.lerpVectors(spots[k], spots[(k + 1) % spots.length], ease);
      }
      aimBeam();
      beaconMat.opacity = reduce ? 0.7 : 0.55 + 0.2 * Math.sin(t * 1.6);
      renderer.render(scene, camera);
    };
    frame = requestAnimationFrame(draw);
    setReady(true);

    return () => {
      cancelAnimationFrame(frame);
      ro.disconnect();
      io.disconnect();
      disposables.forEach((d) => d.dispose());
      renderer.dispose();
      renderer.domElement.remove();
    };
  }, [pair, buildings, hotspots]);

  const nHot = hotspots?.hot_spots.length ?? 0, nSafe = hotspots?.safe_areas.length ?? 0;
  return (
    <figure className="scene3d" aria-label={`A 3D view at night of the ${prettyEvent(pair.info.event)} pair: ${buildings.length} buildings mapped by our model, ${nHot} hot spots and ${nSafe} safe areas`}>
      <div ref={host} className={`scene3d-stage${ready ? ' is-ready' : ''}`} />
      <figcaption className="scene3d-hud">
        <p className="scene3d-place">{prettyEvent(pair.info.event)}<span> · a validation pair, {pair.info.source}</span></p>
        <ul>
          {CLASS_IDS.map((c) => <li key={c}><span className={`swatch swatch-${c}`} />{CLASS_NAMES[c]}<b className="num">{counts[c]}</b></li>)}
          <li><span className="scene3d-key scene3d-key-hot" />Hot spots<b className="num">{nHot}</b></li>
          <li><span className="scene3d-key scene3d-key-safe" />Safe areas<b className="num">{nSafe}</b></li>
        </ul>
        <p className="scene3d-note">A 3D view of our 2D results, not a reconstruction: a block's height shows its class only.</p>
      </figcaption>
    </figure>
  );
}
