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
  await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
