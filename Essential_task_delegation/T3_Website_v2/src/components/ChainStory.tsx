// How it works, told by scrolling. One real pair stays pinned while the steps pass beside it,
// and the pinned picture changes at each step: photos, damage map, one table row, counts, heatmap.
// The motion is the explanation: each step adds exactly what that part of the system adds.
import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import type { Building } from '../types/disaster.ts';
import { CLASS_IDS } from '../types/disaster.ts';
import type { PaletteId } from '../core/palette.ts';
import { countsByClass } from '../core/queries.ts';
import { METHOD_LABELS, prettyEvent, useGalleryIndex, useMethodData } from '../core/useGallery.ts';
import { classLabel, eventLabel, methodLabelFor, tx, useLang } from '../core/i18n.ts';
import { DEFAULT_LAYERS, OfflineCanvas, type Layers } from './OfflineCanvas.tsx';
import { Num, Provenance } from './ResultsTables.tsx';

const NO_LAYERS: Layers = { classes: { 1: false, 2: false, 3: false }, spots: false, heat: false, truth: false, mistakes: false };
const HEAT_LAYERS: Layers = { ...DEFAULT_LAYERS, spots: true, heat: true };

interface Step {
  title: string;
  body: ReactNode;
  /** Who or what does this step, in plain words. */
  model: ReactNode;
  number: ReactNode;
}

export function ChainStory({ palette }: { palette: PaletteId }) {
  const lang = useLang();
  const index = useGalleryIndex();
  const pair = index?.pairs.find((p) => p.info.hero) ?? index?.pairs.find((p) => p.has_before && p.has_after) ?? index?.pairs[0] ?? null;
  const method = pair?.methods[0] ?? null;
  const state = useMethodData(pair?.id ?? null, method?.id ?? null);
  const data = state.status === 'ready' ? state.data : null;
  const [step, setStep] = useState(0);
  const items = useRef<(HTMLLIElement | null)[]>([]);

  // The step whose block crosses the middle of the screen is the one the pinned picture shows.
  useEffect(() => {
    // On a narrow screen the picture is pinned over the top half, so the line sits lower.
    const line = window.matchMedia('(min-width: 900px)').matches ? 50 : 78;
    const seen = new IntersectionObserver((entries) => {
      for (const e of entries) if (e.isIntersecting) setStep(Number((e.target as HTMLElement).dataset.step));
    }, { rootMargin: `-${line}% 0px -${100 - line}% 0px` });
    items.current.forEach((el) => el && seen.observe(el));
    return () => seen.disconnect();
  }, [pair?.id]);

  // The example row: the building nearest the middle of the image.
  const cx = (pair?.info.width ?? 0) / 2;
  const cy = (pair?.info.height ?? 0) / 2;
  const example = useMemo<Building | null>(() => {
    if (!data) return null;
    return data.buildings.reduce<Building | null>((best, b) => (!best || Math.hypot(b.centroid_x - cx, b.centroid_y - cy) < Math.hypot(best.centroid_x - cx, best.centroid_y - cy) ? b : best), null);
  }, [data, cx, cy]);
  const exampleSet = useMemo(() => (example ? new Set([example.building_id]) : null), [example]);

  if (!index) return <p className="ws-note ws-loading">{tx(lang, 'Loading the gallery.', 'গ্যালারি লোড হচ্ছে।')}</p>;
  if (!pair || !method) return <p className="ws-missing">{tx(lang, "This build has no gallery pair yet, so the steps can't be shown on one.", 'এই বিল্ডে এখনো কোনো গ্যালারি জোড়া নেই, তাই ধাপগুলো দেখানো যাচ্ছে না।')}</p>;

  const rawMethodLabel = methodLabelFor(lang, method.id, METHOD_LABELS[method.id] ?? method.id);
  const methodLabel = lang === 'bn' ? rawMethodLabel : rawMethodLabel.toLowerCase();
  const counts = data ? countsByClass(data.buildings) : null;
  const evName = eventLabel(lang, prettyEvent(pair.info.event));
  const onThisPair = lang === 'bn'
    ? <>এই জোড়ায় মানচিত্রটি {methodLabel}-এর ফলাফল{index.fixture && ' (ডেভেলপমেন্ট ফিক্সচার)'}।</>
    : <>On this pair the map is the output of the {methodLabel}{index.fixture && ' (a development fixture)'}.</>;

  const steps: Step[] = [
    {
      title: tx(lang, 'Two photos of the same place', 'একই জায়গার দুটি ছবি'),
      body: lang === 'bn'
        ? <>দুর্যোগের আগের একটি এবং পরের একটি স্যাটেলাইট ছবি। এই জোড়াটি DisasterM3 ডেটাসেটের ভ্যালিডেশন সেটের {evName} থেকে নেওয়া।</>
        : <>One satellite photo from before the disaster and one from after. This pair is from the {prettyEvent(pair.info.event)}, in the DisasterM3 dataset's validation set.</>,
      model: tx(lang, 'No model yet: these are the inputs.', 'এখনো কোনো মডেল নয়: এগুলো ইনপুট ছবি।'),
      number: lang === 'bn'
        ? <><Num id="validation_pairs" />টি ভ্যালিডেশন জোড়া পরীক্ষার জন্য ব্যবহৃত হয়; বাকিগুলো ট্রেনিংয়ের সাথে মিলে যাওয়ায় বাদ দেওয়া হয়েছে। <Provenance id="validation_pairs" /></>
        : <><Num id="validation_pairs" /> validation pairs are used for testing. The rest share images with training and are left out. <Provenance id="validation_pairs" /></>,
    },
    {
      title: tx(lang, 'Every building gets a class', 'প্রতিটি ভবন একটি শ্রেণি পায়'),
      body: lang === 'bn'
        ? <>ক্ষতির মানচিত্র প্রতিটি ভবনকে অক্ষত, ক্ষতিগ্রস্ত বা ধ্বংসপ্রাপ্ত হিসেবে চিহ্নিত করে। আমরা দুটি পদ্ধতি ব্যবহার করি: xBD ধরনের ছবিতে U-Net, আর বাকি স্পষ্ট ছবিতে খুঁজে-গ্রেড (যেখানে প্রতিটি ভবন তার আশপাশসহ তিনটি গ্রেডার দিয়ে যাচাই করে গড় করা হয়)। এই হাইব্রিড মানচিত্রটি পরীক্ষামূলক জোড়া খোলার আগেই ভ্যালিডেশন জোড়ায় বাছাই করা হয়েছিল। {onThisPair}</>
        : <>The damage map marks each building intact, damaged or destroyed. We make it two ways and use each where it does better: the U-Net on xBD-style photos, find-then-grade on the others, where each building is graded by three graders that see its surroundings, averaged. This mix, the hybrid map, was chosen on the validation pairs before the test pairs were opened. {onThisPair}</>,
      model: tx(lang,
        'A U-Net (a network that labels every pixel) that reads both photos together, and find-then-grade: SAM 3, a model that outlines objects, finds each building on the before photo, and our grader compares its before and after crops.',
        'একটি U-Net (প্রতিটি পিক্সেল লেবেলকারী নেটওয়ার্ক) যা দুটি ছবি একসাথে পড়ে, এবং খুঁজে-গ্রেড পদ্ধতি: SAM 3 আগের ছবিতে প্রতিটি ভবনের সীমারেখা আঁকে, আর আমাদের গ্রেডার তার আগে-পরের ক্রপ তুলনা করে।',
      ),
      number: lang === 'bn'
        ? <>অদেখা পরীক্ষামূলক জোড়ায় প্রকৃত ধ্বংসপ্রাপ্ত ভবনের সাথে ওভারল্যাপ (IoU, ০% থেকে ১০০%): হাইব্রিড মানচিত্রে <Num id="test_c4_destroyed_iou" />, একক U-Net-এ <Num id="test_pair_unet_destroyed_iou" /> এবং একক খুঁজে-গ্রেড মডেলে <Num id="test_ftg_destroyed_iou" />।{data?.accuracy.iou.destroyed != null && <> এই ছবির মানচিত্রটির স্কোর {(data.accuracy.iou.destroyed * 100).toFixed(1)}%।</>} <Provenance id="test_c4_destroyed_iou" /></>
        : <>Overlap with the true destroyed buildings (IoU, from 0% to 100%) on unseen test pairs: <Num id="test_c4_destroyed_iou" /> for the hybrid map, against <Num id="test_pair_unet_destroyed_iou" /> for the U-Net alone and <Num id="test_ftg_destroyed_iou" /> for find-then-grade alone.{data?.accuracy.iou.destroyed != null && <> The map shown on this image scores {(data.accuracy.iou.destroyed * 100).toFixed(1)}%.</>} <Provenance id="test_c4_destroyed_iou" /></>,
    },
    {
      title: tx(lang, 'Each building becomes a row', 'প্রতিটি ভবন একটি সারিতে রূপ নেয়'),
      body: tx(lang,
        "Every outlined region of at least 20 pixels becomes one row of a table: its class, its area, where it is, and how far it is from the nearest destroyed building. Distances shown here are in pixels, because DisasterM3's masks carry no ground scale (xBD label files carry coordinates, not yet shown on this site).",
        'অন্তত ২০ পিক্সেলের প্রতিটি চিহ্নিত ভবন সারণির একটি সারি হয়: এর শ্রেণি, আয়তন, অবস্থান এবং নিকটতম ধ্বংসপ্রাপ্ত ভবন থেকে দূরত্ব। DisasterM3-এর মাস্কে ভূমির স্কেল না থাকায় দূরত্ব এখানে পিক্সেলে দেখানো হয় (xBD লেবেল ফাইলে স্থানাঙ্ক আছে, যা এখনো সাইটে যুক্ত হয়নি)।',
      ),
      model: tx(lang, 'No model: plain code reads the damage map.', 'কোনো মডেল নয়: সাধারণ কোড ক্ষতির মানচিত্র পড়ে।'),
      number: lang === 'bn'
        ? <>বেঞ্চমার্কের জন্য তৈরি সারণিতে আছে <Num id="table_size" />। <Provenance id="table_size" /></>
        : <>The table built for the benchmark has <Num id="table_size" />. <Provenance id="table_size" /></>,
    },
    {
      title: tx(lang, 'Counts come from the table', 'সংখ্যাগুলো সারণি থেকে আসে'),
      body: tx(lang,
        "How many buildings are destroyed? The answer is a fixed query on the table, never a language model's guess. Counting is still weak: about a third of the benchmark's counting questions come out right.",
        'কতগুলো ভবন ধ্বংস হয়েছে? উত্তর আসে সারণির ওপর নির্দিষ্ট কোয়েরি থেকে, ল্যাঙ্গুয়েজ মডেলের অনুমান থেকে নয়। তবে গণনা এখনো দুর্বল: বেঞ্চমার্কের গণনা প্রশ্নের প্রায় এক-তৃতীয়াংশ সঠিক হয়।',
      ),
      model: tx(lang, 'No model: fixed, hand-checked queries.', 'কোনো মডেল নয়: হাতে যাচাই করা নির্দিষ্ট কোয়েরি।'),
      number: lang === 'bn'
        ? <>বেঞ্চমার্কের গণনা প্রশ্নে সঠিক <Num id="table_counting_accuracy" />, যেখানে বেস ল্যাঙ্গুয়েজ মডেলের স্কোর <Num id="base_counting_accuracy" />। <Provenance id="table_counting_accuracy" /></>
        : <><Num id="table_counting_accuracy" /> of the benchmark's counting questions right, against <Num id="base_counting_accuracy" /> for the base language model. <Provenance id="table_counting_accuracy" /></>,
    },
    {
      title: tx(lang, 'Where to look first', 'প্রথমে কোথায় খুঁজতে হবে'),
      body: tx(lang,
        "The danger heatmap shows where damage is densest, with up to three hot spots (circles) and the open ground farthest from any damage (squares, called safe areas). It is a guide to where to search first. It doesn't detect survivors.",
        'ঝুঁকির হিটম্যাপ দেখায় কোথায় ক্ষতি সবচেয়ে ঘন, সর্বোচ্চ তিনটি ঝুঁকিপূর্ণ অঞ্চল (বৃত্ত) এবং ক্ষতি থেকে সবচেয়ে দূরের খোলা জায়গা (বর্গক্ষেত্র, নিরাপদ এলাকা)। এটি আগে কোথায় খুঁজতে হবে তার নির্দেশিকা; জীবিত মানুষ শনাক্ত করে না।',
      ),
      model: tx(lang, 'No model: a density map computed from the damage map.', 'কোনো মডেল নয়: ক্ষতির মানচিত্র থেকে গণনা করা ঘনত্ব মানচিত্র।'),
      number: lang === 'bn'
        ? <>ঝুঁকিপূর্ণ অঞ্চলগুলোর <Num id="hotspot_point_on_damage" /> চিহ্নিত বিন্দু প্রকৃত ক্ষতিগ্রস্ত বা ধ্বংসপ্রাপ্ত ভবনের ২০ পিক্সেলের মধ্যে রয়েছে। <Provenance id="hotspot_point_on_damage" /></>
        : <><Num id="hotspot_point_on_damage" /> of hot spots have their marked point within 20 px of a building that is truly damaged or destroyed. <Provenance id="hotspot_point_on_damage" /></>,
    },
    {
      title: tx(lang, 'What the guidelines say', 'নির্দেশিকায় কী বলা আছে'),
      body: tx(lang,
        'An offline search finds the passages of the response guidelines we collected (Sphere, INSARAG and others) that fit the situation, with no internet.',
        'ইন্টারনেট ছাড়াই একটি অফলাইন অনুসন্ধান আমাদের সংগৃহীত উদ্ধার নির্দেশিকা (Sphere, INSARAG ইত্যাদি) থেকে পরিস্থিতির সাথে মানানসই অনুচ্ছেদ খুঁজে বের করে।',
      ),
      model: tx(lang, 'An offline search over the guideline texts, by meaning and by keywords.', 'অর্থ ও কীওয়ার্ডের ভিত্তিতে নির্দেশিকার ওপর অফলাইন অনুসন্ধান।'),
      number: lang === 'bn'
        ? <><Num id="guideline_retrieval" />টি পরীক্ষামূলক প্রশ্নের উত্তর সঠিক অনুচ্ছেদ থেকে পাওয়া গেছে; পাস করার জন্য ২৪টি প্রয়োজন ছিল। <Provenance id="guideline_retrieval" /></>
        : <><Num id="guideline_retrieval" /> test questions answered from the right passage; 24 were needed to pass. <Provenance id="guideline_retrieval" /></>,
    },
    {
      title: tx(lang, 'Six reports, written offline', 'অফলাইনে লেখা ছয়টি প্রতিবেদন'),
      body: tx(lang,
        "Our fine-tuned language model writes six reports for different teams, from the hybrid map's building table, the counts, the heatmap and the guideline passages. Every number it writes is checked against those facts while it writes, and a section with a wrong number is asked again.",
        'আমাদের ফাইন-টিউন করা ল্যাঙ্গুয়েজ মডেল হাইব্রিড মানচিত্রের ভবন সারণি, সংখ্যা, হিটম্যাপ ও নির্দেশিকার অনুচ্ছেদ থেকে ছয়টি আলাদা দলের জন্য ছয়টি প্রতিবেদন লেখে। লেখার সময়ই প্রতিটি সংখ্যা তথ্যের সাথে যাচাই করা হয় এবং ভুল সংখ্যা থাকলে অংশটি আবার লেখানো হয়।',
      ),
      model: tx(lang, 'Our fine-tuned Qwen2.5-VL-7B, inside DisasTeller.', 'DisasTeller-এর ভেতরে আমাদের ফাইন-টিউন করা Qwen2.5-VL-7B।'),
      number: lang === 'bn'
        ? <>ইন্টারনেট বন্ধ অবস্থায় ১০টি অদেখা দুর্যোগের ৬০টি প্রতিবেদনে ১,০২৭টি সংখ্যার মধ্যে ভুল, উৎসবিহীন বা অপব্যবহৃত সংখ্যা: <Num id="report_number_check_ten" />। <Provenance id="report_number_check_ten" /></>
        : <><Num id="report_number_check_ten" /> wrong, unsourced or misused numbers among 1,027 in the 60 reports written for ten unseen disaster events with the internet off. <Provenance id="report_number_check_ten" /></>,
    },
  ];

  const layers = step === 0 ? NO_LAYERS : step === 4 ? HEAT_LAYERS : DEFAULT_LAYERS;
  const detached = step >= 5; // the last two steps ran on two other test pairs, not this one

  return (
    <div className="story">
      <div className={`story-stage${detached ? ' is-detached' : ''}`}>
        <OfflineCanvas pair={pair} methodId={method.id} buildings={data?.buildings ?? null} hotspots={data?.hotspots ?? null} palette={palette}
          layers={layers} switches position={step === 0 ? 50 : 0} highlight={step === 2 ? exampleSet : null} selectedId={step === 2 ? example?.building_id ?? null : null}
          label={`The ${evName} pair, shown at step ${step + 1} of ${steps.length}: ${steps[step].title}`} />
        <div className="story-readout" aria-hidden="true">
          {step === 0 && <p>{tx(lang, 'Drag the slider to compare the two photos.', 'দুটি ছবি তুলনা করতে স্লাইডারটি টানুন।')}</p>}
          {step === 1 && <p>{onThisPair}</p>}
          {step === 2 && (example ? (
            <dl>
              <div><dt>{tx(lang, 'Building', 'ভবন')}</dt><dd className="num">{example.building_id}</dd></div>
              <div><dt>{tx(lang, 'Class', 'শ্রেণি')}</dt><dd><span className={`swatch swatch-${example.class_id}`} />{classLabel(lang, example.class_id)}</dd></div>
              <div><dt>{tx(lang, 'Area', 'আয়তন')}</dt><dd className="num">{example.area_px.toLocaleString('en')} px</dd></div>
              <div><dt>{tx(lang, 'Nearest destroyed', 'নিকটতম ধ্বংসপ্রাপ্ত')}</dt><dd className="num">{example.dist_to_nearest_destroyed_px === null ? tx(lang, 'none other', 'অন্য কোনোটি নেই') : `${example.dist_to_nearest_destroyed_px} px`}</dd></div>
            </dl>
          ) : <p>{tx(lang, 'No building table for this pair.', 'এই জোড়ার কোনো ভবন সারণি নেই।')}</p>)}
          {step === 3 && (counts ? (
            <dl>
              {CLASS_IDS.map((c) => <div key={c}><dt><span className={`swatch swatch-${c}`} />{classLabel(lang, c)}</dt><dd className="num">{counts[c]}</dd></div>)}
            </dl>
          ) : <p>{tx(lang, 'No counts: this pair has no building table. Missing is not zero.', 'কোনো সংখ্যা নেই: এই জোড়ার ভবন সারণি অনুপস্থিত। অনুপস্থিত মানে শূন্য নয়।')}</p>)}
          {step === 4 && (data
            ? <p>{lang === 'bn'
              ? `এই ছবিতে ${data.hotspots.hot_spots.length}টি ঝুঁকিপূর্ণ অঞ্চল এবং ${data.hotspots.safe_areas.length}টি নিরাপদ এলাকা চিহ্নিত আছে।`
              : `${data.hotspots.hot_spots.length} hot spot${data.hotspots.hot_spots.length === 1 ? '' : 's'} and ${data.hotspots.safe_areas.length} safe area${data.hotspots.safe_areas.length === 1 ? '' : 's'} marked on this image.`}</p>
            : <p>{tx(lang, 'No heatmap for this pair.', 'এই জোড়ার কোনো হিটম্যাপ নেই।')}</p>)}
          {detached && <p>{tx(lang, 'This step ran on two other test pairs, a Turkey earthquake pair and another Santa Rosa pair, so this picture is shown faded.', 'এই ধাপটি অন্য দুটি পরীক্ষামূলক জোড়ায় (একটি তুরস্ক ভূমিকম্প ও আরেকটি সান্তা রোসা জোড়া) চালানো হয়েছিল, তাই এই ছবিটি ম্লান দেখানো হয়েছে।')}</p>}
        </div>
      </div>
      <ol className="story-steps">
        {steps.map((s, i) => (
          <li key={i} data-step={i} ref={(el) => { items.current[i] = el; }} className={i === step ? 'is-current' : undefined}>
            <div className="story-card p3-glass">
              <span className="story-n num">{i + 1} {tx(lang, 'of', '/')} {steps.length}</span>
              <h3>{s.title}</h3>
              <p>{s.body}</p>
              <p className="story-model"><b>{tx(lang, 'Done by:', 'যা ব্যবহার করে:')}</b> {s.model}</p>
              {s.number && <p className="story-number">{s.number}</p>}
            </div>
          </li>
        ))}
      </ol>
    </div>
  );
}
