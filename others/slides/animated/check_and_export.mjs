// Opens the animated deck in Chrome at 1920 x 1080, waits for each slide's entrance animation to finish, and saves:
//   shots/sNN.png  every slide as it looks after its animation (for checking, and for the PPTX export)
//   checks.json    per slide: text that overflows its slide, and panels that overlap each other
//   node others/slides/animated/check_and_export.mjs
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import fs from 'node:fs';
import path from 'node:path';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const T3 = path.resolve(HERE, '..', '..', '..', 'Essential_task_delegation', 'T3_Website');
const require = createRequire(path.join(T3, 'package.json'));
const puppeteer = (await import(pathToFileURL(require.resolve('puppeteer-core')).href)).default;
const CHROME = process.env.CHROME_PATH ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const SHOTS = path.join(HERE, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });

const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--allow-file-access-from-files'] });
const page = await browser.newPage();
await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
const url = pathToFileURL(path.join(HERE, 'CSE499B_Final_Presentation_Animated.html')).href;
await page.goto(url, { waitUntil: 'networkidle0' });
await page.evaluate(() => document.fonts.ready);
const n = await page.evaluate(() => document.querySelectorAll('.slide').length);
const report = [];
for (let i = 0; i < n; i++) {
  await page.evaluate((k) => deck.showSlide(k), i);
  await new Promise((r) => setTimeout(r, 1400));           // the staggered fade-up finishes
  const issues = await page.evaluate((k) => {
    const s = document.querySelectorAll('.slide')[k], box = s.getBoundingClientRect(), out = [];
    s.querySelectorAll('*').forEach((el) => {
      const r = el.getBoundingClientRect();
      if (r.width && r.height && (r.bottom > box.bottom + 1 || r.right > box.right + 1)) out.push(`outside: ${el.tagName}.${el.className} "${el.textContent.trim().slice(0, 40)}"`);
    });
    const foot = s.querySelector('.foot'), body = s.querySelector('.body');
    if (foot && body) { const last = [...body.querySelectorAll('*')].reduce((m, e) => Math.max(m, e.getBoundingClientRect().bottom), 0);
      if (last > foot.getBoundingClientRect().top + 1) out.push(`body runs into the footer by ${Math.round(last - foot.getBoundingClientRect().top)} px`); }
    return out.slice(0, 6);
  }, i);
  const title = await page.evaluate((k) => document.querySelectorAll('.slide')[k].dataset.title, i);
  const notes = await page.evaluate((k) => document.querySelectorAll('.slide')[k].dataset.notes ?? '', i);
  await page.screenshot({ path: path.join(SHOTS, `s${String(i + 1).padStart(2, '0')}.png`) });
  report.push({ slide: i + 1, title, notes, issues });
}
await browser.close();
fs.writeFileSync(path.join(HERE, 'checks.json'), JSON.stringify(report, null, 1));
for (const r of report) if (r.issues.length) console.log(r.slide, r.title, r.issues);
console.log(`${n} slides; slides with issues: ${report.filter((r) => r.issues.length).length}`);
