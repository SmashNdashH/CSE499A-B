import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire('d:/CSE499AB_project/Essential_task_delegation/T3_Website_v2/package.json');
const puppeteer = require('puppeteer-core');

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const ICONS_DIR = path.resolve('d:/CSE499AB_project/Essential_task_delegation/T3_Website_v2/public/icons');
const KIT_DIR = path.resolve('d:/CSE499AB_project/Essential_task_delegation/Future_Work/A6_A10_site/brand_mark');
fs.mkdirSync(KIT_DIR, { recursive: true });

function markSvg(ink, acc, bg = null, scale = 0.84, rx = 0) {
  const pad = ((1 - scale) * 32) / 2;
  const bgRect = bg ? `<rect width="32" height="32" rx="${rx}" fill="${bg}"/>` : '';
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" fill="none">
  ${bgRect}
  <g transform="translate(${pad.toFixed(2)} ${pad.toFixed(2)}) scale(${scale})">
    <polygon points="16,3.5 27.5,10 16,16.5 4.5,10" fill="${ink}"/>
    <polygon points="4.5,10 16,16.5 16,28.5 4.5,22" fill="${ink}" fill-opacity="0.11"/>
    <path fill-rule="evenodd" d="M4.5 10 L16 16.5 L16 28.5 L4.5 22 Z M5.85 12.1 L14.65 17.07 L14.65 26.38 L5.85 21.41 Z" fill="${ink}"/>
    <g transform="translate(10.25 19.35) matrix(0.8705 0.4921 0 1 0 0)">
      <path d="M-2.2 2.95 L-0.18 -3.1 L0.18 -3.1 L2.2 2.95 M-1.4 1.05 L1.4 1.05" stroke="${ink}" stroke-opacity="0.46" stroke-width="0.72" stroke-linecap="butt" stroke-linejoin="miter"/>
    </g>
    <polygon points="16,16.5 27.5,10 27.5,16.8 16,23.3" fill="${acc}"/>
    <polygon points="16,23.3 24.5,18.5 24.5,23.7 16,28.5" fill="${ink}" fill-opacity="0.46"/>
    <line x1="16" y1="16.5" x2="16" y2="28.5" stroke="${acc}" stroke-width="0.95" stroke-linecap="butt"/>
  </g>
</svg>`;
}

// Write reusable SVGs for README, slides, poster
fs.writeFileSync(path.join(KIT_DIR, 'aftermap_mark_obsidian.svg'), markSvg('#ECEBE6', '#FF6A1A', null, 1.0));
fs.writeFileSync(path.join(KIT_DIR, 'aftermap_mark_paper.svg'), markSvg('#161616', '#1747D6', null, 1.0));
fs.writeFileSync(path.join(KIT_DIR, 'aftermap_mark_mono.svg'), markSvg('#161616', '#161616', null, 1.0));

const browser = await puppeteer.launch({ executablePath: CHROME, headless: true });
try {
  async function renderPng(svg, size, outPath, omitBg = false) {
    const page = await browser.newPage();
    await page.setViewport({ width: size, height: size, deviceScaleFactor: 1 });
    await page.setContent(`<!doctype html><html><body style="margin:0;background:transparent;width:${size}px;height:${size}px;overflow:hidden;">${svg.replace('<svg ', `<svg width="${size}" height="${size}" `)}</body></html>`);
    await page.screenshot({ path: outPath, omitBackground: omitBg });
    await page.close();
  }

  // PWA icons (replacing the old 4-square icons)
  await renderPng(markSvg('#ECEBE6', '#FF6A1A', '#111214', 0.78, 7), 192, path.join(ICONS_DIR, 'icon-192.png'), true);
  await renderPng(markSvg('#ECEBE6', '#FF6A1A', '#111214', 0.78, 7), 512, path.join(ICONS_DIR, 'icon-512.png'), true);
  // Maskable icon: full-bleed dark background with generous safe-zone scale 0.64
  await renderPng(markSvg('#ECEBE6', '#FF6A1A', '#111214', 0.64, 0), 512, path.join(ICONS_DIR, 'icon-maskable-512.png'), false);

  // Transparent brand kit PNGs for README / slides / poster
  await renderPng(markSvg('#ECEBE6', '#FF6A1A', null, 0.96), 512, path.join(KIT_DIR, 'aftermap_mark_obsidian_512.png'), true);
  await renderPng(markSvg('#161616', '#1747D6', null, 0.96), 512, path.join(KIT_DIR, 'aftermap_mark_paper_512.png'), true);

  // Clean visual inspection sheet
  const sheet = await browser.newPage();
  await sheet.setViewport({ width: 1080, height: 480, deviceScaleFactor: 1 });
  const obsSvg = markSvg('#ECEBE6', '#FF6A1A', null, 1.0);
  const papSvg = markSvg('#161616', '#1747D6', null, 1.0);
  await sheet.setContent(`<!doctype html><html><body style="margin:0;padding:24px;background:#0a0b0d;font-family:'Segoe UI',system-ui,sans-serif;display:grid;grid-template-columns:1fr 1fr;gap:20px;">
    <div style="background:#111214;color:#ECEBE6;border:1px solid rgba(236,235,230,.15);border-radius:18px;padding:28px;display:flex;flex-direction:column;gap:24px;">
      <div style="font:700 13px monospace;letter-spacing:.12em;color:#FF6A1A;">OPTION C + ISOMETRIC A (OBSIDIAN)</div>
      <div style="display:flex;align-items:center;gap:28px;">
        <div style="width:140px;height:140px;background:#191B1E;border:1px solid rgba(236,235,230,.12);border-radius:20px;display:grid;place-items:center;">${obsSvg.replace('<svg ', '<svg width="108" height="108" ')}</div>
        <div style="display:flex;flex-direction:column;gap:14px;">
          <div style="display:inline-flex;align-items:center;gap:10px;padding:10px 16px;background:#191B1E;border:1px solid rgba(236,235,230,.16);border-radius:12px;font-size:20px;font-weight:800;">${obsSvg.replace('<svg ', '<svg width="26" height="26" ')}<span>Aftermap</span></div>
          <div style="display:flex;align-items:center;gap:16px;font:12px monospace;color:#8F9196;">
            <span>${obsSvg.replace('<svg ', '<svg width="32" height="32" ')}</span>
            <span>${obsSvg.replace('<svg ', '<svg width="20" height="20" ')}</span>
            <span>${obsSvg.replace('<svg ', '<svg width="16" height="16" ')}</span>
            <span>32 / 20 / 16 px</span>
          </div>
        </div>
      </div>
    </div>
    <div style="background:#ECECE9;color:#161616;border:1px solid rgba(22,22,22,.16);border-radius:18px;padding:28px;display:flex;flex-direction:column;gap:24px;">
      <div style="font:700 13px monospace;letter-spacing:.12em;color:#1747D6;">OPTION C + ISOMETRIC A (PAPER)</div>
      <div style="display:flex;align-items:center;gap:28px;">
        <div style="width:140px;height:140px;background:#E2E2DE;border:1px solid rgba(22,22,22,.14);border-radius:20px;display:grid;place-items:center;">${papSvg.replace('<svg ', '<svg width="108" height="108" ')}</div>
        <div style="display:flex;flex-direction:column;gap:14px;">
          <div style="display:inline-flex;align-items:center;gap:10px;padding:10px 16px;background:#E2E2DE;border:1px solid rgba(22,22,22,.16);border-radius:12px;font-size:20px;font-weight:800;">${papSvg.replace('<svg ', '<svg width="26" height="26" ')}<span>Aftermap</span></div>
          <div style="display:flex;align-items:center;gap:16px;font:12px monospace;color:#555553;">
            <span>${papSvg.replace('<svg ', '<svg width="32" height="32" ')}</span>
            <span>${papSvg.replace('<svg ', '<svg width="20" height="20" ')}</span>
            <span>${papSvg.replace('<svg ', '<svg width="16" height="16" ')}</span>
            <span>32 / 20 / 16 px</span>
          </div>
        </div>
      </div>
    </div>
  </body></html>`);
  await sheet.screenshot({ path: path.join(KIT_DIR, 'brand_mark_verified.png') });
  await sheet.close();
  console.log('Brand icons and verification sheet rendered cleanly.');
} finally {
  await browser.close();
}
