// The frame every page shares (prototype 3): the 3D scene behind everything, the floating cockpit bar with the
// seven pages, the CAD INSPECT dock, and the footer with the decision-support line, the team and the credits.
import { Suspense, useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import '@fontsource-variable/plus-jakarta-sans';
import '@fontsource-variable/jetbrains-mono';
import '@fontsource-variable/noto-sans-bengali';
import './site.css';
import { damageVars } from '../core/palette.ts';
import { COURSE_BN, UI, langStore, tx, useLang } from '../core/i18n.ts';
import { webglAvailable } from '../core/webgl.ts';
import { COURSE, SITE_NAME, TEAM } from './shared.tsx';
import { BrandMark } from './BrandMark.tsx';
import { CadInspect, SceneStats } from './CadInspect.tsx';
import { THEMES, sceneStore, setHome } from './sceneState.ts';

interface BeforeInstallPromptEvent extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

const PAGE_ROUTES = ['/', '/how', '/explore', '/try', '/results', '/reports', '/about'] as const;

export function Layout() {
  const { pathname } = useLocation();
  const page = pathname === '/' ? 'home' : pathname.slice(1).split('/')[0];
  const lang = useLang();
  const t = UI[lang];
  const [updateReg, setUpdateReg] = useState<ServiceWorkerRegistration | null>(null);
  const [installPrompt, setInstallPrompt] = useState<BeforeInstallPromptEvent | null>(null);
  const [gl] = useState(webglAvailable);
  const canvas = useRef<HTMLCanvasElement>(null), header = useRef<HTMLElement>(null), nav = useRef<HTMLElement>(null);
  const theme = useSyncExternalStore(sceneStore.subscribe, () => sceneStore.get().theme);

  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  // A new page starts at its top, and keyboard and screen-reader users land on its content. The scene follows:
  // the city on Home, the contours elsewhere (a pulse marks the change). On phones, keep the active tab in view.
  useEffect(() => {
    window.scrollTo(0, 0);
    document.documentElement.dataset.page = page;
    setHome(page === 'home');
    const activeLink = nav.current?.querySelector<HTMLElement>('a.active, a[aria-current="page"]');
    if (activeLink && nav.current && nav.current.scrollWidth > nav.current.clientWidth + 1) {
      activeLink.scrollIntoView({ inline: 'center', block: 'nearest' });
    }
  }, [page, lang]);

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
    const sync = () => document.documentElement.style.setProperty('--hdr-b', `${Math.round(el.getBoundingClientRect().bottom)}px`);
    sync();
    const ro = new ResizeObserver(sync);
    ro.observe(el, { box: 'border-box' });
    window.addEventListener('resize', sync);
    void document.fonts?.ready.then(sync);
    return () => {
      ro.disconnect();
      window.removeEventListener('resize', sync);
    };
  }, [lang, installPrompt, updateReg]);

  // The bar tucks away once the page is scrolled past it. It comes back while the pointer is over its place, while
  // keyboard focus is inside it, and, on touch screens (no hover), when the reader scrolls back up.
  useEffect(() => {
    const el = header.current;
    if (!el) return;
    const hover = window.matchMedia('(hover: hover) and (pointer: fine)');
    let lastY = window.scrollY, over = false;
    const update = () => {
      // clamped, so a phone's elastic overscroll at the top or bottom doesn't count as scrolling up
      const y = Math.max(0, Math.min(window.scrollY, document.documentElement.scrollHeight - window.innerHeight));
      const up = y < lastY;
      lastY = y;
      // keyboard focus only: a nav link clicked with the mouse keeps focus after the page changes and would pin the bar
      const show = y <= el.offsetHeight || over || !!el.querySelector(':focus-visible') || (!hover.matches && up);
      el.toggleAttribute('data-tucked', !show);
    };
    const onMove = (e: PointerEvent) => {
      const now = e.clientY <= el.offsetTop + el.offsetHeight + 8;     // the bar's own place, even while it is tucked
      if (now !== over) { over = now; update(); }
    };
    const onLeave = () => { if (over) { over = false; update(); } };
    const onFocus = () => requestAnimationFrame(update);
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('pointermove', onMove, { passive: true });
    document.documentElement.addEventListener('pointerleave', onLeave);
    el.addEventListener('focusin', onFocus);
    el.addEventListener('focusout', onFocus);
    update();
    return () => {
      window.removeEventListener('scroll', update);
      window.removeEventListener('pointermove', onMove);
      document.documentElement.removeEventListener('pointerleave', onLeave);
      el.removeEventListener('focusin', onFocus);
      el.removeEventListener('focusout', onFocus);
    };
  }, [page]);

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
      <a className="skip" href="#main">{t.skip}</a>
      <header ref={header} className="cockpit p3-glass">
        <div className="hrow">
          <NavLink className="brand" to="/" end><BrandMark size={24} /><span>{SITE_NAME}</span></NavLink>
          <span className="sub">{t.subtitle}</span>
          {gl && <SceneStats />}
          <div className="lang-switch" role="group" aria-label={t.langLabel}>
            <button type="button" lang="en" aria-pressed={lang === 'en'} className={lang === 'en' ? 'is-on' : undefined} onClick={() => langStore.set('en')}>EN</button>
            <button type="button" lang="bn" aria-pressed={lang === 'bn'} className={lang === 'bn' ? 'is-on' : undefined} onClick={() => langStore.set('bn')}>বাংলা</button>
          </div>
          {(updateReg || installPrompt) && (
            <div className="a-pwa-pill" role="status">
              {updateReg && <button type="button" className="a-btn" onClick={reloadToUpdate} title="A new version of the app is ready">{t.reloadUpdate}</button>}
              {installPrompt && <button type="button" className="a-btn a-btn-quiet" onClick={installApp} title="Install this site as an offline app on your device">{t.installApp}</button>}
            </div>
          )}
        </div>
        <nav ref={nav} aria-label={t.navLabel}>
          {PAGE_ROUTES.map((to) => <NavLink key={to} to={to} end={to === '/'}>{t.pages[to]}</NavLink>)}
          <span className="org num">{lang === 'bn' ? COURSE_BN : COURSE}</span>
        </nav>
        {t.machineNote && <p className="lang-note">{t.machineNote}</p>}
      </header>
      <main id="main">
        <Suspense fallback={<p className="a-section ws-note ws-loading">{tx(lang, 'Loading the page.', 'পৃষ্ঠা লোড হচ্ছে।')}</p>}>
          <Outlet />
        </Suspense>
      </main>
      <footer className="team-footer">
        <p className="decision">{t.decisionLine}</p>
        <p>{TEAM.join(', ')}</p>
        <p>{lang === 'bn' ? COURSE_BN : COURSE}</p>
        <p className="credits">{tx(lang, 'Built on DisasterM3, xBD, Qwen2.5-VL, SAM 3, DisasTeller and ONNX Runtime Web.', 'ভিত্তি প্রযুক্তি: DisasterM3, xBD, Qwen2.5-VL, SAM 3, DisasTeller এবং ONNX Runtime Web।')}</p>
      </footer>
      <CadInspect page={page} />
    </div>
  );
}
