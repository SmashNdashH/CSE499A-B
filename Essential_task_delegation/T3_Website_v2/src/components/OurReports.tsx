// The twelve reports our own chain wrote on 20 Nov (T2 step 5, run 4) for two unseen test pairs, word
// for word: C4's damage map, building table, counts and hot spots, the guideline search and our 7B,
// with the internet off and every number checked while it wrote. The files in public/reports/c4/
// are byte copies of the run's output; the site never edits them.
// Beside them: the labelled map the run saved (map.webp, its 4_anotated.png in WebP) and C4's mask of
// 19 Nov that the reports were written from (c4_map.png, a byte copy from E7 step 3's c4_maps.zip).
import { useEffect, useState, type KeyboardEvent } from 'react';
import { OUR_ERRORS, REPORTS } from '../core/reportNotes.ts';
import { sourceUrl } from '../core/facts.ts';
import { flag } from '../core/flag.tsx';
import { paintPng } from '../core/gallery.ts';
import { DAMAGE_COLOURS, hexToRgb } from '../core/palette.ts';
import { classLabel, reportTabLabel, tx, useLang } from '../core/i18n.ts';
import { Num, Provenance } from './ResultsTables.tsx';

const MASK_RGBA = [[0, 0, 0, 0], ...([1, 2, 3] as const).map((k) => [...hexToRgb(DAMAGE_COLOURS.dark[k]), 85])] as [number, number, number, number][];

const RUN = 'Essential_task_delegation/Offline_RAG_KR2/results/t2_step5_c4_fix3/';
const PAIRS = [
  { id: 'turkey_earthquake4_post_327', name: 'Turkey earthquake', nameBn: 'তুরস্ক ভূমিকম্প', note: 'sharper photos, mapped by find-then-grade', noteBn: 'অধিক স্পষ্ট ছবি, খুঁজে-গ্রেড পদ্ধতিতে মানচিত্র তৈরি' },
  { id: 'santa_rosa_wildfire_00000155_post_disaster', name: 'Santa Rosa wildfire', nameBn: 'সান্তা রোসা দাবানল', note: 'an xBD pair, mapped by the before-and-after U-Net', noteBn: 'একটি xBD জোড়া, আগে-ও-পরের U-Net দিয়ে মানচিত্র তৈরি' },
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
  const lang = useLang();
  const [pair, setPair] = useState(0);
  const [tab, setTab] = useState(0);
  const [text, setText] = useState<{ key: string; body: string | null } | null>(null);
  const p = PAIRS[pair];
  const [file, name] = REPORTS[tab];
  const pName = tx(lang, p.name, p.nameBn);
  const rName = reportTabLabel(lang, file, name);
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
  const flagged = body ? flag(body, OUR_ERRORS[p.id] ?? []) : null;

  const [showMap, setShowMap] = useState(true);
  const [mask, setMask] = useState<{ id: string; url: string | null } | null>(null);
  useEffect(() => {
    if (!showMap) return;
    let current = true;
    paintPng(`/reports/c4/${p.id}/c4_map.png`, (v) => MASK_RGBA[v] ?? MASK_RGBA[0])
      .then((url) => { if (current) setMask({ id: p.id, url }); }).catch(() => { if (current) setMask({ id: p.id, url: null }); });
    return () => { current = false; };
  }, [p.id, showMap]);
  const maskUrl = mask?.id === p.id ? mask.url : null;

  return (
    <div className="our-reports">
      <ul className="ws-caveats">
        <li>{tx(lang,
          'Written on 20 Nov by our fine-tuned Qwen2.5-VL-7B with the internet off, from what our system found on two of the 2,007 unseen test pairs: the damage map, the building table, the counts, the hot spots and safe areas, and the guideline passages the offline search returned.',
          '২০ নভেম্বর ইন্টারনেট বন্ধ অবস্থায় আমাদের ফাইন-টিউন করা Qwen2.5-VL-7B দিয়ে ২,০০৭টি অদেখা পরীক্ষামূলক জোড়ার দুটির ওপর লেখা: ক্ষতির মানচিত্র, ভবন সারণি, সংখ্যা, ঝুঁকিপূর্ণ ও নিরাপদ এলাকা এবং অফলাইন অনুসন্ধানের নির্দেশিকা অনুচ্ছেদ থেকে।',
        )}</li>
        <li>{lang === 'bn'
          ? <>মডেল লেখার সময়ই প্রতিটি সংখ্যা তথ্যের সাথে যাচাই করা হয়েছে এবং ভুল সংখ্যা থাকলে অংশটি আবার লেখানো হয়েছে: ১২টি প্রতিবেদনে ভুল, উৎসবিহীন বা অপব্যবহৃত সংখ্যা <Num id="report_number_check" />। </>
          : <>Every number was checked against those facts while the model wrote, and a section with a wrong number was asked again: <Num id="report_number_check" /> wrong, unsourced or misused numbers in all twelve. </>}
          <Provenance id="report_number_check" />
        </li>
        <li>{tx(lang,
          "That check covers numbers only. Wording that doesn't match the photo, the damage map or the facts is marked in the text and explained under it (checked 7 Dec); the text itself is never edited. These are a model's estimates, to be checked by people on the ground. Distances shown here are in pixels, because DisasterM3's masks carry no ground scale.",
          'এই যাচাই কেবল সংখ্যার জন্য। ছবি বা তথ্যের সাথে না মেলা ভাষা লেখার ভেতর দাগ দিয়ে নিচে ব্যাখ্যা করা হয়েছে (৭ ডিসে যাচাইকৃত); মূল লেখাটি কখনো সম্পাদনা করা হয়নি। এগুলো মডেলের অনুমান, মাঠে থাকা মানুষদের যাচাই করতে হবে।',
        )}</li>
      </ul>
      <div className="aud-tabs" role="tablist" aria-label={tx(lang, 'Test pair', 'পরীক্ষামূলক জোড়া')} onKeyDown={arrowKeys(PAIRS.length, pair, setPair, (i) => `our-pair-${i}`)}>
        {PAIRS.map((x, i) => (
          <button key={x.id} id={`our-pair-${i}`} type="button" role="tab" aria-selected={i === pair} aria-controls="our-report"
            tabIndex={i === pair ? 0 : -1} className={i === pair ? 'is-on' : undefined} onClick={() => setPair(i)}>{tx(lang, x.name, x.nameBn)}</button>
        ))}
      </div>
      <p className="ws-note">{pName}: {tx(lang, p.note, p.noteBn)}.</p>
      <div className="our-split">
      <figure className="our-map">
        <div className="our-map-stage">
          <img src={`/reports/c4/${p.id}/map.webp`} width={1024} height={1024} loading="lazy" decoding="async"
            alt={`The ${pName} after-photo as the run labelled it: hot spots H1 to H3 in red circles, safe areas S1 to S3 in green triangles.`} />
          {showMap && maskUrl && <img src={maskUrl} width={1024} height={1024} alt="" className="our-map-mask" />}
        </div>
        <div className="oc-switches">
          <label><input type="checkbox" role="switch" checked={showMap} data-our-map onChange={() => setShowMap(!showMap)} /><span>{tx(lang, 'Damage map', 'ক্ষতির মানচিত্র')}</span></label>
        </div>
        <figcaption className="ws-note">
          {tx(lang,
            'The labelled map the run saved beside these reports: the after-photo with the hot spots (H1 to H3) and safe areas (S1 to S3) the reports name.',
            'এই প্রতিবেদনগুলোর সাথে সংরক্ষিত লেবেলযুক্ত মানচিত্র: পরের ছবির ওপর ঝুঁকিপূর্ণ অঞ্চল (H1 থেকে H3) ও নিরাপদ এলাকা (S1 থেকে S3)।',
          )}
          {showMap && <> {tx(lang, 'On top, the damage map the reports were written from (the hybrid map, 19 Nov):', 'এর ওপরে যে হাইব্রিড ক্ষতির মানচিত্র থেকে প্রতিবেদন লেখা হয়েছে (১৯ নভে):')} <span className="swatch swatch-1" />{classLabel(lang, 1)}, <span className="swatch swatch-2" />{classLabel(lang, 2)}, <span className="swatch swatch-3" />{classLabel(lang, 3)}.</>}
        </figcaption>
      </figure>
      <div className="our-split-text">
      <div className="our-report-tabs" role="tablist" aria-label={tx(lang, 'Report', 'প্রতিবেদন')} onKeyDown={arrowKeys(REPORTS.length, tab, setTab, (i) => `our-tab-${i}`)}>
        {REPORTS.map(([f, n], i) => (
          <button key={f} id={`our-tab-${i}`} type="button" role="tab" aria-selected={i === tab} aria-controls="our-report"
            tabIndex={i === tab ? 0 : -1} className={i === tab ? 'is-on' : undefined} onClick={() => setTab(i)}>{reportTabLabel(lang, f, n)}</button>
        ))}
      </div>
      {lang === 'bn' && <p className="ws-note">মডেলের মূল প্রতিবেদনটি ইংরেজিতে লেখা; নিচে অপরিবর্তিতভাবে দেখানো হয়েছে।</p>}
      <div id="our-report" role="tabpanel" className="our-report" aria-label={`${rName} report for ${pName}`}>
        {body === undefined && <p className="ws-note">{tx(lang, 'Loading the report.', 'প্রতিবেদন লোড হচ্ছে।')}</p>}
        {body === null && <p className="ws-missing">{tx(lang, 'This report is missing from this build.', 'এই বিল্ডে এই প্রতিবেদনটি অনুপস্থিত।')}</p>}
        {flagged && <pre>{flagged.nodes}</pre>}
      </div>
      {flagged && (flagged.notes.length > 0
        ? <ol className="ws-flags">{flagged.notes.map((n) => <li key={n}>{n}</li>)}</ol>
        : <p className="ws-note">{tx(lang, 'No phrase is marked in this report. Other errors may be unmarked.', 'এই প্রতিবেদনে কোনো বাক্যাংশ চিহ্নিত করা হয়নি। অন্যান্য ভুল অচিহ্নিত থাকতে পারে।')}</p>)}
      </div>
      </div>
      <p className="ws-note">{tx(lang, "Word for word from the run's output:", 'রানের মূল আউটপুট থেকে হুবহু:')} <a href={sourceUrl(`${RUN}t2_step5_c4_fix3_internet_off/run_${p.id}/reports/offline/${file}`)}>{file}</a>. {tx(lang, 'How the run went:', 'রানের বিবরণ:')} <a href={sourceUrl(`${RUN}README.md`)}>{tx(lang, "run 4's README", 'রান ৪-এর README')}</a>.</p>
    </div>
  );
}
