// Home: the opening is the 3D night scene of one real gallery pair, with the headline, the three audiences and the
// way in over it. Every number comes from the facts file. Three candidate looks ("?look=a|b|c", 4 Dec) are kept
// side by side until one is chosen: A night operations, B signal, C field report.
import { lazy, Suspense, useEffect, useState, type KeyboardEvent } from 'react';
import { Link } from 'react-router-dom';
import { DECISION_LINE, HeroPair } from '../site/shared.tsx';
import { useGalleryIndex, useMethodData } from '../core/useGallery.ts';
import { fact, sourceUrl } from '../core/facts.ts';
import { webglAvailable } from '../core/webgl.ts';

const HeroScene3D = lazy(() => import('../components/HeroScene3D.tsx'));
const GITHUB = 'https://github.com/SmashNdashH/CSE499A-B';

type Look = 'a' | 'b' | 'c';
function useLook(): Look {
  const q = new URLSearchParams(window.location.search).get('look');
  const look: Look = q === 'b' || q === 'c' ? q : 'a';
  useEffect(() => {
    const root = document.documentElement;
    root.dataset.look = look;
    root.dataset.page = 'home';
    return () => { delete root.dataset.look; delete root.dataset.page; };
  }, [look]);
  return look;
}

/** The opening scene: the hero pair in 3D, or the flat slider when there is no WebGL or no data. */
function OpeningScene() {
  const index = useGalleryIndex();
  const pair = index?.pairs.find((p) => p.info.hero) ?? index?.pairs.find((p) => p.has_after) ?? index?.pairs[0] ?? null;
  const method = pair?.methods[0] ?? null;
  const state = useMethodData(pair?.id ?? null, method?.id ?? null);
  const [gl] = useState(webglAvailable);
  if (!gl || !pair || state.status === 'missing') return <div className="scene3d-flat"><HeroPair palette="dark" /></div>;
  if (state.status !== 'ready') return <div className="scene3d scene3d-loading" aria-busy="true" />;
  return (
    <Suspense fallback={<div className="scene3d scene3d-loading" aria-busy="true" />}>
      <HeroScene3D pair={pair} buildings={state.data.buildings} hotspots={state.data.hotspots} />
    </Suspense>
  );
}

/** Who it is for, inside the hero: each audience gets its own sentence and its own way in. */
const AUDIENCES = [
  { id: 'coordinator', tab: 'Rescue coordinator', to: '/explore', cta: 'Open the building map',
    text: 'Two satellite photos in. A building-by-building damage map, the counts and where to search first out, on a laptop with no internet.' },
  { id: 'team', tab: 'Search team', to: '/try', cta: 'Try it on your photos',
    text: 'The map, the hot spots and every building\'s facts in a phone-sized browser, ready before you lose signal.' },
  { id: 'planner', tab: 'Planner', to: '/reports', cta: 'Read the reports',
    text: 'Six reports written offline by our own model, every number checked against the map and every citation a real guideline passage.' },
] as const;

function Hero({ look }: { look: Look }) {
  const [active, setActive] = useState(0);
  const a = AUDIENCES[active];
  const score = fact('test_c4_destroyed_iou');
  const onKey = (e: KeyboardEvent) => {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    e.preventDefault();
    const next = (active + (e.key === 'ArrowRight' ? 1 : AUDIENCES.length - 1)) % AUDIENCES.length;
    setActive(next);
    document.getElementById(`hx-tab-${next}`)?.focus();
  };
  return (
    <section className={`hx hx-${look}`} aria-labelledby="home-h1">
      <div className="hx-scene"><OpeningScene /></div>
      <div className="hx-copy">
        {score && (
          <a className="hx-badge" href={sourceUrl(score.source)}>
            <span className="hx-badge-tag">New</span>
            Damage map: <b className="num">{score.display}</b> on 2,007 unseen test pairs
          </a>
        )}
        <h1 id="home-h1">See what a disaster did, <em>building by building.</em></h1>
        <div className="hx-tabs" role="tablist" aria-label="Who it is for" onKeyDown={onKey}>
          {AUDIENCES.map((x, i) => (
            <button key={x.id} id={`hx-tab-${i}`} type="button" role="tab" aria-selected={i === active} aria-controls="hx-panel"
              tabIndex={i === active ? 0 : -1} className={i === active ? 'is-on' : undefined} onClick={() => setActive(i)}>{x.tab}</button>
          ))}
        </div>
        <div id="hx-panel" role="tabpanel" aria-labelledby={`hx-tab-${active}`} className="hx-panel">
          <p className="hx-sub">{a.text}</p>
          <div className="hx-ctas">
            <Link className="hx-btn hx-btn-main" to={a.to}>{a.cta}</Link>
            <Link className="hx-btn hx-btn-quiet" to="/how">See how it works</Link>
          </div>
        </div>
        <ul className="hx-trust" aria-label="Where it comes from">
          <li>Built at North South University</li>
          <li>CSE499B, Group 5</li>
          <li><a href={GITHUB}>Code on GitHub</a></li>
        </ul>
        <p className="hx-decision">{DECISION_LINE}</p>
      </div>
    </section>
  );
}

/** Four numbers, each linked to the results file it comes from. A missing fact drops its tile. */
const STATS = [
  ['test_c4_destroyed_iou', 'destroyed-building overlap (IoU) on 2,007 unseen test pairs; the goal was 0.30'],
  ['report_number_check_ten', 'wrong, unsourced or misused numbers in 60 reports on ten disasters, written with the internet off'],
  ['pair_model_int8_size', 'the damage model that runs inside your browser, in 8 bits'],
  ['browser_time', 'per photo in the browser after the first run, with nothing uploaded'],
] as const;

function StatsBand() {
  const tiles = STATS.map(([id, label]) => ({ id, label, f: fact(id) })).filter((t) => t.f);
  if (!tiles.length) return null;
  return (
    <section className="stats-band" aria-label="The system in four numbers">
      <ul>
        {tiles.map(({ id, label, f }) => (
          <li key={id}>
            <a className="num stats-value" href={sourceUrl(f!.source)} title={`${f!.measures}. Measured on: ${f!.image_set}.`}>{f!.display}</a>
            <span>{label}</span>
          </li>
        ))}
      </ul>
    </section>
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

function DeviceShowcase() {
  return (
    <section className="a-section" aria-labelledby="home-where">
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
  );
}

const NEXT = [
  ['/how', 'See how it works', 'Scroll through the seven steps on one real pair of photos.'],
  ['/explore', 'Click a building', 'Every outline on the map is one row of a table, with its class, size and distances.'],
  ['/try', 'Run it on your own photos', 'The before-and-after model, in 8 bits, runs inside your browser. Your photos never leave your device.'],
  ['/results', 'Check the numbers', 'Each number links to the results file it comes from.'],
] as const;

export default function Home() {
  const look = useLook();
  return (
    <>
      <Hero look={look} />
      <StatsBand />
      <DeviceShowcase />
      <section className="a-section" aria-labelledby="home-next">
        <h2 id="home-next">Where to go from here</h2>
        <ul className="a-next">
          {NEXT.map(([to, title, text]) => (
            <li key={to}><Link to={to}>{title}</Link><span>{text}</span></li>
          ))}
        </ul>
      </section>
    </>
  );
}
