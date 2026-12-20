const CACHE_NAME = 'nexa-control-v10';
const APP_SHELL = [
  '/static/app.css',
  '/static/app.js',
  '/static/i18n.js',
  '/static/pause_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg',
  '/static/play_arrow_24dp_E3E3E3_FILL0_wght400_GRAD0_opsz24.svg',
  '/static/theme.js',
  '/static/material-symbols-settings.woff2',
  '/static/brand/favicon.ico',
  '/static/brand/nexa-logo.svg',
  '/static/brand/nexa-logo-16.png',
  '/static/brand/nexa-logo-32.png',
  '/static/brand/nexa-logo-square-180.png',
  '/static/brand/nexa-logo-square-192.png',
  '/static/brand/nexa-logo-square-512.png',
  '/static/manifest.webmanifest'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(APP_SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(key => key !== CACHE_NAME).map(key => caches.delete(key))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const pathname = new URL(event.request.url).pathname;
  if (!pathname.startsWith('/static/')) return;
  const networkResponse = fetch(event.request);
  event.respondWith(
    networkResponse
      .catch(() => caches.match(event.request).then(response => response || caches.match('/')))
  );
  event.waitUntil(
    networkResponse.then(response => {
      const copy = response.clone();
      return caches.open(CACHE_NAME).then(cache => cache.put(event.request, copy));
    }, () => undefined).catch(error => console.error('Failed to cache static asset:', error))
  );
});
