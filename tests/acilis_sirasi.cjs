// Ters sıralı yanıt (ChatGPT denetimi #3): aynı hissenin önce 2 haftalık, hemen ardından 2 aylık işlemi açılır; 2 haftalık grafik dosyası GEÇ gelir.
// Beklenen: ekranda 2 aylık işlem kalır, grafik verisi ve giriş/stop/hedef çizgileri 2 aylık işlemin. Aynı sınama hisse sayfası → işlem sayfası için de.
// Çalıştırma: node tests/acilis_sirasi.cjs
const fs=require('fs'),path=require('path'),http=require('http');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
// Playwright yoksa sonuç GEÇTİ değil ATLANDI'dır; CI'da (CI ortam değişkeni) atlamak hata sayılır, çünkü orada Playwright kurulu olmalı
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('ATLANDI: playwright yok, bu sınama çalışmadı (geçti sayılmaz)');process.exit(process.env.CI?1:0)}
const ROOT=path.join(__dirname,'..','docs');
const mum=(b0)=>[...Array(90)].map((_,i)=>{const c=b0+i*0.1;return[new Date(Date.UTC(2026,8,1+i)).toISOString().slice(0,10),c-.3,c+.8,c-.9,c,1e6]});
const TF={haftalik:{bars:mum(40),ind:{},intraday:false,spec:{lines:[],markers:[],levels:[]},hb:[],etiket:'haftalik'},aylik:{bars:mum(80),ind:{},intraday:false,spec:{lines:[],markers:[],levels:[]},hb:[],etiket:'aylik'}};
const GEC={haftalik:900,aylik:50,t:700};   // ms: 2 haftalık dosya aylıktan çok sonra gelir
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]),m=u.match(/\/data\/tf\/(haftalik|aylik)_(\w+)\.json$/),t=u.match(/\/data\/t\/(\w+)\.json$/);
  if(m){setTimeout(()=>{r.writeHead(200,{'Content-Type':'application/json'});r.end(JSON.stringify(TF[m[1]]))},GEC[m[1]]);return}
  if(t){setTimeout(()=>{r.writeHead(200,{'Content-Type':'application/json'});r.end(JSON.stringify({t:t[1],bars:mum(10),ind:{},spec:{lines:[],markers:[],levels:[]},hb:[],news:[],texts:[],etiket:'hisse'}))},GEC.t);return}
  fs.readFile(path.join(ROOT,u.endsWith('/')?u+'index.html':u),(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(0);
(async()=>{const b=await chromium.launch(),PORT=srv.address().port;
  const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
  await pg.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"uzman"')});
  await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
  await pg.evaluate(()=>{const g=document.getElementById('gate');if(g)g.hidden=true;S={built:'x',close_date:'2026-12-23',rows:[],macro:[],trades:{gunluk:{long:[],short:[],etf:[]},haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},longterm:{members:[],log:[]},takip:{}};LIVE={}});
  const H={t:'ZZZ',side:'LONG',type:'Kırılım',why:'h',entry:41,stop:38,t1:45,t2:49,rr:2,score:70,close:42},A={t:'ZZZ',side:'LONG',type:'Kırılım',why:'a',entry:81,stop:76,t1:88,t2:95,rr:2,score:70,close:82};
  const durum=()=>pg.evaluate(()=>({w:detail&&detail.w,kind:detail&&detail.kind,lv:detail&&detail.base?detail.base.spec.levels.filter(l=>['Giriş','Stop','H1','H2'].includes(l.title)).map(l=>l.price):null,et:typeof curD!=='undefined'&&curD?curD.etiket:null}));
  // 1) 2 haftalık → 2 aylık, 2 haftalık yanıt geç
  await pg.evaluate(([h,a])=>{openTrade('haftalik',h);openTrade('aylik',a)},[H,A]);await pg.waitForTimeout(1600);
  let d=await durum();ok('2 hafta → 2 ay: ekranda 2 aylık işlem',d.w==='aylik'&&d.kind==='trade',JSON.stringify(d));
  ok('2 hafta → 2 ay: çizgiler 2 aylık (81/76/88/95)',JSON.stringify(d.lv)===JSON.stringify([81,76,88,95]),JSON.stringify(d.lv));
  ok('2 hafta → 2 ay: grafik verisi 2 aylık dosyadan',d.et==='aylik',String(d.et));
  // 2) işlem sayfası → hisse sayfası, işlem dosyası geç: hisse sayfası kalmalı
  await pg.evaluate(h=>{openTrade('haftalik',h);openStock('ZZZ')},H);await pg.waitForTimeout(1600);
  d=await durum();ok('işlem → hisse: ekranda hisse sayfası, veri hisse dosyasından',d.kind==='stock'&&d.et==='hisse',JSON.stringify(d));
  // 3) hisse sayfası → işlem, hisse dosyası geç: işlem sayfası kalmalı
  await pg.evaluate(a=>{openStock('ZZZ');openTrade('aylik',a)},A);await pg.waitForTimeout(1600);
  d=await durum();ok('hisse → işlem: ekranda 2 aylık işlem, veri 2 aylık dosyadan',d.kind==='trade'&&d.w==='aylik'&&d.et==='aylik'&&JSON.stringify(d.lv)===JSON.stringify([81,76,88,95]),JSON.stringify(d));
  ok('sayfa hatası yok',!errs.length,errs.join(' | '));
  await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
