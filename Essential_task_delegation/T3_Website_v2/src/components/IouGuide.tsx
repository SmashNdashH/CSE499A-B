// "How to read the overlap numbers": the guide card on Results (look B, the overlap drawn as two shapes; picked
// 11 Dec). Every number comes from the facts file; the round "?" beside each IoU number on the site links here.
import { useEffect, useRef } from 'react';
import { tx, useLang } from '../core/i18n.ts';
import { IOU_GUIDE_ID } from './IouHelp.tsx';
import { Num } from './ResultsTables.tsx';

export function IouGuide() {
  const lang = useLang();
  const ref = useRef<HTMLElement>(null);
  // Arriving from a "?" link (#iou-guide): bring the card into view and move focus to it.
  useEffect(() => {
    const go = () => {
      if (window.location.hash !== `#${IOU_GUIDE_ID}`) return;
      ref.current?.scrollIntoView({ block: 'start' });
      ref.current?.focus({ preventScroll: true });
    };
    go();
    window.addEventListener('hashchange', go);
    return () => window.removeEventListener('hashchange', go);
  }, []);
  const n = (id: string) => <Num id={id} help={false} />;
  return (
    <section id={IOU_GUIDE_ID} ref={ref} tabIndex={-1} className="iou-guide" aria-labelledby={`${IOU_GUIDE_ID}-h`}>
      <h2 id={`${IOU_GUIDE_ID}-h`} className="res-title">{tx(lang, 'How to read the overlap numbers', 'ওভারল্যাপ সংখ্যাগুলো কীভাবে পড়বেন')}</h2>
      <div className="iou-guide-row">
        <svg className="iou-svg" viewBox="0 0 230 170" width="230" height="170" role="img"
          aria-label={tx(lang, "Two overlapping shapes: the model's destroyed pixels and the true destroyed pixels. The overlap is the part both cover.", 'দুটি পরস্পর-ছেদী আকৃতি: মডেলের ধ্বংসপ্রাপ্ত পিক্সেল ও প্রকৃত ধ্বংসপ্রাপ্ত পিক্সেল। ওভারল্যাপ হলো যে অংশ দুটোই ঢাকে।')}>
          <rect className="iou-m" x="14" y="20" width="120" height="100" rx="12" />
          <rect className="iou-t" x="86" y="44" width="120" height="100" rx="12" />
          <rect className="iou-b" x="86" y="44" width="48" height="76" />
          <text x="16" y="14">{tx(lang, "the model's destroyed pixels", 'মডেলের ধ্বংসপ্রাপ্ত পিক্সেল')}</text>
          <text x="96" y="162">{tx(lang, 'the true destroyed pixels', 'প্রকৃত ধ্বংসপ্রাপ্ত পিক্সেল')}</text>
          <text className="iou-b-label" x="110" y="86" textAnchor="middle">{tx(lang, 'both', 'দুটোই')}</text>
        </svg>
        <div>
          <h3>{tx(lang, 'Overlap = pixels both mark ÷ pixels either marks', 'ওভারল্যাপ = দুটোই চিহ্নিত পিক্সেল ÷ যেকোনো একটির চিহ্নিত পিক্সেল')}</h3>
          <p>{tx(lang,
            'Take every pixel the model marks as destroyed and every pixel the true labels mark as destroyed. The overlap (IoU) is the share of all those pixels that both agree on: 100% is a perfect match, 0% means they never meet.',
            'মডেল যে পিক্সেলগুলোকে ধ্বংসপ্রাপ্ত বলে এবং প্রকৃত লেবেল যেগুলোকে ধ্বংসপ্রাপ্ত বলে, সব একসাথে নিন। ওভারল্যাপ (IoU) হলো এই সব পিক্সেলের মধ্যে যেগুলোতে দুটোই একমত, তার অংশ: ১০০% মানে হুবহু মিল, ০% মানে কোনো মিল নেই।')}</p>
          <h3>{tx(lang, 'How to judge ours', 'আমাদের ফল কীভাবে বিচার করবেন')}</h3>
          <p>{lang === 'bn'
            ? <>পাশের সংখ্যাগুলোর সাথে তুলনা করুন, পরীক্ষার নম্বরের মতো করে নয়। ২,০০৭টি অদেখা ছবির জোড়ায় শুধু U-Net পায় {n('test_pair_unet_destroyed_iou')}, আমাদের মানচিত্র {n('test_c4_destroyed_iou')}, আর আমাদের ভবন-সীমারেখায় একটি নিখুঁত গ্রেডার পেত {n('test_ceiling_destroyed_iou')}। তুরস্ক ভূমিকম্পের বেশি স্পষ্ট, কোণ থেকে তোলা ছবিতে শুধু U-Net বনাম শুধু খুঁজে-গ্রেড পদ্ধতি {n('test_turkey_destroyed_iou')}, আর আমাদের মানচিত্র {n('test_c4_turkey_destroyed_iou')}।</>
            : <>Compare it with the numbers beside it, not with a school grade. On 2,007 unseen photo pairs the U-Net alone scores {n('test_pair_unet_destroyed_iou')}, our map {n('test_c4_destroyed_iou')}, and a perfect grader on our building outlines would reach {n('test_ceiling_destroyed_iou')}. On the Turkey earthquake's sharper, angled photos the U-Net alone against find-then-grade alone scores {n('test_turkey_destroyed_iou')}, and our map {n('test_c4_turkey_destroyed_iou')}.</>}</p>
          <h3>{tx(lang, 'Why it looks low, and mean IoU', 'কেন কম দেখায়, এবং গড় IoU')}</h3>
          <p>{tx(lang,
            'It counts misses, false alarms and outlines a few pixels off, all at once, so a modest-looking number can still mark the right areas with outlines a little off. Mean IoU averages the overlap over background, intact, damaged and destroyed. Background is the easy part and lifts the mean, so we lead with the destroyed-building number.',
            'এটি একসাথে বাদ পড়া, ভুল সতর্কতা এবং কয়েক পিক্সেল সরে থাকা সীমারেখা গোনে, তাই সাধারণ দেখানো একটি সংখ্যাও সঠিক এলাকা চিহ্নিত করতে পারে, শুধু সীমারেখা একটু সরে থাকে। গড় IoU হলো পটভূমি, অক্ষত, ক্ষতিগ্রস্ত ও ধ্বংসপ্রাপ্ত, এই চার শ্রেণির ওভারল্যাপের গড়। পটভূমি সহজ অংশ এবং গড়কে বাড়িয়ে দেয়, তাই আমরা ধ্বংসপ্রাপ্ত ভবনের সংখ্যাটিকে প্রধান হিসেবে দেখাই।')}</p>
        </div>
      </div>
    </section>
  );
}
