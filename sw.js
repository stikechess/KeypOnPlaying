const CACHE = "keys-v1.1";
const FILES = ["./", "index.html", "main.py", "manifest.json",
  "https://pyscript.net/releases/2024.11.1/core.js",
  "https://pyscript.net/releases/2024.11.1/core.css"];
self.addEventListener("install", e =>
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))));
self.addEventListener("activate", e => e.waitUntil(clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(res => {
    const copy = res.clone();
    caches.open(CACHE).then(c => c.put(e.request, copy));
    return res;
  })));
});
