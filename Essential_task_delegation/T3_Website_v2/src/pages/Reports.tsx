// Reports: the six offline reports, the evidence that the run stayed offline, and the grounding:
// which guideline searches fed each report, and each citation beside the passage it names.
import { useState } from 'react';
import { sourceUrl } from '../core/facts.ts';
import { REPORTS } from '../core/reportNotes.ts';
import { ReportCaveats, ReportsBody } from '../components/DisasTellerReportsModal.tsx';
import { GuidelineSearch, PassageQuote, useRunFile } from '../components/GuidelineSearch.tsx';
import { OurReports } from '../components/OurReports.tsx';
import { UI, reportTabLabel, tx, useLang } from '../core/i18n.ts';

export default function Reports() {
  const lang = useLang();
  const t = UI[lang];
  const [tab, setTab] = useState(0);
  const run = useRunFile();
  const [file, name] = REPORTS[tab];
  const rName = reportTabLabel(lang, file, name);
  return (
    <>
      <section className="a-section a-page" aria-labelledby="reports-h1">
        <header className="p3-intro p3-glass">
          <h1 id="reports-h1">{t.reportsTitle}</h1>
          <p className="a-lede">{t.reportsLede}</p>
        </header>
      </section>

      <section className="a-section" aria-labelledby="reports-ours">
        <h2 id="reports-ours">{tx(lang, "Our system's reports on two unseen test pairs", 'দুটি অদেখা পরীক্ষামূলক জোড়ায় আমাদের সিস্টেমের প্রতিবেদন')}</h2>
        <div className="a-panel"><OurReports /></div>
      </section>

      <section className="a-section" aria-labelledby="reports-proof-run">
        <h2 id="reports-proof-run">{tx(lang, "The first offline run (11 Nov), on DisasTeller's sample photos", 'প্রথম অফলাইন রান (১১ নভে), DisasTeller-এর নমুনা ছবিতে')}</h2>
        <div className="a-panel"><ReportCaveats /></div>
      </section>

      <section className="a-section" aria-labelledby="reports-read">
        <h2 id="reports-read">{tx(lang, 'Read a report of the first run', 'প্রথম রানের একটি প্রতিবেদন পড়ুন')}</h2>
        <div className="a-reports">
          <div className="a-panel"><ReportsBody tab={tab} onTab={setTab} print /></div>
          <aside className="a-panel" aria-label={`Guideline passages given to the ${rName} report`}>
            <h3>{tx(lang, 'What the guidelines gave this report', 'এই প্রতিবেদনে নির্দেশিকা থেকে যা নেওয়া হয়েছে')}</h3>
            <p className="ws-note">{lang === 'bn'
              ? `${rName} প্রতিবেদনটি লেখার আগে সিস্টেম নিচের নির্দেশিকা অনুসন্ধানগুলো চালিয়ে প্রাপ্ত অনুচ্ছেদগুলো মডেলকে দিয়েছিল।`
              : `Before writing the ${name} report, the system ran these guideline searches and gave the model the passages they returned.`}</p>
            <GuidelineSearch key={file} report={file} />
          </aside>
        </div>
      </section>

      <section className="a-section" aria-labelledby="reports-cites">
        <h2 id="reports-cites">{tx(lang, 'The citations, beside what they cite', 'উদ্ধৃতি ও সংশ্লিষ্ট মূল অনুচ্ছেদ')}</h2>
        <p className="a-lede">{tx(lang,
          'Only the Expert team report cites guideline passages in square brackets. Each citation is shown here with the passage it names, word for word.',
          'শুধু বিশেষজ্ঞ দলের প্রতিবেদনটি তৃতীয় বন্ধনীতে নির্দেশিকার অনুচ্ছেদ উদ্ধৃত করে। প্রতিটি উদ্ধৃতি তার মূল অনুচ্ছেদসহ হুবহু নিচে দেখানো হলো।',
        )}</p>
        {run === undefined && <p className="ws-note">{tx(lang, 'Loading the citations.', 'উদ্ধৃতিগুলো লোড হচ্ছে।')}</p>}
        {run === null && <p className="ws-missing">{tx(lang, 'The citations file is missing from this build.', 'এই বিল্ডে উদ্ধৃতি ফাইল অনুপস্থিত।')}</p>}
        {run && (
          <ul className="a-cites">
            {run.citations.map((c) => (
              <li key={c.id} className="a-panel">
                <h3><span className="num">[{c.id}]</span> {lang === 'bn' ? (c.times === 1 ? '১ বার উদ্ধৃত' : `${c.times} বার উদ্ধৃত`) : (c.times === 1 ? 'cited once' : `cited ${c.times} times`)}</h3>
                {c.passage ? <PassageQuote p={c.passage} /> : <p className="ws-missing">{tx(lang, 'This passage could not be found in the guideline index.', 'নির্দেশিকা সূচিতে এই অনুচ্ছেদটি পাওয়া যায়নি।')}</p>}
                {!c.shown && <p className="ws-missing">{tx(lang, 'The model was never shown this passage: no search of the run returned it. The passage is real, but the model cited it from its own memory.', 'মডেলকে এই অনুচ্ছেদটি দেখানো হয়নি: রানের কোনো অনুসন্ধানে এটি আসেনি। অনুচ্ছেদটি বাস্তব হলেও মডেল নিজের স্মৃতি থেকে উদ্ধৃত করেছে।')}</p>}
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="a-section" aria-labelledby="reports-proof">
        <h2 id="reports-proof">{tx(lang, 'Proof that the run stayed offline', 'রানটি সম্পূর্ণ অফলাইন থাকার প্রমাণ')}</h2>
        {run === null && <p className="ws-missing">{tx(lang, "The run's evidence is missing from this build.", 'এই বিল্ডে রানের প্রমাণ অনুপস্থিত।')}</p>}
        {run && (
          <div className="a-panel">
            <table className="ws-table">
              <thead><tr><th scope="col">{tx(lang, 'Rule fixed before the run', 'রানের আগে নির্ধারিত নিয়ম')}</th><th scope="col">{tx(lang, 'Result', 'ফলাফল')}</th></tr></thead>
              <tbody>
                {Object.entries(run.evidence.rules).map(([rule, ok]) => (
                  <tr key={rule}><th scope="row">{rule.replace(/^\d+\.\s*/, '')}</th><td>{ok ? tx(lang, 'passed', 'উত্তীর্ণ') : tx(lang, 'failed', 'ব্যর্থ')}</td></tr>
                ))}
              </tbody>
            </table>
            <p>{lang === 'bn' ? (
              <>রানের নেটওয়ার্ক লগে মোট <span className="num">{run.evidence.network_events}</span>টি সংযোগ নথিভুক্ত হয়েছে, যার সবগুলোই ছিল <span className="num">{run.evidence.hosts.join(', ')}</span> (একই কম্পিউটারে মডেলের স্থানীয় সার্ভার)-এ, এবং বাইরে গেছে {run.evidence.outside.length === 0 ? 'শূন্য' : run.evidence.outside.length}টি। {run.evidence.gemini_modules_loaded.length === 0 ? 'কোনো Gemini লাইব্রেরি লোড হয়নি।' : `লোড হওয়া লাইব্রেরি: ${run.evidence.gemini_modules_loaded.join(', ')}।`}</>
            ) : (
              <>The run's network log recorded <span className="num">{run.evidence.network_events}</span> lookups and connections, all to{' '}
              <span className="num">{run.evidence.hosts.join(', ')}</span> (the model's own server on the same machine), and{' '}
              {run.evidence.outside.length === 0 ? 'none' : run.evidence.outside.length} to anywhere else.{' '}
              {run.evidence.gemini_modules_loaded.length === 0 ? 'No Gemini library was loaded.' : `Gemini libraries loaded: ${run.evidence.gemini_modules_loaded.join(', ')}.`}</>
            )}</p>
            <p className="ws-note">
              {tx(lang, "This shows the run needed no internet. It doesn't show the reports are good.", 'এটি প্রমাণ করে রানটিতে কোনো ইন্টারনেট লাগেনি; প্রতিবেদনগুলোর মান ভালো কিনা তা এতে প্রমাণিত হয় না।')}{' '}
              {tx(lang, 'Sources:', 'উৎস:')} {run.evidence.sources.map((s, i) => <span key={s}>{i > 0 && tx(lang, ' and ', ' এবং ')}<a href={sourceUrl(s)}>{s.split('/').pop()}</a></span>)}.
            </p>
          </div>
        )}
      </section>
    </>
  );
}
