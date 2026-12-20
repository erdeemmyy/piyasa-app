const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const U='https://erdeemmyy.github.io/piyasa-app/?v='+Date.now();
async function ctx(b,lang,mod){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(([l,m])=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('mod',JSON.stringify(m));setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)},[lang,mod]);return c}
const ss=(p,n)=>p.screenshot({path:'../kv/ss/232_'+n+'.jpg',type:'jpeg',quality:72});
const yaz=(...a)=>console.log(' A',...a);
(async()=>{const b=await pw.webkit.launch();const errs=[];let c,p;
// 1 Basit ana sayfa
c=await ctx(b,'tr','basit');p=await c.newPage();p.on('pageerror',e=>errs.push('basit:'+e.message));await p.goto(U);await p.waitForTimeout(9000);
yaz('appv',await p.evaluate(()=>APPV));
yaz('basit_ust',JSON.stringify((await p.evaluate(()=>document.getElementById('view').innerText)).slice(0,500)));
yaz('basit_qqq',await p.evaluate(()=>/\bQQQ\b/.test(document.getElementById('view').innerText)));
await ss(p,'basit_ana');await c.close();
// 2 Uzman: listeler, QQQ, dip/tepe
c=await ctx(b,'tr','uzman');p=await c.newPage();p.on('pageerror',e=>errs.push('uzman:'+e.message));await p.goto(U);await p.waitForTimeout(9000);
const r=await p.evaluate(()=>{const o={};for(const w of Object.keys(S.trades||{})){const L=(S.trades[w].long||[]).filter(s=>s.t==='QQQ');o[w]=L.map(s=>({side:s.side,izleme:!!s.izleme,durum:s.durum||s.karar||''}))}
 const tk=(S.takip||[]).filter?S.takip.filter(k=>k.t==='QQQ').map(k=>[k.w,k.side,k.durum,k.R]):null;
 return {trades:o,takip:tk,kural:S.kirilim_kurali&&S.kirilim_kurali.durum,poz:S.piyasa_poz||null,ana_qqq_al:/QQQ[^\n]{0,40}\bAL\b/.test(document.getElementById('view').innerText)}});
yaz('uzman',JSON.stringify(r));
const t=await p.evaluate(()=>document.getElementById('view').innerText);const i=t.search(/Dip \/ tepe|Dip\/tepe|Tepe \/ dip/i);yaz('diptepe',JSON.stringify(i>=0?t.slice(i,i+260):'yok'));
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view *')].find(x=>/^(Dip \/ tepe|Dip\/tepe)/i.test(x.textContent.trim())&&x.children.length<3);if(e){e.scrollIntoView();document.getElementById('view').scrollTop-=80}});await p.waitForTimeout(800);await ss(p,'diptepe');
// QQQ sayfası
await p.evaluate(()=>openStock('QQQ'));await p.waitForTimeout(4000);yaz('qqq_sayfa',JSON.stringify((await p.evaluate(()=>document.getElementById('view').innerText)).slice(0,400)));await ss(p,'qqq');
// opsiyon küçük bütçe
await p.evaluate(()=>go('opsiyon'));await p.waitForTimeout(5000);
await p.evaluate(()=>{const b=document.querySelector('[data-opsbutce="300"]');if(b)b.click()});await p.waitForTimeout(1500);
yaz('kucuk',await p.evaluate(()=>{const b=document.querySelectorAll('[data-opsbutce]').length;const cards=[...document.querySelectorAll('[data-opsekle]')].length;const t=document.getElementById('view').innerText;const i=t.indexOf('Küçük bütçe');return JSON.stringify({dugme:b,kart:cards,metin:i>=0?t.slice(i,i+400):'yok'})}));
await p.evaluate(()=>{const e=document.querySelector('[data-opsbutce]');if(e){e.scrollIntoView();document.getElementById('view').scrollTop-=140}});await p.waitForTimeout(800);await ss(p,'kucuk_butce');
// Para planı
await p.evaluate(()=>go('arac'));await p.waitForTimeout(4000);
const tl=await p.$('#pa_tl');if(tl){await p.fill('#pa_tl','100000');await p.evaluate(()=>{const b=[...document.querySelectorAll('#view button')].find(x=>/Dağıt|Hesapla|Oluştur/.test(x.textContent));if(b)b.click()});await p.waitForTimeout(3000)}
yaz('paraplani',JSON.stringify((await p.evaluate(()=>document.getElementById('view').innerText)).match(/[^\n]*(stop|Stop)[^\n]*/g)?.slice(0,5)||'stop satırı yok'));await ss(p,'para_plani');await c.close();
// 3 EN hisse sayfası
c=await ctx(b,'en','uzman');p=await c.newPage();p.on('pageerror',e=>errs.push('en:'+e.message));await p.goto(U);await p.waitForTimeout(9000);
const tr=await p.evaluate(async()=>{const out=[];for(const s of (S.rows||S.liste||[]).slice(0,400)){}return out});
let bulunan=null;for(const tk of ['QQQ','SPY','NVDA','AAPL','CCL','INTC','TSLA','AMD','MSFT','NFLX']){await p.evaluate(x=>openStock(x),tk);await p.waitForTimeout(2500);const tx=await p.evaluate(()=>document.getElementById('view').innerText);const m=tx.match(/Weekly trend[^\n]*|Haftalık trend[^\n]*|aşağı\.[^\n]*/);if(m){bulunan=[tk,m[0]];break}}
yaz('en_trend',JSON.stringify(bulunan),'tr_kalinti',await p.evaluate(()=>/Haftalık trend|Yön belirsiz|Kademe yok/.test(document.getElementById('view').innerText)));await ss(p,'en_hisse');
yaz('errs',JSON.stringify(errs.slice(0,6)));await b.close()})();
