import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { defineConfig, type Plugin } from 'vite';

// Cross-origin isolation: without these two headers the in-browser model runs on one thread.
// vercel.json sends the same headers in production.
const ISOLATION = {
  'Cross-Origin-Opener-Policy': 'same-origin',
  'Cross-Origin-Embedder-Policy': 'require-corp',
};

/** `virtual:facts`: the facts file without anything dated after the build date. */
function facts(): Plugin {
  const file = path.resolve(import.meta.dirname, 'src/data/facts.json');
  return {
    name: 'facts',
    resolveId: (id) => (id === 'virtual:facts' ? '\0virtual:facts' : null),
    load(id) {
      if (id !== '\0virtual:facts') return null;
      this.addWatchFile(file);
      const buildDate = process.env.FACTS_DATE ?? new Intl.DateTimeFormat('en-CA').format(new Date());
      const all: { public_from: string; find?: unknown }[] = JSON.parse(fs.readFileSync(file, 'utf8'));
      const shown = all.filter((f) => f.public_from <= buildDate).map(({ find: _find, ...f }) => f);
      return `export const buildDate = ${JSON.stringify(buildDate)};\nexport const facts = ${JSON.stringify(shown)};`;
    },
  };
}

/**
 * Development fixtures. They are served at /data/ by the dev server and copied into a build only
 * in `--mode fixtures` (which writes to dist-fixtures/). The normal build never sees them.
 */
function fixtures(mode: string): Plugin {
  const dir = path.resolve(import.meta.dirname, 'fixtures/data');
  let outDir = '';
  return {
    name: 'fixtures',
    configResolved(c) { outDir = path.resolve(c.root, c.build.outDir); },
    configureServer(server) {
      if (fs.existsSync(path.resolve(import.meta.dirname, 'public/data/index.json')) && JSON.parse(fs.readFileSync(path.resolve(import.meta.dirname, 'public/data/index.json'), 'utf8')).pairs.length) return;
      server.middlewares.use('/data', (req, res, next) => {
        const file = path.join(dir, decodeURIComponent((req.url ?? '').split('?')[0]));
        if (!file.startsWith(dir) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) return next();
        const type = { '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.txt': 'text/plain' }[path.extname(file)];
        res.writeHead(200, { ...ISOLATION, 'Content-Type': type ?? 'application/octet-stream' });
        fs.createReadStream(file).pipe(res);
      });
    },
    closeBundle() {
      if (mode !== 'fixtures') return;
      if (path.basename(outDir) === 'dist') throw new Error('Fixtures must not be built into dist/. Use `npm run build:fixtures`.');
      fs.cpSync(dir, path.join(outDir, 'data'), { recursive: true });
    },
  };
}

/**
 * The in-browser model's runtime (ONNX Runtime Web) fetches its own WebAssembly files when a run
 * starts. They are served from this site at /ort/, straight from the installed package, so the
 * version is the one pinned in package.json and nothing comes from a CDN.
 */
function modelRuntime(): Plugin {
  const dir = path.resolve(import.meta.dirname, 'node_modules/onnxruntime-web/dist');
  const files = ['ort-wasm-simd-threaded.wasm', 'ort-wasm-simd-threaded.mjs'];
  let outDir = '';
  return {
    name: 'model-runtime',
    configResolved(c) { outDir = path.resolve(c.root, c.build.outDir); },
    configureServer(server) {
      server.middlewares.use('/ort', (req, res, next) => {
        const name = (req.url ?? '').split('?')[0].slice(1);
        if (!files.includes(name)) return next();
        res.writeHead(200, { ...ISOLATION, 'Content-Type': name.endsWith('.wasm') ? 'application/wasm' : 'text/javascript' });
        fs.createReadStream(path.join(dir, name)).pipe(res);
      });
    },
    closeBundle() {
      fs.mkdirSync(path.join(outDir, 'ort'), { recursive: true });
      for (const f of files) fs.copyFileSync(path.join(dir, f), path.join(outDir, 'ort', f));
    },
  };
}

/**
 * Populates BUILD_VERSION and PRECACHE_FILES in the built sw.js from the exact output files
 * (including /assets/*, /ort/*, /model/*, /data/*, /reports/*, /guidelines/*, /icons/*).
 */
function serviceWorkerPrecache(): Plugin {
  let outDir = '';
  return {
    name: 'sw-precache',
    configResolved(c) { outDir = path.resolve(c.root, c.build.outDir); },
    closeBundle() {
      const swPath = path.join(outDir, 'sw.js');
      if (!fs.existsSync(swPath)) return;
      const files: string[] = [];
      const hash = crypto.createHash('sha256');
      const walk = (dir: string) => {
        for (const entry of fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
          const full = path.join(dir, entry.name);
          if (entry.isDirectory()) { walk(full); continue; }
          const rel = '/' + path.relative(outDir, full).replace(/\\/g, '/');
          if (rel === '/sw.js' || rel.endsWith('.map')) continue;
          files.push(rel);
          const stat = fs.statSync(full);
          hash.update(`${rel}:${stat.size}:${Math.trunc(stat.mtimeMs)}\n`);
        }
      };
      walk(outDir);
      const version = hash.digest('hex').slice(0, 12);
      const src = fs.readFileSync(swPath, 'utf8')
        .replace("const BUILD_VERSION = 'dev';", `const BUILD_VERSION = ${JSON.stringify(version)};`)
        .replace('const PRECACHE_FILES = [];', `const PRECACHE_FILES = ${JSON.stringify(files)};`);
      fs.writeFileSync(swPath, src);
    },
  };
}

export default defineConfig(({ mode }) => ({
  plugins: [react(), tailwindcss(), facts(), fixtures(mode), modelRuntime(), serviceWorkerPrecache()],
  worker: { format: 'es' },
  server: { host: '127.0.0.1', port: 3000, headers: ISOLATION },
  preview: { host: '127.0.0.1', port: 4173, headers: ISOLATION },
}));
