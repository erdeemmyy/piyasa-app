const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(7000);
console.log(' A',await p.evaluate(()=>APPV),await p.evaluate(()=>S.generated||S.tarih||S.zaman||''));
const r=await p.evaluate(()=>{const L=(S.trades.haftalik.long||[]);return {n:L.length,form:L.filter(x=>x.formasyon).map(x=>x.t+':'+JSON.stringify(x.formasyon)).slice(0,5),ft:(S.formasyon_tarama||[]).length,ag:((S.longterm.agresif||{}).liste||[]).length}});console.log(' A',JSON.stringify(r));
await p.evaluate(()=>go('trade'));await p.waitForTimeout(1500);const t=await p.evaluate(()=>document.getElementById('view').innerText);const i=t.indexOf('Formasyon:');console.log(' A satir',i>=0?JSON.stringify(t.slice(i-200,i+80)):'yok');
for(const T of ['RKLB']){await p.evaluate(T=>openStock(T),T);await p.waitForTimeout(4000);const d=await p.evaluate(()=>{const v=document.getElementById('view').innerText;return v.match(/(Günlük grafik[^\n]*\n[^\n]*)/)?.[1]});console.log(' A',T,JSON.stringify(d));}
const tsn=await p.evaluate(async()=>{const r=await fetch('data/t/RKLB.json?'+Date.now());const j=await r.json();return {ts:(j.ts&&j.ts.liste||[]).map(x=>x.ad||x.tip||x.name)}});console.log(' A RKLB ts',JSON.stringify(tsn));
const op=await p.evaluate(async()=>{const r=await fetch('data/opsiyon.json?'+Date.now());if(!r.ok)return r.status;const j=await r.json();return {tarih:j.tarih||j.guncellendi,keys:Object.keys(j).slice(0,15)}});console.log(' A opsiyon.json',JSON.stringify(op));
await p.evaluate(()=>go('opsiyon'));await p.waitForTimeout(3000);const o=await p.evaluate(()=>document.getElementById('view').innerText);console.log(' A ops',/hedefli/i.test(o),/Opsiyon akışı/.test(o),o.length);
await p.evaluate(()=>go('paper'));await p.waitForTimeout(3000);console.log(' A paper kartlar',await p.evaluate(()=>(document.getElementById('view').innerText.match(/Odaklı|2 haftalık işlemler|2 aylık işlemler/g)||[]).join(',')));
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close();})();
