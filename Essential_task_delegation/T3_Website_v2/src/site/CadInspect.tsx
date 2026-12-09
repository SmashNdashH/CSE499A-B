// CAD INSPECT: the bottom-right control dock (its look copied from the Alder & Stone page, 9 Dec mockup). Every
// control of the 3D scene and the page's colours lives here, grouped: scene, colours, map, camera and motion.
import { useState, useSyncExternalStore, type ReactNode } from 'react';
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

const LAYERS: [keyof SceneState['layers'], string][] = [['lines', 'Wireframes'], ['points', 'Point scan'], ['fill', 'X-ray fill'], ['sweep', 'Scan sweep']];

function Panel() {
  const s = useScene(), t = useTelemetry();
  return (
    <div id="cad-panel" className="cad-panel">
      <div className="cad-cat">Scene</div>
      <div className="cad-sec">
        <div className="cad-grid-2">
          <Btn on={s.paused} onClick={() => setScene({ paused: !s.paused })}>{s.paused ? 'Play scene' : 'Pause scene'}</Btn>
          <Btn onClick={() => pulse()}>Scan pulse</Btn>
          <Btn on={s.sweep} onClick={() => setScene({ sweep: !s.sweep })}>Sweep</Btn>
          <Btn on={s.grid} onClick={() => setScene({ grid: !s.grid })}>+ Grid</Btn>
        </div>
      </div>

      <div className="cad-cat">Colours</div>
      <div className="cad-sec boxed">
        <div className="cad-head"><span>Page colorway</span><span className="cad-val">{THEMES[s.theme].name}</span></div>
        <div className="cad-grid-2">
          {(Object.keys(THEMES) as (keyof typeof THEMES)[]).map((k) => (
            <Btn key={k} on={s.theme === k} onClick={() => setScene({ theme: k })} title={k === 'gavy' ? 'Navy and gold' : undefined}>
              <s style={{ background: THEMES[k].bg }} />{THEMES[k].name}
            </Btn>
          ))}
        </div>
      </div>
      <div className="cad-sec boxed">
        <div className="cad-head"><span>Contour palette</span><span className="cad-val">{PALETTES[s.palette].name}</span></div>
        <div className="cad-grid-3">
          {(Object.keys(PALETTES) as (keyof typeof PALETTES)[]).map((k) => (
            <Btn key={k} on={s.palette === k} onClick={() => setScene({ palette: k })}><i style={{ background: PALETTES[k].ui }} />{PALETTES[k].name.split(' ')[1]}</Btn>
          ))}
        </div>
      </div>

      <div className="cad-cat">Map</div>
      <div className="cad-sec">
        <div className="cad-head"><span>Terrain &amp; sector</span><span className="cad-val">{SECTORS[s.sector].name}</span></div>
        <div className="cad-grid-3">
          {(Object.keys(SECTORS) as (keyof typeof SECTORS)[]).map((k) => <Btn key={k} on={s.sector === k} onClick={() => setScene({ sector: k })}>{k === 'quake' ? 'Quake' : k[0].toUpperCase() + k.slice(1)}</Btn>)}
        </div>
        <Slider id="cad-ba" label="Before / after scan" value={Math.round(t.scan * 100)} min={0} max={100} step={1} show={`${Math.round(t.scan * 100)}%`} onChange={(v) => setScan(v / 100)} />
      </div>
      <div className="cad-sec">
        <div className="cad-head"><span>Pointer probe</span><span className="cad-val">{PROBE_NAMES[s.probe]}</span></div>
        <div className="cad-grid-3">{PROBES.map((p, i) => <Btn key={p} on={s.probe === i} onClick={() => setScene({ probe: i as 0 | 1 | 2 })}>{p}</Btn>)}</div>
      </div>
      <div className="cad-sec">
        <div className="cad-head"><span>Render layers</span></div>
        <div className="cad-grid-2">{LAYERS.map(([k, label]) => <Btn key={k} on={s.layers[k]} onClick={() => setScene({ layers: { ...s.layers, [k]: !s.layers[k] } })}>{label}</Btn>)}</div>
      </div>

      <div className="cad-cat">Camera &amp; motion</div>
      <div className="cad-sec">
        <div className="cad-head"><span>Camera rig</span></div>
        <div className="cad-grid-2">
          <Btn on={s.rig === 'scroll'} onClick={() => setScene({ rig: 'scroll' })}>Scroll choreo</Btn>
          <Btn on={s.rig === 'orbit'} onClick={() => setScene({ rig: 'orbit' })} title="On Home: drag to turn the city, right-drag to pan, wheel or pinch to zoom">Free orbit</Btn>
        </div>
        <Slider id="cad-size" label="Point size" value={s.size} min={1.2} max={4.5} step={0.1} show={s.size.toFixed(1)} onChange={(v) => setScene({ size: v })} />
        <Slider id="cad-par" label="Parallax" value={s.parallax} min={0} max={2} step={0.1} show={`${s.parallax.toFixed(1)}x`} onChange={(v) => setScene({ parallax: v })} />
        <Slider id="cad-speed" label="Scan speed" value={s.scanSpeed} min={0} max={2.5} step={0.1} show={`${s.scanSpeed.toFixed(1)}x`} onChange={(v) => setScene({ scanSpeed: v })} />
      </div>
      <div className="cad-sec">
        <Slider id="cad-cont" label="Contours" value={s.contours} min={12} max={30} step={1} show={String(s.contours)} onChange={(v) => setScene({ contours: v })} />
        <Slider id="cad-drift" label="Drift" value={s.drift} min={0} max={0.4} step={0.01} show={s.drift.toFixed(2)} onChange={(v) => setScene({ drift: v })} />
        <Slider id="cad-opa" label="Panel opacity" value={s.opacity} min={52} max={96} step={2} show={`${s.opacity}%`} onChange={(v) => setScene({ opacity: v })} />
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
  const t = useTelemetry();
  return (
    <aside className="cad-dock" aria-label="Scene and colour controls">
      {open && <Panel />}
      <button type="button" className="cad-pill" aria-label="Scene and colour controls (CAD Inspect)" aria-expanded={open} aria-controls="cad-panel" onClick={() => setOpen(!open)}>
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="square" aria-hidden="true">
          <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
          <polyline points="3.27 6.96 12 12.01 20.73 6.96" /><line x1="12" y1="22.08" x2="12" y2="12" />
        </svg>
        <span className="cad-label">CAD INSPECT</span>
        <span className="cad-stage-tag">{page === 'home' ? t.stage : page.toUpperCase()}</span>
      </button>
    </aside>
  );
}

/** The header's live numbers: frames a second and the buildings of the map in the scene. */
export function SceneStats() {
  const t = useTelemetry();
  return <span className="hstats num" aria-hidden="true">{t.fps} fps · {t.buildings} buildings</span>;
}
