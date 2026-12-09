// The benchmark panel: every number comes from the facts file, with its source and its set of images.
import { useEffect, useRef } from 'react';
import { tx, useLang } from '../core/i18n.ts';
import { DamageMapTable, OtherParts, SixTasksTable } from './ResultsTables.tsx';

interface BenchmarkPanelModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export function BenchmarkPanelModal({ isOpen, onClose }: BenchmarkPanelModalProps) {
  const lang = useLang();
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (isOpen && !d.open) d.showModal();
    if (!isOpen && d.open) d.close();
  }, [isOpen]);
  return (
    <dialog ref={ref} className="ws-dialog" onClose={onClose} aria-labelledby="bench-title" {...{ closedby: 'any' }}>
      <header>
        <h2 id="bench-title">{tx(lang, 'Benchmark', 'বেঞ্চমার্ক')}</h2>
        <button type="button" className="ws-chip" onClick={onClose}>{tx(lang, 'Close', 'বন্ধ করুন')}</button>
      </header>
      {isOpen && (
        <div className="ws-dialog-body">
          <p className="ws-note">{tx(lang,
            'Each benchmark table tests one part on its own model and test set, so these numbers must not be read as one combined score (the full chain ran end to end offline on ten unseen test pairs for the sixty reports).',
            'প্রতিটি বেঞ্চমার্ক সারণি একটি অংশকে তার নিজস্ব মডেল ও পরীক্ষামূলক সেটে মাপে, তাই এগুলোকে একত্রে একটি স্কোর হিসেবে পড়া উচিত নয় (পুরো চেইনটি ১০টি অদেখা জোড়ায় অফলাইনে চলে ৬০টি প্রতিবেদন লিখেছে)।',
          )}</p>
          <DamageMapTable />
          <SixTasksTable />
          <OtherParts />
        </div>
      )}
    </dialog>
  );
}
