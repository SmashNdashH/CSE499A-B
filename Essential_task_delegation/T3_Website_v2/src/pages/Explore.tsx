// Explore: the interactive proof. Every building of a pair, drawn from its outline, with its facts.
import { Workspace } from '../components/Workspace.tsx';
import { UI, useLang } from '../core/i18n.ts';

export default function Explore() {
  const t = UI[useLang()];
  return (
    <section className="a-section a-page" aria-labelledby="explore-h1">
      <header className="p3-intro p3-glass">
        <h1 id="explore-h1">{t.exploreTitle}</h1>
        <p className="a-lede">{t.exploreLede}</p>
      </header>
      <h2 className="sr-only">The building map</h2>
      <Workspace palette="dark" />
    </section>
  );
}
