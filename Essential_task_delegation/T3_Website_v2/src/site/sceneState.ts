// The 3D scene's settings and live numbers, without three.js: the page colours, the CAD INSPECT dock and Home read
// and change them here, so the first paint doesn't wait for the 3D library. src/site/scene.ts (loaded afterwards)
// draws the scene and binds itself here.
import type { ClassId } from '../types/disaster.ts';

export const THEMES = {
  obsidian: { name: 'Obsidian', bg: '#111214', ground: '#8F9196', before: '#ECEBE6', scan: '#FFFFFF', fill: '#ECEBE6', light: false },
  gavy: { name: 'Gavy', bg: '#1C2644', ground: '#8A96A8', before: '#E2DCD0', scan: '#F3DDAE', fill: '#C8A870', light: false },
  blueprint: { name: 'Blueprint', bg: '#0D2342', ground: '#9BC0E6', before: '#EEF6FF', scan: '#BFEFFF', fill: '#66D9FF', light: false },
  paper: { name: 'Paper', bg: '#ECECE9', ground: '#6B6B68', before: '#161616', scan: '#161616', fill: '#161616', light: true },
} as const;
export type ThemeId = keyof typeof THEMES;
/** Contour palettes: the line colour, the glow under the pointer, and the interface accent. */
export const PALETTES = {
  slate: { name: 'Quiet slate', line: '#8FA0C8', hi: '#E8C27A', ui: '#8A94C8' },
  amber: { name: 'Tactical amber', line: '#C98A2E', hi: '#F7E27A', ui: '#E59A3A' },
  teal: { name: 'Survey teal', line: '#1FA88F', hi: '#C9FFF2', ui: '#19C3A0' },
} as const;
export type PaletteId = keyof typeof PALETTES;
/** Three real gallery maps, each by the method the hybrid map uses for its photos, and a terrain shape for each. */
export const SECTORS = {
  wildfire: { name: 'Santa Rosa wildfire', pair: 'santa_rosa_wildfire_00000058', method: 'before-after-unet', pre: [1, 0, 0] },
  quake: { name: 'Turkey earthquake', pair: 'turkey_earthquake0_post_380', method: 'find-then-grade', pre: [0, 1, 0] },
  tsunami: { name: 'Palu tsunami', pair: 'palu_tsunami_00000122', method: 'before-after-unet', pre: [0, 0, 1] },
} as const;
export type SectorId = keyof typeof SECTORS;
export const PROBES = ['Lift', 'Trace', 'Lamp'] as const;
export const PROBE_NAMES = ['Rebuild before', 'Trace', 'Light up'] as const;

export interface SceneState {
  theme: ThemeId; palette: PaletteId; sector: SectorId; probe: 0 | 1 | 2;
  layers: { lines: boolean; points: boolean; fill: boolean; sweep: boolean };
  sweep: boolean; grid: boolean; rig: 'scroll' | 'orbit'; paused: boolean;
  size: number; parallax: number; scanSpeed: number; contours: number; drift: number; opacity: number;
}
export interface Telemetry { fps: number; calls: number; lines: number; points: number; scan: number; buildings: number; counts: Record<ClassId, number>; stage: string }

const savedTheme = localStorage.getItem('aftermap-theme');
let state: SceneState = {
  theme: savedTheme && savedTheme in THEMES ? (savedTheme as ThemeId) : 'obsidian', palette: 'slate', sector: 'wildfire', probe: 0,
  layers: { lines: true, points: true, fill: true, sweep: true }, sweep: true, grid: true, rig: 'scroll',
  paused: window.matchMedia('(prefers-reduced-motion: reduce)').matches,
  size: 2.4, parallax: 1, scanSpeed: 1, contours: 18, drift: 0.12, opacity: 84,
};
let telemetry: Telemetry = { fps: 0, calls: 0, lines: 0, points: 0, scan: 0, buildings: 0, counts: { 1: 0, 2: 0, 3: 0 }, stage: '01/07' };
let home = true;
const listeners = new Set<() => void>(), tListeners = new Set<() => void>();
export const sceneStore = {
  subscribe: (f: () => void) => { listeners.add(f); return () => { listeners.delete(f); }; },
  get: () => state,
  subscribeTelemetry: (f: () => void) => { tListeners.add(f); return () => { tListeners.delete(f); }; },
  getTelemetry: () => telemetry,
};
export const tellT = (t: Partial<Telemetry>) => { telemetry = { ...telemetry, ...t }; tListeners.forEach((f) => f()); };
export const isHome = () => home;

/** What the running scene does when the settings change; set by scene.ts once it is drawing. */
interface Engine { refresh: () => void; pulse: (x: number, z: number) => void; scan: (v: number) => void; sector: () => void }
let engine: Engine | null = null;
export function bindEngine(e: Engine | null) { engine = e; }

/** The page colours live in CSS (site.css, html[data-theme]); this sets the theme, the accent and the panel opacity. */
function applyPageLook() {
  const root = document.documentElement;
  root.dataset.theme = state.theme;
  root.style.setProperty('--pal', PALETTES[state.palette].ui);
  root.style.setProperty('--glass-a', String(state.opacity / 100));
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', THEMES[state.theme].bg);
}
applyPageLook();

/** A scan pulse on the city and a wave through the contours, at a ground point (the centre by default). */
export function pulse(x = 0, z = 0) { engine?.pulse(x, z); }

/** Changes the controls; the scene and the page follow. */
export function setScene(patch: Partial<SceneState>) {
  const prev = state;
  state = { ...state, ...patch, layers: { ...state.layers, ...patch.layers } };
  if (patch.theme) localStorage.setItem('aftermap-theme', patch.theme);
  if (patch.theme || patch.palette || patch.opacity !== undefined) applyPageLook();
  listeners.forEach((f) => f());   // first, so the scene's own copy is current before it redraws
  engine?.refresh();
  if (patch.sector && patch.sector !== prev.sector) { engine?.sector(); pulse(); }
}

/** The before/after scan position, 0 to 1 (the CAD slider); dragging it stops the automatic sweep. */
export function setScan(v: number) {
  engine?.scan(v); tellT({ scan: v });
  if (state.sweep || !state.layers.sweep) setScene({ sweep: false, layers: { ...state.layers, sweep: true } });
}

/** Home shows the city; any other page shows the contours. Crossing between them sends a pulse. */
export function setHome(isHomePage: boolean) { if (isHomePage !== home) pulse(); home = isHomePage; }
