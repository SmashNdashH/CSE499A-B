// Fixed question templates. There is no free-text box: each answer is a hand-written query on the
// building table's columns (core/queries.ts), and each answer highlights its buildings.
import { useEffect, useState } from 'react';
import type { Building, ClassId, HotSpots } from '../types/disaster.ts';
import { CLASS_IDS, CLASS_NAMES } from '../types/disaster.ts';
import { countsByClass, DISTANCES_PX, largestOfClass, withinOfDestroyed } from '../core/queries.ts';
import { fact, sourceUrl } from '../core/facts.ts';
import { classLabel, tx, useLang, whereLabel } from '../core/i18n.ts';
import { GuidelineSearch } from './GuidelineSearch.tsx';

interface FixedQuestionConsoleProps {
  buildings: Building[];
  hotspots: HotSpots;
  /** Highlight these buildings on the map; null clears the highlight. */
  onHighlight: (ids: number[] | null) => void;
  onSelect: (id: number | null) => void;
  onShowSpots: () => void;
}

const TEMPLATES: [string, string][] = [
  ['How many buildings of each class?', 'প্রতিটি শ্রেণিতে কতগুলো ভবন আছে?'],
  ['How many are near a destroyed building?', 'ধ্বংসপ্রাপ্ত ভবনের কাছাকাছি কতগুলো ভবন আছে?'],
  ['Which is the largest damaged or destroyed building?', 'সবচেয়ে বড় ক্ষতিগ্রস্ত বা ধ্বংসপ্রাপ্ত ভবন কোনটি?'],
  ['Where are the hot spots and the safe areas?', 'ঝুঁকিপূর্ণ অঞ্চল ও নিরাপদ এলাকাগুলো কোথায়?'],
  ['What do the response guidelines say?', 'উদ্ধার নির্দেশিকায় কী বলা আছে?'],
];

export function FixedQuestionConsole({ buildings, hotspots, onHighlight, onSelect, onShowSpots }: FixedQuestionConsoleProps) {
  const lang = useLang();
  const [template, setTemplate] = useState(0);
  const [cls, setCls] = useState<ClassId>(1);
  const [dist, setDist] = useState(100);
  const [bigCls, setBigCls] = useState<ClassId>(3);
  const [showSql, setShowSql] = useState(false);
  const counts = countsByClass(buildings);
  const near = withinOfDestroyed(buildings, cls, dist);
  const largest = largestOfClass(buildings, bigCls);
  const anyDestroyed = counts[3] > 0;

  // Each answer lights up its buildings.
  useEffect(() => {
    // An empty answer clears the highlight: dimming every building would read as "nothing here".
    if (template === 1) onHighlight(near.length ? near.map((b) => b.building_id) : null);
    else if (template === 2) { onHighlight(largest ? [largest.building_id] : null); onSelect(largest ? largest.building_id : null); }
    else if (template === 3) { onHighlight(null); onShowSpots(); }
    // template 4 quotes guideline passages; it isn't about this pair's buildings
    else onHighlight(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- the answers are derived from these inputs
  }, [template, cls, dist, bigCls, buildings]);

  const sql = [
    'SELECT class_name, COUNT(*) FROM buildings\nWHERE image = ? GROUP BY class_name',
    `SELECT COUNT(*) FROM buildings\nWHERE image = ? AND class_name = '${CLASS_NAMES[cls]}'\n  AND dist_to_nearest_destroyed_px <= ${dist}`,
    `SELECT building_id, area_px FROM buildings\nWHERE image = ? AND class_name = '${CLASS_NAMES[bigCls]}'\nORDER BY area_px DESC LIMIT 1`,
    null,
  ][template];
  const wrong = fact('free_sql_wrong_answer');

  return (
    <div className="fq">
      <p className="ws-note">
        {tx(lang,
          'There is no box to type in. Each question below was written and checked by hand.',
          'এখানে ইচ্ছেমতো টাইপ করার বক্স নেই। নিচের প্রতিটি প্রশ্ন হাতে লিখে যাচাই করা হয়েছে।',
        )}
        {wrong && (lang === 'bn'
          ? <> একটি ল্যাঙ্গুয়েজ মডেল যখন দ্বিতীয় প্রশ্নের জন্য নিজের কোয়েরি লিখেছিল, তখন ছবি ফিল্টার না করায় একটি ছবির জন্য উত্তর দিয়েছিল <a href={sourceUrl(wrong.source)} title={wrong.measures}>{wrong.display}</a>।</>
          : <> When a language model wrote its own query for the second question, it answered <a href={sourceUrl(wrong.source)} title={wrong.measures}>{wrong.display}</a> for one image, because its query never filtered by image.</>)}
      </p>
      <div className="fq-templates" role="group" aria-label={tx(lang, 'Question', 'প্রশ্ন')}>
        {TEMPLATES.map(([en, bn], i) => <button key={en} type="button" aria-pressed={template === i} onClick={() => { setTemplate(i); setShowSql(false); }}>{tx(lang, en, bn)}</button>)}
      </div>

      <div className="fq-answer" aria-live="polite">
        {template === 0 && (
          <>
            <p>{tx(lang, 'In this image the model found:', 'এই ছবিতে মডেল যা পেয়েছে:')}</p>
            <div className="fq-counts">
              {CLASS_IDS.map((c) => (
                <button key={c} type="button" onClick={() => onHighlight(buildings.filter((b) => b.class_id === c).map((b) => b.building_id))}>
                  <span className={`swatch swatch-${c}`} /><b className="num">{counts[c]}</b> {classLabel(lang, c)}
                </button>
              ))}
            </div>
            <p className="ws-note">{tx(lang, 'Press a count to highlight its buildings.', 'যেকোনো সংখ্যায় চাপ দিয়ে সংশ্লিষ্ট ভবনগুলো চিহ্নিত করুন।')}</p>
          </>
        )}
        {template === 1 && (
          <>
            <p>
              {tx(lang, 'How many ', 'ধ্বংসপ্রাপ্ত ভবনের ')}
              <select value={cls} onChange={(e) => setCls(Number(e.target.value) as ClassId)} aria-label={tx(lang, 'Damage class', 'ক্ষতির শ্রেণি')}>
                {CLASS_IDS.map((c) => <option key={c} value={c}>{classLabel(lang, c)}</option>)}
              </select>{' '}
              {tx(lang, 'buildings are within ', 'শ্রেণির কতগুলো ভবন ')}
              <select value={dist} onChange={(e) => setDist(Number(e.target.value))} aria-label={tx(lang, 'Distance in pixels', 'দূরত্ব (পিক্সেলে)')}>
                {DISTANCES_PX.map((d) => <option key={d} value={d}>{d} px</option>)}
              </select>{' '}
              {tx(lang, 'of a destroyed building?', 'দূরত্বের মধ্যে আছে?')}
            </p>
            {anyDestroyed
              ? <p className="fq-result"><b className="num">{near.length}</b> {lang === 'bn' ? `টি ভবন${near.length > 0 ? ', মানচিত্রে চিহ্নিত করা হয়েছে' : ''}।` : `${near.length === 1 ? 'building' : 'buildings'}${near.length > 0 ? ', highlighted on the map' : ''}.`}</p>
              : <p className="fq-result">{tx(lang, "This image has no destroyed building in the model's map, so no distance exists. That is not the same as zero buildings nearby.", 'মডেলের মানচিত্রে এই ছবিতে কোনো ধ্বংসপ্রাপ্ত ভবন নেই, তাই দূরত্ব নির্ণয় করা যায় না। এটি শূন্যটি কাছাকাছি ভবনের সমান নয়।')}</p>}
            <p className="ws-note">{tx(lang, 'Centre to centre, in pixels. The dataset gives no ground resolution, so this site never shows metres.', 'কেন্দ্র থেকে কেন্দ্র, পিক্সেলে। ডেটাসেটে ভূমির স্কেল না থাকায় এখানে মিটার দেখানো হয় না।')}</p>
          </>
        )}
        {template === 2 && (
          <>
            <p>
              {tx(lang, 'Which is the largest ', 'সবচেয়ে বড় ')}
              <select value={bigCls} onChange={(e) => setBigCls(Number(e.target.value) as ClassId)} aria-label={tx(lang, 'Damage class', 'ক্ষতির শ্রেণি')}>
                <option value={2}>{classLabel(lang, 2)}</option>
                <option value={3}>{classLabel(lang, 3)}</option>
              </select>{' '}
              {tx(lang, 'building?', 'ভবন কোনটি?')}
            </p>
            <p className="fq-result">
              {largest
                ? (lang === 'bn'
                  ? <>ভবন <b className="num">{largest.building_id}</b>, আয়তন <b className="num">{largest.area_px.toLocaleString('en')} px</b>। এটি মানচিত্রে নির্বাচিত হয়েছে।</>
                  : <>Building <b className="num">{largest.building_id}</b>, with an area of <b className="num">{largest.area_px.toLocaleString('en')} px</b>. It is selected on the map.</>)
                : (lang === 'bn'
                  ? <>এই ছবিতে মডেল কোনো {classLabel(lang, bigCls)} ভবন পায়নি।</>
                  : <>The model found no {CLASS_NAMES[bigCls]} building in this image.</>)}
            </p>
          </>
        )}
        {template === 3 && (
          <>
            <p className="ws-note">{tx(lang, 'From the danger heatmap, not the building table. The markers are now on the map.', 'ঝুঁকির হিটম্যাপ থেকে নেওয়া, ভবন সারণি থেকে নয়। চিহ্নগুলো এখন মানচিত্রে দেখা যাচ্ছে।')}</p>
            {hotspots.hot_spots.length === 0 && <p className="fq-result">{tx(lang, 'The heatmap marked no hot spot in this image.', 'এই ছবিতে হিটম্যাপ কোনো ঝুঁকিপূর্ণ অঞ্চল চিহ্নিত করেনি।')}</p>}
            <ul className="fq-spots">
              {hotspots.hot_spots.map((s) => (
                <li key={`h${s.rank}`}>
                  <b>{tx(lang, `Hot spot ${s.rank}`, `ঝুঁকিপূর্ণ অঞ্চল ${s.rank}`)}</b>:{' '}
                  {lang === 'bn'
                    ? `ছবির ${whereLabel(lang, s.where)}, চিহ্নিত বিন্দু (${s.point_xy[0]}, ${s.point_xy[1]}) px।`
                    : `${s.where} of the image, marked point at (${s.point_xy[0]}, ${s.point_xy[1]}) px.`}
                </li>
              ))}
              {hotspots.safe_areas.map((s) => (
                <li key={`s${s.rank}`}>
                  <b>{tx(lang, `Safe area S${s.rank}`, `নিরাপদ এলাকা S${s.rank}`)}</b>:{' '}
                  {lang === 'bn'
                    ? `ছবির ${whereLabel(lang, s.where)}, নিকটতম ক্ষতি থেকে ${s.distance_px} px দূরে।`
                    : `${s.where} of the image, ${s.distance_px} px from the nearest damage.`}
                </li>
              ))}
            </ul>
            <p className="ws-note">{tx(lang, "A guide to where to look first. It doesn't detect survivors.", 'আগে কোথায় খুঁজতে হবে তার নির্দেশিকা। এটি জীবিত মানুষ শনাক্ত করে না।')}</p>
          </>
        )}
        {template === 4 && <GuidelineSearch />}
        {sql && (
          <>
            <button type="button" className="ws-link" aria-expanded={showSql} onClick={() => setShowSql(!showSql)}>
              {showSql ? tx(lang, 'Hide the fixed query', 'নির্দিষ্ট কোয়েরি লুকান') : tx(lang, 'Show the fixed query', 'নির্দিষ্ট কোয়েরি দেখুন')}
            </button>
            {showSql && <pre className="fq-sql">{sql}</pre>}
          </>
        )}
      </div>
    </div>
  );
}
