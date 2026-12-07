// A short written summary of one damage map, made by code from its building table and hot spots,
// so every mode of the site (the browser alone too) gives some text. No model writes it: each
// number is a count or a distance read straight from the table, and the wording is fixed here.
import type { Building, HotSpots } from '../types/disaster.ts';
import { countsByClass } from './queries.ts';

/** Destroyed buildings whose centre lies within this many pixels of a hot spot's marked point. */
export const NEAR_PX = 100;

export interface Summary {
  /** The first sentence: what the map found. */
  found: string;
  /** One line per hot spot, in rank order. */
  lookFirst: string[];
  /** One line per safe area, in rank order. */
  safe: string[];
  /** What the numbers can't tell. */
  limits: string[];
}

const pct = (n: number, d: number) => (d ? Math.round((100 * n) / d) : 0);

export function writtenSummary(buildings: Building[], hotspots: HotSpots | null, outlines: boolean): Summary {
  const c = countsByClass(buildings);
  const total = c[1] + c[2] + c[3];
  const unit = outlines ? 'buildings' : 'building patches';
  const found = total === 0
    ? `The map finds no ${unit} on this photo.`
    : `The map finds ${total} ${unit}: ${c[1]} intact, ${c[2]} damaged and ${c[3]} destroyed (${pct(c[3], total)}% destroyed).`;
  const destroyed = buildings.filter((b) => b.class_id === 3);
  const lookFirst = (hotspots?.hot_spots ?? []).map((s) => {
    const near = destroyed.filter((b) => Math.hypot(b.centroid_x - s.point_xy[0], b.centroid_y - s.point_xy[1]) <= NEAR_PX).length;
    return `${s.rank}. The ${s.where} of the photo, around (${s.point_xy[0]}, ${s.point_xy[1]}) px: ${near} destroyed ${near === 1 ? unit.replace(/s$/, '') : unit} within ${NEAR_PX} px.`;
  });
  const safe = (hotspots?.safe_areas ?? []).map((s) =>
    `S${s.rank}. The ${s.where}, around (${s.xy[0]}, ${s.xy[1]}) px, ${s.distance_px} px from the nearest damage the map shows.`);
  const limits = [
    'A model\'s estimate, to be checked by people on the ground.',
    'Hot spots mark where the mapped damage is densest, not where people are; on photos with no real damage they are often false alarms.',
    'Distances are in pixels, because the photo carries no ground scale.',
  ];
  if (!outlines) limits.push('This map labels pixels, so touching buildings can merge into one patch and the counts can be low.');
  return { found, lookFirst, safe, limits };
}

/** H5's frozen count range in words, as count_ranges.sentence() words it (Tamanna_task_2/Plan_3). */
export function rangeSentence(centre: number, low: number, high: number, note: string, unit: string, cls: string): string {
  if (low === 0 && high === 0) return `No ${cls} ${unit}s found.`;
  const text = `About ${centre} ${cls} ${unit}${centre === 1 ? '' : 's'} (likely ${low} to ${high})`;
  return note ? `${text}. ${note[0].toUpperCase()}${note.slice(1)}.` : `${text}.`;
}
