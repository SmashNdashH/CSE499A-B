// The twelve reports our own chain wrote on 20 Nov (T2 step 5, run 4) for two unseen test pairs, word
// for word: C4's damage map, building table, counts and hot spots, the guideline search and our 7B,
// with the internet off and every number checked while it wrote. The files in public/reports/c4/
// are byte copies of the run's output; the site never edits them.
import { useEffect, useState, type KeyboardEvent } from 'react';
import { REPORTS } from '../core/reportNotes.ts';
import { sourceUrl } from '../core/facts.ts';
import { Num, Provenance } from './ResultsTables.tsx';

const RUN = 'Essential_task_delegation/Offline_RAG_KR2/results/t2_step5_c4_fix3/';
const PAIRS = [
  { id: 'turkey_earthquake4_post_327', name: 'Turkey earthquake', note: 'sharper photos, mapped by find-then-grade' },
  { id: 'santa_rosa_wildfire_00000155_post_disaster', name: 'Santa Rosa wildfire', note: 'an xBD pair, mapped by the before-and-after U-Net' },
] as const;

/** Arrow keys move between tabs in a tablist, as the ARIA pattern expects. */
function arrowKeys(count: number, active: number, set: (i: number) => void, idOf: (i: number) => string) {
  return (e: KeyboardEvent) => {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    e.preventDefault();
    const next = (active + (e.key === 'ArrowRight' ? 1 : count - 1)) % count;
    set(next);
    document.getElementById(idOf(next))?.focus();
  };
}

export function OurReports() {
  const [pair, setPair] = useState(0);
  const [tab, setTab] = useState(0);
  const [text, setText] = useState<{ key: string; body: string | null } | null>(null);
  const p = PAIRS[pair];
  const [file, name] = REPORTS[tab];
  const key = `${p.id}/${file}`;

  useEffect(() => {
    let current = true;
    fetch(`/reports/c4/${key}`)
      .then((r) => (r.ok ? r.text() : Promise.reject(new Error(String(r.status)))))
      .then((body) => { if (current) setText({ key, body }); })
      .catch(() => { if (current) setText({ key, body: null }); });
    return () => { current = false; };
  }, [key]);
  const body = text?.key === key ? text.body : undefined;

  return (
    <div className="our-reports">
      <ul className="ws-caveats">
        <li>Written on 20 Nov by our fine-tuned Qwen2.5-VL-7B with the internet off, from what our system found on two of the 2,007 unseen test pairs: the damage map, the building table, the counts, the hot spots and safe areas, and the guideline passages the offline search returned.</li>
        <li>Every number was checked against those facts while the model wrote, and a section with a wrong number was asked again: <Num id="report_number_check" /> wrong, unsourced or misused numbers in all twelve. <Provenance id="report_number_check" /></li>
        <li>That check covers numbers only. The wording hasn't been judged, and these are a model's estimates, to be checked by people on the ground. Distances are in pixels, because the dataset gives no ground scale.</li>
      </ul>
      <div className="aud-tabs" role="tablist" aria-label="Test pair" onKeyDown={arrowKeys(PAIRS.length, pair, setPair, (i) => `our-pair-${i}`)}>
        {PAIRS.map((x, i) => (
          <button key={x.id} id={`our-pair-${i}`} type="button" role="tab" aria-selected={i === pair} aria-controls="our-report"
            tabIndex={i === pair ? 0 : -1} className={i === pair ? 'is-on' : undefined} onClick={() => setPair(i)}>{x.name}</button>
        ))}
      </div>
      <p className="ws-note">{p.name}: {p.note}.</p>
      <div className="our-report-tabs" role="tablist" aria-label="Report" onKeyDown={arrowKeys(REPORTS.length, tab, setTab, (i) => `our-tab-${i}`)}>
        {REPORTS.map(([f, n], i) => (
          <button key={f} id={`our-tab-${i}`} type="button" role="tab" aria-selected={i === tab} aria-controls="our-report"
            tabIndex={i === tab ? 0 : -1} className={i === tab ? 'is-on' : undefined} onClick={() => setTab(i)}>{n}</button>
        ))}
      </div>
      <article id="our-report" role="tabpanel" className="our-report" aria-label={`${name} report for the ${p.name} pair`}>
        {body === undefined && <p className="ws-note">Loading the report.</p>}
        {body === null && <p className="ws-missing">This report is missing from this build.</p>}
        {body && <pre>{body}</pre>}
      </article>
      <p className="ws-note">Word for word from the run's output: <a href={sourceUrl(`${RUN}t2_step5_c4_fix3_internet_off/run_${p.id}/reports/offline/${file}`)}>{file}</a>. How the run went: <a href={sourceUrl(`${RUN}README.md`)}>run 4's README</a>.</p>
    </div>
  );
}
