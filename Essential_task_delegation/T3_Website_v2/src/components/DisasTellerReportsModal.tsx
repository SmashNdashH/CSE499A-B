// The six reports of the offline proof run (11 Nov), word for word. The text is never edited:
// known errors are marked in place and explained underneath (the list is in core/reportNotes.ts).
// ReportsBody is the content; the Reports page shows it in full, and the map's pop-up shows it compact.
import { useEffect, useRef, useState } from 'react';
import { fact, sourceUrl, type Fact } from '../core/facts.ts';
import { flag } from '../core/flag.tsx';
import { KNOWN_ERRORS, REPORT_NOTES, REPORTS } from '../core/reportNotes.ts';
import { COURSE_BN, UI, reportTabLabel, tx, useLang } from '../core/i18n.ts';
import { COURSE, DECISION_LINE } from '../site/shared.tsx';

interface DisasTellerReportsModalProps {
  isOpen: boolean;
  onClose: () => void;
}

const RUN_PATH = 'Essential_task_delegation/Offline_RAG_KR2/results/t2_proof/t2_run_internet_off/run/reports/offline/';
const ERRORS_SOURCE = 'Essential_task_delegation/Offline_RAG_KR2/README.md';
const CALL_LOG = 'Essential_task_delegation/Offline_RAG_KR2/results/t2_proof/t2_run_internet_off/run/llm_calls.jsonl';

/** The chosen report alone goes to the printer, with its caveats, its notes and the decision line. */
function printReport() {
  const root = document.documentElement;
  root.dataset.printing = 'report';
  window.addEventListener('afterprint', () => { delete root.dataset.printing; }, { once: true });
  window.print();
}

/** What every view of the reports says first. */
export function ReportCaveats() {
  const lang = useLang();
  const proof = fact('proof_run') as (Fact & { value: Record<string, number> }) | undefined;
  return (
    <ul className="ws-caveats">
      <li>{tx(lang,
        "These reports are about DisasTeller's own sample inputs: six ground photos from Wajima, Japan, and a map. They are not about our satellite pairs. The link from our damage map to the report isn't connected yet.",
        'এই প্রতিবেদনগুলো DisasTeller-এর নিজস্ব নমুনা ইনপুট (জাপানের ওয়াজিমার ছয়টি স্থলচিত্র ও একটি মানচিত্র) নিয়ে লেখা, আমাদের স্যাটেলাইট জোড়া নিয়ে নয়।',
      )}</li>
      <li>{tx(lang,
        'Our fine-tuned Qwen2.5-VL-7B wrote them on 11 Nov with the internet off, inside DisasTeller, a published report system that we rewired to run on our model.',
        '১১ নভেম্বর ইন্টারনেট বন্ধ অবস্থায় আমাদের ফাইন-টিউন করা Qwen2.5-VL-7B দিয়ে DisasTeller সিস্টেমের ভেতরে এগুলো লেখা হয়েছে।',
      )}</li>
      <li>{tx(lang,
        "Their quality hasn't been judged yet, and they contain errors. Known errors are marked in the text; the text itself is never edited.",
        'এগুলোর গুণগত মান এখনো মূল্যায়ন হয়নি এবং এতে কিছু ভুল রয়েছে। জানা ভুলগুলো লেখার ভেতর দাগ দিয়ে দেখানো আছে; মূল লেখা কখনো পরিবর্তন করা হয়নি।',
      )}</li>
      {proof && (
        <li>
          {lang === 'bn'
            ? <>শুধু বিশেষজ্ঞ দলের প্রতিবেদনটি তৃতীয় বন্ধনীতে নির্দেশিকার অনুচ্ছেদ উদ্ধৃত করে: {proof.value.citations}টি উদ্ধৃতি, সবই প্রকৃত অনুচ্ছেদ। পুনর্গঠন প্রতিবেদনটি পরিশিষ্টে নাম উল্লেখ করে। <a href={sourceUrl(proof.source)}>রানের সারাংশ</a></>
            : <>Only the Expert team report cites guideline passages in square brackets: {proof.value.citations} citations, all pointing to real passages. The Reconstruction plan names its passages in an appendix, without brackets. The other four cite none, although the Emergency team, Resource allocation and Public community reports were each given passages. <a href={sourceUrl(proof.source)}>Run summary</a></>}
        </li>
      )}
    </ul>
  );
}

/** The report picker and the chosen report, word for word, with its known errors marked. `print` adds a Print button. */
export function ReportsBody({ tab, onTab, print }: { tab: number; onTab: (i: number) => void; print?: boolean }) {
  const lang = useLang();
  const [texts, setTexts] = useState<Record<string, string | null>>({});
  const [copied, setCopied] = useState<string | null>(null);
  const [file, name] = REPORTS[tab];
  const rName = reportTabLabel(lang, file, name);

  useEffect(() => {
    if (file in texts) return;
    let current = true;
    fetch(`/reports/offline/${file}`).then((r) => (r.ok ? r.text() : null)).catch(() => null)
      .then((t) => { if (current) setTexts((all) => ({ ...all, [file]: t })); });
    return () => { current = false; };
  }, [file, texts]);

  const text = texts[file];
  const flagged = typeof text === 'string' ? flag(text, KNOWN_ERRORS) : null;
  const unmarked = REPORT_NOTES[file] ?? [];
  return (
    <>
      <div className="ws-tabs" role="tablist" aria-label={tx(lang, 'Report', 'প্রতিবেদন')}>
        {REPORTS.map(([f, label], i) => <button key={f} type="button" role="tab" aria-selected={tab === i} onClick={() => onTab(i)}>{reportTabLabel(lang, f, label)}</button>)}
      </div>
      <div className="print-area">
        {/* A printed sheet leaves the page behind, so it carries what the page says around the report. */}
        <div className="print-only">
          <h2>{lang === 'bn' ? `আমাদের মডেলে অফলাইনে লেখা ${rName} প্রতিবেদন` : `The ${name} report, written offline by our model`}</h2>
          <ReportCaveats />
        </div>
        <p className="ws-note">{tx(lang, 'Model output, word for word:', 'মডেলের মূল আউটপুট (ইংরেজি, অপরিবর্তিত):')} <a href={sourceUrl(RUN_PATH + file)}>{file}</a></p>
        {typeof text === 'string' && (
          <>
            <div className="ws-actions">
              <a className="ws-chip" href={`/reports/offline/${file}`} download={file}>{tx(lang, 'Download this report (.txt)', 'প্রতিবেদন ডাউনলোড (.txt)')}</a>
              <button type="button" className="ws-chip" onClick={() => { navigator.clipboard?.writeText(text).then(() => setCopied(file), () => setCopied(null)); }}>
                {copied === file ? tx(lang, 'Copied', 'কপি হয়েছে') : tx(lang, 'Copy the text', 'লেখা কপি করুন')}
              </button>
              {print && <button type="button" className="ws-chip" onClick={printReport}>{tx(lang, 'Print this report', 'প্রতিবেদন প্রিন্ট করুন')}</button>}
            </div>
            <p className="ws-note no-print">
              {tx(lang,
                'The download and the copy are the report exactly as the model wrote it, so its known errors are not marked there. They are listed under the report.',
                'ডাউনলোড ও কপি করা অংশটি মডেল যেমন লিখেছে ঠিক তেমনই; জানা ভুলগুলো নিচে তালিকাভুক্ত আছে।',
              )}
              {print && tx(lang, ' A printout carries the marks, the notes and the lines above.', ' প্রিন্ট কপিতে দাগ, ব্যাখ্যা ও ওপরের সতর্কতা যুক্ত থাকে।')}
            </p>
          </>
        )}
        {text === undefined && <p className="ws-note">{tx(lang, 'Loading the report.', 'প্রতিবেদন লোড হচ্ছে।')}</p>}
        {text === null && <p className="ws-missing">{tx(lang, "This report's file is missing from the build.", 'এই বিল্ডে এই প্রতিবেদনের ফাইলটি অনুপস্থিত।')}</p>}
        {flagged && (
          <>
            <pre className="ws-report">{flagged.nodes}</pre>
            {flagged.notes.length > 0
              ? <ol className="ws-flags">{flagged.notes.map((n) => <li key={n}>{n}</li>)}</ol>
              : <p className="ws-note">{tx(lang, "No phrase is marked in this report. That doesn't mean it has no error: nobody has judged these reports yet.", 'এই প্রতিবেদনে কোনো বাক্যাংশ চিহ্নিত করা হয়নি। এর অর্থ এই নয় যে কোনো ভুল নেই।')}</p>}
            {unmarked.length > 0 && (
              <>
                <p className="ws-flags-more">{tx(lang, 'Also known about this report, with no single phrase to mark:', 'এই প্রতিবেদন সম্পর্কে আরও জানা সীমাবদ্ধতা:')}</p>
                <ul className="ws-flags ws-flags-plain">{unmarked.map((n) => <li key={n}>{n}</li>)}</ul>
              </>
            )}
            <p className="ws-note">
              {lang === 'bn'
                ? <>দাগ ও ব্যাখ্যাগুলো প্রতিবেদন সিস্টেমের নিজস্ব নোট থেকে নেওয়া: <a href={sourceUrl(ERRORS_SOURCE)}>এর README</a> এবং <a href={sourceUrl(CALL_LOG)}>রানের লগ</a>। অন্যান্য ভুল অচিহ্নিত থাকতে পারে।</>
                : <>The marks and notes follow the report system's own notes: <a href={sourceUrl(ERRORS_SOURCE)}>its README</a>, "Practice run 5", "Quality problems". One mark isn't in those notes, the hall as a "temporary command center": <a href={sourceUrl(CALL_LOG)}>the run's log</a> shows the phrase first in the model's own answer, and in none of its inputs. Other errors may be unmarked: nobody has judged these reports yet.</>}
            </p>
          </>
        )}
        <p className="print-only print-foot">{lang === 'bn' ? `${UI.bn.decisionLine} ${COURSE_BN}.` : `${DECISION_LINE} ${COURSE}.`}</p>
      </div>
    </>
  );
}

export function DisasTellerReportsModal({ isOpen, onClose }: DisasTellerReportsModalProps) {
  const lang = useLang();
  const ref = useRef<HTMLDialogElement>(null);
  const [tab, setTab] = useState(0);

  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (isOpen && !d.open) d.showModal();
    if (!isOpen && d.open) d.close();
  }, [isOpen]);

  return (
    <dialog ref={ref} className="ws-dialog" onClose={onClose} aria-labelledby="reports-title" {...{ closedby: 'any' }}>
      <header>
        <h2 id="reports-title">{tx(lang, 'The six offline reports', 'ছয়টি অফলাইন প্রতিবেদন')}</h2>
        <button type="button" className="ws-chip" onClick={onClose}>{tx(lang, 'Close', 'বন্ধ করুন')}</button>
      </header>
      {isOpen && (
        <div className="ws-dialog-body">
          <ReportCaveats />
          <ReportsBody tab={tab} onTab={setTab} />
        </div>
      )}
    </dialog>
  );
}
