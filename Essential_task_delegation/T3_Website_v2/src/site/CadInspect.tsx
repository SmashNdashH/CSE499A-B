// CAD INSPECT: the bottom-right control dock (its look copied from the Alder & Stone page, 9 Dec mockup). Every
// control of the 3D scene and the page's colours lives here, grouped: scene, colours, map, camera and motion.
import { useState, useSyncExternalStore, type ReactNode } from 'react';
import { tx, useLang } from '../core/i18n.ts';
import { PALETTES, PROBES, PROBE_NAMES, SECTORS, THEMES, pulse, sceneStore, setScan, setScene, type SceneState } from './sceneState.ts';

const useScene = () => useSyncExternalStore(sceneStore.subscribe, sceneStore.get);
const useTelemetry = () => useSyncExternalStore(sceneStore.subscribeTelemetry, sceneStore.getTelemetry);

function Btn({ on, onClick, children, title }: { on?: boolean; onClick: () => void; children: ReactNode; title?: string }) {
  return <button type="button" className={`cad-btn${on ? ' active' : ''}`} aria-pressed={on} onClick={onClick} title={title}>{children}</button>;
}

function Slider({ id, label, value, min, max, step, show, onChange }: { id: string; label: string; value: number; min: number; max: number; step: number; show: string; onChange: (v: number) => void }) {
  return (
    <>
      <div className="cad-head"><label htmlFor={id}>{label}</label><span className="cad-val">{show}</span></div>
      <input id={id} className="cad-slider" type="range" min={min} max={max} step={step} value={value} onChange={(e) => onChange(+e.target.value)} />
    </>
  );
}

const LAYERS: [keyof SceneState['layers'], string, string][] = [
  ['lines', 'Wireframes', 'ওয়্যারফ্রেম'],
  ['points', 'Point scan', 'পয়েন্ট স্ক্যান'],
  ['fill', 'X-ray fill', 'এক্স-রে ফিল'],
  ['sweep', 'Scan sweep', 'স্ক্যান সুইপ'],
];

function Panel() {
  const s = useScene(), t = useTelemetry(), lang = useLang();
  const themeNames: Record<keyof typeof THEMES, string> = lang === 'bn'
    ? { obsidian: 'অবসিডিয়ান', gavy: 'নেভি-গোল্ড', blueprint: 'ব্লুপ্রিন্ট', paper: 'পেপার' }
    : { obsidian: THEMES.obsidian.name, gavy: THEMES.gavy.name, blueprint: THEMES.blueprint.name, paper: THEMES.paper.name };
  const sectorNames: Record<keyof typeof SECTORS, string> = lang === 'bn'
    ? { wildfire: 'দাবানল', quake: 'ভূমিকম্প', tsunami: 'সুনামি' }
    : { wildfire: 'Wildfire', quake: 'Quake', tsunami: 'Tsunami' };
  const probeNames = lang === 'bn' ? ['আগে-পরের প্রোব', 'তাপ তরঙ্গ', 'বন্ধ'] : PROBE_NAMES;
  return (
    <div id="cad-panel" className="cad-panel">
      <div className="cad-cat">{tx(lang, 'Scene', 'দৃশ্য')}</div>
      <div className="cad-sec">
        <div className="cad-grid-2">
          <Btn on={s.paused} onClick={() => setScene({ paused: !s.paused })}>{s.paused ? tx(lang, 'Play scene', 'দৃশ্য চালু') : tx(lang, 'Pause scene', 'দৃশ্য স্থির')}</Btn>
          <Btn onClick={() => pulse()}>{tx(lang, 'Scan pulse', 'স্ক্যান পালস')}</Btn>
          <Btn on={s.sweep} onClick={() => setScene({ sweep: !s.sweep })}>{tx(lang, 'Sweep', 'সুইপ')}</Btn>
          <Btn on={s.grid} onClick={() => setScene({ grid: !s.grid })}>{tx(lang, '+ Grid', '+ গ্রিড')}</Btn>
        </div>
      </div>

      <div className="cad-cat">{tx(lang, 'Colours', 'রং')}</div>
      <div className="cad-sec boxed">
        <div className="cad-head"><span>{tx(lang, 'Page colorway', 'পৃষ্ঠার থিম')}</span><span className="cad-val">{themeNames[s.theme]}</span></div>
        <div className="cad-grid-2">
          {(Object.keys(THEMES) as (keyof typeof THEMES)[]).map((k) => (
            <Btn key={k} on={s.theme === k} onClick={() => setScene({ theme: k })} title={k === 'gavy' ? 'Navy and gold' : undefined}>
              <s style={{ background: THEMES[k].bg }} />{themeNames[k]}
            </Btn>
          ))}
        </div>
      </div>
      <div className="cad-sec boxed">
        <div className="cad-head"><span>{tx(lang, 'Contour palette', 'কনট্যুর প্যালেট')}</span><span className="cad-val">{PALETTES[s.palette].name}</span></div>
        <div className="cad-grid-3">
          {(Object.keys(PALETTES) as (keyof typeof PALETTES)[]).map((k) => (
            <Btn key={k} on={s.palette === k} onClick={() => setScene({ palette: k })}><i style={{ background: PALETTES[k].ui }} />{PALETTES[k].name.split(' ')[1]}</Btn>
          ))}
        </div>
      </div>

      <div className="cad-cat">{tx(lang, 'Map', 'মানচিত্র')}</div>
      <div className="cad-sec">
        <div className="cad-head"><span>{tx(lang, 'Terrain & sector', 'এলাকা ও দুর্যোগ')}</span><span className="cad-val">{lang === 'bn' ? sectorNames[s.sector] : SECTORS[s.sector].name}</span></div>
        <div className="cad-grid-3">
          {(Object.keys(SECTORS) as (keyof typeof SECTORS)[]).map((k) => <Btn key={k} on={s.sector === k} onClick={() => setScene({ sector: k })}>{sectorNames[k]}</Btn>)}
        </div>
        <Slider id="cad-ba" label={tx(lang, 'Before / after scan', 'আগে / পরে স্ক্যান')} value={Math.round(t.scan * 100)} min={0} max={100} step={1} show={`${Math.round(t.scan * 100)}%`} onChange={(v) => setScan(v / 100)} />
      </div>
      <div className="cad-sec">
        <div className="cad-head"><span>{tx(lang, 'Pointer probe', 'পয়েন্টার প্রোব')}</span><span className="cad-val">{probeNames[s.probe]}</span></div>
        <div className="cad-grid-3">{PROBES.map((p, i) => <Btn key={p} on={s.probe === i} onClick={() => setScene({ probe: i as 0 | 1 | 2 })}>{lang === 'bn' ? ['উত্থান', 'তরঙ্গ', 'বন্ধ'][i] : p}</Btn>)}</div>
      </div>
      <div className="cad-sec">
        <div className="cad-head"><span>{tx(lang, 'Render layers', 'রেন্ডার স্তর')}</span></div>
        <div className="cad-grid-2">{LAYERS.map(([k, en, bn]) => <Btn key={k} on={s.layers[k]} onClick={() => setScene({ layers: { ...s.layers, [k]: !s.layers[k] } })}>{tx(lang, en, bn)}</Btn>)}</div>
      </div>

      <div className="cad-cat">{tx(lang, 'Camera & motion', 'ক্যামেরা ও গতি')}</div>
      <div className="cad-sec">
        <div className="cad-head"><span>{tx(lang, 'Camera rig', 'ক্যামেরা মোড')}</span></div>
        <div className="cad-grid-2">
          <Btn on={s.rig === 'scroll'} onClick={() => setScene({ rig: 'scroll' })}>{tx(lang, 'Scroll choreo', 'স্ক্রল পথ')}</Btn>
          <Btn on={s.rig === 'orbit'} onClick={() => setScene({ rig: 'orbit' })} title={tx(lang, 'On Home: drag to turn the city, right-drag to pan, wheel or pinch to zoom', 'হোমে: ড্র্যাগ করে ঘোরান, জুম করুন')}>{tx(lang, 'Free orbit', 'ফ্রি অরবিট')}</Btn>
        </div>
        <Slider id="cad-size" label={tx(lang, 'Point size', 'পয়েন্টের আকার')} value={s.size} min={1.2} max={4.5} step={0.1} show={s.size.toFixed(1)} onChange={(v) => setScene({ size: v })} />
        <Slider id="cad-par" label={tx(lang, 'Parallax', 'প্যারালাক্স')} value={s.parallax} min={0} max={2} step={0.1} show={`${s.parallax.toFixed(1)}x`} onChange={(v) => setScene({ parallax: v })} />
        <Slider id="cad-speed" label={tx(lang, 'Scan speed', 'স্ক্যানের গতি')} value={s.scanSpeed} min={0} max={2.5} step={0.1} show={`${s.scanSpeed.toFixed(1)}x`} onChange={(v) => setScene({ scanSpeed: v })} />
      </div>
      <div className="cad-sec">
        <Slider id="cad-cont" label={tx(lang, 'Contours', 'কনট্যুর রেখা')} value={s.contours} min={12} max={30} step={1} show={String(s.contours)} onChange={(v) => setScene({ contours: v })} />
        <Slider id="cad-drift" label={tx(lang, 'Drift', 'মৃদু চলাচল')} value={s.drift} min={0} max={0.4} step={0.01} show={s.drift.toFixed(2)} onChange={(v) => setScene({ drift: v })} />
        <Slider id="cad-opa" label={tx(lang, 'Panel opacity', 'প্যানেলের স্বচ্ছতা')} value={s.opacity} min={52} max={96} step={2} show={`${s.opacity}%`} onChange={(v) => setScene({ opacity: v })} />
      </div>
      <div className="cad-sec">
        <div className="cad-telemetry">
          <div>FPS: <strong>{t.fps}</strong></div><div>CALLS: <strong>{t.calls}</strong></div>
          <div>LINES: <strong>{t.lines.toLocaleString()}</strong></div><div>POINTS: <strong>{t.points.toLocaleString()}</strong></div>
        </div>
      </div>
    </div>
  );
}

export function CadInspect({ page }: { page: string }) {
  const [open, setOpen] = useState(false);
  const t = useTelemetry(), lang = useLang();
  return (
    <aside className="cad-dock" aria-label={tx(lang, 'Scene and colour controls', 'দৃশ্য ও রঙের নিয়ন্ত্রণ')}>
      {open && <Panel />}
      <button type="button" className="cad-pill" aria-label={tx(lang, 'Scene and colour controls (CAD Inspect)', 'দৃশ্য ও রঙের নিয়ন্ত্রণ (ক্যাড ইন্সপেক্ট)')} aria-expanded={open} aria-controls="cad-panel" onClick={() => setOpen(!open)}>
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="square" aria-hidden="true">
          <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
          <polyline points="3.27 6.96 12 12.01 20.73 6.96" /><line x1="12" y1="22.08" x2="12" y2="12" />
        </svg>
        <span className="cad-label">{tx(lang, 'CAD INSPECT', 'দৃশ্য নিয়ন্ত্রণ')}</span>
        <span className="cad-stage-tag">{page === 'home' ? t.stage : page.toUpperCase()}</span>
      </button>
    </aside>
  );
}

/** The header's live numbers: frames a second and the buildings of the map in the scene. */
export function SceneStats() {
  const t = useTelemetry(), lang = useLang();
  return <span className="hstats num" aria-hidden="true">{t.fps} fps · {t.buildings} {tx(lang, 'buildings', 'ভবন')}</span>;
}
