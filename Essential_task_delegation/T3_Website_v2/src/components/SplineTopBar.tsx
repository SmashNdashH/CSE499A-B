// The workspace's top bar: which pair, which method (only when a pair has two), and the two panels.
import { BarChart3, FileText, MapPin } from 'lucide-react';
import type { PairEntry } from '../types/disaster.ts';
import { METHOD_LABELS, prettyEvent } from '../core/useGallery.ts';
import { eventLabel, methodLabelFor, tx, useLang } from '../core/i18n.ts';

interface SplineTopBarProps {
  pairs: PairEntry[];
  pairId: string;
  onSelectPair: (id: string) => void;
  methodId: string;
  onSelectMethod: (id: string) => void;
  onOpenReports: () => void;
  onOpenBenchmark: () => void;
}

export function SplineTopBar({ pairs, pairId, onSelectPair, methodId, onSelectMethod, onOpenReports, onOpenBenchmark }: SplineTopBarProps) {
  const lang = useLang();
  const pair = pairs.find((p) => p.id === pairId);
  return (
    <header className="ws-top">
      <div className="ws-group" role="group" aria-label={tx(lang, 'Image pair', 'ছবির জোড়া')}>
        {pairs.map((p) => (
          <button key={p.id} type="button" className="ws-chip" aria-pressed={p.id === pairId} onClick={() => onSelectPair(p.id)}>
            {eventLabel(lang, prettyEvent(p.info.event))}
          </button>
        ))}
      </div>
      {pair?.info.geo && (   // D7: the photo's place in Google Maps; a plain link, so nothing loads until it is clicked
        <a className="ws-chip" href={`https://www.google.com/maps/search/?api=1&query=${pair.info.geo.lat},${pair.info.geo.lng}`}
          target="_blank" rel="noopener noreferrer">
          <MapPin aria-hidden="true" size={15} /> {tx(lang, 'Open in Google Maps (online)', 'গুগল ম্যাপে খুলুন (অনলাইন)')}
          <span className="visually-hidden">{tx(lang, ', opens in a new tab', ', নতুন ট্যাবে খোলে')}</span>
        </a>
      )}
      {pair && pair.methods.length > 1 && (
        <div className="ws-group" role="group" aria-label={tx(lang, 'Damage-map method', 'ক্ষতি মানচিত্রের পদ্ধতি')}>
          {pair.methods.map((m) => (
            <button key={m.id} type="button" className="ws-chip" aria-pressed={m.id === methodId} onClick={() => onSelectMethod(m.id)}>
              {methodLabelFor(lang, m.id, METHOD_LABELS[m.id] ?? m.id)}
            </button>
          ))}
        </div>
      )}
      <div className="ws-group ws-group-end">
        <button type="button" className="ws-chip" onClick={onOpenReports}><FileText aria-hidden="true" size={15} /> {tx(lang, 'The six offline reports', 'ছয়টি অফলাইন প্রতিবেদন')}</button>
        <button type="button" className="ws-chip" onClick={onOpenBenchmark}><BarChart3 aria-hidden="true" size={15} /> {tx(lang, 'Benchmark', 'বেঞ্চমার্ক')}</button>
      </div>
    </header>
  );
}
