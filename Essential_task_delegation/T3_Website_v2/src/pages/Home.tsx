// Home (prototype 3): the headline over the point-cloud city of a real gallery map, then six stages that the camera
// flies through as the page scrolls (src/site/scene.ts reads the [data-scene-stage] sections). Every number comes
// from the facts file, each linked to the results file it comes from, or from the building table of the map shown.
import { useState, useSyncExternalStore, type KeyboardEvent, type ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { DECISION_LINE } from '../site/shared.tsx';
import { UI, useLang } from '../core/i18n.ts';
import { fact, sourceUrl } from '../core/facts.ts';
import { SECTORS, sceneStore } from '../site/sceneState.ts';
import { CLASS_IDS, CLASS_NAMES } from '../types/disaster.ts';

const GITHUB = 'https://github.com/SmashNdashH/CSE499A-B';

/** Who it is for, inside the hero: each audience gets its own sentence and its own way in. */
const AUDIENCES = [
  { id: 'coordinator', tab: 'Rescue coordinator', to: '/explore', cta: 'Open the building map',
    text: 'Two satellite photos in. A building-by-building damage map, the counts and where to search first out, on a laptop with no internet.' },
  { id: 'team', tab: 'Search team', to: '/try', cta: 'Try it on your photos',
    text: 'The map, the hot spots and every building\'s facts in a phone-sized browser, ready before you lose signal.' },
  { id: 'planner', tab: 'Planner', to: '/reports', cta: 'Read the reports',
    text: 'Six reports written offline by our own model, every number checked against the map and every citation a real guideline passage.' },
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
            <i>New</i>Damage map: <b>{score.display}</b> on {score.image_set}
          </a>
        )}
        <h1 id="home-h1">{t.homeHeroA} <em className="p3-grad">{t.homeHeroB}</em></h1>
        <div className="p3-who" role="tablist" aria-label="Who it is for" onKeyDown={onKey}>
          {AUDIENCES.map((x, i) => (
            <button key={x.id} id={`who-tab-${i}`} type="button" role="tab" aria-selected={i === active} aria-controls="who-panel"
              tabIndex={i === active ? 0 : -1} className={i === active ? 'is-on' : undefined} onClick={() => setActive(i)}>{x.tab}</button>
          ))}
        </div>
        <div id="who-panel" role="tabpanel" aria-labelledby={`who-tab-${active}`}>
          <p className="p3-lead">{a.text}</p>
          <div className="p3-cta">
            <Link className="p3-btn solid" to={a.to}>{a.cta}</Link>
            <Link className="p3-btn" to="/how">See how it works</Link>
          </div>
        </div>
        <p className="p3-hint" aria-hidden="true">
          <span className="p3-hint-pointer">Move the cursor to rebuild the city as it stood before · scroll to fly through · click for a scan pulse</span>
          <span className="p3-hint-touch">Scroll to fly through the damaged city · tap for a scan pulse</span>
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
        <h2 id={`stage-${n}`}>{title}</h2>
        {children}
      </div>
    </section>
  );
}

function Stages() {
  const sector = useSyncExternalStore(sceneStore.subscribe, () => sceneStore.get().sector);
  const t = useSyncExternalStore(sceneStore.subscribeTelemetry, sceneStore.getTelemetry);
  const turkeyUnet = fact('test_turkey_destroyed_iou')?.display.split(' against ')[0];
  const turkeyHybrid = fact('test_c4_turkey_destroyed_iou');
  const wrong = fact('report_number_check_ten'), checked = fact('report_numbers_checked_ten');
  const gpt = fact('vlm_mean_gpt41'), size = fact('pair_model_int8_size'), time = fact('browser_time');
  return (
    <>
      <Stage n="01" kick={<>Two photos in · {SECTORS[sector].name}</>} title="The same place, before and after" right>
        <p>Aftermap reads two free satellite photos of the same place. Behind this card, the scan sweep passes over a real map from our gallery, building by building: each one drops from how it stood to what the model saw after.</p>
        {t.buildings > 0 && (
          <div className="p3-row3">
            {CLASS_IDS.map((c) => (
              <div key={c}><b className="num">{t.counts[c]}</b><span><span className={`swatch swatch-${c}`} />{CLASS_NAMES[c]}</span></div>
            ))}
          </div>
        )}
      </Stage>
      <Stage n="02" kick="The hybrid map" title="Each photo goes to the model that reads it best">
        <p>A U-Net reads both photos at once, and for sharper photos SAM 3 outlines every building before three graders mark each one.</p>
        <Num id="test_c4_destroyed_iou" /><small>destroyed-building overlap on 2,007 unseen test pairs</small>
        {turkeyUnet && turkeyHybrid && <p>On the Turkey earthquake, where the before-and-after model alone reaches {turkeyUnet}, the hybrid map reaches {turkeyHybrid.display}.</p>}
      </Stage>
      <Stage n="03" kick="Seen from above" title="One row per building, with counts you can check" right>
        <p>The map becomes a table of every building: its class, its size and its distance to the nearest destroyed one. Every count comes with a likely range.</p>
        <Num id="count_range_cover_destroyed" /><small>of test photos with the true count of destroyed buildings inside the range</small>
      </Stage>
      <Stage n="04" kick="Questions, on a laptop" title="A small model that answers questions about the scene">
        <p>Our 3B vision-language model answers questions about a scene and is small enough for a laptop with no graphics card.</p>
        <Num id="vlm_mean_ours_3b_4bit" /><small>on DisasterM3's six question tasks{gpt && `; GPT-4.1 scores ${gpt.display}`}</small>
      </Stage>
      <Stage n="05" kick="Reports, internet off" title="Six reports for six teams, every number checked" right>
        <p>Written offline from the map's facts and three international guideline books, with every number checked by code while it is written.</p>
        {wrong && checked && <><Num id="report_number_check_ten">{wrong.display} of {checked.display}</Num><small>numbers wrong in 60 reports on ten disasters</small></>}
      </Stage>
      <Stage n="06" kick="Where the network is down" title="Runs in a browser, keeps working offline">
        <p>The {size?.display ?? 'small'} map model runs inside the browser with nothing uploaded{time && `, in ${time.display} a photo after the first run`}, and the site installs as an app.</p>
        <p>{DECISION_LINE}</p>
        <div className="p3-cta">
          <Link className="p3-btn solid" to="/try">Try it on your photos</Link>
          <Link className="p3-btn" to="/results">See the results</Link>
        </div>
      </Stage>
    </>
  );
}

/** Where it runs, with and without the internet. Pictures are screenshots of this site. */
const DEVICES = [
  { kind: 'laptop', name: 'Laptop', shot: '/showcase/explore_desktop.jpg', alt: 'The building map on a laptop screen',
    online: 'Installs from the browser as an app.', offline: 'Every page and the in-browser damage model keep working; with the local helper also the full map and answers.' },
  { kind: 'phone', name: 'Phone', shot: '/showcase/explore_phone.jpg', alt: 'The building map on a phone screen',
    online: 'Opens like any website.', offline: 'Pages already visited keep working. The in-browser model is not yet tested on a real phone.' },
  { kind: 'browser', name: 'Any browser', shot: '/showcase/tryit_desktop.jpg', alt: 'Try it with the damage map of a gallery pair',
    online: 'Try it on your own photo pair: nothing is uploaded.', offline: 'After one visit, Try it runs from the stored copy of the model.' },
] as const;

const NEXT = [
  ['/how', 'See how it works', 'Scroll through the seven steps on one real pair of photos.'],
  ['/explore', 'Click a building', 'Every outline on the map is one row of a table, with its class, size and distances.'],
  ['/try', 'Run it on your own photos', 'The before-and-after model, in 8 bits, runs inside your browser. Your photos never leave your device.'],
  ['/results', 'Check the numbers', 'Each number links to the results file it comes from.'],
] as const;

export default function Home() {
  return (
    <>
      <Hero />
      <Stages />
      <div className="p3-after">
        <section className="p3-glass" aria-labelledby="home-where">
          <h2 id="home-where">Where it runs</h2>
          <ul className="devices">
            {DEVICES.map((d) => (
              <li key={d.kind} className={`device device-${d.kind}`}>
                <div className="device-frame"><img src={d.shot} alt={d.alt} loading="lazy" decoding="async" /></div>
                <h3>{d.name}</h3>
                <dl>
                  <div><dt>Online</dt><dd>{d.online}</dd></div>
                  <div><dt>Offline</dt><dd>{d.offline}</dd></div>
                </dl>
              </li>
            ))}
          </ul>
        </section>
        <section className="p3-glass" aria-labelledby="home-next">
          <h2 id="home-next">Where to go from here</h2>
          <ul className="a-next">
            {NEXT.map(([to, title, text]) => (
              <li key={to}><Link to={to}>{title}</Link><span>{text}</span></li>
            ))}
          </ul>
          <p className="a-lede" style={{ margin: '18px 0 0' }}>Built at North South University, CSE499B, Group 5 · <a href={GITHUB}>Code on GitHub</a></p>
        </section>
      </div>
    </>
  );
}
