import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('d:/CSE499AB_project/Essential_task_delegation/T3_Website_v2/package.json');
const puppeteer = require('puppeteer-core');

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const DIR = path.resolve('d:/CSE499AB_project/Essential_task_delegation/Future_Work/A6_A10_site');

const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--hide-scrollbars'] });
try {
  // 1. Logo previews (Obsidian + Paper)
  const pLogo = await browser.newPage();
  await pLogo.setViewport({ width: 1400, height: 820, deviceScaleFactor: 1 });
  await pLogo.goto('file:///' + path.join(DIR, 'aftermap_logo_preview.html').replace(/\\/g, '/'), { waitUntil: 'networkidle0' });
  await pLogo.screenshot({ path: path.join(DIR, 'logo_preview_obsidian.png'), fullPage: true });
  await pLogo.click('button[data-set="paper"]');
  await new Promise((r) => setTimeout(r, 300));
  await pLogo.screenshot({ path: path.join(DIR, 'logo_preview_paper.png'), fullPage: true });
  await pLogo.close();

  // 2. Bangla mode check on Explore + About (if preview server running on 4173)
  const base = process.env.BASE_URL;
  if (base) {
    const pBn = await browser.newPage();
    await pBn.setViewport({ width: 1440, height: 900, deviceScaleFactor: 1 });
    const errs = [];
    pBn.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
    pBn.on('pageerror', (e) => errs.push(e.message));
    await pBn.goto(base + '/explore', { waitUntil: 'networkidle0' });
    await pBn.click('.lang-switch button[lang="bn"]');
    await new Promise((r) => setTimeout(r, 700));
    const langAttr = await pBn.evaluate(() => document.documentElement.lang);
    const overflow = await pBn.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    const h1Text = await pBn.$eval('#explore-h1', (el) => el.textContent);
    const sumHeading = await pBn.$eval('#ws-summary-h', (el) => el.textContent).catch(() => '');
    await pBn.screenshot({ path: path.join(DIR, 'explore_bn_1440.png') });
    await pBn.goto(base + '/about', { waitUntil: 'networkidle0' });
    await new Promise((r) => setTimeout(r, 700));
    const aboutH1 = await pBn.$eval('#about-h1', (el) => el.textContent);
    await pBn.screenshot({ path: path.join(DIR, 'about_bn_1440.png') });
    await pBn.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
    await new Promise((r) => setTimeout(r, 500));
    const mobOverflow = await pBn.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    console.log(JSON.stringify({ langAttr, overflow, mobOverflow, h1Text, sumHeading, aboutH1, errs }));
    await pBn.close();
  }
} finally {
  await browser.close();
}
