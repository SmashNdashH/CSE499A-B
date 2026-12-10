// Right panel: one building's row of the table, this image's accuracy against the ground truth,
// where the map came from, and the fixed questions.
import { useEffect, useState } from 'react';
import type { Accuracy, Building, HotSpots, MethodEntry, PairEntry } from '../types/disaster.ts';
import { methodUrl } from '../core/gallery.ts';
import { sourceUrl } from '../core/facts.ts';
import { classLabel, tx, useLang } from '../core/i18n.ts';
import { FixedQuestionConsole } from './FixedQuestionConsole.tsx';
import { IouHelp } from './IouHelp.tsx';

interface SplineInspectorPanelProps {
  pair: PairEntry;
  method: MethodEntry;
  buildings: Building[] | null;
  hotspots: HotSpots | null;
  accuracy: Accuracy | null;
  selected: Building | null;
  tab: 'building' | 'questions';
  onTab: (t: 'building' | 'questions') => void;
  onHighlight: (ids: number[] | null) => void;
  onSelect: (id: number | null) => void;
  onShowSpots: () => void;
  /** A result made in the browser (Try it): it isn't scored here, and it has no report facts. */
  own?: boolean;
  /** Whether the selected building's outline is hidden on the map, and the switch for it. */
  selectedHidden: boolean;
  onToggleHidden: (id: number) => void;
}

const IOU_ROWS = [
  ['destroyed', 'Destroyed', 'ধ্বংসপ্রাপ্ত'],
  ['damaged', 'Damaged', 'ক্ষতিগ্রস্ত'],
  ['intact', 'Intact', 'অক্ষত'],
  ['background', 'Background', 'পটভূমি'],
] as const;

function ReportInputs({ pair, method }: { pair: PairEntry; method: MethodEntry }) {
  const lang = useLang();
  const [text, setText] = useState<string | null>(null);
  const url = method.has_report_inputs ? methodUrl(pair.id, method.id, 'report_inputs.txt') : null;
  useEffect(() => {
    if (!url) return;
    let current = true;
    fetch(url).then((r) => (r.ok ? r.text() : null)).then((t) => { if (current) setText(t); }).catch(() => undefined);
    return () => { current = false; };
  }, [url]);
  if (!url) return <p className="ws-missing">{tx(lang, "Missing for this pair. The step that turns the building table and hot spots into the report writer's facts isn't connected yet.", 'এই জোড়ার জন্য তথ্য অনুপস্থিত। ভবন সারণি ও ঝুঁকিপূর্ণ অঞ্চলকে প্রতিবেদন লেখকের তথ্যে রূপান্তরের ধাপটি এখনো যুক্ত হয়নি।')}</p>;
  return text === null ? <p className="ws-note">{tx(lang, 'Loading.', 'লোড হচ্ছে।')}</p> : <pre className="fq-sql">{text}</pre>;
}

export function SplineInspectorPanel({ pair, method, buildings, hotspots, accuracy, selected, tab, onTab, onHighlight, onSelect, onShowSpots, own, selectedHidden, onToggleHidden }: SplineInspectorPanelProps) {
  const lang = useLang();
  const src = method.source;
  return (
    <aside className="ws-panel ws-right" aria-label={tx(lang, 'Building inspector', 'ভবন পরিদর্শক')}>
      <details open>
      <summary className="ws-fold">{tx(lang, 'Facts and questions', 'তথ্য ও প্রশ্ন')}</summary>
      <div className="ws-tabs" role="tablist" aria-label={tx(lang, 'Inspector', 'পরিদর্শক')}>
        <button type="button" role="tab" aria-selected={tab === 'building'} onClick={() => onTab('building')}>{tx(lang, 'Building', 'ভবন')}</button>
        <button type="button" role="tab" aria-selected={tab === 'questions'} onClick={() => onTab('questions')}>{tx(lang, 'Questions', 'প্রশ্নাবলি')}</button>
      </div>

      {tab === 'questions' && (buildings && hotspots
        ? <FixedQuestionConsole buildings={buildings} hotspots={hotspots} onHighlight={onHighlight} onSelect={onSelect} onShowSpots={onShowSpots} />
        : <p className="ws-missing">{tx(lang, 'No building table for this pair, so no question can be answered. That is missing data, not zero buildings.', 'এই জোড়ার কোনো ভবন সারণি নেই, তাই কোনো প্রশ্নের উত্তর দেওয়া সম্ভব নয়। এটি অনুপস্থিত ডেটা, শূন্য ভবন নয়।')}</p>)}

      {tab === 'building' && (
        <>
          <h3>{tx(lang, 'Selected building', 'নির্বাচিত ভবন')}</h3>
          {!selected && <p className="ws-note">{buildings ? tx(lang, 'Click a building on the map, or pick one from the list.', 'মানচিত্রে যেকোনো ভবনে ক্লিক করুন অথবা তালিকা থেকে বাছাই করুন।') : tx(lang, 'No building table for this pair.', 'এই জোড়ার কোনো ভবন সারণি নেই।')}</p>}
          {selected && (
            <dl className="ws-facts">
              <dt>{tx(lang, 'Building', 'ভবন')}</dt><dd className="num">{selected.building_id}</dd>
              <dt>{tx(lang, "Class (the model's estimate)", 'শ্রেণি (মডেলের অনুমান)')}</dt><dd><span className={`swatch swatch-${selected.class_id}`} />{classLabel(lang, selected.class_id)}</dd>
              <dt>{tx(lang, 'Area', 'আয়তন')}</dt><dd className="num">{selected.area_px.toLocaleString('en')} px</dd>
              <dt>{tx(lang, 'Nearest destroyed building', 'নিকটতম ধ্বংসপ্রাপ্ত ভবন')}</dt>
              <dd className="num">{selected.dist_to_nearest_destroyed_px === null ? tx(lang, 'none other in this image', 'এই ছবিতে অন্য কোনোটি নেই') : `${selected.dist_to_nearest_destroyed_px} px, ${tx(lang, 'centre to centre', 'কেন্দ্র থেকে কেন্দ্র')}`}</dd>
              <dt>{tx(lang, 'Centre', 'কেন্দ্র')}</dt><dd className="num">({selected.centroid_x}, {selected.centroid_y}) px</dd>
              <dt>{tx(lang, 'Bounding box', 'বাউন্ডিং বক্স')}</dt><dd className="num">{selected.bbox_w} x {selected.bbox_h} px {tx(lang, 'at', 'স্থানাঙ্কে')} ({selected.bbox_x}, {selected.bbox_y})</dd>
            </dl>
          )}
          {selected && (
            <button type="button" className="ws-chip ws-hide-one" onClick={() => onToggleHidden(selected.building_id)}>
              {selectedHidden ? tx(lang, 'Show its outline on the map again', 'মানচিত্রে সীমারেখা আবার দেখান') : tx(lang, 'Hide its outline on the map', 'মানচিত্রে সীমারেখা লুকান')}
            </button>
          )}

          <h3>{tx(lang, 'This image against the ground truth', 'প্রকৃত লেবেলের সাথে এই ছবির তুলনা')}</h3>
          {own && <p className="ws-note">{tx(lang, "A map made on this device just now isn't scored: a picture you bring has no ground truth, and a gallery photo's stored map is scored on the Explore page. How well this model does on labelled images is stated above the map.", 'এই ডিভাইসে সদ্য তৈরি মানচিত্রের স্কোর নেই, কারণ আপনার ছবির কোনো প্রকৃত লেবেল নেই। গ্যালারির ছবির স্কোর মানচিত্র দেখুন পৃষ্ঠায় দেওয়া আছে।')}</p>}
          {!own && !accuracy && <p className="ws-missing">{tx(lang, 'No accuracy file for this pair.', 'এই জোড়ার কোনো নির্ভুলতা ফাইল নেই।')}</p>}
          {accuracy && (
            <>
              <table className="ws-table">
                <thead><tr><th scope="col">{tx(lang, 'Class', 'শ্রেণি')}</th><th scope="col">IoU<IouHelp /></th></tr></thead>
                <tbody>
                  {IOU_ROWS.map(([key, en, bn]) => (
                    <tr key={key}><th scope="row">{tx(lang, en, bn)}</th><td className="num">{accuracy.iou[key] === null ? tx(lang, 'not in this image', 'এই ছবিতে নেই') : `${(accuracy.iou[key]! * 100).toFixed(1)}%`}</td></tr>
                  ))}
                </tbody>
              </table>
              <p className="ws-note">{tx(lang, "IoU is the overlap between the model's pixels and the true pixels of a class, from 0% (none) to 100% (exact). The gallery comes from validation images, so the truth is known.", 'IoU হলো মডেলের চিহ্নিত পিক্সেল ও প্রকৃত পিক্সেলের ওভারল্যাপ (০% থেকে ১০০%)। গ্যালারি ভ্যালিডেশন ছবি থেকে নেওয়া হওয়ায় প্রকৃত লেবেল জানা আছে।')}</p>
            </>
          )}

          <h3>{tx(lang, 'Where this map comes from', 'এই মানচিত্রের উৎস')}</h3>
          <dl className="ws-facts">
            <dt>{tx(lang, 'Model', 'মডেল')}</dt><dd>{src.model}</dd>
            <dt>{tx(lang, 'Averaged over 8 flipped and rotated views', '৮টি ঘোরানো দৃশ্যের গড়')}</dt><dd>{src.tta ? tx(lang, 'yes', 'হ্যাঁ') : tx(lang, 'no', 'না')}</dd>
            <dt>{tx(lang, 'Checkpoint', 'চেকপয়েন্ট')}</dt><dd className="num">{src.checkpoint ?? tx(lang, 'not recorded', 'নথিভুক্ত নয়')}</dd>
            <dt>{tx(lang, 'Notebook', 'নোটবুক')}</dt><dd><a href={sourceUrl(src.notebook)}>{src.notebook.split('/').pop()}</a></dd>
            <dt>{tx(lang, 'Run on', 'চালানোর তারিখ')}</dt><dd className="num">{src.date}</dd>
            <dt>{tx(lang, 'Image', 'ছবি')}</dt><dd className="num">{pair.info.image} ({own ? pair.info.split : `${pair.info.source}, ${pair.info.split}`})</dd>
          </dl>

          {!own && <h3>{tx(lang, 'What the report writer is given for this pair', 'প্রতিবেদন লেখককে এই জোড়ার জন্য যে তথ্য দেওয়া হয়')}</h3>}
          {!own && <ReportInputs pair={pair} method={method} />}
        </>
      )}
      </details>
    </aside>
  );
}
