// The written summary under the building map (Explore and Try it): plain sentences made by code
// from the map's table, with the summary's own caveats. It says that no AI model wrote it.
// On the gallery pairs H5 calibrated, it adds H5's frozen count ranges (Task C idea 1).
import { useMemo } from 'react';
import type { Building, HotSpots } from '../types/disaster.ts';
import { UI, useLang } from '../core/i18n.ts';
import { rangeSentence, writtenSummary } from '../core/summary.ts';
import { countsByClass } from '../core/queries.ts';
import RANGES from '../data/count_ranges.json';
import { Num, Provenance } from './ResultsTables.tsx';

interface Props { buildings: Building[]; hotspots: HotSpots | null; methodId: string; pairId?: string | null }
type Range = [number, number, number, string];

export function WrittenSummary({ buildings, hotspots, methodId, pairId }: Props) {
  const lang = useLang();
  const t = UI[lang];
  // Find-then-grade draws one outline per building; the U-Nets label pixels, so touching buildings can merge.
  const s = useMemo(() => writtenSummary(buildings, hotspots, methodId === 'find-then-grade', lang), [buildings, hotspots, methodId, lang]);
  // Ranges only where the table's counts are the counts H5 calibrated on: same method, same centre.
  const r = (RANGES.pairs as unknown as Record<string, Record<'destroyed' | 'damaged', Range>>)[pairId ?? ''];
  const c = countsByClass(buildings);
  const ranges = r && methodId === RANGES.method && r.destroyed[0] === c[3] && r.damaged[0] === c[2] ? r : null;
  return (
    <section className="ws-summary" aria-labelledby="ws-summary-h">
      <h3 id="ws-summary-h">{t.summaryHeading}</h3>
      <p className="ws-note">{t.summaryCodeNote}</p>
      <p>{s.found}</p>
      {ranges && (<>
        <h4>{t.summaryLikely}</h4>
        <ul>{(['destroyed', 'damaged'] as const).map((k) => <li key={k}>{rangeSentence(...ranges[k], RANGES.unit, k, lang)}</li>)}</ul>
        <p className="ws-note">
          On 2,007 unseen test photos the true count fell inside the range for <Num id="count_range_cover_destroyed" /> of photos for destroyed
          buildings (<Num id="count_range_cover_destroyed_some" /> of the 684 that have some) and <Num id="count_range_cover_damaged" /> for damaged
          ones (<Num id="count_range_cover_damaged_some" /> of the 950 that have some). This photo was one of the 605 the ranges were set on, so it is no test of them. <Provenance id="count_range_cover_destroyed" />
        </p>
      </>)}
      {s.lookFirst.length > 0 && (<><h4>{t.summaryLookFirst}</h4><ul>{s.lookFirst.map((line) => <li key={line}>{line}</li>)}</ul></>)}
      {s.safe.length > 0 && (<><h4>{t.summarySafe}</h4><ul>{s.safe.map((line) => <li key={line}>{line}</li>)}</ul></>)}
      <ul className="ws-summary-limits">{s.limits.map((line) => <li key={line}>{line}</li>)}</ul>
    </section>
  );
}
