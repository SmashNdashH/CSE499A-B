// Try it: the 8-bit before-and-after model on the visitor's own photos, inside their browser. The page
// prepares each picture (says what it did to it), a worker runs the model and measures the result, and
// the same building map as Explore shows it, with the before/after slider.
import { Fragment, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import type { PairEntry } from '../types/disaster.ts';
import { pairUrl } from '../core/gallery.ts';
import { AFTER_ONLY_MODEL, FIELD_MODEL } from '../core/modelConfig.ts';
import type { RunMessage, RunRequest } from '../core/segment.worker.ts';
import { prettyEvent, useGalleryIndex } from '../core/useGallery.ts';
import { eventLabel, tx, useLang, type Lang } from '../core/i18n.ts';
import { Num, Provenance } from './ResultsTables.tsx';
import { Workspace, type OwnImage } from './Workspace.tsx';

type Role = (typeof FIELD_MODEL.images)[number];
const SIZE = FIELD_MODEL.size;
const MB = (bytes: number) => (bytes / 1e6).toFixed(1);
const ROLE_LABEL: Record<Lang, Record<Role, string>> = {
  en: { before: 'The photo from before the disaster', after: 'The photo from after the disaster' },
  bn: { before: 'দুর্যোগের আগের ছবি', after: 'দুর্যোগের পরের ছবি' },
};
/** A file name that may wrap after its underscores, never in the middle of a number. */
const breakAtUnderscores = (s: string) => s.split('_').map((part, i) => <Fragment key={i}>{i > 0 && <>_<wbr /></>}{part}</Fragment>);

interface Prepared {
  name: string;
  rgba: Uint8ClampedArray;
  /** The picture the model reads, as a PNG on this device. */
  url: string;
  /** What was done to the visitor's picture to make it the model's size. */
  note: string;
  /** Set when the picture is a gallery photo, not the visitor's own: the result is labelled so. */
  gallery?: PairEntry;
}

type Run =
  | { status: 'idle' }
  | { status: 'busy'; stage: 'download' | 'loading' | 'running' | 'measuring'; loaded: number }
  | { status: 'error'; reason: 'no-model' | 'failed' | 'unreadable'; detail?: string }
  | { status: 'done'; result: OwnImage; maskUrl: string; modelSeconds: number; afterSeconds: number; loadSeconds: number; threads: number };

const toBlobUrl = (canvas: HTMLCanvasElement) =>
  new Promise<string>((resolve) => canvas.toBlob((b) => resolve(URL.createObjectURL(b!)), 'image/png'));

/** Cuts the middle square out of a picture and resizes it to the model's size. */
async function prepare(source: Blob, name: string): Promise<Prepared> {
  const bmp = await createImageBitmap(source, { colorSpaceConversion: 'none' });
  const { width: w, height: h } = bmp;
  const side = Math.min(w, h);
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = SIZE;
  const ctx = canvas.getContext('2d', { willReadFrequently: true })!;
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(bmp, Math.floor((w - side) / 2), Math.floor((h - side) / 2), side, side, 0, 0, SIZE, SIZE);
  bmp.close();
  const px = (a: number, b: number) => `${a.toLocaleString('en')} × ${b.toLocaleString('en')} px`;
  const note = w === SIZE && h === SIZE
    ? `It is ${px(w, h)}, the size the model reads, so nothing was changed.`
    : w === h
      ? `It is ${px(w, h)}. The model reads ${px(SIZE, SIZE)}, so the picture was ${w > SIZE ? 'shrunk' : 'enlarged'} to that size.`
      : `It is ${px(w, h)}. The model reads a ${px(SIZE, SIZE)} square, so the middle ${px(side, side)} square was cut out and ${side > SIZE ? 'shrunk' : side < SIZE ? 'enlarged' : 'used'} ${side === SIZE ? 'as it is' : 'to that size'}. The rest of the picture was not read.`;
  return { name, rgba: ctx.getImageData(0, 0, SIZE, SIZE).data, url: await toBlobUrl(canvas), note };
}

/** One value per pixel as a grey PNG on this device (the value in every colour channel). */
function greyPng(values: Uint8Array, side: number): Promise<string> {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = side;
  const image = new ImageData(side, side);
  for (let i = 0; i < values.length; i++) { image.data.set([values[i], values[i], values[i], 255], i * 4); }
  canvas.getContext('2d')!.putImageData(image, 0, 0);
  return toBlobUrl(canvas);
}

const STAGE_TEXT: Record<Lang, Record<'loading' | 'running' | 'measuring', string>> = {
  en: {
    loading: 'Starting the model.',
    running: 'The model is reading the picture. This takes a few seconds, longer on a phone.',
    measuring: 'Finding each building and drawing the heatmap.',
  },
  bn: {
    loading: 'মডেল চালু হচ্ছে।',
    running: 'মডেল ছবিটি পড়ছে। এটি কয়েক সেকেন্ড সময় নেয়, ফোনে আরও কিছুটা বেশি।',
    measuring: 'প্রতিটি ভবন শনাক্ত করে হিটম্যাপ আঁকা হচ্ছে।',
  },
};

export function TryItRunner() {
  const lang = useLang();
  const index = useGalleryIndex();
  const [pictures, setPictures] = useState<Partial<Record<Role, Prepared>>>({});
  const [run, setRun] = useState<Run>({ status: 'idle' });
  // "I have only an after-photo" (Plan 4, Task B): R9 in 8 bits instead of R11, one photo.
  const [afterOnly, setAfterOnly] = useState(false);
  const model = afterOnly ? AFTER_ONLY_MODEL : FIELD_MODEL;
  const readsBefore = model.images.includes('before');
  /** The boxes are shown before-photo first, as people think of the pair; the model's channel order stays model.images. */
  const shown = (['before', 'after'] as Role[]).filter((r) => model.images.includes(r));
  const worker = useRef<Worker | null>(null);
  useEffect(() => () => worker.current?.terminate(), []);

  const ready = model.images.every((role) => pictures[role]);
  const busy = run.status === 'busy';
  // The moving background is hidden while the model runs (site.css): drawing it takes processor
  // time the model needs. In our test a run took about 2 s longer with it.
  useEffect(() => {
    document.documentElement.toggleAttribute('data-model-running', busy);
    return () => document.documentElement.removeAttribute('data-model-running');
  }, [busy]);

  const choose = async (role: Role, source: Blob, name: string, gallery?: PairEntry) => {
    try {
      const next = { ...(await prepare(source, name)), gallery };
      setPictures((p) => { if (p[role]) URL.revokeObjectURL(p[role].url); return { ...p, [role]: next }; });
      setRun({ status: 'idle' });
    } catch {
      setRun({ status: 'error', reason: 'unreadable' });
    }
  };
  const chooseSample = async (pair: PairEntry) => {
    for (const role of model.images) {
      const r = await fetch(pairUrl(pair.id, `${role}.webp`));
      // The pair's name, not pair.info.image: that is the after-photo's file name, and the before-photo isn't named in pair.json.
      if (r.ok) await choose(role, await r.blob(), `${pair.id} (the gallery's ${role} photo)`, pair);
    }
  };

  const start = () => {
    const after = pictures.after;
    const before = readsBefore ? pictures.before : undefined;
    if (!ready || !after) return;
    worker.current ??= new Worker(new URL('../core/segment.worker.ts', import.meta.url), { type: 'module' });
    worker.current.onerror = (e) => setRun({ status: 'error', reason: 'failed', detail: e.message });
    worker.current.onmessage = async ({ data: m }: MessageEvent<RunMessage>) => {
      if (m.type === 'download') setRun({ status: 'busy', stage: 'download', loaded: m.loaded });
      else if (m.type === 'stage') setRun({ status: 'busy', stage: m.stage, loaded: model.bytes });
      else if (m.type === 'error') setRun({ status: 'error', reason: m.reason, detail: m.detail });
      else {
        // A gallery photo keeps its own event and origin on every label; only a picture the
        // visitor brought is called theirs.
        const from = after.gallery?.info;
        const pair: PairEntry = {
          id: 'your-image', has_before: Boolean(before), has_after: true,
          info: {
            event: from ? `${from.event} (gallery photo)` : 'your image', source: from?.source ?? 'other',
            split: from ? `a gallery photo from DisasterM3, ${from.split}; this map was made on this device just now` : 'your own image, read on this device, not from our dataset',
            image: after.name, width: SIZE, height: SIZE,
          },
          methods: [{
            id: readsBefore ? 'pair-model-int8' : 'after-only-int8', has_report_inputs: false,
            source: {
              model: readsBefore
                ? 'A U-Net that reads the before and after photos together, stored as 8-bit numbers, run in this browser'
                : 'The after-photo-only model: a U-Net that reads only the after photo, stored as 8-bit numbers, run in this browser',
              tta: false, checkpoint: model.file.split('/').pop()!, notebook: model.notebook,
              date: new Intl.DateTimeFormat('en-CA').format(new Date()),
            },
          }],
        };
        const [heat, maskUrl] = await Promise.all([greyPng(m.heat, 256), greyPng(m.mask, SIZE)]);
        setRun((old) => {
          if (old.status === 'done') { URL.revokeObjectURL(old.maskUrl); URL.revokeObjectURL(old.result.urls.heat); }
          return {
            status: 'done', maskUrl, modelSeconds: m.modelSeconds, afterSeconds: m.afterSeconds, loadSeconds: m.loadSeconds, threads: m.threads,
            result: { pair, buildings: m.buildings, hotspots: m.hotspots, urls: { after: after.url, before: before?.url, heat } },
          };
        });
      }
    };
    setRun({ status: 'busy', stage: 'download', loaded: 0 });
    const request: RunRequest = { pictures: model.images.map((role) => pictures[role]!.rgba), name: after.name, afterOnly };
    worker.current.postMessage(request);
  };

  const samples = index?.pairs.filter((p) => p.has_after && (p.has_before || !readsBefore)) ?? [];

  return (
    <>
      <div className="a-panel try-about">
        <h2>{tx(lang, 'What runs here', 'এখানে কী চলে')}</h2>
        {afterOnly ? (
          <>
            <p>{lang === 'bn'
              ? <>শুধু-পরের-ছবি মডেল: একই ধরনের একটি U-Net যা আগের ছবি না থাকলে কেবল দুর্যোগের পরের ছবিটি পড়ে। প্রতিটি সংখ্যা ৮-বিটে সংরক্ষিত, তাই ফাইলটির আকার মাত্র <Num id="field_model_size" /> এবং গ্রাফিক্স কার্ড ছাড়াই ল্যাপটপ বা ফোনে চলতে পারে।</>
              : <>The after-photo-only model: a U-Net of the same kind that reads only the photo taken after the disaster, for a disaster with no before-photo. Its numbers are stored in 8 bits each, which makes it a <Num id="field_model_size" /> file that a laptop or a phone can run without a graphics card.</>}</p>
            <p>{lang === 'bn'
              ? <>আগের ছবি না থাকায় মানচিত্র তুলনামূলক কম ভবন শনাক্ত করে: ৬০৫টি ভ্যালিডেশন জোড়ায় সব শ্রেণির গড় IoU <Num id="field_unet_miou_clean" />, যেখানে আগে-ও-পরের মডেলের স্কোর <Num id="pair_unet_miou_clean" /> (উভয়ই পূর্ণ নির্ভুলতায় ৮টি ঘোরানো দৃশ্যের গড়)। </>
              : <>Without a before-photo the map finds fewer buildings: on the 605 clean validation pairs this model scores <Num id="field_unet_miou_clean" /> averaged over all classes, against <Num id="pair_unet_miou_clean" /> for the before-and-after model (both at full precision, averaged over 8 flipped and rotated views). </>}
              <Provenance id="field_unet_miou_clean" />
            </p>
            <p>{tx(lang, 'It learned from satellite photos taken from straight above. On a phone photo, a picture taken at an angle or a very different zoom, expect a poor map.', 'এটি সোজা ওপর থেকে তোলা স্যাটেলাইট ছবি থেকে শিখেছে। ফোনের ছবি, তির্যক ছবি বা ভিন্ন জুমে ফলাফল খারাপ হবে।')}</p>
          </>
        ) : (<>
        <p>{lang === 'bn'
          ? <>আগে-ও-পরের মডেল: একটি U-Net যা দুর্যোগের আগের ও পরের দুটি ছবি একসাথে পড়ে যাতে ধ্বংসস্তূপ হওয়ার আগে ভবন কোথায় ছিল তা বুঝতে পারে। ৮-বিটে সংরক্ষিত ফাইলটির আকার <Num id="pair_model_int8_size" />, যা গ্রাফিক্স কার্ড ছাড়াই ল্যাপটপ বা ফোনে চলে।</>
          : <>The before-and-after model: a U-Net (a network that labels every pixel) that reads the photo taken before the disaster and the photo taken after it together, so it can see where a building stood before it became rubble. Its numbers are stored in 8 bits each, which makes it a <Num id="pair_model_int8_size" /> file that a laptop or a phone can run without a graphics card.</>}</p>
        <p>{lang === 'bn'
          ? <>এখানে যে ফাইলটি চলে তা ৬০৫টি ভ্যালিডেশন জোড়ায় ধ্বংসপ্রাপ্ত ভবনে <Num id="pair_model_int8_destroyed_iou_clean" /> এবং সব শ্রেণির গড় IoU <Num id="pair_model_int8_miou_clean" /> পায়। পূর্ণ নির্ভুলতায় ৮টি ঘোরানো দৃশ্যের গড়ে এর স্কোর <Num id="pair_unet_miou_clean" />। পূর্ণ সারণি দেখতে <Link to="/results">ফলাফল</Link> পৃষ্ঠা দেখুন। </>
          : <>The exact file that runs here scores <Num id="pair_model_int8_destroyed_iou_clean" /> on destroyed buildings and <Num id="pair_model_int8_miou_clean" /> averaged over all classes, on the 605 clean validation pairs, with one prediction per pair. At full precision, averaged over 8 flipped and rotated views, the same model scores <Num id="pair_unet_miou_clean" /> averaged over all classes. <Link to="/results">Results</Link> has the whole table, with find-then-grade, which does better on destroyed buildings. These are IoU: the overlap between the pixels the model marks and the true ones, from 0 (none) to 1 (exact). </>}
          <Provenance id="pair_model_int8_miou_clean" />
        </p>
        <p>{tx(lang,
          'It learned from satellite photos taken from straight above. The two photos must show the same place, at the same size and from the same angle, because it compares them pixel by pixel. On a phone photo, a picture taken at an angle or a very different zoom, expect a poor map.',
          'এটি সোজা ওপর থেকে তোলা স্যাটেলাইট ছবি থেকে শিখেছে। দুটি ছবি একই জায়গার, একই আকারের ও একই কোণ থেকে তোলা হতে হবে, কারণ এটি পিক্সেল ধরে তুলনা করে। ফোনের ছবি বা তির্যক ছবিতে মানচিত্র খারাপ আসবে।',
        )}</p>
        </>)}
        <p className="decision">{tx(lang, 'Your photos never leave your device. The model is downloaded once, then it runs inside this browser tab; nothing is uploaded.', 'আপনার ছবি কখনো ডিভাইসের বাইরে যায় না। মডেলটি একবার ডাউনলোড হয়ে এই ব্রাউজার ট্যাবেই চলে; কিছুই আপলোড হয় না।')}</p>
      </div>

      <div className="a-panel try-pick">
        <h2>{model.images.length > 1 ? tx(lang, 'Choose the photos', 'ছবিগুলো বেছে নিন') : tx(lang, 'Choose a photo', 'একটি ছবি বেছে নিন')}</h2>
        <div className="oc-switches try-switch">
          <label>
            <input type="checkbox" role="switch" checked={afterOnly} disabled={busy} data-after-only
              onChange={(e) => { setAfterOnly(e.target.checked); setRun({ status: 'idle' }); }} />
            <span>{tx(lang, 'I have only an after-photo', 'আমার কাছে শুধু পরের ছবি আছে')}</span>
          </label>
        </div>
        {shown.map((role) => (
          <div key={role} className="try-file">
            <label>
              <span>{ROLE_LABEL[lang][role]}</span>
              <input type="file" accept="image/*" disabled={busy} data-role={role}
                onChange={(e) => { const f = e.target.files?.[0]; if (f) choose(role, f, f.name); }} />
            </label>
            {pictures[role] && (
              <p className="try-note"><img src={pictures[role].url} alt="" width={72} height={72} /><span><b>{breakAtUnderscores(pictures[role].name)}</b> {pictures[role].note}</span></p>
            )}
          </div>
        ))}
        {samples.length > 0 && (
          <div className="ws-group" role="group" aria-label={tx(lang, 'Photos from the gallery', 'গ্যালারির ছবি')}>
            <span className="try-or">{tx(lang, 'or use a gallery photo:', 'অথবা গ্যালারির ছবি ব্যবহার করুন:')}</span>
            {samples.map((p) => (
              <button key={p.id} type="button" className="ws-chip" disabled={busy} onClick={() => chooseSample(p)}>{eventLabel(lang, prettyEvent(p.info.event))}</button>
            ))}
          </div>
        )}
        <div className="a-actions">
          <button type="button" className="a-btn" disabled={!ready || busy} onClick={start}>
            {run.status === 'done'
              ? tx(lang, 'Run the model again', 'মডেলটি আবার চালান')
              : (lang === 'bn' ? `মডেল চালান (প্রথমবার ${MB(model.bytes)} MB ডাউনলোড)` : `Run the model (a ${MB(model.bytes)} MB download the first time)`)}
          </button>
        </div>

        <div className="try-status" role="status" aria-live="polite">
          {run.status === 'busy' && run.stage === 'download' && (
            <label>
              <span>{lang === 'bn' ? `মডেল ডাউনলোড হচ্ছে: ${MB(run.loaded)} / ${MB(model.bytes)} MB` : `Downloading the model: ${MB(run.loaded)} of ${MB(model.bytes)} MB`}</span>
              <progress max={model.bytes} value={run.loaded} />
            </label>
          )}
          {run.status === 'busy' && run.stage !== 'download' && <p>{STAGE_TEXT[lang][run.stage]}</p>}
          {run.status === 'error' && run.reason === 'unreadable' && <p className="ws-missing">{tx(lang, 'This file could not be read as a picture. Try a PNG or a JPEG.', 'এই ফাইলটি ছবি হিসেবে পড়া যায়নি। PNG বা JPEG ছবি ব্যবহার করুন।')}</p>}
          {run.status === 'error' && run.reason === 'no-model' && (
            <p className="ws-missing">{tx(lang, 'The model file is not part of this copy of the site, so nothing can be run here. Nothing was sent anywhere. The gallery on the Explore page shows the same kind of map.', 'এই কপিতে মডেল ফাইল নেই, তাই এখানে চালানো সম্ভব নয়। কিছুই কোথাও পাঠানো হয়নি। মানচিত্র দেখুন পৃষ্ঠায় একই ধরনের গ্যালারি মানচিত্র আছে।')}</p>
          )}
          {run.status === 'error' && run.reason === 'failed' && (
            <p className="ws-missing">{lang === 'bn'
              ? `এই ব্রাউজারে মডেল চালানো যায়নি${run.detail ? ` (${run.detail.slice(0, 200)})` : ''}। এর জন্য WebAssembly ও প্রায় ১ জিবি ফাঁকা মেমোরি প্রয়োজন। কিছুই কোথাও পাঠানো হয়নি।`
              : `The model could not run in this browser${run.detail ? ` (${run.detail.slice(0, 200)})` : ''}. It needs a browser with WebAssembly and about 1 GB of free memory. Nothing was sent anywhere.`}</p>
          )}
          {run.status === 'done' && (
            <p data-model-seconds={run.modelSeconds.toFixed(2)} data-threads={run.threads}>
              {lang === 'bn' ? (
                <>সম্পন্ন। মডেলটি {run.threads} থ্রেডে <b className="num">{run.modelSeconds.toFixed(1)} s</b> সময়ে ছবিটি পড়েছে{run.loadSeconds > 0 && ` (ডাউনলোড ও চালু হতে ${run.loadSeconds.toFixed(1)} s)`}; ভবন শনাক্তকরণ ও হিটম্যাপ তৈরিতে লেগেছে {run.afterSeconds.toFixed(1)} s। নিচের অবস্থান, আয়তন ও দূরত্ব {SIZE} × {SIZE} ছবির পিক্সেলে।</>
              ) : (
                <>Done. The model read the picture in <b className="num">{run.modelSeconds.toFixed(1)} s</b> on {run.threads} {run.threads === 1 ? 'thread' : 'threads'}
                {run.loadSeconds > 0 && <>, after {run.loadSeconds.toFixed(1)} s to download and start it</>}; finding the buildings and the heatmap took {run.afterSeconds.toFixed(1)} s.
                Positions, areas and distances below are in pixels of the {SIZE} × {SIZE} picture the model read.</>
              )}
            </p>
          )}
        </div>
      </div>

      {run.status === 'done' && (
        <>
          <Workspace key={run.maskUrl} palette="dark" own={run.result} />
          <p className="try-mask">
            <a className="a-btn a-btn-quiet" href={run.maskUrl} download={`mask_${run.result.pair.info.image.replace(/\.[^.]+$/, '').replace(/[^\w-]+/g, '_')}.png`} data-mask>
              {tx(lang, 'Download the raw mask (PNG)', 'মূল মাস্ক ডাউনলোড করুন (PNG)')}
            </a>
            <span className="ws-note">{tx(lang, 'One value per pixel: 0 background, 1 intact, 2 damaged, 3 destroyed. In a picture viewer it looks black; it is meant for other software.', 'প্রতি পিক্সেলে একটি মান: ০ পটভূমি, ১ অক্ষত, ২ ক্ষতিগ্রস্ত, ৩ ধ্বংসপ্রাপ্ত। সাধারণ ইমেজ ভিউয়ারে এটি কালো দেখায়; এটি অন্যান্য সফটওয়্যারের জন্য।')}</span>
          </p>
        </>
      )}
    </>
  );
}
