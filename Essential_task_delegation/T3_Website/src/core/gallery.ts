// Reads the gallery (DATA_CONTRACT.md) and paints one-channel PNGs in the browser,
// so the damage colours come from one place (core/palette.ts).
import type { Accuracy, Building, GalleryIndex, HotSpots } from '../types/disaster.ts';

async function getJson<T>(url: string): Promise<T> {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return r.json() as Promise<T>;
}

export const pairUrl = (pairId: string, file: string) => `/data/${pairId}/${file}`;
export const methodUrl = (pairId: string, methodId: string, file: string) => `/data/${pairId}/methods/${methodId}/${file}`;

/** The index the validator writes. A gallery with no pairs yet is a normal state, not an error. */
export async function loadIndex(): Promise<GalleryIndex> {
  try { return await getJson<GalleryIndex>('/data/index.json'); } catch { return { fixture: false, pairs: [] }; }
}

export interface MethodData {
  buildings: Building[];
  hotspots: HotSpots;
  accuracy: Accuracy;
}

export async function loadMethod(pairId: string, methodId: string): Promise<MethodData> {
  const [buildings, hotspots, accuracy] = await Promise.all([
    getJson<Building[]>(methodUrl(pairId, methodId, 'buildings.json')),
    getJson<HotSpots>(methodUrl(pairId, methodId, 'hotspots.json')),
    getJson<Accuracy>(methodUrl(pairId, methodId, 'accuracy.json')),
  ]);
  return { buildings, hotspots, accuracy };
}

/**
 * Paints a one-channel PNG into a data URL. `paint` maps each pixel's value (0-255) to RGBA.
 * Used for the ground-truth mask (class ids) and the heatmaps (value x 255).
 */
export async function paintPng(url: string, paint: (value: number) => [number, number, number, number]): Promise<string> {
  return paintPngPair(url, url, (v) => paint(v));
}

async function readPng(url: string): Promise<{ ctx: CanvasRenderingContext2D; data: ImageData }> {
  const img = new Image();
  img.src = url;
  await img.decode();
  const canvas = document.createElement('canvas');
  canvas.width = img.naturalWidth;
  canvas.height = img.naturalHeight;
  const ctx = canvas.getContext('2d')!;
  ctx.drawImage(img, 0, 0);
  return { ctx, data: ctx.getImageData(0, 0, canvas.width, canvas.height) };
}

/**
 * Paints two one-channel PNGs of the same size, pixel by pixel, into an object URL: `paint(a, b)` maps
 * a pixel's value in each to RGBA. Used to compare the model's mask with the ground truth.
 * The colours sit in a typed table, one per (a, b) pair, and the PNG is encoded off the main thread
 * (toBlob, not toDataURL), so a 1024 px layer doesn't block a phone for a second.
 */
export async function paintPngPair(urlA: string, urlB: string, paint: (a: number, b: number) => [number, number, number, number]): Promise<string> {
  const [a, b] = urlA === urlB ? await readPng(urlA).then((x) => [x, x]) : await Promise.all([readPng(urlA), readPng(urlB)]);
  const out = a.data.data, other = b.data.data;
  if (out.length !== other.length) throw new Error(`${urlA} and ${urlB} differ in size`);
  const lut = new Uint32Array(65536), done = new Uint8Array(65536);
  const px = new Uint32Array(out.buffer, out.byteOffset, out.length / 4); // RGBA bytes, little-endian
  for (let i = 0, p = 0; i < out.length; i += 4, p++) {
    const key = out[i] * 256 + other[i];
    if (!done[key]) { const c = paint(out[i], other[i]); lut[key] = c[0] | (c[1] << 8) | (c[2] << 16) | (c[3] << 24); done[key] = 1; }
    px[p] = lut[key];
  }
  a.ctx.putImageData(a.data, 0, 0);
  const blob = await new Promise<Blob | null>((ok) => a.ctx.canvas.toBlob(ok));
  if (!blob) throw new Error(`${urlA} could not be painted`);
  return URL.createObjectURL(blob); // ponytail: never revoked; a few small layers per visit, freed when the tab closes
}
