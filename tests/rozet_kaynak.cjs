// Fiyat rozeti (ChatGPT denetimi #19): fiyat dosyasında hata alanı varsa ya da q boşsa rozet "kaynak kullanılamıyor" der, yeşil olmaz.
// Sağlam dosyada eski davranış sürer. ABD (q1.json) ve BIST (qb.json), TR/EN. Çalıştırma: node tests/rozet_kaynak.cjs
const fs=require('fs'),path=require('path'),http=require('http');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('ATLANDI: playwright yok, bu sınama çalışmadı (geçti sayılmaz)');process.exit(process.env.CI?1:0)}
const ROOT=path.join(__dirname,'..','docs');
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);fs.readFile(path.join(ROOT,u.endsWith('/')?u+'index.html':u),(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(0);
(async()=>{const b=await chromium.launch(),PORT=srv.address().port,now=()=>Math.floor(Date.now()/1000);
  const DURUM={saglam:()=>({ts:now()-120,gun:'x',q:{SPY:[700,690,now()-120],'THYAO.IS':[300,295,now()-120]}}),hata:()=>({ts:now()-3600*2,gun:'x',q:{SPY:[700,690,now()-7200],'THYAO.IS':[300,295,now()-7200]},hata:'http 401',hata_ts:now()-60}),bos:()=>({ts:now()-60,gun:'x',q:{}})};
  for(const [mk,dil] of [['abd','tr'],['bist','en']])for(const d of ['saglam','hata','bos']){
    const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
    await pg.route(u=>u.hostname!=='localhost',r=>{const u=r.request().url();if(/raw\.githubusercontent\.com\/.*\/fiyat\/q[1bk2]\.json/.test(u))return r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(DURUM[d]())});return r.abort()});
    await pg.addInitScript(([m,l])=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('mod','"uzman"');localStorage.setItem('lang',JSON.stringify(l))},[mk,dil]);
    await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
    await pg.evaluate(()=>{const g=document.getElementById('gate');if(g)g.hidden=true;S=S||{built:'x',rows:[],macro:[],trades:{},takip:{}};window.key=()=>false;return quotePoll()});await pg.waitForTimeout(300);
    const o=await pg.evaluate(()=>{const e=document.getElementById('livebadge');return{t:e?e.textContent:'',on:e?e.classList.contains('on'):null}});
    const yok=dil==='en'?/source unavailable/:/kaynak kullanılamıyor/;
    if(d==='saglam')ok(`${mk} ${dil} sağlam dosya: eski rozet`,!yok.test(o.t)&&o.t.length>0,JSON.stringify(o));
    else ok(`${mk} ${dil} ${d}: "kaynak kullanılamıyor", yeşil değil`,yok.test(o.t)&&!o.on,JSON.stringify(o));
    await c.close()}
  // Sağlam yanıttan SONRA gelen HTTP hatası, bozuk JSON ve ağ hatası da rozeti söndürür (ChatGPT #19 2. tur)
  for(const [mk,dil] of [['bist','tr'],['abd','en']])for(const d of ['http','bozuk','ag']){
    const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}}),pg=await c.newPage();let tur=0;
    await pg.route(u=>u.hostname!=='localhost',r=>{const u=r.request().url();if(!/raw\.githubusercontent\.com\/.*\/fiyat\/q[1bk2]\.json/.test(u))return r.abort();
      if(/q2\.json/.test(u)||tur===0)return r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(DURUM.saglam())});
      if(d==='http')return r.fulfill({status:503,body:'x'});if(d==='bozuk')return r.fulfill({status:200,contentType:'application/json',body:'{"ts":1,"q":{'});return r.abort('internetdisconnected')});
    await pg.addInitScript(([m,l])=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('mod','"uzman"');localStorage.setItem('lang',JSON.stringify(l))},[mk,dil]);
    await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
    await pg.evaluate(()=>{const g=document.getElementById('gate');if(g)g.hidden=true;S=S||{built:'x',rows:[],macro:[],trades:{},takip:{}};window.key=()=>false;return quotePoll()});
    const o1=await pg.evaluate(()=>document.getElementById('livebadge').textContent);tur=1;
    await pg.evaluate(()=>quotePoll());await pg.waitForTimeout(200);
    const o=await pg.evaluate(()=>{const e=document.getElementById('livebadge');return{t:e.textContent,on:e.classList.contains('on'),title:e.title}});
    const yok=dil==='en'?/source unavailable/:/kaynak kullanılamıyor/,neden={http:/http 503/,bozuk:/ayristirma/,ag:/ag/}[d];
    ok(`${mk} ${dil} sağlamdan sonra ${d}: "kaynak kullanılamıyor" (${o.title})`,!yok.test(o1)&&yok.test(o.t)&&!o.on&&neden.test(o.title),JSON.stringify({o1,o}));
    await c.close()}
  await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
