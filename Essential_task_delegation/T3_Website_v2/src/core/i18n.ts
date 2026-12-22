// Minimal offline i18n store and dictionary (English / Bangla, phase 1 of A10).
// Every number still comes from facts.json or the building table. The Bangla text was machine-translated, then
// read by a Bangla-reading teammate (review returned 18 Dec, no corrections, confirmed 21 Dec); the note now says so.
import { useSyncExternalStore } from 'react';

export type Lang = 'en' | 'bn';

const STORAGE_KEY = 'aftermap_lang';
const listeners = new Set<() => void>();

function readInitial(): Lang {
  try {
    if (typeof window !== 'undefined' && window.localStorage.getItem(STORAGE_KEY) === 'bn') return 'bn';
  } catch { /* private mode or SSR */ }
  return 'en';
}

let current: Lang = readInitial();

export const langStore = {
  get: (): Lang => current,
  set(next: Lang) {
    if (next === current) return;
    current = next;
    try {
      if (typeof window !== 'undefined') window.localStorage.setItem(STORAGE_KEY, next);
    } catch { /* ignore storage restrictions */ }
    if (typeof document !== 'undefined') document.documentElement.lang = next;
    listeners.forEach((fn) => fn());
  },
  subscribe(fn: () => void) {
    listeners.add(fn);
    return () => { listeners.delete(fn); };
  },
};

export function useLang(): Lang {
  return useSyncExternalStore(langStore.subscribe, langStore.get, () => 'en');
}

/** Inline bilingual selector: returns Bangla when active, keeping English exact for tests and default view. */
export function tx<T>(lang: Lang, en: T, bn: T): T {
  return lang === 'bn' ? bn : en;
}

const BN_CLASS: Record<1 | 2 | 3, string> = { 1: 'অক্ষত', 2: 'ক্ষতিগ্রস্ত', 3: 'ধ্বংসপ্রাপ্ত' };
const EN_CLASS: Record<1 | 2 | 3, string> = { 1: 'intact', 2: 'damaged', 3: 'destroyed' };
export function classLabel(lang: Lang, c: 1 | 2 | 3): string {
  return lang === 'bn' ? BN_CLASS[c] : EN_CLASS[c];
}

const BN_EVENTS: Record<string, string> = {
  'hurricane harvey': 'হারিকেন হার্ভি',
  'midwest flooding': 'মিডওয়েস্ট বন্যা',
  'moore tornado': 'মুর টর্নেডো',
  'palu tsunami': 'পালু সুনামি',
  'santa rosa wildfire': 'সান্তা রোসা দাবানল',
  'turkey earthquake': 'তুরস্ক ভূমিকম্প',
  'your image': 'আপনার ছবি',
};
export function eventLabel(lang: Lang, pretty: string): string {
  if (lang !== 'bn') return pretty;
  const low = pretty.toLowerCase();
  if (BN_EVENTS[low]) return BN_EVENTS[low];
  const m = low.match(/^(.+?)\s*\(gallery photo\)$/);
  if (m && BN_EVENTS[m[1]]) return `${BN_EVENTS[m[1]]} (গ্যালারির ছবি)`;
  return pretty;
}

const BN_METHODS: Record<string, string> = {
  'before-after-unet': 'আগে-ও-পরের মডেল',
  'before-after-unet-int8': 'আগে-ও-পরের মডেল (৮-বিট)',
  'pair-model': 'আগে-ও-পরের মডেল',
  'pair-model-int8': 'আগে-ও-পরের মডেল (৮-বিট)',
  'find-then-grade': 'খুঁজে-গ্রেড মডেল',
  'after-only-unet': 'শুধু-পরের-ছবি মডেল',
  'after-only': 'শুধু-পরের-ছবি মডেল',
  'after-only-int8': 'শুধু-পরের-ছবি মডেল (৮-বিট)',
  'c4': 'হাইব্রিড মানচিত্র',
};
export function methodLabelFor(lang: Lang, id: string, fallback: string): string {
  return lang === 'bn' ? (BN_METHODS[id] ?? fallback) : fallback;
}

const BN_MISTAKES = ['সঠিক শ্রেণি', 'ভুল শ্রেণি', 'বাদ পড়া ভবন', 'ভুল শনাক্তকরণ'] as const;
export function mistakeLabel(lang: Lang, index: number, fallback: string): string {
  return lang === 'bn' ? (BN_MISTAKES[index] ?? fallback) : fallback;
}

const BN_REPORTS: Record<string, string> = {
  'expert_team_report.txt': 'বিশেষজ্ঞ দল',
  'emergency_team_report.txt': 'জরুরি উদ্ধার দল',
  'resource_allocation_report.txt': 'সম্পদ বণ্টন',
  'government_report.txt': 'সরকারি সংস্থা',
  'public_community_report.txt': 'সাধারণ জনগণ',
  'reconstruction_report.txt': 'পুনর্গঠন',
};
export function reportTabLabel(lang: Lang, file: string, fallback: string): string {
  return lang === 'bn' ? (BN_REPORTS[file] ?? fallback) : fallback;
}

const BN_WHERE: Record<string, string> = {
  'north-west': 'উত্তর-পশ্চিম অংশে',
  'north-east': 'উত্তর-পূর্ব অংশে',
  'south-west': 'দক্ষিণ-পশ্চিম অংশে',
  'south-east': 'দক্ষিণ-পূর্ব অংশে',
  'north': 'উত্তর অংশে',
  'south': 'দক্ষিণ অংশে',
  'east': 'পূর্ব অংশে',
  'west': 'পশ্চিম অংশে',
  'centre': 'কেন্দ্রে',
  'center': 'কেন্দ্রে',
};
export function whereLabel(lang: Lang, w: string): string {
  if (lang !== 'bn') return w;
  return BN_WHERE[w.toLowerCase()] ?? w;
}

export function roleLabel(lang: Lang, role: string): string {
  if (lang !== 'bn') return role;
  if (role === 'Team lead') return 'দলনেতা';
  if (role === 'Research engineer') return 'গবেষণা প্রকৌশলী';
  return role;
}

export const COURSE_BN = 'নর্থ সাউথ ইউনিভার্সিটি, CSE499B, সেকশন ১৩, গ্রুপ ৫';

export const UI = {
  en: {
    skip: 'Skip to the content',
    subtitle: 'Building damage from before-and-after satellite photos, offline',
    navLabel: 'Pages',
    langLabel: 'Language',
    pages: {
      '/': 'Home',
      '/how': 'How it works',
      '/explore': 'Explore',
      '/try': 'Try it',
      '/results': 'Results',
      '/reports': 'Reports',
      '/about': 'About',
    },
    reloadUpdate: 'Reload to update',
    installApp: 'Install app',
    decisionLine: "A model's estimate, to be checked by people on the ground.",
    machineNote: '',
    homeHeroA: 'See what a disaster did,',
    homeHeroB: 'building by building.',
    howTitle: 'How it works',
    howLede: 'Scroll down. The same pair of photos stays in view and changes at each step, so you see what every part of the system adds. Benchmark numbers measure each part on its own; the full chain ran end to end offline to write sixty reports across ten unseen test pairs (two shown in full on Reports).',
    exploreTitle: 'Click a building',
    exploreLede: 'Every outline is one row of the building table. Click one for its facts, press a count to light up its buildings, or ask one of the fixed questions.',
    tryTitle: 'Run the model on your own photos',
    tryLede: 'Choose two satellite photos of the same place, one taken before a disaster and one after, or only the after-photo if there is no before-photo. The model runs inside your browser, so the photos never leave your device.',
    tryNote: 'This app reads satellite photos, or aerial photos taken straight down, as a before-and-after pair of the same place. It is built for rescue coordinators planning across an area, and does not read ground or phone photos of a single building.',
    resultsTitle: 'What we measured',
    resultsLede: 'Each chart below measures one part of the system on its own model and test set, so these numbers must not be read as one combined score. On ten unseen test pairs the parts also ran end to end offline to write sixty checked reports.',
    reportsTitle: 'The reports, written offline',
    reportsLede: "Twelve reports our system wrote for two unseen satellite pairs come first. Below them is the first offline run, on DisasTeller's own sample photos, with its known errors marked.",
    aboutTitle: "What it can't do yet",
    aboutLede: 'A map like this can send people to the wrong place if it is trusted too far. These are its known limits.',
    aboutIdeas: 'Future ideas, not built',
    aboutTeam: 'The team',
    summaryHeading: 'Written summary',
    summaryCodeNote: "Written by code from this map's building table, not by an AI model.",
    summaryLikely: 'Likely counts',
    summaryLookFirst: 'Look here first',
    summarySafe: 'Open ground farthest from damage',
  },
  bn: {
    skip: 'মূল বিষয়বস্তুতে যান',
    subtitle: 'দুর্যোগের আগে ও পরের স্যাটেলাইট ছবি থেকে ভবনের ক্ষতির মানচিত্র, অফলাইনে',
    navLabel: 'পৃষ্ঠাসমূহ',
    langLabel: 'ভাষা',
    pages: {
      '/': 'হোম',
      '/how': 'কীভাবে কাজ করে',
      '/explore': 'মানচিত্র দেখুন',
      '/try': 'নিজে পরীক্ষা করুন',
      '/results': 'ফলাফল',
      '/reports': 'প্রতিবেদন',
      '/about': 'সীমাবদ্ধতা ও দল',
    },
    reloadUpdate: 'নতুন সংস্করণ লোড করুন',
    installApp: 'অ্যাপ ইনস্টল করুন',
    decisionLine: 'এটি মডেলের অনুমান, মাঠে থাকা মানুষদের দ্বারা যাচাই করতে হবে।',
    machineNote: 'বাংলা লেখা একজন বাংলাভাষী পাঠক যাচাই করেছেন। সংখ্যাগুলো সরাসরি ভবন সারণি ও ফলাফল ফাইল থেকে নেওয়া।',
    homeHeroA: 'দুর্যোগে কোথায় কী ক্ষতি হয়েছে,',
    homeHeroB: 'ভবন ধরে ধরে দেখুন।',
    howTitle: 'কীভাবে কাজ করে',
    howLede: 'নিচে স্ক্রল করুন। একই জোড়া ছবি সামনে থাকে এবং প্রতিটি ধাপে সিস্টেমের প্রতিটি অংশ কী যোগ করে তা দেখায়। বেঞ্চমার্ক সংখ্যাগুলো প্রতিটি অংশকে আলাদাভাবে মাপে; পুরো চেইনটি ইন্টারনেট ছাড়া ১০টি অদেখা পরীক্ষামূলক জোড়ায় একসাথে চলে ৬০টি প্রতিবেদন লিখেছে।',
    exploreTitle: 'যেকোনো ভবনে ক্লিক করুন',
    exploreLede: 'প্রতিটি সীমারেখা ভবন সারণির একটি সারি। তথ্য দেখতে যেকোনো ভবনে ক্লিক করুন, সংখ্যা বোতামে চাপ দিয়ে সেই শ্রেণির ভবন চিহ্নিত করুন, অথবা নির্দিষ্ট প্রশ্ন করুন।',
    tryTitle: 'নিজের ছবিতে মডেল চালান',
    tryLede: 'একই জায়গার দুর্যোগের আগে ও পরের দুটি স্যাটেলাইট ছবি বেছে নিন, অথবা আগের ছবি না থাকলে কেবল পরের ছবি দিন। মডেলটি আপনার ব্রাউজারেই চলে, তাই কোনো ছবি ডিভাইসের বাইরে যায় না।',
    tryNote: 'এই অ্যাপটি সোজা ওপর থেকে তোলা স্যাটেলাইট বা আকাশচিত্রের আগে-পরের জোড়া পড়ে। এটি পুরো এলাকার উদ্ধার পরিকল্পনার জন্য তৈরি; রাস্তার স্তর থেকে ফোনে তোলা একক ভবনের ছবির জন্য নয়।',
    resultsTitle: 'আমরা যা পরিমাপ করেছি',
    resultsLede: 'নিচের প্রতিটি চার্ট সিস্টেমের একটি অংশকে তার নিজস্ব মডেল ও পরীক্ষামূলক ছবিতে আলাদাভাবে মাপে, তাই এগুলোকে একত্রে একটি স্কোর হিসেবে পড়া উচিত নয়। ১০টি অদেখা জোড়ায় পুরো চেইনটি অফলাইনে একসাথে চলে ৬০টি যাচাইকৃত প্রতিবেদন লিখেছে।',
    reportsTitle: 'অফলাইনে লেখা প্রতিবেদনসমূহ',
    reportsLede: 'দুটি অদেখা স্যাটেলাইট জোড়ার জন্য আমাদের সিস্টেমের লেখা ১২টি প্রতিবেদন প্রথমে দেখানো হয়েছে। এর নিচে রয়েছে ডিসাসটেলারের নিজস্ব নমুনা ছবিতে প্রথম অফলাইন রান, যেখানে জানা ভুলগুলো চিহ্নিত করা আছে।',
    aboutTitle: 'এটি এখনো যা করতে পারে না',
    aboutLede: 'এ ধরনের মানচিত্রের ওপর অতিরিক্ত নির্ভর করলে উদ্ধারকর্মীরা ভুল জায়গায় যেতে পারেন। এখানে সিস্টেমের জানা সীমাবদ্ধতাগুলো দেওয়া হলো।',
    aboutIdeas: 'ভবিষ্যৎ পরিকল্পনা, এখনো তৈরি হয়নি',
    aboutTeam: 'আমাদের দল',
    summaryHeading: 'লিখিত সারসংক্ষেপ',
    summaryCodeNote: 'এই মানচিত্রের ভবন সারণি থেকে কোড দিয়ে তৈরি, কোনো এআই মডেল এটি লেখেনি। যন্ত্র-অনূদিত, ব্যবহারের আগে যাচাই করুন।',
    summaryLikely: 'সম্ভাব্য সংখ্যা',
    summaryLookFirst: 'প্রথমে এখানে দেখুন',
    summarySafe: 'ক্ষতি থেকে সবচেয়ে দূরে খোলা জায়গা',
  },
} as const;
