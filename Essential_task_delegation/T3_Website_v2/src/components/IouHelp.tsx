// The round "?" beside an overlap (IoU) number: a native pop-up (popover="auto": Esc and a click outside close it)
// that says what the number is and links to the full guide on Results. Browsers without pop-ups (before Chrome 116,
// Safari 17, Firefox 125) get a plain link to that guide instead; no polyfill is shipped (Abrar's pick, 11 Dec).
import { useId } from 'react';
import { tx, useLang } from '../core/i18n.ts';

const HAS_POPOVER = typeof HTMLElement !== 'undefined' && Object.hasOwn(HTMLElement.prototype, 'popover');
export const IOU_GUIDE_ID = 'iou-guide';
const GUIDE_HREF = `/results#${IOU_GUIDE_ID}`;

export function IouHelp() {
  const lang = useLang();
  const id = useId();
  const label = tx(lang, 'What does this overlap number mean?', 'এই ওভারল্যাপ সংখ্যার মানে কী?');
  if (!HAS_POPOVER) return <a className="iou-q" href={GUIDE_HREF} aria-label={label}>?</a>;
  return (
    <>
      <button type="button" className="iou-q" popoverTarget={id} aria-label={label}>?</button>
      <span id={id} popover="auto" className="iou-pop">
        <strong>{tx(lang, 'Overlap (IoU)', 'ওভারল্যাপ (IoU)')}</strong>
        {tx(lang,
          'The share of pixels that the model and the true labels both mark, out of all pixels either one marks. 100% is a perfect match. It is not an accuracy score: compare it with the methods beside it.',
          'মডেল ও প্রকৃত লেবেল দুটোই যে পিক্সেলগুলো চিহ্নিত করে, তা যেকোনো একটির চিহ্নিত সব পিক্সেলের কত অংশ। ১০০% মানে হুবহু মিল। এটি নির্ভুলতার স্কোর নয়: পাশের পদ্ধতিগুলোর সাথে তুলনা করুন।')}
        {/* Closing the pop-up first: the guide card takes focus when its hash arrives (IouGuide). */}
        <a href={GUIDE_HREF} onClick={(e) => (e.currentTarget.closest('[popover]') as HTMLElement | null)?.hidePopover()}>
          {tx(lang, 'How to read these numbers', 'এই সংখ্যাগুলো কীভাবে পড়বেন')}
        </a>
      </span>
    </>
  );
}
