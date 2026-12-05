// The frame every page shares: the header with the seven pages, and the footer with the
// decision-support line, the team and the credits.
import { Suspense, useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import '@fontsource-variable/plus-jakarta-sans';
import '@fontsource-variable/jetbrains-mono';
// Prototype 2's three candidate headline faces (4 Dec): only the chosen look's stays.
import '@fontsource-variable/bricolage-grotesque';
import '@fontsource-variable/unbounded';
import '@fontsource/instrument-serif';
import '@fontsource/instrument-serif/400-italic.css';
import './site.css';
import { damageVars } from '../core/palette.ts';
import { HeroBackground } from './HeroBackground.tsx';
import { COURSE, DECISION_LINE, SITE_NAME, TEAM } from './shared.tsx';

interface BeforeInstallPromptEvent extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

const PAGES = [
  ['/how', 'How it works'],
  ['/explore', 'Explore'],
  ['/try', 'Try it'],
  ['/results', 'Results'],
  ['/reports', 'Reports'],
  ['/about', 'About'],
] as const;

export function Layout() {
  const { pathname } = useLocation();
  const [updateReg, setUpdateReg] = useState<ServiceWorkerRegistration | null>(null);
  const [installPrompt, setInstallPrompt] = useState<BeforeInstallPromptEvent | null>(null);

  // A new page starts at its top, and keyboard and screen-reader users land on its content.
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);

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
    <div className="dir dir-a" style={damageVars('dark')}>
      {/* On the home page the 3D scene is the only moving background, so the two never compete. */}
      {pathname !== '/' && <HeroBackground quiet />}
      <a className="skip" href="#main">Skip to the content</a>
      <header className="a-bar">
        <NavLink className="a-name" to="/" end>{SITE_NAME}</NavLink>
        <nav aria-label="Pages">
          {PAGES.map(([to, label]) => <NavLink key={to} to={to}>{label}</NavLink>)}
        </nav>
        {(updateReg || installPrompt) && (
          <div className="a-pwa-pill" role="status">
            {updateReg && <button type="button" className="a-btn" onClick={reloadToUpdate} title="A new version of the app is ready">Reload to update</button>}
            {installPrompt && <button type="button" className="a-btn a-btn-quiet" onClick={installApp} title="Install this site as an offline app on your device">Install app</button>}
          </div>
        )}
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
        <p className="credits">Built on DisasterM3, xBD, Qwen2.5-VL, SAM 3, DisasTeller and ONNX Runtime Web. The building map's workspace began as Aryan Sami's prototype.</p>
      </footer>
    </div>
  );
}
