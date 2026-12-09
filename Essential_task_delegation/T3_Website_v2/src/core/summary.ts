// A short written summary of one damage map, made by code from its building table and hot spots,
// so every mode of the site (the browser alone too) gives some text. No model writes it: each
// number is a count or a distance read straight from the table, and the wording is fixed here.
import type { Building, HotSpots } from '../types/disaster.ts';
import type { Lang } from './i18n.ts';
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

const BN_DIR: Record<string, string> = {
  'north-west': 'উত্তর-পশ্চিম',
  'north-east': 'উত্তর-পূর্ব',
  'south-west': 'দক্ষিণ-পশ্চিম',
  'south-east': 'দক্ষিণ-পূর্ব',
  north: 'উত্তর',
  south: 'দক্ষিণ',
  east: 'পূর্ব',
  west: 'পশ্চিম',
  centre: 'মাঝখান',
  center: 'মাঝখান',
};

const bnWhere = (w: string) => BN_DIR[w.toLowerCase()] ?? w;

export function writtenSummary(buildings: Building[], hotspots: HotSpots | null, outlines: boolean, lang: Lang = 'en'): Summary {
  const c = countsByClass(buildings);
  const total = c[1] + c[2] + c[3];
  const destroyed = buildings.filter((b) => b.class_id === 3);

  if (lang === 'bn') {
    const unit = outlines ? 'ভবন' : 'ভবন অংশ';
    const found = total === 0
      ? `মানচিত্রে এই ছবিতে কোনো ${unit} পাওয়া যায়নি।`
      : `মানচিত্রে মোট ${total}টি ${unit} পাওয়া গেছে: ${c[1]}টি অক্ষত, ${c[2]}টি ক্ষতিগ্রস্ত এবং ${c[3]}টি ধ্বংসপ্রাপ্ত (${pct(c[3], total)}% ধ্বংসপ্রাপ্ত)।`;
    const lookFirst = (hotspots?.hot_spots ?? []).map((s) => {
      const near = destroyed.filter((b) => Math.hypot(b.centroid_x - s.point_xy[0], b.centroid_y - s.point_xy[1]) <= NEAR_PX).length;
      return `${s.rank}. ছবির ${bnWhere(s.where)} অংশে, (${s.point_xy[0]}, ${s.point_xy[1]}) px এর আশেপাশে: ${NEAR_PX} px এর মধ্যে ${near}টি ধ্বংসপ্রাপ্ত ${unit}।`;
    });
    const safe = (hotspots?.safe_areas ?? []).map((s) =>
      `S${s.rank}. ${bnWhere(s.where)} অংশে, (${s.xy[0]}, ${s.xy[1]}) px এর আশেপাশে, মানচিত্রে দেখানো নিকটতম ক্ষতি থেকে ${s.distance_px} px দূরে।`);
    const limits = [
      'এটি মডেলের অনুমান, মাঠে থাকা মানুষদের দ্বারা যাচাই করতে হবে। (যন্ত্র-অনূদিত, ব্যবহারের আগে যাচাই করুন।)',
      'হট স্পট দেখায় কোথায় অনুমিত ক্ষতি সবচেয়ে ঘন, মানুষ কোথায় আটকা আছে তা নয়; প্রকৃত ক্ষতিহীন ছবিতে এগুলো প্রায়ই ভুল সতর্কতা হয়।',
      'দূরত্বগুলো পিক্সেলে দেওয়া, কারণ এই ছবিতে বাস্তব ভূমির স্কেল নেই।',
    ];
    if (!outlines) limits.push('এই মানচিত্র পিক্সেল ধরে চিহ্নিত করে, তাই গায়ে গায়ে লাগা ভবনগুলো একটি অংশে মিশে যেতে পারে এবং সংখ্যা কম দেখাতে পারে।');
    return { found, lookFirst, safe, limits };
  }

  const unit = outlines ? 'buildings' : 'building patches';
  const found = total === 0
    ? `The map finds no ${unit} on this photo.`
    : `The map finds ${total} ${unit}: ${c[1]} intact, ${c[2]} damaged and ${c[3]} destroyed (${pct(c[3], total)}% destroyed).`;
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
export function rangeSentence(centre: number, low: number, high: number, note: string, unit: string, cls: string, lang: Lang = 'en'): string {
  if (lang === 'bn') {
    const clsBn = cls === 'destroyed' ? 'ধ্বংসপ্রাপ্ত' : cls === 'damaged' ? 'ক্ষতিগ্রস্ত' : cls;
    const unitBn = unit === 'building' ? 'ভবন' : 'অংশ';
    if (low === 0 && high === 0) return `কোনো ${clsBn} ${unitBn} পাওয়া যায়নি।`;
    const base = `প্রায় ${centre}টি ${clsBn} ${unitBn} (সম্ভাব্য সীমা ${low} থেকে ${high})`;
    return note ? `${base}। (নোট: ${note})` : `${base}।`;
  }
  if (low === 0 && high === 0) return `No ${cls} ${unit}s found.`;
  const text = `About ${centre} ${cls} ${unit}${centre === 1 ? '' : 's'} (likely ${low} to ${high})`;
  return note ? `${text}. ${note[0].toUpperCase()}${note.slice(1)}.` : `${text}.`;
}
