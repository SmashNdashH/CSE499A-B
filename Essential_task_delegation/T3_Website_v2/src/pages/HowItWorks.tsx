// How it works: the chain, told by scrolling. Each step names what does it and shows its own number.
import { ChainStory } from '../components/ChainStory.tsx';
import { UI, useLang } from '../core/i18n.ts';

export default function HowItWorks() {
  const t = UI[useLang()];
  return (
    <section className="a-section a-page" aria-labelledby="how-h1">
      <header className="p3-intro p3-glass">
        <h1 id="how-h1">{t.howTitle}</h1>
        <p className="a-lede">{t.howLede}</p>
      </header>
      <h2 className="sr-only">The seven steps</h2>
      <ChainStory palette="dark" />
    </section>
  );
}
