// Keeps the app on the device. Made by build/build.py: run it after changing any file.
// Files: 33558dc68518ae1c
const V='unwork-dance-102';const FILES=["./", "alchemy.js", "app.js", "apple-touch-icon.png", "art.js", "figure.js", "fonts/carlito-b.woff2", "fonts/carlito.woff2", "fonts/gelasio-b.woff2", "fonts/gelasio-i.woff2", "game.js", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "img/industry.jpg", "img/serpent.jpg", "img/spa.jpg", "img/still.jpg", "img/tarn.jpg", "img/wood.jpg", "manifest.webmanifest", "moves.js", "opus.js", "sound.js", "troupe.js", "turn.js", "words.js"];
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('unwork-dance-')&&n!==V).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;e.respondWith(caches.match(e.request.mode==='navigate'?'./':e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});
