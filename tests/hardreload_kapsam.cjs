// hardReload yalnız Key'in SW kaydını (kapsam = uygulama klasörü) ve pf- önbelleklerini silmeli (denetim #3, Tasarım).
// Aynı alan adındaki başka uygulamanın SW kaydı ve önbelleği kalmalı. Çalıştırma: node tests/hardreload_kapsam.cjs
const fs=require('fs'),path=require('path'),http=require('http');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('playwright yok: sınama atlandı');process.exit(0)}
const DOCS=path.join(__dirname,'..','docs'),PORT=8900+Math.floor(Math.random()*90);
// /piyasa-app/ → docs (GitHub Pages yolu gibi); /baska/ → aynı kökte ayrı bir uygulama
const BASKA={'/baska/index.html':'<!doctype html><title>b</title>','/baska/sw.js':"self.addEventListener('fetch',()=>{})"};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);
  if(u.startsWith('/baska/')){const k=u.endsWith('/')?u+'index.html':u;if(BASKA[k]){r.setHeader('Content-Type',k.endsWith('.js')?'text/javascript':'text/html');r.end(BASKA[k])}else{r.writeHead(404);r.end()}return}
  if(!u.startsWith('/piyasa-app/')){r.writeHead(404);r.end();return}
  let f=path.join(DOCS,u.slice('/piyasa-app/'.length));if(f.endsWith(path.sep)||u.endsWith('/'))f=path.join(f,'index.html');
  const ty={'.js':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json'}[path.extname(f)];
  fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}if(ty)r.setHeader('Content-Type',ty);r.end(d)})}).listen(PORT);
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:844}});const errs=[];
 try{
  // Önce Key açılır (kendi SW'si kurulur), sonra aynı kökteki başka uygulama kendi SW'sini ve önbelleğini kurar
  const pg=await c.newPage();pg.on('pageerror',e=>errs.push(e.message));
  await pg.route(/finnhub|ntfy\.sh|api\.github|yahoo|binance|tradingview/,r=>r.abort());
  await pg.goto(`http://localhost:${PORT}/piyasa-app/`);await pg.waitForTimeout(2500);
  const o=await c.newPage();await o.goto(`http://localhost:${PORT}/baska/`);
  await o.evaluate(async()=>{await navigator.serviceWorker.register('sw.js');await navigator.serviceWorker.ready;for(const ad of ['baska-v1','pf-v7','pf-data-b','pf-baska']){const x=await caches.open(ad);await x.put('/baska/'+ad,new Response('a'))}});
  await pg.evaluate(async()=>{const x=await caches.open('pf-data');await x.put('/piyasa-app/data/t',new Response('t'));const y=await caches.open('pf-v1');await y.put('/piyasa-app/index.html',new Response('eski'))});
  const once=await o.evaluate(async()=>({sc:(await navigator.serviceWorker.getRegistrations()).map(r=>r.scope),k:await caches.keys()}));
  ok('Hazırlık: iki SW kaydı ve iki uygulamanın önbelleği var',once.sc.length===2&&once.k.includes('baska-v1')&&once.k.includes('pf-data')&&once.k.includes('pf-v1')&&once.k.includes('pf-v7'),JSON.stringify(once));
  // hardReload'un silme adımı (kabukSil) tek başına; yeniden açılışta Key SW'si tekrar kurulacağı için gezinmeden önce ölçülür
  await pg.evaluate(()=>kabukSil());
  const sonra=await o.evaluate(async()=>({sc:(await navigator.serviceWorker.getRegistrations()).map(r=>r.scope),k:await caches.keys()}));
  ok('Key SW kaydı silindi',!sonra.sc.some(s=>s.endsWith('/piyasa-app/')),JSON.stringify(sonra.sc));
  ok('Key önbellekleri (pf-data, eski pf-v1, güncel pf-vNNN) silindi',!sonra.k.includes('pf-data')&&!sonra.k.includes('pf-v1')&&!sonra.k.some(k=>/^pf-v\d{3}$/.test(k)),JSON.stringify(sonra.k));
  ok('Başka uygulamanın SW kaydı kaldı',sonra.sc.some(s=>s.endsWith('/baska/')),JSON.stringify(sonra.sc));
  ok('Başka uygulamanın önbelleği kaldı',sonra.k.includes('baska-v1'),JSON.stringify(sonra.k));
  ok('Başka uygulamanın pf- önekli önbellekleri (pf-v7, pf-data-b, pf-baska) kaldı',sonra.k.includes('pf-v7')&&sonra.k.includes('pf-data-b')&&sonra.k.includes('pf-baska'),JSON.stringify(sonra.k));
  await Promise.all([pg.waitForNavigation(),pg.evaluate(()=>hardReload())]);
  ok('hardReload Key adresini ?v= ile yeniden açar',/\/piyasa-app\/\?v=\d+/.test(pg.url()),pg.url());
  ok('Sayfa hatası yok',errs.filter(e=>!/null/.test(e)).length===0,errs.join(' | '));
 }catch(e){ok('sınama çalıştı',false,e.message)}
 await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
