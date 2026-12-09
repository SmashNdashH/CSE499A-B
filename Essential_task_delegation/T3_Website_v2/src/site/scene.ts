// The one 3D scene behind every page (prototype 3, from the 9 Dec mockup). On Home it is a point-cloud city of a
// real gallery map: each building stands at its "before" height and drops to its class's "after" height; a sweep
// shows the disaster passing, the pointer rebuilds the city as it stood (Lift), traces rings (Trace) or lights it
// (Lamp), and a click sends a scan pulse. On the other pages the city dissolves into a contour terrain that ripples
// outward, with the same three pointer probes and a click wave. Everything is drawn from the bundled three.js and
// the gallery's own files, so it works offline. Its settings live in sceneState.ts (no three.js there), which the
// CAD INSPECT dock and the pages use; Layout loads this module after the first paint.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { DAMAGE_COLOURS } from '../core/palette.ts';
import { PALETTES, SECTORS, THEMES, bindEngine, isHome, sceneStore, tellT, type SectorId } from './sceneState.ts';
import { methodUrl } from '../core/gallery.ts';
import type { Building, ClassId } from '../types/disaster.ts';

// ---------- Geometry: each building at its before height (all intact) and its after height (by class) ----------
const W = 26, toW = (v: number) => (v - 512) / 1024 * W;
const rng = (seed: number) => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
type Pt = [number, number];
const inPoly = (x: number, y: number, p: Pt[]) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const [xi, yi] = p[i], [xj, yj] = p[j]; if (((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / (yj - yi) + xi)) c = !c; } return c; };
interface Buf { pos: number[]; frac: number[]; hb: number[]; ha: number[]; col: number[]; seed: number[]; grd: number[] }
const buf = (): Buf => ({ pos: [], frac: [], hb: [], ha: [], col: [], seed: [], grd: [] });

function buildCity(blds: { c: ClassId; p: Pt[] }[], light: boolean) {
  const r = rng(11), P = buf(), L = buf(), F = buf(), pal = DAMAGE_COLOURS[light ? 'light' : 'dark'];
  const push = (T: Buf, x: number, y: number, f: number, hb: number, ha: number, c: THREE.Color) => { T.pos.push(toW(x), 0, toW(y)); T.frac.push(f); T.hb.push(hb); T.ha.push(ha); T.col.push(c.r, c.g, c.b); };
  for (const b of blds) {
    const hb = 1.4 + 0.6 * r(), ha = b.c === 1 ? hb : b.c === 2 ? hb * 0.55 : 0.18, c = new THREE.Color(pal[b.c]);
    const pts = b.p.length > 90 ? b.p.filter((_, i) => i % 2 === 0) : b.p;
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of b.p) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
    for (let x = x0; x <= x1; x += 4) for (let y = y0; y <= y1; y += 4) { const jx = x + r() * 3, jy = y + r() * 3; if (inPoly(jx, jy, b.p)) { push(P, jx, jy, 1, hb, ha, c); P.seed.push(r()); P.grd.push(0); } }
    const levels = Math.max(2, Math.round(hb / 0.3)); let acc = 0, accV = 0;
    for (let i = 0; i < pts.length; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[(i + 1) % pts.length], len = Math.hypot(bx - ax, by - ay);
      push(L, ax, ay, 1, hb, ha, c); push(L, bx, by, 1, hb, ha, c); push(L, ax, ay, 0, hb, ha, c); push(L, bx, by, 0, hb, ha, c);
      acc += len; accV += len;
      if (acc >= 5) { acc = 0; for (let k = 0; k < levels; k++) { push(P, ax, ay, k / (levels - 1), hb, ha, c); P.seed.push(r() * 0.6); P.grd.push(0); } }
      if (accV >= 34) { accV = 0; push(L, ax, ay, 0, hb, ha, c); push(L, ax, ay, 1, hb, ha, c); }
      push(F, ax, ay, 0, hb, ha, c); push(F, bx, by, 0, hb, ha, c); push(F, bx, by, 1, hb, ha, c);
      push(F, ax, ay, 0, hb, ha, c); push(F, bx, by, 1, hb, ha, c); push(F, ax, ay, 1, hb, ha, c);
    }
    try { for (const t of THREE.ShapeUtils.triangulateShape(pts.map(([x, y]) => new THREE.Vector2(x, y)), [])) for (const k of t) push(F, pts[k][0], pts[k][1], 1, hb, ha, c); } catch { /* an odd outline keeps its walls only */ }
  }
  const white = new THREE.Color(1, 1, 1);
  for (let i = 0; i < 16000; i++) { push(P, r() * 1024, r() * 1024, 0, 0, 0, white); P.seed.push(r()); P.grd.push(1); }
  return { P, L, F };
}

// ---------- City shaders: the scan turns before into after; the probe rebuilds (Lift), rings (Trace) or lights (Lamp) ----------
const COMMON = `
  uniform float uTime, uScan, uSweepOn, uCursorOn, uMode, uLens, uPulseT, uSize, uDim;
  uniform vec3 uCursor, uPulseO; attribute float aFrac, aHB, aHA;
  float diagOf(vec2 xz) { return (xz.x + xz.y) * 0.7071; }
  float beforeF(vec2 xz) { float sp = mix(-19.0, 19.0, uScan);
    float bf = uSweepOn * smoothstep(sp - 0.6, sp + 0.6, diagOf(xz));
    float d = length(xz - uCursor.xz); float lens = uCursorOn * (1.0 - step(0.5, uMode)) * (1.0 - smoothstep(uLens * 0.55, uLens, d));
    return max(bf, lens); }
  float glowF(vec2 xz) { float sp = mix(-19.0, 19.0, uScan);
    float h = uSweepOn * exp(-pow((diagOf(xz) - sp) * 0.9, 2.0)) * 0.9;
    float d = length(xz - uCursor.xz);
    if (uMode > 1.5) h = max(h, uCursorOn * exp(-d * d / (uLens * uLens * 0.35)));
    else if (uMode > 0.5) h = max(h, uCursorOn * exp(-pow(d - uLens, 2.0) * 1.6));
    else h = max(h, uCursorOn * exp(-d * d / (uLens * uLens * 0.35)) * 0.45);
    float age = uTime - uPulseT; if (age >= 0.0 && age < 3.0) { float rr = exp(-pow(length(xz - uPulseO.xz) - age * 9.0, 2.0) * 0.5) * (1.0 - age / 3.0); h = max(h, rr); }
    return h; }
  vec3 placeIt(vec3 p, out float bf, out float gl) { bf = beforeF(p.xz); gl = glowF(p.xz);
    float d = length(p.xz - uCursor.xz); float lift = uCursorOn * (1.0 - step(0.5, uMode)) * (1.0 - smoothstep(0.0, uLens, d)) * 0.35;
    float H = mix(aHA, aHB, bf) + lift * step(0.001, aHB); return vec3(p.x, aFrac * H, p.z); }`;
const PTS_VS = COMMON + `
  attribute vec3 aColor; attribute float aSeed, aGround; uniform vec3 uGround, uBefore; varying vec3 vCol; varying float vA, vH;
  void main() { float bf, gl; vec3 p = placeIt(position, bf, gl); vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mv;
    float fade = 1.0 - smoothstep(13.0, 19.0, length(p.xz));
    vCol = aGround > 0.5 ? uGround : mix(aColor, uBefore, bf * 0.85); vH = gl;
    vA = (aGround > 0.5 ? 0.12 + 0.16 * aSeed : 0.42 + 0.35 * aSeed + gl * 0.5) * fade * uDim;
    gl_PointSize = clamp(uSize * (1.0 + gl * 0.7) * (34.0 / max(-mv.z, 6.0)), 1.0, 7.0); }`;
const PTS_FS = `uniform vec3 uScanCol; varying vec3 vCol; varying float vA, vH;
  void main() { vec2 c = gl_PointCoord - 0.5; float d = length(c); if (d > 0.5) discard; gl_FragColor = vec4(mix(vCol, uScanCol, vH * 0.55), (1.0 - smoothstep(0.25, 0.5, d)) * vA); }`;
const LINE_VS = COMMON + `
  attribute vec3 aColor; uniform vec3 uBefore; varying vec3 vCol; varying float vH;
  void main() { float bf, gl; vec3 p = placeIt(position, bf, gl); vCol = mix(aColor, uBefore, bf * 0.85); vH = gl; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`;
const LINE_FS = `uniform float uAlpha, uDim; uniform vec3 uScanCol; varying vec3 vCol; varying float vH;
  void main() { gl_FragColor = vec4(mix(vCol, uScanCol, vH * 0.5), (uAlpha + vH * 0.3) * uDim); }`;
const FILL_VS = COMMON + `
  attribute vec3 aColor; uniform vec3 uBefore, uFill; varying vec3 vCol;
  void main() { float bf, gl; vec3 p = placeIt(position, bf, gl); vCol = mix(mix(aColor, uFill, 0.5), uBefore, bf * 0.6); gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`;
const FILL_FS = `uniform float uDim, uFillA; varying vec3 vCol; void main() { gl_FragColor = vec4(vCol, uFillA * uDim); }`;

// ---------- Contour terrain (the inner pages): Wildfire, Quake and Tsunami shapes; contours ripple outward; a click
// sends a wave (up to four); thin lines with a brighter one every fifth; soft sun on the slopes; + grid ----------
const TERR_COMMON = `
  uniform float uTime, uDriftOff, uContours, uGrid, uReveal, uCursorOn, uMode; uniform vec3 uPre, uCursor, uLineCol, uHiCol;
  uniform vec4 uRip[4];
  vec2 ripples(vec2 xz) { float h = 0.0, g = 0.0;
    for (int i = 0; i < 4; i++) { vec4 R = uRip[i]; float age = uTime - R.z;
      if (R.w > 0.5 && age >= 0.0 && age < 4.2) { float d = length(xz - R.xy), rad = age * 7.5, band = exp(-pow(d - rad, 2.0) * 0.38), dec = 1.0 - age / 4.2;
        h += cos((d - rad) * 2.2) * band * dec * 0.42; g += band * dec; } }
    return vec2(h, clamp(g, 0.0, 1.0)); }
  float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float noise(vec2 p) { vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y); }
  float fbm(vec2 p) { float v = 0.0, a = 0.5; for (int k = 0; k < 5; k++) { v += a * noise(p); p *= 2.03; a *= 0.5; } return v; }
  float rfbm(vec2 p) { float v = 0.0, a = 0.5; for (int k = 0; k < 5; k++) { v += a * (1.0 - abs(noise(p) * 2.0 - 1.0)); p *= 2.07; a *= 0.5; } return v; }
  float heightAt(vec2 xz) { vec2 q = xz + vec2(uDriftOff, uDriftOff * 0.6);
    float hw = fbm(q * 0.07) * 4.2 - 1.6;
    float hq = rfbm(q * 0.085) * 4.6 - 2.3;
    float ht = clamp(xz.x * 0.07 + fbm(q * 0.06) * 2.2 - 0.4, -1.2, 2.6) - 0.4;
    return dot(uPre, vec3(hw, hq, ht)); }
  float contourK() { return uContours / 18.0 * 2.4; }`;
const TERR_VS = TERR_COMMON + `
  varying vec3 vW, vN; varying float vH;
  float hAt(vec2 xz) { float h = heightAt(xz) + ripples(xz).x, d = length(xz - uCursor.xz);
    if (uMode < 0.5) h += uCursorOn * 1.1 * exp(-d * d / 12.0);
    return h; }
  void main() { vec3 p = position; float h = hAt(p.xz), e = 0.35;
    vN = normalize(vec3(h - hAt(p.xz + vec2(e, 0.0)), e, h - hAt(p.xz + vec2(0.0, e))));
    p.y = h; vH = h; vec4 w = modelMatrix * vec4(p, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const TERR_FS = TERR_COMMON + `
  varying vec3 vW, vN; varying float vH;
  void main() { float r = length(vW.xz), k = contourK();
    float c = vH * k + r * 0.16 - uTime * 0.45;
    float fc = max(fwidth(c), 1e-4), cM = c / 5.0, fcM = max(fwidth(cM), 1e-4);
    float minor = 1.0 - smoothstep(0.35, 1.18, abs(fract(c - 0.5) - 0.5) / fc);
    float major = 1.0 - smoothstep(0.45, 1.6, abs(fract(cM - 0.5) - 0.5) / fcM);
    float line = max(minor * 0.62 / (1.0 + fc * 2.2), major * 1.1 / (1.0 + fcM * 1.8));
    float shade = 0.55 + 0.6 * max(dot(normalize(vN), normalize(vec3(0.55, 0.72, 0.42))), 0.0);
    vec2 rip = ripples(vW.xz);
    float reveal = 1.0 - smoothstep(uReveal * 52.0 - 7.0, uReveal * 52.0, r), fade = 1.0 - smoothstep(24.0, 42.0, r);
    float cd = length(vW.xz - uCursor.xz), glow;
    if (uMode > 1.5) glow = uCursorOn * exp(-cd * cd / 16.0);
    else if (uMode > 0.5) { float cc = heightAt(uCursor.xz) * k + length(uCursor.xz) * 0.16 - uTime * 0.45;
      glow = uCursorOn * (1.0 - smoothstep(0.0, 0.55, abs(c - cc))); }
    else glow = uCursorOn * exp(-cd * cd / 30.0) * 0.6;
    vec2 cell = vW.xz / 5.0, l = fract(cell) - 0.5, fw = fwidth(cell);
    float plus = uGrid * max(step(abs(l.y), fw.y * 0.9) * step(abs(l.x), 0.06), step(abs(l.x), fw.x * 0.9) * step(abs(l.y), 0.06));
    glow = max(glow, rip.y * 0.8);
    float a = (line * shade * (0.28 + 0.45 * clamp((vH + 1.6) / 4.2, 0.0, 1.0) + glow * 0.7) + rip.y * 0.06 + plus * 0.35) * reveal * fade;
    gl_FragColor = vec4(mix(uLineCol * mix(1.0, 1.35, major), uHiCol, glow), a); }`;

// ---------- The running scene (created by mountScene) ----------
const U = {
  uTime: { value: 0 }, uScan: { value: 0 }, uSweepOn: { value: 1 }, uCursorOn: { value: 0 }, uMode: { value: 0 }, uLens: { value: 3.2 },
  uPulseT: { value: -10 }, uSize: { value: 2.4 }, uDim: { value: 1 }, uCursor: { value: new THREE.Vector3() }, uPulseO: { value: new THREE.Vector3() },
  uGround: { value: new THREE.Color() }, uBefore: { value: new THREE.Color() }, uScanCol: { value: new THREE.Color() }, uFill: { value: new THREE.Color() },
  uAlpha: { value: 0.24 }, uFillA: { value: 0.09 },
};
const TU = {
  uTime: U.uTime, uCursor: U.uCursor, uCursorOn: U.uCursorOn, uMode: U.uMode, uReveal: { value: 0 }, uDriftOff: { value: 0 }, uContours: { value: 18 }, uGrid: { value: 1 },
  uPre: { value: new THREE.Vector3(1, 0, 0) }, uLineCol: { value: new THREE.Color() }, uHiCol: { value: new THREE.Color() },
  uRip: { value: [0, 1, 2, 3].map(() => new THREE.Vector4(0, 0, -10, 0)) },
};
let ripI = 0;
const cityCache = new Map<SectorId, { c: ClassId; p: Pt[] }[]>();
let state = sceneStore.get();
sceneStore.subscribe(() => { state = sceneStore.get(); });
let refreshScene: () => void = () => {};

function pulseAt(x: number, z: number) {
  U.uPulseO.value.set(x, 0, z); U.uPulseT.value = U.uTime.value;
  TU.uRip.value[ripI++ % 4].set(x, z, U.uTime.value, 1);
}

async function loadSector() {
  const k = state.sector, s = SECTORS[k];
  let blds = cityCache.get(k);
  if (!blds) {
    try {
      const rows = await (await fetch(methodUrl(s.pair, s.method, 'buildings.json'))).json() as Building[];
      blds = rows.filter((b) => b.outline?.[0]?.length).map((b) => ({ c: b.class_id, p: b.outline[0].map(([x, y]) => [x, y] as Pt) }));
    } catch { blds = []; }   // a build without this pair: the terrain and the page still work
    cityCache.set(k, blds);
  }
  if (state.sector !== k) return;
  const counts: Record<ClassId, number> = { 1: 0, 2: 0, 3: 0 };
  for (const b of blds) counts[b.c]++;
  tellT({ buildings: blds.length, counts });
  refreshScene();
}

export function mountScene(canvas: HTMLCanvasElement): () => void {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  const dpr = Math.min(devicePixelRatio, innerWidth < 760 ? 1 : 2);
  renderer.setPixelRatio(dpr);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(32, 1, 0.1, 300);
  const mat = (vs: string, fs: string, u: object, extra: Partial<THREE.ShaderMaterialParameters> = {}) => new THREE.ShaderMaterial({ uniforms: u as never, vertexShader: vs, fragmentShader: fs, transparent: true, depthWrite: false, ...extra });
  const ptsMat = mat(PTS_VS, PTS_FS, U, { blending: THREE.AdditiveBlending }), lineMat = mat(LINE_VS, LINE_FS, U);
  const fillMat = mat(FILL_VS, FILL_FS, U, { side: THREE.DoubleSide }), terrMat = mat(TERR_VS, TERR_FS, TU, { blending: THREE.AdditiveBlending });
  const points = new THREE.Points(new THREE.BufferGeometry(), ptsMat), lines = new THREE.LineSegments(new THREE.BufferGeometry(), lineMat), fill = new THREE.Mesh(new THREE.BufferGeometry(), fillMat);
  const terrGeo = new THREE.PlaneGeometry(90, 90, innerWidth < 760 ? 160 : 280, innerWidth < 760 ? 160 : 280); terrGeo.rotateX(-Math.PI / 2);
  const terrain = new THREE.Mesh(terrGeo, terrMat);
  for (const o of [terrain, fill, lines, points]) { o.frustumCulled = false; scene.add(o); }
  const grid = new THREE.GridHelper(28, 28); (grid.material as THREE.Material).transparent = true; (grid.material as THREE.Material).opacity = 0.07; scene.add(grid);
  const controls = new OrbitControls(cam, canvas);
  Object.assign(controls, { enabled: false, enableDamping: true, dampingFactor: 0.08, autoRotate: true, autoRotateSpeed: 0.5, minPolarAngle: 0, maxPolarAngle: Math.PI,
    minDistance: 6, maxDistance: 110, zoomSpeed: 1.2, screenSpacePanning: true, zoomToCursor: true });
  controls.addEventListener('start', () => { controls.autoRotate = false; });

  let builtFor = '';
  const geo = (T: Buf, ground?: boolean) => { const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(T.pos, 3)); g.setAttribute('aFrac', new THREE.Float32BufferAttribute(T.frac, 1));
    g.setAttribute('aHB', new THREE.Float32BufferAttribute(T.hb, 1)); g.setAttribute('aHA', new THREE.Float32BufferAttribute(T.ha, 1));
    g.setAttribute('aColor', new THREE.Float32BufferAttribute(T.col, 3));
    if (ground) { g.setAttribute('aSeed', new THREE.Float32BufferAttribute(T.seed, 1)); g.setAttribute('aGround', new THREE.Float32BufferAttribute(T.grd, 1)); }
    return g; };
  let lastRig = state.rig;
  /** Applies the store to the scene: colours, layers, sliders, and the city when its sector or colours changed. */
  const refresh = () => {
    const T = THEMES[state.theme], P = PALETTES[state.palette];
    renderer.setClearColor(T.bg); U.uGround.value.set(T.ground); U.uBefore.value.set(T.before); U.uScanCol.value.set(T.scan); U.uFill.value.set(T.fill);
    for (const m of [ptsMat, terrMat]) { m.blending = T.light ? THREE.NormalBlending : THREE.AdditiveBlending; m.needsUpdate = true; }
    U.uAlpha.value = T.light ? 0.32 : 0.24; U.uFillA.value = T.light ? 0.07 : 0.09; (grid.material as THREE.LineBasicMaterial).color.set(T.ground);
    TU.uLineCol.value.set(P.line); TU.uHiCol.value.set(P.hi); if (T.light) { TU.uLineCol.value.multiplyScalar(0.7); TU.uHiCol.value.multiplyScalar(0.6); }
    U.uMode.value = state.probe; U.uSweepOn.value = state.layers.sweep ? 1 : 0; TU.uGrid.value = state.grid ? 1 : 0; TU.uContours.value = state.contours;
    U.uSize.value = state.size * dpr;
    if (state.rig !== lastRig) { lastRig = state.rig; controls.enabled = state.rig === 'orbit'; document.documentElement.classList.toggle('scene-orbit', controls.enabled);
      if (controls.enabled) { cam.clearViewOffset(); controls.target.copy(camTgt); controls.autoRotate = true; controls.update(); } }
    const blds = cityCache.get(state.sector), key = `${state.sector}|${T.light}|${blds?.length}`;
    if (blds && key !== builtFor) { builtFor = key; const G = buildCity(blds, T.light);
      for (const [o, g] of [[points, geo(G.P, true)], [lines, geo(G.L)], [fill, geo(G.F)]] as const) { o.geometry.dispose(); o.geometry = g; }
      tellT({ lines: G.L.pos.length / 6, points: G.P.pos.length / 3 }); }
  };

  // Camera: scroll choreography on Home (key frames per stage, the city shifted to the side without text), a slow drift elsewhere
  const KF: [number[], number[]][] = [[[31, 25, 34], [0, 0, 0]], [[11, 7, 24], [0, 1, 0]], [[-22, 16, 24], [0, 0, 0]], [[0, 38, 0.1], [0, 0, 0]], [[-26, 19, -20], [0, 0, 0]], [[20, 10, -22], [0, 1, 0]], [[32, 32, 32], [0, 0, 0]]];
  const SHIFT = [-0.2, 0.16, -0.16, 0.16, -0.16, 0.16, -0.16];
  const camPos = new THREE.Vector3(...KF[0][0]), camTgt = new THREE.Vector3(), ease = (x: number) => x * x * (3 - 2 * x);
  const ndc = new THREE.Vector2(), smooth = new THREE.Vector2(), pre = new THREE.Vector3(1, 0, 0);
  let scrollS = 0, shift = -0.2, t = 0, fps = 60, last = performance.now(), frame = 0, raf = 0;
  const scrollStage = () => { const secs = [...document.querySelectorAll<HTMLElement>('[data-scene-stage]')]; const mid = scrollY + innerHeight * 0.5; let s = 0;
    secs.forEach((el, i) => { const top = el.getBoundingClientRect().top + scrollY, h = el.offsetHeight; if (mid >= top) s = i + Math.min(1, (mid - top) / h) - 0.5; });
    return Math.max(0, Math.min(KF.length - 1, s)); };
  const choreo = (dt: number) => {
    let p: THREE.Vector3, tg: THREE.Vector3, shiftTarget = 0;
    if (isHome()) {
      scrollS += (scrollStage() - scrollS) * Math.min(1, dt * 4);
      const i = Math.min(KF.length - 2, Math.floor(scrollS)), f = ease(scrollS - i);
      p = new THREE.Vector3(...KF[i][0]).lerp(new THREE.Vector3(...KF[i + 1][0]), f); tg = new THREE.Vector3(...KF[i][1]).lerp(new THREE.Vector3(...KF[i + 1][1]), f);
      shiftTarget = innerWidth > 900 ? SHIFT[i] + (SHIFT[i + 1] - SHIFT[i]) * f : 0;
      if (frame % 6 === 0) tellT({ stage: String(Math.round(scrollS) + 1).padStart(2, '0') + '/07' });
    } else { const a = t * 0.03; p = new THREE.Vector3(Math.sin(a) * 7, 13, 30); tg = new THREE.Vector3(0, 0, -5); }
    shift += (shiftTarget - shift) * Math.min(1, dt * 3);
    cam.setViewOffset(innerWidth, innerHeight, shift * innerWidth, 0, innerWidth, innerHeight);
    smooth.lerp(ndc, 0.06); p.x += smooth.x * 2.2 * state.parallax; p.y += smooth.y * 1.4 * state.parallax;
    camPos.lerp(p, Math.min(1, dt * 3)); camTgt.lerp(tg, Math.min(1, dt * 3)); cam.position.copy(camPos); cam.lookAt(camTgt);
  };

  // Pointer: the probe follows the ground point under it; a click on open space sends a pulse
  const ray = new THREE.Raycaster(), plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), hit = new THREE.Vector3();
  let downAt = [0, 0];
  const onMove = (e: PointerEvent) => { ndc.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
    const lim = isHome() ? 16 : 40; ray.setFromCamera(ndc, cam);
    if (ray.ray.intersectPlane(plane, hit) && Math.abs(hit.x) < lim && Math.abs(hit.z) < lim) { U.uCursor.value.copy(hit); U.uCursorOn.value = 1; } else U.uCursorOn.value = 0; };
  const onLeave = () => { U.uCursorOn.value = 0; };
  const onDown = (e: PointerEvent) => { downAt = [e.clientX, e.clientY]; };
  const OPEN = 'a, button, input, select, textarea, label, summary, dialog, svg, img, video, table, pre, p, li, dt, dd, h1, h2, h3, h4, figure, header, aside, footer, [role], canvas:not(.scene-canvas), .p3-glass, .a-panel, .ws-panel, .ws, .oc';
  const onClick = (e: MouseEvent) => { const el = e.target as Element | null;
    if (!el || el.closest(OPEN) || Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 5 || getSelection()?.toString()) return;
    ray.setFromCamera(ndc, cam); if (ray.ray.intersectPlane(plane, hit)) pulseAt(hit.x, hit.z); };
  addEventListener('pointermove', onMove); document.addEventListener('pointerleave', onLeave); addEventListener('pointerdown', onDown); addEventListener('click', onClick);
  const resize = () => { renderer.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); };
  addEventListener('resize', resize); resize();

  const loop = (now: number) => {
    raf = requestAnimationFrame(loop);
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (document.documentElement.hasAttribute('data-model-running')) return;   // Try it's model gets the machine
    fps += ((1 / Math.max(dt, 1e-3)) - fps) * 0.05;
    if (!state.paused) { t += dt; U.uTime.value = t; TU.uDriftOff.value += dt * state.drift * 4; if (state.sweep) U.uScan.value = (U.uScan.value + dt * 0.08 * state.scanSpeed) % 1; }
    pre.lerp(new THREE.Vector3(...SECTORS[state.sector].pre), Math.min(1, dt * 1.5)); TU.uPre.value.copy(pre);
    U.uDim.value += ((isHome() ? 1 : 0) - U.uDim.value) * Math.min(1, dt * 2.2);
    TU.uReveal.value += ((isHome() ? 0 : 1) - TU.uReveal.value) * Math.min(1, dt * 1.1);
    const cityOn = U.uDim.value > 0.01;
    points.visible = cityOn && state.layers.points; lines.visible = cityOn && state.layers.lines; fill.visible = cityOn && state.layers.fill; grid.visible = cityOn && state.grid;
    terrain.visible = TU.uReveal.value > 0.004;
    if (state.rig === 'orbit') controls.update(); else choreo(dt);
    renderer.render(scene, cam);
    if (++frame % 6 === 0) tellT({ fps: Math.round(fps), calls: renderer.info.render.calls, scan: U.uScan.value });
  };
  raf = requestAnimationFrame(loop);

  const dispose = () => {
    cancelAnimationFrame(raf);
    removeEventListener('pointermove', onMove); document.removeEventListener('pointerleave', onLeave); removeEventListener('pointerdown', onDown); removeEventListener('click', onClick); removeEventListener('resize', resize);
    controls.dispose(); for (const o of [terrain, fill, lines, points]) o.geometry.dispose(); for (const m of [ptsMat, lineMat, fillMat, terrMat]) m.dispose(); renderer.dispose();
    bindEngine(null); refreshScene = () => {};
  };
  refreshScene = refresh;
  bindEngine({ refresh, pulse: pulseAt, sector: () => void loadSector(), scan: (v) => { U.uScan.value = v; U.uSweepOn.value = 1; } });
  refresh(); void loadSector();
  return dispose;
}
