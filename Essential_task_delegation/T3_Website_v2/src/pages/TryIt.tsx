// Try it: the 8-bit before-and-after model, run on the visitor's own photos inside their browser.
import { TryItRunner } from '../components/TryItRunner.tsx';
import { UI, useLang } from '../core/i18n.ts';

export default function TryIt() {
  const t = UI[useLang()];
  return (
    <section className="a-section a-page" aria-labelledby="try-h1">
      <header className="p3-intro p3-glass">
        <h1 id="try-h1">{t.tryTitle}</h1>
        <p className="a-lede">{t.tryLede}</p>
        <p className="ws-note">{t.tryNote}</p>
      </header>
      <TryItRunner />
    </section>
  );
}
