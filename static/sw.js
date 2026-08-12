// Service worker for MBTA Live Tracker PWA.
//
// This is intentionally minimal -- it satisfies the browser's PWA
// installability requirement without doing anything complex. We're not
// caching map data (it needs to be live) and we're not doing offline
// support (a transit tracker with stale data is worse than useless).
//
// What it DOES do:
// - Registers itself so Chrome offers "Add to Home Screen"
// - On install/activate, claims all open tabs immediately so the SW
//   is active from the first load rather than only after a refresh

const CACHE_NAME = "mbta-live-v1";

// Only cache the static shell (CSS, JS, icons) -- never the map pages
// or /api/* endpoints, which must always hit the network.
const STATIC_ASSETS = [
  "/static/css/style.css",
  "/static/js/map.js",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    // Remove old cache versions if we ever bump CACHE_NAME
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);

  // Always go to the network for map pages and API calls
  if (url.pathname.startsWith("/api/") || url.pathname.startsWith("/line/") || url.pathname === "/") {
    return; // let browser handle it normally
  }

  // For static assets: cache-first (they change rarely)
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request))
  );
});
