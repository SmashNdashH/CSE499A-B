// What the offline guideline search returned for the report system's own fixed queries, during the
// proof run of 11 Nov (internet off). The passages are quoted word for word from the guideline index;
// nothing is computed from them, and they are not advice about the pair on the map.
// Data: public/guidelines/searches.json, built and checked by scripts/make-guidelines.ts.
import { useEffect, useState } from 'react';
import { sourceUrl } from '../core/facts.ts';
import { tx, useLang } from '../core/i18n.ts';

export interface Passage { id: string; doc: string; section: string; page_start: number; page_end: number; text: string }
export interface Search { order: number; query: string; report: string | null; passages: (Passage & { rank: number })[] }
export interface Citation { id: string; times: number; shown: boolean; passage: Passage | null }
export interface RunFile {
  run: string;
  index: string;
  searches: Search[];
  citations: Citation[];
  evidence: { verdict: string; rules: Record<string, boolean>; network_events: number; hosts: string[]; outside: string[]; gemini_modules_loaded: string[]; sources: string[] };
}

let cache: Promise<RunFile | null> | null = null;
const load = () => (cache ??= fetch('/guidelines/searches.json').then((r) => (r.ok ? r.json() : null)).catch(() => null));

/** The proof run's searches, citations and evidence: undefined while loading, null if the file is missing. */
export function useRunFile(): RunFile | null | undefined {
  const [file, setFile] = useState<RunFile | null | undefined>(undefined);
  useEffect(() => { let on = true; load().then((f) => { if (on) setFile(f); }); return () => { on = false; }; }, []);
  return file;
}

export const pages = (p: Passage) => (p.page_start === p.page_end ? `page ${p.page_start}` : `pages ${p.page_start} to ${p.page_end}`);

export function PassageQuote({ p }: { p: Passage }) {
  const lang = useLang();
  return (
    <>
      <blockquote>{p.text}</blockquote>
      <p className="ws-note">{tx(lang, 'Passage', 'অনুচ্ছেদ')} <span className="num">{p.id}</span>: {p.doc}, {pages(p)}.</p>
    </>
  );
}

/** With `report`, only the searches that fed that report's sections are offered. */
export function GuidelineSearch({ report }: { report?: string }) {
  const lang = useLang();
  const file = useRunFile();
  const [pick, setPick] = useState(0);
  if (file === undefined) return <p className="ws-note">{tx(lang, 'Loading the guideline passages.', 'নির্দেশিকার অনুচ্ছেদ লোড হচ্ছে।')}</p>;
  if (file === null) return <p className="ws-missing">{tx(lang, 'The guideline passages are missing from this build.', 'এই বিল্ডে নির্দেশিকার অনুচ্ছেদ অনুপস্থিত।')}</p>;
  const list = report ? file.searches.filter((s) => s.report === report) : file.searches;
  if (!list.length) return <p className="ws-note">{tx(lang, 'No guideline search ran for this report, so it was written without any guideline passage.', 'এই প্রতিবেদনের জন্য কোনো নির্দেশিকা অনুসন্ধান চলেনি, তাই এটি নির্দেশিকা ছাড়াই লেখা হয়েছে।')}</p>;
  const s = list[Math.min(pick, list.length - 1)];
  return (
    <div className="gs">
      {!report && (
        <p className="ws-note">
          {tx(lang,
            'These are the searches the report system ran on its own while writing the six offline reports (11 Nov, internet off), and the three passages the offline search returned for each, word for word. They are quotes from the guidelines, not advice about the pair on the map, and the first passage is not always the best answer.',
            'ছয়টি অফলাইন প্রতিবেদন (১১ নভে, ইন্টারনেট বন্ধ) লেখার সময় সিস্টেম নিজে যে অনুসন্ধানগুলো চালিয়েছিল এবং প্রতিটির জন্য অফলাইন সার্চ যে তিনটি অনুচ্ছেদ ফিরিয়ে দিয়েছে তা এখানে হুবহু দেখানো হলো। এগুলো নির্দেশিকার উদ্ধৃতি (ইংরেজি মূল পাঠ্য), মানচিত্রের ছবির জন্য সরাসরি পরামর্শ নয়।',
          )}
        </p>
      )}
      <label className="gs-pick">
        <span>{tx(lang, 'Search', 'অনুসন্ধান')} {report ? (lang === 'bn' ? `(${list.length}টি এই প্রতিবেদনে ব্যবহৃত)` : `(${list.length} fed this report)`) : ''}</span>
        <select value={Math.min(pick, list.length - 1)} onChange={(e) => setPick(Number(e.target.value))}>
          {list.map((x, i) => <option key={x.order} value={i}>{x.query}</option>)}
        </select>
      </label>
      <ol className="gs-results" aria-live="polite">
        {s.passages.map((p) => (
          <li key={p.id}>
            <details open={p.rank === 1}>
              <summary><span className="num">{p.rank}.</span> {p.doc}, {pages(p)}<small>{p.section}</small></summary>
              <PassageQuote p={p} />
            </details>
          </li>
        ))}
      </ol>
      <p className="ws-note">{tx(lang, 'Sources:', 'উৎস:')} <a href={sourceUrl(file.run)}>{tx(lang, "the run's log", 'রানের লগ')}</a> {tx(lang, 'and', 'এবং')} <a href={sourceUrl(file.index)}>{tx(lang, 'the guideline index', 'নির্দেশিকা সূচি')}</a>.</p>
    </div>
  );
}
