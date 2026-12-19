const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(()=>{localStorage.setItem('mkt','"kripto"');localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)});
await c.addInitScript(fs.readFileSync('hook.js','utf8'));
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(8000);
console.log(' A APPV',await p.evaluate(()=>APPV),'built',await p.evaluate(()=>S.built));
const say=await p.evaluate(async()=>{const ks=Object.keys(ALL);const out=[];for(const t of ks){try{const r=await fetch(`${DBT(t)}t/${encodeURIComponent(t)}.json?`+S.built);if(!r.ok){out.push([t,'yok']);continue}const D=await r.json();const L=D.ts?(D.ts.liste||D.ts):null;out.push([t,Array.isArray(L)?L.length:(L?'?':0),Array.isArray(L)?L.slice(0,3).map(x=>x.ad||x.tur||x.name||'').join('|'):'',(D.bars||D.c||[]).length])}catch(e){out.push([t,'hata'])}}return out});
console.log(" A sayim",say.length,JSON.stringify(say));
const ciz=say.filter(x=>typeof x[1]==='number'&&x[1]>0&&x[0]!=='BTC-USD').sort((a,b)=>b[1]-a[1]);
const alt=(ciz[0]||['ETH-USD'])[0];
for(const [t,ad] of [['BTC-USD','btc'],[alt,'alt']]){await p.evaluate(t=>openStock(t),t);await p.waitForTimeout(6000);
await p.evaluate(()=>{const c=document.getElementById('chart'),v=document.getElementById('view');if(!c)return;const r=c.getBoundingClientRect(),vr=v.getBoundingClientRect();v.scrollTop+=r.top-vr.top-90});await p.waitForTimeout(1500);
console.log(' A diag',t,JSON.stringify(await p.evaluate(()=>({ts:detail&&detail.ts?(detail.ts.liste||detail.ts).length:null,svg:[...document.querySelectorAll('#chart svg text')].map(t=>t.textContent).slice(0,12),tsov:[...document.querySelectorAll('#chart .tsov *')].filter(e=>e.children.length===0&&e.textContent.trim()).map(e=>e.textContent.trim()).slice(0,12)}))));
await p.screenshot({path:`../kv/ss/222_kripto_${ad}.jpg`,type:'jpeg',quality:72});}
console.log(' A errs',JSON.stringify(errs.slice(0,3)));await b.close()})();
