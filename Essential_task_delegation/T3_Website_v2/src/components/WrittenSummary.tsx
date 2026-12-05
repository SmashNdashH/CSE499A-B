// The written summary under the building map (Explore and Try it): plain sentences made by code
// from the map's table, with the summary's own caveats. It says that no AI model wrote it.
import { useMemo } from 'react';
import type { Building, HotSpots } from '../types/disaster.ts';
import { writtenSummary } from '../core/summary.ts';

interface Props { buildings: Building[]; hotspots: HotSpots | null; methodId: string }

export function WrittenSummary({ buildings, hotspots, methodId }: Props) {
  // Find-then-grade draws one outline per building; the U-Nets label pixels, so touching buildings can merge.
  const s = useMemo(() => writtenSummary(buildings, hotspots, methodId === 'find-then-grade'), [buildings, hotspots, methodId]);
  return (
    <section className="ws-summary" aria-labelledby="ws-summary-h">
      <h3 id="ws-summary-h">Written summary</h3>
      <p className="ws-note">Written by code from this map's building table, not by an AI model.</p>
      <p>{s.found}</p>
      {s.lookFirst.length > 0 && (<><h4>Look here first</h4><ul>{s.lookFirst.map((t) => <li key={t}>{t}</li>)}</ul></>)}
      {s.safe.length > 0 && (<><h4>Open ground farthest from damage</h4><ul>{s.safe.map((t) => <li key={t}>{t}</li>)}</ul></>)}
      <ul className="ws-summary-limits">{s.limits.map((t) => <li key={t}>{t}</li>)}</ul>
    </section>
  );
}
