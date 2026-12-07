/* global self, caches, fetch, Response, Headers, URL */
// Service worker for offline use and cross-origin isolation.
// BUILD_VERSION and PRECACHE_FILES are injected by vite.config.ts on build.
const BUILD_VERSION = 'dev';
const PRECACHE_FILES = [];

const CACHE_NAME = 'aftermap-' + BUILD_VERSION;
// Each model file's exact size (src/core/modelConfig.ts): a stored or downloaded copy of any other size is refused.
const MODEL_BYTES = {
  '/model/r11_int8_static_keep1_3.onnx': 33163619,
  '/model/r9_int8_static_keep1_3.onnx': 33125992,
};

const ISOLATION_HEADERS = {
  'Cross-Origin-Opener-Policy': 'same-origin',
  'Cross-Origin-Embedder-Policy': 'require-corp',
  'Cross-Origin-Resource-Policy': 'same-origin',
};

function withIsolation(response) {
  if (!response || response.status === 0) return response;
  const headers = new Headers(response.headers);
  for (const [k, v] of Object.entries(ISOLATION_HEADERS)) headers.set(k, v);
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers,
  });
}

async function isValidForPath(pathname, response) {
  if (!response || !response.ok) return false;
  if (!(pathname in MODEL_BYTES)) return true;
  const blob = await response.clone().blob();
  return blob.size === MODEL_BYTES[pathname];
}

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    const queue = [...PRECACHE_FILES];
    const workerCount = Math.min(6, queue.length || 1);
    await Promise.all(Array.from({ length: workerCount }, async () => {
      while (queue.length > 0) {
        const url = queue.shift();
        if (!url) continue;
        try {
          const res = await fetch(url, { cache: 'reload' });
          if (await isValidForPath(url, res)) {
            await cache.put(url, res);
          }
        } catch {
          // Skip transient failures during dev; built assets are local.
        }
      }
    }));
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(
      keys
        .filter((k) => k.startsWith('aftermap-') && k !== CACHE_NAME)
        .map((k) => caches.delete(k)),
    );
    await self.clients.claim();
  })());
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});

async function matchValid(cache, requestOrUrl, pathname) {
  const cached = await cache.match(requestOrUrl);
  if (!cached) return null;
  if (pathname in MODEL_BYTES) {
    const blob = await cached.clone().blob();
    if (blob.size !== MODEL_BYTES[pathname]) {
      await cache.delete(requestOrUrl);
      return null;
    }
  }
  return cached;
}

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname === '/sw.js') return;
  if (url.pathname.startsWith('/@') || url.pathname.startsWith('/src/') || url.pathname.startsWith('/node_modules/')) return;

  if (request.mode === 'navigate') {
    event.respondWith((async () => {
      const cache = await caches.open(CACHE_NAME);
      try {
        const net = await fetch(request);
        if (net.ok) return withIsolation(net);
      } catch {
        // Offline: fall through to cached shell.
      }
      const fallback = (await cache.match('/index.html')) || (await cache.match('/'));
      return fallback ? withIsolation(fallback) : new Response('Offline', { status: 503, headers: ISOLATION_HEADERS });
    })());
    return;
  }

  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    const cached = await matchValid(cache, url.pathname, url.pathname);
    if (cached) return withIsolation(cached);

    try {
      const net = await fetch(request);
      if (await isValidForPath(url.pathname, net)) {
        await cache.put(url.pathname, net.clone());
      } else if (url.pathname in MODEL_BYTES) {
        return new Response('Invalid model size', { status: 502, headers: ISOLATION_HEADERS });
      }
      return withIsolation(net);
    } catch {
      return new Response('Offline', { status: 503, headers: ISOLATION_HEADERS });
    }
  })());
});
