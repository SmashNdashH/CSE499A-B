// Left panel: the map's layers, and every building of the pair as a list. The list is also the
// keyboard's way to a building, since the outlines on the map are pointer targets.
import type { Building, ClassId } from '../types/disaster.ts';
import { CLASS_IDS } from '../types/disaster.ts';
import { MISTAKE_NAMES } from '../core/palette.ts';
import { classLabel, mistakeLabel, tx, useLang } from '../core/i18n.ts';
import type { Layers } from './OfflineCanvas.tsx';

interface SplineLayersPanelProps {
  buildings: Building[] | null;
  layers: Layers;
  onLayers: (next: Layers) => void;
  /** The map's "Damage map" switch is off: the class checkboxes are greyed out, their ticks kept. */
  mapOff?: boolean;
  selectedId: number | null;
  onSelect: (id: number | null) => void;
  methodLabel: string;
  /** The visitor's own image: it has no ground truth to show. */
  own?: boolean;
  /** Buildings whose outline the visitor has hidden on the map. They stay in the table and in every count. */
  hidden: Set<number>;
  onToggleHidden: (id: number) => void;
  onShowAll: () => void;
  /** Digits typed into the search: the list keeps the buildings whose number starts with them. */
  query: string;
  onQuery: (digits: string) => void;
}

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const plural = (n: number, one: string, many: string) => `${n.toLocaleString('en')} ${n === 1 ? one : many}`;

export function SplineLayersPanel({ buildings, layers, onLayers, mapOff, selectedId, onSelect, methodLabel, own, hidden, onToggleHidden, onShowAll, query, onQuery }: SplineLayersPanelProps) {
  const lang = useLang();
  const toggleClass = (c: ClassId) => onLayers({ ...layers, classes: { ...layers.classes, [c]: !layers.classes[c] } });
  const matches = (b: Building) => String(b.building_id).startsWith(query);
  const found = buildings && query ? buildings.filter(matches).length : null;
  return (
    <aside className="ws-panel ws-left" aria-label={tx(lang, 'Layers and buildings', 'স্তর ও ভবন তালিকা')}>
      <details open>
        <summary className="ws-fold">{tx(lang, 'Layers and buildings', 'স্তর ও ভবন তালিকা')}</summary>
        <h3>{tx(lang, 'Layers', 'স্তরসমূহ')}</h3>
        <p className="ws-note">{tx(lang, 'Model output:', 'মডেলের ফলাফল:')} {lang === 'bn' ? methodLabel : methodLabel.charAt(0).toLowerCase() + methodLabel.slice(1)}.</p>
        <ul className="ws-layers">
          {CLASS_IDS.map((c) => (
            <li key={c}>
              <label><input type="checkbox" checked={layers.classes[c]} disabled={layers.mistakes || mapOff} onChange={() => toggleClass(c)} /><span className={`swatch swatch-${c}`} />{lang === 'bn' ? `${classLabel(lang, c)} ভবন` : `${cap(classLabel(lang, c))} buildings`}</label>
            </li>
          ))}
          {layers.mistakes && <li className="ws-note">{tx(lang, 'The damage colours are paused while "Where the model was wrong" is on.', '"মডেল যেখানে ভুল করেছে" চালু থাকায় ক্ষতির রং স্থগিত আছে।')}</li>}
          {mapOff && !layers.mistakes && <li className="ws-note">{tx(lang, 'Damage colours are off. Turn on "Damage map" under the map to change them.', 'ক্ষতির রং বন্ধ আছে। পরিবর্তন করতে মানচিত্রের নিচে "ক্ষতির মানচিত্র" চালু করুন।')}</li>}
          <li><label><input type="checkbox" checked={layers.spots} onChange={() => onLayers({ ...layers, spots: !layers.spots })} /><span className="swatch swatch-spot" />{tx(lang, 'Hot spots and safe areas', 'ঝুঁকিপূর্ণ ও নিরাপদ এলাকা')}</label></li>
          <li><label><input type="checkbox" checked={layers.heat} onChange={() => onLayers({ ...layers, heat: !layers.heat })} /><span className="swatch swatch-heat" />{tx(lang, 'Danger heatmap', 'ঝুঁকির হিটম্যাপ')}</label></li>
          {!own && <li><label><input type="checkbox" checked={layers.truth} onChange={() => onLayers({ ...layers, truth: !layers.truth })} /><span className="swatch swatch-truth" />{tx(lang, "Ground truth (the dataset's own labels)", 'প্রকৃত লেবেল (ডেটাসেটের নিজস্ব লেবেল)')}</label></li>}
          {!own && <li><label><input type="checkbox" checked={layers.mistakes} data-mistakes onChange={() => onLayers({ ...layers, mistakes: !layers.mistakes })} /><span className="swatch swatch-mistakes" />{tx(lang, 'Where the model was wrong', 'মডেল যেখানে ভুল করেছে')}</label></li>}
        </ul>
        {layers.mistakes && !own && (
          <>
            <p className="ws-note">{tx(lang, "Pixel by pixel, the model's map against the dataset's own labels:", 'পিক্সেল ধরে ধরে ডেটাসেটের প্রকৃত লেবেলের সাথে মডেলের মানচিত্রের তুলনা:')}</p>
            <ul className="ws-legend">
              {MISTAKE_NAMES.map((name, i) => <li key={name}><span className={`swatch swatch-m${i + 1}`} />{mistakeLabel(lang, i, name)}</li>)}
            </ul>
            <p className="ws-note">{tx(lang, 'A thin rim around a building means its outline differs slightly from the label; a whole building in one colour is a real miss or false alarm.', 'ভবনের চারপাশে পাতলা রেখা মানে সীমারেখা সামান্য আলাদা; পুরো ভবন এক রঙে থাকলে সেটি আসল বাদ পড়া বা ভুল শনাক্তকরণ।')}</p>
          </>
        )}

        <h3>{tx(lang, 'Buildings', 'ভবনসমূহ')}</h3>
        {!buildings && <p className="ws-missing">{tx(lang, 'No building table for this image. That is missing data, not zero buildings.', 'এই ছবির জন্য কোনো ভবন সারণি নেই। এটি অনুপস্থিত ডেটা, শূন্য ভবন নয়।')}</p>}
        {buildings && (
          <>
            <label className="ws-search">
              <span className="sr-only">{tx(lang, 'Find a building by its number', 'নম্বর দিয়ে ভবন খুঁজুন')}</span>
              <input type="search" inputMode="numeric" autoComplete="off" placeholder={tx(lang, 'Find a building by its number', 'নম্বর দিয়ে ভবন খুঁজুন')} value={query}
                onChange={(e) => onQuery(e.target.value.replace(/\D/g, ''))} />
            </label>
            <p className="ws-note" role="status">
              {found !== null && (found === 0
                ? tx(lang, `No building's number starts with ${query}.`, `${query} দিয়ে শুরু হওয়া কোনো ভবন নেই।`)
                : tx(lang, `${plural(found, 'building has', 'buildings have')} a number that starts with ${query}.`, `${query} দিয়ে শুরু হওয়া ${found.toLocaleString('en')}টি ভবন পাওয়া গেছে।`))}
            </p>
            {hidden.size > 0 && (
              <p className="ws-note ws-hidden-note">
                {lang === 'bn'
                  ? `${hidden.size.toLocaleString('en')}টি সীমারেখা মানচিত্রে লুকানো আছে। লুকানো ভবনগুলো গণনায় ও সংরক্ষিত ছবিতে থেকেই যায়। `
                  : `${plural(hidden.size, 'outline is', 'outlines are')} hidden on the map. Hidden buildings still count, and a saved picture still draws them. `}
                <button type="button" className="ws-link" onClick={onShowAll}>{tx(lang, 'Show all', 'সব দেখান')}</button>
              </p>
            )}
          </>
        )}
        {buildings && CLASS_IDS.slice().reverse().map((c) => {
          const ofClass = buildings.filter((b) => b.class_id === c).sort((a, b) => b.area_px - a.area_px);
          const list = query ? ofClass.filter(matches) : ofClass;
          return (
            <details key={c} className="ws-blist" open={query ? list.length > 0 : c === 3}>
              <summary><span className={`swatch swatch-${c}`} />{cap(classLabel(lang, c))}<span className="ws-count">{query ? `${list.length} ${tx(lang, 'of', '/')} ${ofClass.length}` : ofClass.length}</span></summary>
              {list.length === 0 ? <p className="ws-note">{ofClass.length ? tx(lang, 'None with that number.', 'এই নম্বরে কোনো ভবন নেই।') : tx(lang, 'None in this image.', 'এই ছবিতে নেই।')}</p> : (
                <ul>
                  {list.map((b) => (
                    <li key={b.building_id} className={hidden.has(b.building_id) ? 'is-hidden' : undefined}>
                      <button type="button" aria-pressed={b.building_id === selectedId} onClick={() => onSelect(b.building_id === selectedId ? null : b.building_id)}>
                        <span>{tx(lang, 'Building', 'ভবন')} {b.building_id}</span><span className="num">{b.area_px.toLocaleString('en')} px</span>
                      </button>
                      {/* Out of the Tab order, so the list stays one stop a building; from the keyboard, the same switch is in the inspector. */}
                      <button type="button" className="ws-eye" tabIndex={-1} aria-pressed={hidden.has(b.building_id)} aria-label={tx(lang, `Hide building ${b.building_id} on the map`, `মানচিত্রে ভবন ${b.building_id} লুকান`)}
                        title={hidden.has(b.building_id) ? tx(lang, 'Show it on the map again', 'মানচিত্রে আবার দেখান') : tx(lang, 'Hide its outline on the map', 'মানচিত্রে সীমারেখা লুকান')} onClick={() => onToggleHidden(b.building_id)} />
                    </li>
                  ))}
                </ul>
              )}
            </details>
          );
        })}
      </details>
    </aside>
  );
}
