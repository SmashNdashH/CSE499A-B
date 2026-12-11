// About: what the system can't do yet, what is only an idea, who built it, and what it is built on.
import { FutureIdeas, Limitations } from '../components/AboutSections.tsx';
import { COURSE, TEAM_PROFILES } from '../site/shared.tsx';
import { COURSE_BN, UI, roleLabel, tx, useLang } from '../core/i18n.ts';

const CREDITS: [string, string, string][] = [
  ['DisasterM3', 'the dataset and benchmark of before-and-after satellite pairs that every result here is measured on', 'আগে-ও-পরের স্যাটেলাইট ছবির ডেটাসেট ও বেঞ্চমার্ক, যার ওপর এখানকার প্রতিটি ফলাফল পরিমাপ করা হয়েছে'],
  ['xBD', 'the building-damage dataset that most of DisasterM3\'s validation pairs come from', 'ভবন ক্ষতির ডেটাসেট, যেখান থেকে DisasterM3-এর বেশিরভাগ ভ্যালিডেশন জোড়া এসেছে'],
  ['Qwen2.5-VL', 'the language model we fine-tuned to read disaster images and write the reports', 'দুর্যোগের ছবি পড়া ও প্রতিবেদন লেখার জন্য আমাদের ফাইন-টিউন করা ল্যাঙ্গুয়েজ মডেল'],
  ['SAM 3', 'the model that outlines each building on the before photo in the find-then-grade method', 'খুঁজে-গ্রেড পদ্ধতিতে আগের ছবিতে প্রতিটি ভবনের সীমারেখা আঁকার মডেল'],
  ['DisasTeller', 'the published report system we rewired to run on our own model, offline', 'প্রকাশিত প্রতিবেদন ব্যবস্থা, যা আমরা আমাদের নিজের মডেলে অফলাইনে চালানোর উপযোগী করেছি'],
  ['ONNX Runtime Web', 'the engine that runs the 8-bit before-and-after model inside the visitor\'s browser', 'ইঞ্জিন যা ব্যবহারকারীর ব্রাউজারের ভেতরেই ৮-বিট আগে-ও-পরের মডেল চালায়'],
  ['OpenStreetMap', 'the street map under the damage outlines on Explore: map data © OpenStreetMap contributors (ODbL), cut from Protomaps\' build and drawn with MapLibre, stored with the site so it works offline', 'Explore-এ ক্ষতির রেখার নিচের রাস্তার মানচিত্র: মানচিত্রের তথ্য © ওপেনস্ট্রিটম্যাপ অবদানকারীরা (ODbL), প্রোটোম্যাপস থেকে নেওয়া এবং MapLibre দিয়ে আঁকা, সাইটের সাথেই রাখা তাই অফলাইনেও চলে'],
];

export default function About() {
  const lang = useLang();
  const t = UI[lang];
  return (
    <>
      <section className="a-section a-page" aria-labelledby="about-h1">
        <header className="p3-intro p3-glass">
          <h1 id="about-h1">{t.aboutTitle}</h1>
          <p className="a-lede">{t.aboutLede}</p>
        </header>
        <div className="a-panel"><Limitations /></div>
      </section>

      <section className="a-section" aria-labelledby="about-ideas">
        <h2 id="about-ideas">{t.aboutIdeas}</h2>
        <div className="a-panel"><FutureIdeas /></div>
      </section>

      <section className="a-section" aria-labelledby="about-team">
        <h2 id="about-team">{t.aboutTeam}</h2>
        <div className="a-panel">
          <ul className="p3-team">
            {TEAM_PROFILES.map((p) => (
              <li key={p.github}>
                <a className="p3-member" href={`https://github.com/${p.github}`} aria-label={`${p.name}, ${roleLabel(lang, p.role)}, on GitHub as ${p.github}`}>
                  <span className="p3-avatar"><img src={`/icons/team/${p.github}.webp`} alt="" width="96" height="96" loading="lazy" decoding="async" /></span>
                  <b>{p.name}</b>
                  <span className="p3-role">{roleLabel(lang, p.role)}</span>
                  <span className="p3-handle num">@{p.github}</span>
                </a>
              </li>
            ))}
          </ul>
          <p className="ws-note">{lang === 'bn' ? COURSE_BN : COURSE}.</p>
        </div>
      </section>

      <section className="a-section" aria-labelledby="about-credits">
        <h2 id="about-credits">{tx(lang, 'Built on', 'ভিত্তি প্রযুক্তি')}</h2>
        <div className="a-panel">
          <dl className="ideas">
            {CREDITS.map(([name, en, bn]) => <div key={name}><dt>{name}</dt><dd>{tx(lang, en, bn)}</dd></div>)}
          </dl>
        </div>
      </section>
    </>
  );
}
