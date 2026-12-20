// Home (prototype 3): the headline over the point-cloud city of a real gallery map, then six stages that the camera
// flies through as the page scrolls (src/site/scene.ts reads the [data-scene-stage] sections). Every number comes
// from the facts file, each linked to the results file it comes from, or from the building table of the map shown.
import { useState, useSyncExternalStore, type KeyboardEvent, type MouseEvent, type ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { DECISION_LINE } from '../site/shared.tsx';
import { IouHelp } from '../components/IouHelp.tsx';
import { COURSE_BN, UI, classLabel, tx, useLang } from '../core/i18n.ts';
import { fact, sourceUrl } from '../core/facts.ts';
import { SECTORS, sceneStore, setScene } from '../site/sceneState.ts';
import { CLASS_IDS } from '../types/disaster.ts';

const GITHUB = 'https://github.com/SmashNdashH/CSE499A-B';

/** The hero's down arrow (the original hero's square button): the camera back on its scroll path, a smooth scroll to
 *  stage 01, then focus on its heading. A link, so it also works without script; scroll promises where supported. */
async function toFirstStage(e: MouseEvent<HTMLAnchorElement>) {
  const heading = document.getElementById('stage-01');
  if (!heading) return;
  e.preventDefault();
  setScene({ rig: 'scroll' });
  const smooth = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  await heading.closest('section')?.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto', block: 'start' });
  heading.focus({ preventScroll: true });
}

/** Who it is for, inside the hero: each audience gets its own sentence and its own way in. */
const AUDIENCES = [
  { id: 'coordinator', tab: 'Rescue coordinator', tabBn: 'উদ্ধার সমন্বয়কারী', to: '/explore', cta: 'Open the building map', ctaBn: 'ভবন মানচিত্র খুলুন',
    text: 'Two satellite photos in. A building-by-building damage map, the counts and where to search first out, on a laptop with no internet.',
    textBn: 'দুটি স্যাটেলাইট ছবি দিন। প্রতিটি ভবনের ক্ষতির মানচিত্র, সংখ্যা এবং কোথায় আগে খুঁজতে হবে তা বের হবে ইন্টারনেট ছাড়াই ল্যাপটপে।' },
  { id: 'team', tab: 'Search team', tabBn: 'অনুসন্ধান দল', to: '/try', cta: 'Try it on your photos', ctaBn: 'নিজের ছবিতে পরীক্ষা করুন',
    text: 'The map, the hot spots and every building\'s facts in a phone-sized browser, ready before you lose signal.',
    textBn: 'মানচিত্র, ঝুঁকিপূর্ণ অঞ্চল এবং প্রতিটি ভবনের তথ্য ফোন-আকারের ব্রাউজারেই প্রস্তুত থাকে, নেটওয়ার্ক চলে যাওয়ার আগেই।' },
  { id: 'planner', tab: 'Planner', tabBn: 'পরিকল্পনাকারী', to: '/reports', cta: 'Read the reports', ctaBn: 'প্রতিবেদন পড়ুন',
    text: 'Six reports written offline by our own model, every number checked against the map and every citation a real guideline passage.',
    textBn: 'আমাদের নিজের মডেলে অফলাইনে লেখা ছয়টি প্রতিবেদন, যার প্রতিটি সংখ্যা মানচিত্রের সাথে যাচাই করা এবং প্রতিটি উদ্ধৃতি বাস্তব নির্দেশিকা থেকে নেওয়া।' },
] as const;

/** A fact's value as a link to its source file; nothing when the fact isn't in this build. */
function Num({ id, children }: { id: string; children?: ReactNode }) {
  const f = fact(id);
  if (!f) return null;
  return <a className="p3-big num" href={sourceUrl(f.source)} title={`${f.measures}. Measured on: ${f.image_set}.`}>{children ?? f.display}</a>;
}

function Hero() {
  const lang = useLang();
  const t = UI[lang];
  const [active, setActive] = useState(0);
  const a = AUDIENCES[active];
  const score = fact('test_c4_destroyed_iou');
  const onKey = (e: KeyboardEvent) => {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    e.preventDefault();
    const next = (active + (e.key === 'ArrowRight' ? 1 : AUDIENCES.length - 1)) % AUDIENCES.length;
    setActive(next);
    document.getElementById(`who-tab-${next}`)?.focus();
  };
  return (
    <section className="p3-hero" data-scene-stage aria-labelledby="home-h1">
      <div className="p3-hero-inner">
        {score && (
          <a className="p3-pill" href={sourceUrl(score.source)}>
            <i>{tx(lang, 'New', 'নতুন')}</i>
            {lang === 'bn'
              ? <>ক্ষতির মানচিত্র: <b>{score.display}</b> ধ্বংসপ্রাপ্ত ভবনের ওভারল্যাপ (২,০০৭ অদেখা পরীক্ষামূলক জোড়ায়)</>
              : <>Damage map: <b>{score.display}</b> destroyed-building overlap on {score.image_set}</>}
          </a>
        )}
        {score && <IouHelp />}
        <h1 id="home-h1">{t.homeHeroA} <em className="p3-grad">{t.homeHeroB}</em></h1>
        <div className="p3-who" role="tablist" aria-label={tx(lang, 'Who it is for', 'কার জন্য তৈরি')} onKeyDown={onKey}>
          {AUDIENCES.map((x, i) => (
            <button key={x.id} id={`who-tab-${i}`} type="button" role="tab" aria-selected={i === active} aria-controls="who-panel"
              tabIndex={i === active ? 0 : -1} className={i === active ? 'is-on' : undefined} onClick={() => setActive(i)}>{tx(lang, x.tab, x.tabBn)}</button>
          ))}
        </div>
        <div id="who-panel" role="tabpanel" aria-labelledby={`who-tab-${active}`}>
          <p className="p3-lead">{tx(lang, a.text, a.textBn)}</p>
          <div className="p3-cta">
            <Link className="p3-btn solid" to={a.to}>{tx(lang, a.cta, a.ctaBn)}</Link>
            <Link className="p3-btn" to="/how">{tx(lang, 'See how it works', 'কীভাবে কাজ করে দেখুন')}</Link>
            <a className="p3-sq" href="#stage-01" onClick={toFirstStage} aria-label={tx(lang, 'Scroll to the first stage', 'প্রথম ধাপে স্ক্রল করুন')}
              title={tx(lang, 'Scroll to the first stage', 'প্রথম ধাপে স্ক্রল করুন')}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <line x1="12" y1="5" x2="12" y2="19" /><polyline points="19 12 12 19 5 12" />
              </svg>
            </a>
          </div>
        </div>
        <p className="p3-hint" aria-hidden="true">
          <span className="p3-hint-pointer">{tx(lang, 'Move the cursor to rebuild the city as it stood before · scroll to fly through · click for a scan pulse', 'কার্সার সরিয়ে দুর্যোগের আগের শহর দেখুন · স্ক্রল করে উড়ে দেখুন · ক্লিক করে স্ক্যান পালস দিন')}</span>
          <span className="p3-hint-touch">{tx(lang, 'Scroll to fly through the damaged city · tap for a scan pulse', 'স্ক্রল করে ক্ষতিগ্রস্ত শহর দেখুন · ট্যাপ করে স্ক্যান পালস দিন')}</span>
        </p>
      </div>
    </section>
  );
}

function Stage({ n, kick, title, right, children }: { n: string; kick: ReactNode; title: string; right?: boolean; children: ReactNode }) {
  return (
    <section className={`p3-stage${right ? ' right' : ''}`} data-scene-stage aria-labelledby={`stage-${n}`}>
      <div className="p3-card p3-glass">
        <div className="p3-kick">{n} · {kick}</div>
        <h2 id={`stage-${n}`} tabIndex={-1}>{title}</h2>
        {children}
      </div>
    </section>
  );
}

function Stages() {
  const lang = useLang();
  const sector = useSyncExternalStore(sceneStore.subscribe, () => sceneStore.get().sector);
  const t = useSyncExternalStore(sceneStore.subscribeTelemetry, sceneStore.getTelemetry);
  const turkeyUnet = fact('test_turkey_destroyed_iou')?.display.split(' against ')[0];
  const turkeyHybrid = fact('test_c4_turkey_destroyed_iou');
  const wrong = fact('report_number_check_ten'), checked = fact('report_numbers_checked_ten');
  const gpt = fact('vlm_mean_gpt41'), size = fact('pair_model_int8_size'), time = fact('browser_time');
  const sectorLabel = lang === 'bn'
    ? ({ wildfire: 'সান্তা রোসা দাবানল', tsunami: 'পালু সুনামি', quake: 'তুরস্ক ভূমিকম্প' }[sector])
    : SECTORS[sector].name;
  return (
    <>
      <Stage n="01" kick={<>{tx(lang, 'Two photos in', 'দুটি ছবি ইনপুট')} · {sectorLabel}</>} title={tx(lang, 'The same place, before and after', 'একই জায়গা, আগে এবং পরে')} right>
        <p>{tx(lang,
          'Aftermap reads two free satellite photos of the same place. Behind this card, the scan sweep passes over a real map from our gallery, building by building: each one drops from how it stood to what the model saw after.',
          'Aftermap একই জায়গার দুটি মুক্ত স্যাটেলাইট ছবি পড়ে। এই কার্ডের পেছনে স্ক্যান সুইপ আমাদের গ্যালারির বাস্তব মানচিত্রের ওপর দিয়ে ভবন ধরে ধরে যায়: প্রতিটি ভবন আগের অবস্থা থেকে মডেল পরের ছবিতে যা দেখেছে তাতে নেমে আসে।',
        )}</p>
        {t.buildings > 0 && (
          <div className="p3-row3">
            {CLASS_IDS.map((c) => (
              <div key={c}><b className="num">{t.counts[c]}</b><span><span className={`swatch swatch-${c}`} />{classLabel(lang, c)}</span></div>
            ))}
          </div>
        )}
      </Stage>
      <Stage n="02" kick={tx(lang, 'The hybrid map', 'হাইব্রিড মানচিত্র')} title={tx(lang, 'Each photo goes to the model that reads it best', 'প্রতিটি ছবি সেই মডেলে যায় যা এটি সবচেয়ে ভালো পড়ে')}>
        <p>{tx(lang,
          'A U-Net reads both photos at once, and for sharper photos SAM 3 outlines every building before three graders mark each one.',
          'একটি U-Net দুটি ছবি একসাথে পড়ে, আর বেশি স্পষ্ট ছবির জন্য SAM 3 প্রতিটি ভবনের সীমারেখা আঁকে এবং তিনটি গ্রেডার প্রতিটি ভবনের ক্ষতির মাত্রা নির্ধারণ করে।',
        )}</p>
        <Num id="test_c4_destroyed_iou" /><small>{tx(lang, 'destroyed-building overlap on 2,007 unseen test pairs', '২,০০৭ অদেখা পরীক্ষামূলক জোড়ায় ধ্বংসপ্রাপ্ত ভবনের ওভারল্যাপ (IoU)')}<IouHelp /></small>
        {turkeyUnet && turkeyHybrid && (
          <p>{lang === 'bn'
            ? `তুরস্ক ভূমিকম্পে, যেখানে শুধু আগে-ও-পরের মডেল ${turkeyUnet} পায়, সেখানে হাইব্রিড মানচিত্র ${turkeyHybrid.display} পায়।`
            : `On the Turkey earthquake, where the before-and-after model alone reaches ${turkeyUnet}, the hybrid map reaches ${turkeyHybrid.display}.`}</p>
        )}
      </Stage>
      <Stage n="03" kick={tx(lang, 'Seen from above', 'ওপর থেকে দেখা')} title={tx(lang, 'One row per building, with counts you can check', 'প্রতি ভবনের জন্য একটি সারি, যাচাইযোগ্য সংখ্যাসহ')} right>
        <p>{tx(lang,
          'The map becomes a table of every building: its class, its size and its distance to the nearest destroyed one. Every count comes with a likely range.',
          'মানচিত্রটি প্রতিটি ভবনের একটি সারণিতে পরিণত হয়: এর শ্রেণি, আয়তন এবং নিকটতম ধ্বংসপ্রাপ্ত ভবন থেকে দূরত্ব। প্রতিটি সংখ্যার সাথে একটি সম্ভাব্য পরিসর থাকে।',
        )}</p>
        <Num id="count_range_cover_destroyed" /><small>{tx(lang, 'of test photos with the true count of destroyed buildings inside the range', 'পরীক্ষামূলক ছবিতে ধ্বংসপ্রাপ্ত ভবনের প্রকৃত সংখ্যা সম্ভাব্য পরিসরের ভেতরে ছিল')}</small>
      </Stage>
      <Stage n="04" kick={tx(lang, 'Questions, on a laptop', 'ল্যাপটপে প্রশ্নোত্তর')} title={tx(lang, 'A small model that answers questions about the scene', 'একটি ছোট মডেল যা দৃশ্য সম্পর্কে প্রশ্নের উত্তর দেয়')}>
        <p>{tx(lang,
          'Our 3B vision-language model answers questions about a scene and is small enough for a laptop with no graphics card.',
          'আমাদের 3B ভিশন-ল্যাঙ্গুয়েজ মডেল দৃশ্য সম্পর্কে প্রশ্নের উত্তর দেয় এবং এটি এত ছোট যে গ্রাফিক্স কার্ড ছাড়াই ল্যাপটপে চলে।',
        )}</p>
        <Num id="vlm_mean_ours_3b_4bit" /><small>{lang === 'bn'
          ? <>DisasterM3-এর ছয়টি প্রশ্ন-কাজে স্কোর{gpt && `; GPT-4.1-এর স্কোর ${gpt.display}`}</>
          : <>on DisasterM3's six question tasks{gpt && `; GPT-4.1 scores ${gpt.display}`}</>}</small>
      </Stage>
      <Stage n="05" kick={tx(lang, 'Reports, internet off', 'ইন্টারনেট ছাড়াই প্রতিবেদন')} title={tx(lang, 'Six reports for six teams, every number checked', 'ছয় দলের জন্য ছয়টি প্রতিবেদন, প্রতিটি সংখ্যা যাচাইকৃত')} right>
        <p>{tx(lang,
          "Written offline from the map's facts and three international guideline books, with every number checked by code while it is written.",
          'মানচিত্রের তথ্য ও তিনটি আন্তর্জাতিক নির্দেশিকা বই থেকে অফলাইনে লেখা, আর লেখার সময়ই কোড দিয়ে প্রতিটি সংখ্যা যাচাই করা হয়।',
        )}</p>
        {wrong && checked && <><Num id="report_number_check_ten">{wrong.display} {tx(lang, 'of', '/')} {checked.display}</Num><small>{tx(lang, 'numbers wrong in 60 reports on ten disasters', '১০টি দুর্যোগের ৬০টি প্রতিবেদনে ভুল সংখ্যা')}</small></>}
      </Stage>
      <Stage n="06" kick={tx(lang, 'Where the network is down', 'নেটওয়ার্ক না থাকলেও')} title={tx(lang, 'Runs in a browser, keeps working offline', 'ব্রাউজারেই চলে, অফলাইনেও কাজ করে')}>
        <p>{lang === 'bn'
          ? `${size?.display ?? 'ছোট'} মানচিত্র মডেলটি কোনো আপলোড ছাড়াই ব্রাউজারের ভেতর চলে${time ? `, প্রথম বারের পর প্রতিটি ছবিতে ${time.display}` : ''}, এবং সাইটটি অ্যাপ হিসেবে ইনস্টল করা যায়।`
          : `The ${size?.display ?? 'small'} map model runs inside the browser with nothing uploaded${time ? `, in ${time.display} a photo after the first run` : ''}, and the site installs as an app.`}</p>
        <p>{lang === 'bn' ? UI.bn.decisionLine : DECISION_LINE}</p>
        <div className="p3-cta">
          <Link className="p3-btn solid" to="/try">{tx(lang, 'Try it on your photos', 'নিজের ছবিতে পরীক্ষা করুন')}</Link>
          <Link className="p3-btn" to="/results">{tx(lang, 'See the results', 'ফলাফল দেখুন')}</Link>
        </div>
      </Stage>
    </>
  );
}

/** Where it runs, with and without the internet. Pictures are screenshots of this site (the live site, 20 Dec). */
const DEVICES = [
  { kind: 'laptop', name: 'Laptop', nameBn: 'ল্যাপটপ', shot: '/showcase/explore_laptop_20dec.jpg', alt: 'The building map on a laptop screen',
    online: 'Installs from the browser as an app.', onlineBn: 'ব্রাউজার থেকে অ্যাপ হিসেবে ইনস্টল হয়।',
    offline: 'Every page and the in-browser damage model keep working; with the local helper also the full map and answers.',
    offlineBn: 'সব পৃষ্ঠা ও ব্রাউজারের ক্ষতি মডেল কাজ করে; স্থানীয় হেল্পার থাকলে পূর্ণ মানচিত্র ও প্রশ্নোত্তরও চলে।' },
  { kind: 'phone', name: 'Phone', nameBn: 'ফোন', shot: '/showcase/explore_phone_20dec.jpg', alt: 'The building map on a phone screen',
    online: 'Opens like any website.', onlineBn: 'যেকোনো ওয়েবসাইটের মতোই খোলে।',
    offline: 'Pages already visited keep working. The in-browser model is not yet tested on a real phone.',
    offlineBn: 'আগে খোলা পৃষ্ঠাগুলো অফলাইনেও কাজ করে। ব্রাউজার মডেলটি এখনো বাস্তব ফোনে পরীক্ষিত নয়।' },
  { kind: 'browser', name: 'Any browser', nameBn: 'যেকোনো ব্রাউজার', shot: '/showcase/tryit_result_20dec.jpg', alt: 'Try it with the damage map of a gallery pair',
    online: 'Try it on your own photo pair: nothing is uploaded.', onlineBn: 'নিজের ছবির জোড়ায় পরীক্ষা করুন: কোনো ছবি আপলোড হয় না।',
    offline: 'After one visit, Try it runs from the stored copy of the model.', offlineBn: 'একবার ভিজিট করার পর মডেলের সংরক্ষিত কপি দিয়েই অফলাইনে চলে।' },
] as const;

const NEXT = [
  ['/how', 'See how it works', 'কীভাবে কাজ করে দেখুন', 'Scroll through the seven steps on one real pair of photos.', 'একটি বাস্তব ছবির জোড়ায় সাতটি ধাপ স্ক্রল করে দেখুন।'],
  ['/explore', 'Click a building', 'যেকোনো ভবনে ক্লিক করুন', 'Every outline on the map is one row of a table, with its class, size and distances.', 'মানচিত্রের প্রতিটি সীমারেখা একটি সারণির সারি, যেখানে শ্রেণি, আয়তন ও দূরত্ব আছে।'],
  ['/try', 'Run it on your own photos', 'নিজের ছবিতে চালান', 'The before-and-after model, in 8 bits, runs inside your browser. Your photos never leave your device.', '৮-বিট আগে-ও-পরের মডেলটি আপনার ব্রাউজারেই চলে। কোনো ছবি ডিভাইসের বাইরে যায় না।'],
  ['/results', 'Check the numbers', 'সংখ্যাগুলো যাচাই করুন', 'Each number links to the results file it comes from.', 'প্রতিটি সংখ্যার সাথে তার মূল ফলাফল ফাইলের লিংক যুক্ত আছে।'],
] as const;

export default function Home() {
  const lang = useLang();
  return (
    <>
      <Hero />
      <Stages />
      <div className="p3-after">
        <section className="p3-glass" aria-labelledby="home-where">
          <h2 id="home-where">{tx(lang, 'Where it runs', 'কোথায় চলে')}</h2>
          <ul className="devices">
            {DEVICES.map((d) => (
              <li key={d.kind} className={`device device-${d.kind}`}>
                <div className="device-frame"><img src={d.shot} alt={d.alt} loading="lazy" decoding="async" /></div>
                <h3>{tx(lang, d.name, d.nameBn)}</h3>
                <dl>
                  <div><dt>{tx(lang, 'Online', 'অনলাইন')}</dt><dd>{tx(lang, d.online, d.onlineBn)}</dd></div>
                  <div><dt>{tx(lang, 'Offline', 'অফলাইন')}</dt><dd>{tx(lang, d.offline, d.offlineBn)}</dd></div>
                </dl>
              </li>
            ))}
          </ul>
        </section>
        <section className="p3-glass" aria-labelledby="home-next">
          <h2 id="home-next">{tx(lang, 'Where to go from here', 'এরপর কোথায় যাবেন')}</h2>
          <ul className="a-next">
            {NEXT.map(([to, title, titleBn, text, textBn]) => (
              <li key={to}><Link to={to}>{tx(lang, title, titleBn)}</Link><span>{tx(lang, text, textBn)}</span></li>
            ))}
          </ul>
          <p className="a-lede" style={{ margin: '18px 0 0' }}>
            {lang === 'bn'
              ? <>তৈরি: {COURSE_BN} · <a href={GITHUB}>GitHub-এ কোড</a></>
              : <>Built at North South University, CSE499B, Group 5 · <a href={GITHUB}>Code on GitHub</a></>}
          </p>
        </section>
      </div>
    </>
  );
}
