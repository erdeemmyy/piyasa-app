const C='pf-v270',DC='pf-data',SHELL=['./','index.html','style.css','fonts/bricolage-grotesque-latin-wght-normal.woff2','fonts/bricolage-grotesque-latin-ext-wght-normal.woff2','app.js','basit.js','bist-canli.js','opsiyon.js','analist.js','portfoy-araci.js','agresif-pf.js','iliski.json','status.js','seal.js','i18n.js','lw.js','manifest.webmanifest','icon-192.png','mark-dark.png','mark-light.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL.map(u=>new Request(u,{cache:'reload'})))).catch(()=>{}));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>/^pf-(v\d+|data)$/.test(x)&&x!==C&&x!==DC).map(async x=>{try{const c=await caches.open(x),r=await c.keys();if(r.some(q=>q.url.startsWith(self.registration.scope)))await caches.delete(x)}catch(e){}}))));self.clients.claim()});
const put=(name,req,res)=>{if(res&&res.ok){const cp=res.clone();caches.open(name).then(c=>c.put(req,cp)).catch(()=>{})}return res};
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(u.origin!==location.origin||e.request.method!=='GET'||u.pathname.endsWith('/sw.js'))return;
  if(u.pathname.includes('/data/')){
    // sürüm etiketli veri (…json?<analiz zamanı>): içerik değişmez -> önce önbellek; etiketsiz ya da zaman damgalı istek -> ağ, olmazsa önbellek
    if(u.search&&!/^\?\d{13}$/.test(u.search)){e.respondWith(caches.open(DC).then(c=>c.match(e.request)).then(h=>h||fetch(e.request).then(r=>put(DC,e.request,r))));return}
    e.respondWith(fetch(e.request,{cache:'no-store'}).catch(()=>caches.match(e.request)));return}
  // uygulama kabuğu: önbellekten hemen aç, arka planda yenile (yeni sürümü uygulamanın kendi sürüm denetimi yükler)
  e.respondWith(caches.open(C).then(c=>c.match(e.request,{ignoreSearch:e.request.mode==='navigate'}).then(h=>{const net=fetch(e.request,{cache:'no-cache'}).then(r=>put(C,e.request,r)).catch(()=>h);return h||net})))});
self.addEventListener('notificationclick',e=>{e.notification.close();const u=(e.notification.data&&e.notification.data.u)||'./';   // u: #t=HİSSE / #bildirim (portföy kolu)
  e.waitUntil(clients.matchAll({type:'window'}).then(l=>l.length?l[0].focus().then(c=>c&&c.navigate?c.navigate(u):c):clients.openWindow(u)))});
