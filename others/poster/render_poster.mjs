// Renders a poster page to an A0 landscape PDF and a preview PNG with the Chrome on this PC.
//   node others/poster/render_poster.mjs [page.html] [output name]
//   (defaults: poster.html -> CSE499B_Poster_A0_landscape; version 1: poster_v1_signal.html CSE499B_Poster_A0_landscape_v1_signal)
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import path from 'node:path';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const T3 = path.resolve(HERE, '..', '..', 'Essential_task_delegation', 'T3_Website');
const require = createRequire(path.join(T3, 'package.json'));
const puppeteer = (await import(pathToFileURL(require.resolve('puppeteer-core')).href)).default;
const CHROME = process.env.CHROME_PATH ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe';

const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--allow-file-access-from-files'] });
const page = await browser.newPage();
// 1189 x 841 mm at 96 px per inch
await page.setViewport({ width: 4494, height: 3179, deviceScaleFactor: 0.5 });
const [SRC = 'poster.html', NAME = 'CSE499B_Poster_A0_landscape'] = process.argv.slice(2);
await page.goto(pathToFileURL(path.join(HERE, SRC)).href, { waitUntil: 'networkidle0' });   // web fonts load
await page.evaluate(() => document.fonts.ready);
// Every section must fit its column: report any whose content is cut off.
const fonts = await page.evaluate(() => [...new Set([...document.fonts].map((f) => f.family.replace(/"/g, '')))].map((f) => [f, document.fonts.check(`28pt "${f}"`)]));
console.log('fonts loaded:', JSON.stringify(fonts));
// A block is cut off when its last child ends below the block's own bottom edge.
const cut = await page.evaluate(() => [...document.querySelectorAll('.panel, .title, .maps, .col, main section')].map((s) => {
  const b = s.getBoundingClientRect().bottom, last = [...s.children].reduce((m, c) => Math.max(m, c.getBoundingClientRect().bottom), 0);
  return [s.className + ':' + (s.querySelector('h1,h2')?.textContent.slice(0, 30) ?? ''), Math.round(last - b)];
}).filter(([, d]) => d > 0));
await page.pdf({ path: path.join(HERE, `${NAME}.pdf`), width: '1189mm', height: '841mm', printBackground: true, preferCSSPageSize: true });
await page.screenshot({ path: path.join(HERE, `${NAME}_preview.png`) });
await browser.close();
console.log(cut.length ? `columns cut off (section, px): ${JSON.stringify(cut)}` : 'every column fits');
