// Açığa satış düşüş uyarısı: hisse ve işlem sayfası, Türkçe/İngilizce, koyu/açık, 390 px. Çalıştırma: node tests/aciga_ui.cjs [ekran görüntüsü klasörü]
const fs=require('fs'),path=require('path'),http=require('http');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('playwright yok: sınama atlandı');process.exit(0)}
const ROOT=path.join(__dirname,'..','docs'),RESIM=process.argv[2];
const bars=[...Array(120)].map((_,i)=>{const c=40+i*0.1+Math.sin(i/5)*2;return[new Date(Date.UTC(2026,7,1+i)).toISOString().slice(0,10),c-.3,c+.8,c-.9,c,1e6]}),ind={};
const det=(t,a)=>({t,hb:[],p2:[],news:[],an:null,sector:'Enerji',bars,ind,spec:{lines:[],markers:[],levels:[],polys:[]},texts:[],info:{s50:45,s200:42,d200:10,dhi:-5,atrp:3,rs3:5,macd_up:true,pats:[]},fund:{src:'SEC',Y:[],Q:[],fd:{},ext:null},...(a?{aciga:a}:{})});
const T={VAR:det('VAR',{oran:36.9,tarih:'2026-12-15'}),YOK:det('YOK'),SINIR:det('SINIR',{oran:20,tarih:'2026-12-15'}),BOZUK:det('BOZUK',{oran:'<img src=x>',tarih:'"><script>'})};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]),m=u.match(/\/data\/t\/(\w+)\.json$/),tf=/\/data\/tf\//.test(u);
  if(m||tf){const d=tf?{bars,ind,intraday:false,spec:{},hb:[]}:T[m[1]];r.writeHead(d?200:404,{'Content-Type':'application/json'});r.end(d?JSON.stringify(d):'');return}
  fs.readFile(path.join(ROOT,u.endsWith('/')?u+'index.html':u),(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(0);
(async()=>{const b=await chromium.launch(),PORT=srv.address().port;
 for(const [dil,tema] of [['tr','dark'],['en','light']]){
  const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844},deviceScaleFactor:2,hasTouch:true,isMobile:true}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
  await pg.addInitScript(([d,t])=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"uzman"');localStorage.setItem('lang',JSON.stringify(d));localStorage.setItem('theme',JSON.stringify(t));localStorage.setItem('dtab','"plan"')},[dil,tema]);
  await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
  await pg.evaluate(()=>{const g=document.getElementById('gate');if(g)g.hidden=true;S={built:'x',close_date:'2026-12-23',rows:[],macro:[],trades:{gunluk:{long:[],short:[],etf:[]},haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},longterm:{members:[],log:[]},takip:{}};LIVE={}});
  const oku=()=>pg.evaluate(()=>{const e=document.querySelectorAll('#aciga'),x=e[0],p=x&&x.closest('.dpane');return{n:e.length,t:x?x.innerText:'',pane:p&&p.dataset.dp,gizli:p&&p.hidden,once:x&&x.previousElementSibling&&x.previousElementSibling.textContent,tasma:x?x.getBoundingClientRect().right>391:false,govde:document.querySelector('#dbody').innerText.length}});
  const bek=dil==='tr'?[/Düşüş uyarısı: açığa satılan pay %37/,/15 Aralık 2026 raporu/,/%40'tan fazla/]:[/Drop warning: 37% of shares sold short/,/December 15, 2026|15 December 2026/,/more than 40%/];
  const say=async(ad,ac)=>{await ac();await pg.waitForTimeout(700);const o=await oku();ok(`${dil} ${ad}: tek uyarı, Plan sekmesinin başında, tarihli`,o.n===1&&o.pane==='plan'&&!o.gizli&&o.once==='Plan'&&bek.every(r=>r.test(o.t))&&!o.tasma,JSON.stringify(o));
    if(RESIM){await pg.evaluate(()=>document.getElementById('aciga').scrollIntoView({block:'center'}));await pg.waitForTimeout(300);await pg.screenshot({path:path.join(RESIM,`aciga_${dil}_${ad}.png`)})}};
  await say('hisse',()=>pg.evaluate(()=>openStock('VAR')));
  await say('islem',()=>pg.evaluate(()=>openTrade('haftalik',{t:'VAR',side:'LONG',type:'Kırılım',why:'x',entry:50,stop:46,t1:55,t2:60,rr:2,score:70,close:51})));
  for(const t of ['YOK','SINIR','BOZUK']){await pg.evaluate(t=>openStock(t),t);await pg.waitForTimeout(500);const o=await oku();ok(`${dil} ${t}: uyarı yok, sayfa açılıyor`,o.n===0&&o.govde>20,JSON.stringify(o))}
  ok(`${dil} sayfa hatası yok`,!errs.length,errs.join(' | '));await c.close()}
 await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
