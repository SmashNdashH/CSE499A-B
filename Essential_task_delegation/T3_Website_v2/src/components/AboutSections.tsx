// What the system can't do yet, and the ideas that are planned but not built. Every number comes
// from the facts file; a fact that isn't public yet is absent, and its line is left out with it.
import { fact } from '../core/facts.ts';
import { tx, useLang } from '../core/i18n.ts';
import { Note, Num, Provenance } from './ResultsTables.tsx';
// Rule: any sentence about a fact that isn't public yet goes in that fact's `note`, never in this file.

export function Limitations() {
  const lang = useLang();
  return (
    <ul className="limits">
      <li>
        <b>{tx(lang, 'Only satellite or straight-down aerial photo pairs.', 'শুধু স্যাটেলাইট বা সোজা ওপর থেকে তোলা আকাশচিত্রের জোড়া।')}</b>{' '}
        {tx(lang,
          'This app reads before-and-after satellite or nadir aerial photos of the same place for rescue coordinators planning across an area; it does not read ground or phone photos of a single building.',
          'এই অ্যাপটি পুরো এলাকায় উদ্ধার পরিকল্পনার জন্য একই জায়গার আগে-ও-পরের স্যাটেলাইট বা সোজা ওপর থেকে তোলা আকাশচিত্র পড়ে; রাস্তার স্তর থেকে ফোনে তোলা একক ভবনের ছবি পড়ে না।',
        )}
      </li>
      <li>
        <b>{tx(lang, 'Each benchmark score tests one part on its own.', 'প্রতিটি বেঞ্চমার্ক স্কোর একটি অংশকে আলাদাভাবে মাপে।')}</b>{' '}
        {lang === 'bn'
          ? <>১০টি অদেখা পরীক্ষামূলক জোড়ায় সব অংশ একসাথে অফলাইন চেইনে চলে ৬০টি প্রতিবেদন লিখেছে, যেখানে <Num id="report_numbers_checked_ten" />টি যাচাইকৃত সংখ্যার মধ্যে ভুল ছিল <Num id="report_number_check_ten" />। তবে ফলাফল পৃষ্ঠায় প্রতিটি অংশ নিজস্ব পরীক্ষামূলক সেটে মাপা, আর নিজে পরীক্ষা করুন পৃষ্ঠায় ৮-বিট আগে-ও-পরের মডেল ৮টি ঘোরানো দৃশ্য ছাড়াই চলে। </>
          : <>On ten unseen test pairs the parts ran end to end as one offline chain, writing sixty reports with <Num id="report_number_check_ten" /> wrong among <Num id="report_numbers_checked_ten" /> checked numbers. On Results, however, each part is measured on its own test set and model, and Try it runs the before-and-after model in 8 bits without the 8 flipped and rotated views. </>}
        <Provenance id="report_number_check_ten" />
      </li>
      <li>
        <b>{tx(lang, 'Distances and areas on this site are in pixels.', 'এই সাইটে দূরত্ব ও আয়তন পিক্সেলে দেখানো হয়।')}</b>{' '}
        {tx(lang,
          "DisasterM3's masks carry no ground scale, so no number shown on this site is in metres yet (xBD's own label files do carry coordinates and ground scale).",
          'DisasterM3-এর মাস্কে ভূমির স্কেল নেই, তাই এই সাইটে এখনো মিটারে কোনো সংখ্যা দেখানো হয় না (xBD-এর নিজস্ব লেবেল ফাইলে স্থানাঙ্ক ও ভূমির স্কেল আছে)।',
        )}
      </li>
      {fact('generated_before_miou') && (
        <li>
          <b>{tx(lang, 'Without a before photo, generated before-photos failed.', 'আগের ছবি না থাকলে কৃত্রিম আগের ছবি তৈরি ব্যর্থ হয়েছে।')}</b>{' '}
          {lang === 'bn'
            ? <>পরের ছবি থেকে আগের ছবি অনুমান করতে প্রশিক্ষিত দুটি ইমেজ জেনারেটর আগে-ও-পরের মডেলে <Num id="generated_before_miou" /> mIoU পেয়েছে, যা <Num id="generated_before_bar" /> মানদণ্ড ছুঁতে পারেনি এবং শুধু-পরের-ছবি মডেলের (<Num id="field_unet_miou_clean" />) চেয়েও কম। তাই আগের ছবি না থাকলে সিস্টেম সরাসরি শুধু-পরের-ছবি মডেল ব্যবহার করে। </>
            : <>Two image generators trained to synthesize a before-photo from the after-photo scored <Num id="generated_before_miou" /> mIoU when fed to the before-and-after model, missing the <Num id="generated_before_bar" /> bar and falling below the after-only model (<Num id="field_unet_miou_clean" />). When no before-photo exists, the system therefore uses the after-only model directly. </>}
          <Provenance id="generated_before_miou" />
        </li>
      )}
      {fact('table_counting_accuracy') && (
        <li>
          <b>{tx(lang, 'Building counts are weak.', 'ভবন গণনার নির্ভুলতা এখনো দুর্বল।')}</b>{' '}
          {lang === 'bn'
            ? <>বেঞ্চমার্কের গণনা প্রশ্নের প্রায় এক-তৃতীয়াংশ সঠিক হয় (<Num id="table_counting_accuracy" />), যা বেস ল্যাঙ্গুয়েজ মডেলের (<Num id="base_counting_accuracy" />) সমান। </>
            : <>About a third of the benchmark's counting questions come out right (<Num id="table_counting_accuracy" />), level with the base language model (<Num id="base_counting_accuracy" />).</>}
          <Note id="no_image_rule" /> <Provenance id="table_counting_accuracy" />
        </li>
      )}
      {fact('after_only_finder_recall') && (
        <li>
          <b>{tx(lang, 'Without a before photo, rubble is hard to find.', 'আগের ছবি ছাড়া ধ্বংসস্তূপ চেনা কঠিন।')}</b>{' '}
          {lang === 'bn'
            ? <>শুধু পরের ছবিতে SAM 3-এর ভবন সীমারেখা ধ্বংসপ্রাপ্ত ভবনের মাত্র <Num id="after_only_finder_recall" /> এলাকা ধরতে পারে, কারণ ধ্বংসস্তূপ ভবনের মতো দেখায় না। </>
            : <>On the after photo alone, SAM 3's building outlines cover only <Num id="after_only_finder_recall" /> of the destroyed-building area, because rubble doesn't look like a building. </>}
          <Provenance id="after_only_finder_recall" />
        </li>
      )}
      {fact('misaligned_pairs') && (
        <li>
          <b>{tx(lang, "Many pairs don't line up.", 'অনেক জোড়া ছবি পুরোপুরি মেলে না।')}</b>{' '}
          {lang === 'bn'
            ? <>পরিমাপ করা জোড়াগুলোর <Num id="misaligned_pairs" /> ক্ষেত্রে আগে ও পরের ছবি ২ পিক্সেলের বেশি সরে থাকে, ফলে একটি ভবনের দুটি ক্রপ সামান্য সরে যেতে পারে। </>
            : <>In <Num id="misaligned_pairs" /> of the pairs measured, the before and after photos are shifted by more than 2 pixels, so a building's two crops can be off. </>}
          <Provenance id="misaligned_pairs" />
        </li>
      )}
      {/* An 18 Nov result: its wording lives in the facts file, so it stays out of the build until then. */}
      {fact('test_turkey_destroyed_iou') && (
        <li><Note id="test_turkey_destroyed_iou" /> <Provenance id="test_turkey_destroyed_iou" /></li>
      )}
      <li>
        <b>{tx(lang, "The reports' quality hasn't been judged,", 'প্রতিবেদনগুলোর গুণগত মান এখনো মানব-মূল্যায়ন করা হয়নি,')}</b>{' '}
        {tx(lang,
          'and they contain known errors, such as a made-up hotline number. They are shown word for word, with the errors marked.',
          'এবং এতে জানা কিছু ভুল (যেমন কাল্পনিক হটলাইন নম্বর) রয়েছে। ভুলগুলো চিহ্নিত করে লেখাগুলো অপরিবর্তিতভাবে দেখানো হয়েছে।',
        )}
      </li>
      <li>
        <b>{tx(lang, 'Language models are slow on a laptop processor and not yet measured on a phone.', 'ল্যাপটপ প্রসেসরে ল্যাঙ্গুয়েজ মডেল ধীর, আর ফোনে এখনো মাপা হয়নি।')}</b>{' '}
        {lang === 'bn'
          ? <>গ্রাফিক্স কার্ড ছাড়া ল্যাপটপ প্রসেসরে ইন্টারনেট বন্ধ অবস্থায় আমাদের ৪-বিট 3B মডেল প্রতিটি প্রশ্নের উত্তর দিতে <Num id="laptop_3b_seconds" /> সময় নেয় এবং ৪-বিট 7B প্রতিবেদন চেইন প্রতি জোড়ায় ছয়টি প্রতিবেদন লিখতে <Num id="laptop_report_minutes_wildfire" /> থেকে <Num id="laptop_report_minutes_quake" /> সময় নেয়। </>
          : <>On a laptop processor with no graphics card and the internet off, our 4-bit 3B answers in <Num id="laptop_3b_seconds" /> per question and the 4-bit 7B report chain writes six reports in <Num id="laptop_report_minutes_wildfire" /> to <Num id="laptop_report_minutes_quake" /> per pair. </>}
        <Provenance id="laptop_3b_seconds" /> <Provenance id="laptop_report_minutes_wildfire" />
      </li>
      <li>
        <b>{tx(lang, 'A building the model misses is never counted.', 'মডেল যে ভবন মিস করে তা কখনো গণনায় আসে না।')}</b>{' '}
        {tx(lang,
          'And every class, count and hot spot here is a model\'s estimate.',
          'আর এখানকার প্রতিটি শ্রেণি, সংখ্যা ও ঝুঁকিপূর্ণ অঞ্চল মডেলের অনুমান।',
        )}
      </li>
    </ul>
  );
}

const IDEAS: [string, string, string, string][] = [
  ['Real 3D reconstruction', 'বাস্তব ৩ডি পুনর্গঠন',
    'A 3D model of one disaster site from drone video taken from several angles. Our satellite pairs show each place from one angle only, so it would stand apart from this pipeline. The 3D view on this site is our 2D results raised into blocks, not a reconstruction.',
    'বিভিন্ন কোণ থেকে নেওয়া ড্রোন ভিডিও দিয়ে একটি দুর্যোগ এলাকার ৩ডি মডেল তৈরি। আমাদের স্যাটেলাইট জোড়া শুধু একটি কোণ দেখায়। এই সাইটের ৩ডি দৃশ্য আমাদের ২ডি ফলাফলকে ব্লকে তুলে দেখানো, বাস্তব পুনর্গঠন নয়।'],
  ['Where shaking was strongest', 'কম্পন কোথায় সবচেয়ে তীব্র ছিল',
    'For one earthquake, fitting how damage falls off with distance to estimate the shaking, then checking it against the official shake map. It needs each image placed on a map.',
    'একটি ভূমিকম্পে দূরত্বের সাথে ক্ষতি কীভাবে কমে তা বিশ্লেষণ করে কম্পন অনুমান করা এবং সরকারি শেক ম্যাপের সাথে মিলিয়ে দেখা। এর জন্য প্রতিটি ছবিকে মানচিত্রে বসাতে হবে।'],
  ['Advice on ground sensors', 'ভূমি-সেন্সর বসানোর পরামর্শ',
    "Our first plan (CSE499A) was to suggest where rescuers should place listening devices or radar. Our data has no information about a building's structure or the spaces inside the rubble, so nothing on this site gives such advice.",
    'আমাদের প্রথম পরিকল্পনায় (CSE499A) উদ্ধারকারীরা কোথায় শ্রবণযন্ত্র বা রাডার বসাবেন তা বলার কথা ছিল। আমাদের ডেটায় ধ্বংসস্তূপের ভেতরের ফাঁকা জায়গা বা কাঠামোর তথ্য নেই, তাই এই সাইটে এমন কোনো পরামর্শ দেওয়া হয় না।'],
  ['Thermal imagery', 'থার্মাল চিত্র',
    'Our images are ordinary colour photos, with no thermal channel, so the system cannot see heat.',
    'আমাদের ছবিগুলো সাধারণ রঙিন ছবি, কোনো থার্মাল চ্যানেল নেই, তাই সিস্টেম তাপ শনাক্ত করতে পারে না।'],
  ['Cleared access routes', 'খোলা যাতায়াত পথ',
    'Routing rescue teams along roads that are still open would need the road network and the images placed on a map. Not built.',
    'যে রাস্তাগুলো এখনো খোলা আছে তা ধরে উদ্ধার দল পাঠানো। এর জন্য সড়ক নেটওয়ার্ক এবং ছবিগুলো মানচিত্রে বসানো প্রয়োজন। এখনো তৈরি হয়নি।'],
];

export function FutureIdeas() {
  const lang = useLang();
  return (
    <>
      <p className="limits-note">{tx(lang, "Nothing below is built. Each is described only in words, so it can't be mistaken for a result.", 'নিচের কোনোটিই এখনো তৈরি হয়নি। এগুলো শুধু কথায় বর্ণনা করা হয়েছে যাতে ফলাফল বলে ভুল না হয়।')}</p>
      <dl className="ideas">
        {/* Wording about the 3B lives in the facts file, so it stays out of the build until it's public. */}
        {fact('vl3b_peak_memory') && <div><dt>{tx(lang, 'A smaller report writer', 'আরও ছোট প্রতিবেদন লেখক')}</dt><dd><Note id="vl3b_peak_memory" /> <Provenance id="vl3b_peak_memory" /></dd></div>}
        {IDEAS.map(([t, tBn, d, dBn]) => <div key={t}><dt>{tx(lang, t, tBn)}</dt><dd>{tx(lang, d, dBn)}</dd></div>)}
      </dl>
    </>
  );
}
