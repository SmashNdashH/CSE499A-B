// Results: the benchmark panel as charts, each with its table one click away. Each number links
// to its source and names the images it was measured on.
import { DamageMapChart, OtherParts, SixTasksChart } from '../components/ResultsTables.tsx';
import { IouGuide } from '../components/IouGuide.tsx';
import { UI, useLang } from '../core/i18n.ts';

export default function Results() {
  const t = UI[useLang()];
  return (
    <section className="a-section a-page" aria-labelledby="results-h1">
      <header className="p3-intro p3-glass">
        <h1 id="results-h1">{t.resultsTitle}</h1>
        <p className="a-lede">{t.resultsLede}</p>
      </header>
      <div className="a-panel"><IouGuide /></div>
      <div className="a-panel"><DamageMapChart /></div>
      <div className="a-panel"><SixTasksChart /></div>
      <div className="a-panel"><OtherParts /></div>
    </section>
  );
}
