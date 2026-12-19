const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
(async()=>{const b=await pw.webkit.launch();const errs=[];
const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)});
await c.addInitScript(fs.readFileSync('hook.js','utf8'));
const p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(8000);
console.log(' A APPV',await p.evaluate(()=>APPV),'built',await p.evaluate(()=>S.built));
const F=await p.evaluate(async()=>{const o=[];for(const t of Object.keys(ALL)){try{const r=await fetch(`${DBT(t)}t/${encodeURIComponent(t)}.json?`+S.built);if(!r.ok)continue;const D=await r.json();const L=(D.ts&&(D.ts.liste||D.ts))||[];const i=L.findIndex(x=>x.tur==='fincan');if(i>=0)o.push([t,i,L[i].durum,L[i].gun])}catch(e){}}return o});
console.log(' A fincan',F.length,JSON.stringify(F));
const sec=['CCL',...F.filter(x=>x[0]!=='CCL').sort((a,b)=>a[1]-b[1]).slice(0,3).map(x=>x[0])];
for(const t of sec){await p.evaluate(t=>openStock(t),t);await p.waitForTimeout(6000);
const ok=await p.evaluate(()=>{const L=(detail.ts&&(detail.ts.liste||detail.ts))||[];const i=L.findIndex(x=>x.tur==='fincan');const e=document.querySelector(`[data-tsi="${i}"]`);if(e){e.click();return [i,L[i].ad,L[i].durum,JSON.stringify(L[i].cizim||{}).slice(0,300)]}return null});await p.waitForTimeout(2500);
console.log(' A sec',t,JSON.stringify(ok));
await p.evaluate(()=>{const c=document.getElementById('chart'),v=document.getElementById('view');const r=c.getBoundingClientRect(),vr=v.getBoundingClientRect();v.scrollTop+=r.top-vr.top-90});await p.waitForTimeout(1200);
await p.screenshot({path:`../kv/ss/223_fincan_${t}.jpg`,type:'jpeg',quality:75});}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
