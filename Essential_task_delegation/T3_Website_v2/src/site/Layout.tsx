// The frame every page shares (prototype 3): the 3D scene behind everything, the floating cockpit bar with the
// seven pages, the CAD INSPECT dock, and the footer with the decision-support line, the team and the credits.
import { Suspense, useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import '@fontsource-variable/plus-jakarta-sans';
import '@fontsource-variable/jetbrains-mono';
import './site.css';
import { damageVars } from '../core/palette.ts';
import { webglAvailable } from '../core/webgl.ts';
import { COURSE, DECISION_LINE, SITE_NAME, TEAM } from './shared.tsx';
import { CadInspect, SceneStats } from './CadInspect.tsx';
import { THEMES, sceneStore, setHome } from './sceneState.ts';

interface BeforeInstallPromptEvent extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

const PAGES = [
  ['/', 'Home'],
  ['/how', 'How it works'],
  ['/explore', 'Explore'],
  ['/try', 'Try it'],
  ['/results', 'Results'],
  ['/reports', 'Reports'],
  ['/about', 'About'],
] as const;

export function Layout() {
  const { pathname } = useLocation();
  const page = pathname === '/' ? 'home' : pathname.slice(1).split('/')[0];
  const [updateReg, setUpdateReg] = useState<ServiceWorkerRegistration | null>(null);
  const [installPrompt, setInstallPrompt] = useState<BeforeInstallPromptEvent | null>(null);
  const [gl] = useState(webglAvailable);
  const canvas = useRef<HTMLCanvasElement>(null), header = useRef<HTMLElement>(null);
  const theme = useSyncExternalStore(sceneStore.subscribe, () => sceneStore.get().theme);

  // A new page starts at its top, and keyboard and screen-reader users land on its content. The scene follows:
  // the city on Home, the contours elsewhere (a pulse marks the change).
  useEffect(() => {
    window.scrollTo(0, 0);
    document.documentElement.dataset.page = page;
    setHome(page === 'home');
  }, [page]);

  // The 3D library loads after the first paint; the page works (and keeps its colours) before and without it.
  useEffect(() => {
    if (!gl || !canvas.current) return;
    let stop: (() => void) | undefined, gone = false;
    void import('./scene.ts').then((m) => { if (!gone && canvas.current) stop = m.mountScene(canvas.current); });
    return () => { gone = true; stop?.(); };
  }, [gl]);

  // Pages start a fixed gap under the bar, whatever its height (it wraps on narrow screens).
  useEffect(() => {
    const el = header.current;
    if (!el) return;
    const ro = new ResizeObserver(() => document.documentElement.style.setProperty('--hdr-b', `${Math.round(el.getBoundingClientRect().bottom)}px`));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  useEffect(() => {
    const onUpdate = (e: Event) => setUpdateReg((e as CustomEvent<ServiceWorkerRegistration>).detail);
    const onInstall = (e: Event) => {
      e.preventDefault();
      setInstallPrompt(e as BeforeInstallPromptEvent);
    };
    const onInstalled = () => setInstallPrompt(null);
    window.addEventListener('sw-update-ready', onUpdate);
    window.addEventListener('beforeinstallprompt', onInstall);
    window.addEventListener('appinstalled', onInstalled);
    return () => {
      window.removeEventListener('sw-update-ready', onUpdate);
      window.removeEventListener('beforeinstallprompt', onInstall);
      window.removeEventListener('appinstalled', onInstalled);
    };
  }, []);

  const reloadToUpdate = () => {
    const waiting = updateReg?.waiting;
    if (!waiting) { window.location.reload(); return; }
    navigator.serviceWorker.addEventListener('controllerchange', () => window.location.reload(), { once: true });
    waiting.postMessage({ type: 'SKIP_WAITING' });
  };

  const installApp = async () => {
    if (!installPrompt) return;
    await installPrompt.prompt();
    await installPrompt.userChoice;
    setInstallPrompt(null);
  };

  return (
    <div className="dir dir-a" style={damageVars(THEMES[theme].light ? 'light' : 'dark')}>
      {gl && <canvas ref={canvas} className="scene-canvas" aria-hidden="true" />}
      <a className="skip" href="#main">Skip to the content</a>
      <header ref={header} className="cockpit p3-glass">
        <div className="hrow">
          <NavLink className="brand" to="/" end>{SITE_NAME}</NavLink>
          <span className="sub">Building damage from before-and-after satellite photos, offline</span>
          {gl && <SceneStats />}
          {(updateReg || installPrompt) && (
            <div className="a-pwa-pill" role="status">
              {updateReg && <button type="button" className="a-btn" onClick={reloadToUpdate} title="A new version of the app is ready">Reload to update</button>}
              {installPrompt && <button type="button" className="a-btn a-btn-quiet" onClick={installApp} title="Install this site as an offline app on your device">Install app</button>}
            </div>
          )}
        </div>
        <nav aria-label="Pages">
          {PAGES.map(([to, label]) => <NavLink key={to} to={to} end={to === '/'}>{label}</NavLink>)}
          <span className="org num">{COURSE}</span>
        </nav>
      </header>
      <main id="main">
        <Suspense fallback={<p className="a-section ws-note ws-loading">Loading the page.</p>}>
          <Outlet />
        </Suspense>
      </main>
      <footer className="team-footer">
        <p className="decision">{DECISION_LINE}</p>
        <p>{TEAM.join(', ')}</p>
        <p>{COURSE}</p>
        <p className="credits">Built on DisasterM3, xBD, Qwen2.5-VL, SAM 3, DisasTeller and ONNX Runtime Web.</p>
      </footer>
      <CadInspect page={page} />
    </div>
  );
}
