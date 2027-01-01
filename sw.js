const CACHE = "keys-v1.7";
const FILES = ["./", "index.html", "main.py", "manifest.json",
  "https://pyscript.net/releases/2024.11.1/core.js",
  "https://pyscript.net/releases/2024.11.1/core.css"];

self.addEventListener("install", e => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then(c =>
    c.addAll(FILES.map(f => new Request(f, {cache: "reload"})))));
});

self.addEventListener("activate", e => e.waitUntil(
  caches.keys()
    .then(names => Promise.all(names.filter(n => n !== CACHE).map(n => caches.delete(n))))
    .then(() => clients.claim())));

self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  e.respondWith(caches.open(CACHE).then(cache =>
    cache.match(e.request).then(hit => hit || fetch(e.request).then(res => {
      cache.put(e.request, res.clone());
      return res;
    }))));
});
