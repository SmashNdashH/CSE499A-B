// Marks known errors in a report's text without editing it: each phrase is wrapped in a <mark> with a
// numbered note. Used for the 11 Nov proof run and for our own reports of 20 Nov (lists in reportNotes.ts).
import type { ReactNode } from 'react';

export interface KnownError { phrase: string; note: string }

/** Splits the text at each known error and wraps it in a mark. Returns the nodes and the notes that apply. */
export function flag(text: string, errors: readonly KnownError[]): { nodes: ReactNode[]; notes: string[] } {
  const nodes: ReactNode[] = [];
  const notes: string[] = [];
  let rest = text;
  let key = 0;
  for (;;) {
    let first: { at: number; e: KnownError } | null = null;
    for (const e of errors) {
      const at = rest.indexOf(e.phrase);
      if (at >= 0 && (!first || at < first.at)) first = { at, e };
    }
    if (!first) break;
    if (!notes.includes(first.e.note)) notes.push(first.e.note);
    nodes.push(rest.slice(0, first.at), <mark key={key++} title={first.e.note}>{first.e.phrase}<sup>{notes.indexOf(first.e.note) + 1}</sup></mark>);
    rest = rest.slice(first.at + first.e.phrase.length);
  }
  nodes.push(rest);
  return { nodes, notes };
}
