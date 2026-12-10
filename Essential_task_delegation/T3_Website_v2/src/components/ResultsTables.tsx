// The benchmark numbers, each read from the facts file and linked to its results file.
// A fact that isn't public yet is absent from the build, so every block copes with a missing fact.
import { useId, type ReactNode } from 'react';
import { fact, sourceLabel, sourceUrl, type Fact } from '../core/facts.ts';
import { tx, useLang, type Lang } from '../core/i18n.ts';
import { IouHelp } from './IouHelp.tsx';

/** A number from the facts file, linked to its source. Renders nothing if the fact isn't in this build. */
export function Num({ id, help = true }: { id: string; help?: boolean }) {
  const f = fact(id);
  if (!f) return null;
  const n = <a className="fact" href={sourceUrl(f.source)} title={`${f.measures}. Measured on: ${f.image_set}. Model: ${f.model}.`}>{f.display}</a>;
  // An overlap (IoU) number gets the round "?" that explains it (help={false} inside the guide itself).
  return help && /\bIoU\b/.test(f.measures) ? <>{n}<IouHelp /></> : n;
}

/** "Measured on ... Source: file" under a number. */
export function Provenance({ id, children }: { id: string; children?: ReactNode }) {
  const lang = useLang();
  const f = fact(id);
  if (!f) return null;
  return (
    <span className="prov">
      {tx(lang, 'Measured on:', 'পরিমাপ করা হয়েছে:')} {f.image_set}. {children}{tx(lang, 'Source:', 'উৎস:')} <a href={sourceUrl(f.source)}>{sourceLabel(f.source)}</a>
    </span>
  );
}

/** A fact's own sentence, with its linked number in place of {value}. Nothing if the fact isn't in this build. */
export function Note({ id }: { id: string }) {
  const f = fact(id);
  if (!f?.note) return null;
  const [before, after] = f.note.split('{value}');
  return <> {before}{after !== undefined && <Num id={id} />}{after}</>;
}

// Facts that become public later. Until then the build holds neither their values nor their
// wording (both live in the facts file); only these ids are in the code.
const LATER = ['test_ftg_destroyed_iou', 'test_ftg_miou', 'test_pair_unet_destroyed_iou', 'test_pair_unet_miou', 'no_image_rule'];

const damageMapNote = (lang: Lang) => (
  <>
    {tx(lang,
      "IoU (intersection over union) is the overlap between the pixels a model marks and the true pixels, from 0% to 100%. Mean IoU averages it over background, intact, damaged and destroyed. The validation set has 645 pairs; 40 share images with training and are left out. Both U-Nets average their predictions over 8 flipped and rotated views. On these validation pairs find-then-grade is ahead on destroyed buildings and the before-and-after model on the mean, so the system uses both: the before-and-after model on xBD photos and find-then-grade on the sharper photos from other sources.",
      'IoU হলো মডেলের চিহ্নিত পিক্সেল ও প্রকৃত পিক্সেলের ওভারল্যাপ (০% থেকে ১০০%)। গড় IoU চারটি শ্রেণির (পটভূমি, অক্ষত, ক্ষতিগ্রস্ত ও ধ্বংসপ্রাপ্ত) গড়। ভ্যালিডেশন সেটে ৬৪৫টি জোড়া আছে; ৪০টি ট্রেনিংয়ের সাথে মিলে যাওয়ায় বাদ দেওয়া হয়েছে। দুটি U-Net-ই ৮টি ঘোরানো দৃশ্যের গড় ব্যবহার করে।',
    )}
  </>
);

/** `bare` leaves out the note underneath, for when the table sits under its chart. */
export function DamageMapTable({ bare }: { bare?: boolean }) {
  const lang = useLang();
  const testRows = fact(LATER[0]) && fact(LATER[2]);
  const capId = useId();
  return (
    <figure className="res-figure">
      <div className="res-table-wrap" tabIndex={0} role="region" aria-labelledby={capId}>
        <table className="res-table">
          <caption id={capId}>{tx(lang, 'The damage map, by three models, on the same 605 validation pairs', 'একই ৬০৫টি ভ্যালিডেশন জোড়ায় তিনটি মডেলের ক্ষতির মানচিত্র')}</caption>
          <thead>
            <tr>
              <th scope="col">{tx(lang, 'Method', 'পদ্ধতি')}</th>
              <th scope="col">{tx(lang, 'Destroyed-building IoU', 'ধ্বংসপ্রাপ্ত ভবন IoU')}</th>
              <th scope="col">{tx(lang, 'Mean IoU', 'গড় IoU')}</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <th scope="row">{tx(lang, 'Find-then-grade', 'খুঁজে-গ্রেড মডেল')}<small>{tx(lang, 'SAM 3 outlines each building on the before image; our grader compares its before and after crops', 'SAM 3 আগের ছবিতে ভবনের সীমারেখা আঁকে; আমাদের গ্রেডার আগে-পরের ক্রপ তুলনা করে')}</small></th>
              <td><Num id="ftg_destroyed_iou_clean" /><small>{tx(lang, 'mean of three graders:', 'তিনটি গ্রেডারের গড়:')} <Num id="ftg_seed_scores" /></small></td>
              <td><Num id="ftg_miou_clean" /></td>
            </tr>
            <tr>
              <th scope="row">{tx(lang, 'Before-and-after model', 'আগে-ও-পরের মডেল')}<small>{tx(lang, 'a U-Net that reads both images together and labels every pixel', 'একটি U-Net যা দুটি ছবি একসাথে পড়ে প্রতিটি পিক্সেল লেবেল করে')}</small></th>
              <td><Num id="pair_unet_destroyed_iou_clean" /></td>
              <td><Num id="pair_unet_miou_clean" /></td>
            </tr>
            <tr>
              <th scope="row">{tx(lang, 'After-photo model, at full precision', 'শুধু-পরের-ছবি মডেল (পূর্ণ নির্ভুলতা)')}<small>{tx(lang, 'a lighter U-Net that reads only the after image', 'একটি হালকা U-Net যা শুধু পরের ছবি পড়ে')}</small></th>
              <td><Num id="field_unet_destroyed_iou_clean" /></td>
              <td><Num id="field_unet_miou_clean" /></td>
            </tr>
          </tbody>
          {testRows && (
            <tbody>
              <tr className="res-sub"><th scope="rowgroup" colSpan={3}><Note id={LATER[0]} /></th></tr>
              <tr><th scope="row">{tx(lang, 'Find-then-grade', 'খুঁজে-গ্রেড মডেল')}</th><td><Num id={LATER[0]} /></td><td><Num id={LATER[1]} /></td></tr>
              <tr><th scope="row">{tx(lang, 'Before-and-after model', 'আগে-ও-পরের মডেল')}</th><td><Num id={LATER[2]} /></td><td><Num id={LATER[3]} /></td></tr>
            </tbody>
          )}
        </table>
      </div>
      {!bare && <figcaption>{damageMapNote(lang)}</figcaption>}
    </figure>
  );
}

const TASKS: [string, string, string, string, string, string][] = [
  ['DTR', 'vlm_dtr_ours', 'Disaster Type Recognition', 'দুর্যোগের ধরন শনাক্তকরণ', 'which kind of disaster happened', 'কোন ধরনের দুর্যোগ ঘটেছে'],
  ['BBR', 'vlm_bbr_ours', 'Disaster Bearing Bodies Recognition', 'ক্ষতিগ্রস্ত স্থাপনা শনাক্তকরণ', 'which kinds of objects were damaged', 'কোন ধরনের বস্তু ক্ষতিগ্রস্ত হয়েছে'],
  ['BDC', 'vlm_bdc_ours', 'Building Damage Counting', 'ভবন ক্ষতি গণনা', 'how many intact, damaged or destroyed buildings', 'কতগুলো ভবন অক্ষত, ক্ষতিগ্রস্ত বা ধ্বংসপ্রাপ্ত'],
  ['DRE', 'vlm_dre_ours', 'Road Damage Counting', 'সড়ক ক্ষতি পরিমাপ', 'what share of the image is intact or damaged road', 'ছবির কত অংশ অক্ষত বা ক্ষতিগ্রস্ত সড়ক'],
  ['DSR', 'vlm_dsr_ours', 'Disaster Scene Recognition', 'দুর্যোগ দৃশ্য শনাক্তকরণ', 'which land-use types the scene has', 'দৃশ্যে কোন ধরনের ভূমির ব্যবহার রয়েছে'],
  ['ORR', 'vlm_orr_ours', 'Relational Reasoning', 'আপেক্ষিক অবস্থান যুক্তি', 'how two boxed objects relate in space', 'দুটি চিহ্নিত বস্তু পরস্পর কীভাবে অবস্থিত'],
];

type PaperColumns = Fact & { value: Record<string, [number, number]> };
const sixTasksNote = (lang: Lang, paper: PaperColumns) => (
  <>
    {lang === 'bn'
      ? `আমাদেরটি হলো DisasterM3-এ ফাইন-টিউন করা Qwen2.5-VL-7B, যা ${paper.image_set}-এ পূর্ণ ছবির আকারে পরীক্ষিত। অন্য দুটি কলাম DisasterM3 পেপারের নিজস্ব সংখ্যা (বেস মডেল ও পেপারের ফাইন-টিউন)। ভবন গণনায় আমাদেরটি বেস মডেলের পিছনে, তাই এই সাইটে সংখ্যাগুলো ভবন সারণি থেকে আসে।`
      : `Ours is Qwen2.5-VL-7B fine-tuned on DisasterM3, scored at full image size on ${paper.image_set}. The other two columns are the DisasterM3 paper's own numbers for the same base model and for its fine-tune. Ours is behind the base model on building counting, which is why counts on this site come from the building table.`}
  </>
);

export function SixTasksTable({ bare }: { bare?: boolean }) {
  const lang = useLang();
  const paper = fact('vlm_paper_columns') as PaperColumns | undefined;
  const capId = useId();
  if (!paper) return null;
  return (
    <figure className="res-figure">
      <div className="res-table-wrap" tabIndex={0} role="region" aria-labelledby={capId}>
        <table className="res-table">
          <caption id={capId}>{tx(lang, "Our fine-tuned language model on the benchmark's six multiple-choice tasks (% answered right)", 'বেঞ্চমার্কের ছয়টি বহুনির্বাচনী কাজে আমাদের ফাইন-টিউন করা ল্যাঙ্গুয়েজ মডেল (% সঠিক উত্তর)')}</caption>
          <thead>
            <tr>
              <th scope="col">{tx(lang, 'Task', 'কাজ')}</th>
              <th scope="col">{tx(lang, 'Ours', 'আমাদের মডেল')}</th>
              <th scope="col">{tx(lang, 'Base model (paper)', 'বেস মডেল (পেপার)')}</th>
              <th scope="col">{tx(lang, "Paper's fine-tune", 'পেপারের ফাইন-টিউন')}</th>
            </tr>
          </thead>
          <tbody>
            {TASKS.map(([code, id, name, nameBn, asks, asksBn]) => (
              <tr key={code}>
                <th scope="row">{tx(lang, name, nameBn)}<small>{tx(lang, asks, asksBn)}</small></th>
                <td><Num id={id} /></td>
                <td><a className="fact" href={sourceUrl(paper.source)}>{paper.value[code][0]}%</a></td>
                <td><a className="fact" href={sourceUrl(paper.source)}>{paper.value[code][1]}%</a></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!bare && <figcaption>{sixTasksNote(lang, paper)}</figcaption>}
    </figure>
  );
}

// ---- The same numbers as charts. Every bar ends in its linked number, so each one still leads to
// its results file; the table stays one click away under each chart. Colours: one blue where a
// chart has one series; blue, orange and aqua (a set checked for colour-blind separation on this
// surface) where it has three. The damage colours are never used here: they mean building classes.

function Bar({ value, max, series = 1, children }: { value: number; max: number; series?: 1 | 2 | 3; children: ReactNode }) {
  return (
    <div className="bar-track">
      <span className={`bar bar-s${series}`} style={{ inlineSize: `${Math.min(100, (value / max) * 100)}%` }} />
      <span className="bar-value">{children}</span>
    </div>
  );
}

/** A horizontal bar for one fact, on a scale from 0 to max. Nothing if the fact isn't in this build. */
function FactBar({ id, max }: { id: string; max: number }) {
  const f = fact(id);
  return f && typeof f.value === 'number' ? <Bar value={f.value} max={max}><Num id={id} /></Bar> : null;
}

const METHODS: [string, string, string, string, string, string][] = [
  ['Find-then-grade', 'খুঁজে-গ্রেড মডেল', 'SAM 3 outlines each building on the before image; our grader compares its before and after crops', 'SAM 3 আগের ছবিতে ভবনের সীমারেখা আঁকে; আমাদের গ্রেডার আগে-পরের ক্রপ তুলনা করে', 'ftg_destroyed_iou_clean', 'ftg_miou_clean'],
  ['Before-and-after model', 'আগে-ও-পরের মডেল', 'a U-Net that reads both images together and labels every pixel', 'একটি U-Net যা দুটি ছবি একসাথে পড়ে প্রতিটি পিক্সেল লেবেল করে', 'pair_unet_destroyed_iou_clean', 'pair_unet_miou_clean'],
  ['After-photo model, at full precision', 'শুধু-পরের-ছবি মডেল (পূর্ণ নির্ভুলতা)', 'a lighter U-Net that reads only the after image', 'একটি হালকা U-Net যা শুধু পরের ছবি পড়ে', 'field_unet_destroyed_iou_clean', 'field_unet_miou_clean'],
];

function IouPanel({ title, rows }: { title: string; rows: [string, string, string][] }) {
  const lang = useLang();
  return (
    <div className="bar-panel">
      <h3>{title}</h3>
      {rows.map(([name, how, id]) => (
        <div key={id} className="bar-row">
          <div className="bar-label">{name}{how && <small>{how}</small>}</div>
          <FactBar id={id} max={1} />
        </div>
      ))}
      <div className="bar-axis" aria-hidden="true"><span>{tx(lang, '0% (no overlap)', '০% (কোনো মিল নেই)')}</span><span>50%</span><span>{tx(lang, '100% (exact)', '১০০% (হুবহু)')}</span></div>
    </div>
  );
}

export function DamageMapChart() {
  const lang = useLang();
  const testRows = fact(LATER[0]) && fact(LATER[2]);
  return (
    <figure className="res-figure">
      <h2 className="res-title">{tx(lang, 'The damage map, by three models, on the same 605 validation pairs', 'একই ৬০৫টি ভ্যালিডেশন জোড়ায় তিনটি মডেলের ক্ষতির মানচিত্র')}</h2>
      <div className="bar-panels">
        <IouPanel title={tx(lang, 'Destroyed-building IoU', 'ধ্বংসপ্রাপ্ত ভবন IoU')} rows={METHODS.map(([n, nBn, h, hBn, destroyed]) => [tx(lang, n, nBn), tx(lang, h, hBn), destroyed])} />
        <IouPanel title={tx(lang, 'Mean IoU over all four classes', 'চার শ্রেণির গড় IoU')} rows={METHODS.map(([n, nBn, h, hBn, , mean]) => [tx(lang, n, nBn), tx(lang, h, hBn), mean])} />
      </div>
      <p className="bar-aside">{tx(lang, 'Find-then-grade is the mean of three graders:', 'খুঁজে-গ্রেড হলো তিনটি গ্রেডারের গড়:')} <Num id="ftg_seed_scores" />.</p>
      {testRows && (
        <>
          <p className="bar-sub"><Note id={LATER[0]} /></p>
          <div className="bar-panels">
            <IouPanel title={tx(lang, 'Destroyed-building IoU', 'ধ্বংসপ্রাপ্ত ভবন IoU')} rows={[[tx(lang, 'Find-then-grade', 'খুঁজে-গ্রেড মডেল'), '', LATER[0]], [tx(lang, 'Before-and-after model', 'আগে-ও-পরের মডেল'), '', LATER[2]]]} />
            <IouPanel title={tx(lang, 'Mean IoU over all four classes', 'চার শ্রেণির গড় IoU')} rows={[[tx(lang, 'Find-then-grade', 'খুঁজে-গ্রেড মডেল'), '', LATER[1]], [tx(lang, 'Before-and-after model', 'আগে-ও-পরের মডেল'), '', LATER[3]]]} />
          </div>
        </>
      )}
      <figcaption>{damageMapNote(lang)}</figcaption>
      <details className="res-details"><summary>{tx(lang, 'Show these numbers as a table', 'এই সংখ্যাগুলো সারণি আকারে দেখুন')}</summary><DamageMapTable bare /></details>
    </figure>
  );
}

export function SixTasksChart() {
  const lang = useLang();
  const paper = fact('vlm_paper_columns') as PaperColumns | undefined;
  if (!paper) return null;
  const link = (v: number) => <a className="fact" href={sourceUrl(paper.source)} title={`From the DisasterM3 paper. Measured on: ${paper.image_set}.`}>{v}%</a>;
  return (
    <figure className="res-figure">
      <h2 className="res-title">{tx(lang, "Our fine-tuned language model on the benchmark's six multiple-choice tasks (% answered right)", 'বেঞ্চমার্কের ছয়টি বহুনির্বাচনী কাজে আমাদের ফাইন-টিউন করা ল্যাঙ্গুয়েজ মডেল (% সঠিক উত্তর)')}</h2>
      <ul className="bar-legend">
        <li><span className="bar-key bar-s1" />{tx(lang, 'Ours', 'আমাদের মডেল')}</li>
        <li><span className="bar-key bar-s2" />{tx(lang, 'Base model (paper)', 'বেস মডেল (পেপার)')}</li>
        <li><span className="bar-key bar-s3" />{tx(lang, "Paper's fine-tune", 'পেপারের ফাইন-টিউন')}</li>
      </ul>
      <div className="bar-tasks">
        {TASKS.map(([code, id, name, nameBn, asks, asksBn]) => {
          const ours = fact(id);
          return (
            <div key={code} className="bar-panel">
              <h3>{tx(lang, name, nameBn)}<small>{tx(lang, asks, asksBn)}</small></h3>
              <div className="bar-row bar-row-tight"><div className="bar-label">{tx(lang, 'Ours', 'আমাদের মডেল')}</div>{ours && typeof ours.value === 'number' && <Bar value={ours.value} max={100} series={1}><Num id={id} /></Bar>}</div>
              <div className="bar-row bar-row-tight"><div className="bar-label">{tx(lang, 'Base model', 'বেস মডেল')}</div><Bar value={paper.value[code][0]} max={100} series={2}>{link(paper.value[code][0])}</Bar></div>
              <div className="bar-row bar-row-tight"><div className="bar-label">{tx(lang, "Paper's fine-tune", 'পেপারের ফাইন-টিউন')}</div><Bar value={paper.value[code][1]} max={100} series={3}>{link(paper.value[code][1])}</Bar></div>
            </div>
          );
        })}
      </div>
      <p className="bar-aside">{tx(lang, 'Every bar runs from 0% to 100% of the questions.', 'প্রতিটি বার ০% থেকে ১০০% প্রশ্নের স্কেলে আঁকা।')}</p>
      <figcaption>{sixTasksNote(lang, paper)}</figcaption>
      <details className="res-details"><summary>{tx(lang, 'Show these numbers as a table', 'এই সংখ্যাগুলো সারণি আকারে দেখুন')}</summary><SixTasksTable bare /></details>
    </figure>
  );
}

export function OtherParts() {
  const lang = useLang();
  const proof = fact('proof_run') as (Fact & { value: Record<string, number> }) | undefined;
  return (
    <ul className="res-parts">
      {fact('table_counting_accuracy') && (
        <li>
          <h3>{tx(lang, 'Counts from the building table', 'ভবন সারণি থেকে গণনা')}</h3>
          <p>{lang === 'bn'
            ? <>বেঞ্চমার্কের গণনা প্রশ্নে সঠিক উত্তর <Num id="table_counting_accuracy" />, যেখানে বেস ল্যাঙ্গুয়েজ মডেলের স্কোর <Num id="base_counting_accuracy" />। প্রায় এক-তৃতীয়াংশ: ভবন গণনা এখনো দুর্বল।</>
            : <><Num id="table_counting_accuracy" /> of the benchmark's counting questions answered right, against <Num id="base_counting_accuracy" /> for the base language model. About a third: building counts are still weak.</>}
            <Note id={LATER[4]} /></p>
          <Provenance id="table_counting_accuracy" />
        </li>
      )}
      {fact('hotspot_point_on_damage') && (
        <li>
          <h3>{tx(lang, 'The danger heatmap', 'ঝুঁকির হিটম্যাপ')}</h3>
          <p>{lang === 'bn'
            ? <>ঝুঁকিপূর্ণ অঞ্চলগুলোর <Num id="hotspot_point_on_damage" /> চিহ্নিত বিন্দু প্রকৃত ক্ষতিগ্রস্ত বা ধ্বংসপ্রাপ্ত ভবনের ২০ পিক্সেলের মধ্যে রয়েছে। আমাদের প্রতিবেদনে একে সারভাইভেবিলিটি হিটম্যাপ বলা হয়েছে।</>
            : <><Num id="hotspot_point_on_damage" /> of its hot spots have their marked point within 20 px of a building that is damaged or destroyed in the ground truth. Our reports call it the survivability heatmap.</>}</p>
          <Provenance id="hotspot_point_on_damage" />
        </li>
      )}
      {fact('guideline_retrieval') && (
        <li>
          <h3>{tx(lang, 'The offline guideline search', 'অফলাইন নির্দেশিকা অনুসন্ধান')}</h3>
          <p>{lang === 'bn'
            ? <>ইন্টারনেট ছাড়াই উদ্ধার নির্দেশিকা থেকে <Num id="guideline_retrieval" />টি পরীক্ষামূলক প্রশ্নের সঠিক উত্তর পাওয়া গেছে। পরীক্ষার আগে নির্ধারিত পাস মানদণ্ড ছিল ২৪।</>
            : <><Num id="guideline_retrieval" /> test questions answered from the response guidelines with no internet. 24 were needed to pass, a bar fixed before the test.</>}</p>
          <Provenance id="guideline_retrieval" />
        </li>
      )}
      {fact('field_model_size') && (
        <li>
          <h3>{tx(lang, 'The after-photo model in 8 bits', '৮-বিটে শুধু-পরের-ছবি মডেল')}</h3>
          <p>{lang === 'bn'
            ? <><Num id="field_model_size" />, সিপিইউ-তে প্রতি ছবিতে <Num id="field_model_cpu_time" />: পূর্ণ-নির্ভুলতা মডেলের চেয়ে <Num id="field_model_speedup" /> দ্রুত, ধ্বংসপ্রাপ্ত ভবনের IoU কমে মাত্র <Num id="field_model_iou_drop" />। নিজে পরীক্ষা করুন পৃষ্ঠায় এখন ৮-বিটে আগে-ও-পরের মডেলও (<Num id="pair_model_int8_size" />) চলে।</>
            : <><Num id="field_model_size" />, <Num id="field_model_cpu_time" /> per image on a CPU: <Num id="field_model_speedup" /> as fast as the full-precision model, for a destroyed-building IoU drop of <Num id="field_model_iou_drop" />. It reads only the after image. Try it now runs the before-and-after model in 8 bits instead (<Num id="pair_model_int8_size" />).</>}</p>
          <Provenance id="field_model_cpu_time" />
        </li>
      )}
      {proof && (
        <li>
          <h3>{tx(lang, 'The reports', 'প্রতিবেদনসমূহ')}</h3>
          <p>{lang === 'bn'
            ? `১১ নভেম্বর ইন্টারনেট বন্ধ অবস্থায় আমাদের ফাইন-টিউন করা ল্যাঙ্গুয়েজ মডেল ${proof.value.searches}টি নির্দেশিকা অনুসন্ধানের পর মোট ${proof.value.reports}টি প্রতিবেদন লিখেছে। এগুলো জাপানের ওয়াজিমার DisasTeller নমুনা ছবির ওপর, আমাদের স্যাটেলাইট জোড়ার ওপর নয়।`
            : `On 11 Nov our fine-tuned language model wrote all ${proof.value.reports} reports with the internet off, after ${proof.value.searches} guideline searches. They are about DisasTeller's sample photos from Wajima, Japan, not our satellite pairs, and their quality hasn't been judged yet.`}</p>
          <Provenance id="proof_run" />
        </li>
      )}
    </ul>
  );
}
