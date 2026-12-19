const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const CASES=[['abd','CCL','d','223_ccl_gunluk'],['abd','CCL','w','223_ccl_haftalik'],['bist','KRPLS.IS','d','223_bist_krpls'],['kripto','GOMINING-USD','d','223_kripto_gomining']];
(async()=>{const b=await pw.webkit.launch();const errs=[];
for(const [mk,T,tf,ad] of CASES){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(mk=>{localStorage.setItem('mkt',JSON.stringify(mk));localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)},mk);
await c.addInitScript(fs.readFileSync('hook.js','utf8'));
const p=await c.newPage();p.on('pageerror',e=>errs.push(ad+':'+e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(8000);
if(ad.endsWith('gunluk'))console.log(' A APPV',await p.evaluate(()=>APPV),'built',await p.evaluate(()=>S.built));
await p.evaluate(T=>openStock(T),T);await p.waitForTimeout(6000);if(tf!=='d'){await p.evaluate(tf=>setTF(tf),tf);await p.waitForTimeout(4000)}
await p.evaluate(()=>{const c=document.getElementById('chart'),v=document.getElementById('view');const r=c.getBoundingClientRect(),vr=v.getBoundingClientRect();v.scrollTop+=r.top-vr.top-90});await p.waitForTimeout(1500);
const d=await p.evaluate(tf=>{const ts=detail&&detail.ts;const L=ts?(ts.liste||ts):[];return {n:L.length,f:(Array.isArray(L)?L:[]).map(x=>[x.ad||x.name||x.tur,x.tur,[...new Set(((x.cizim||{}).lines||[]).map(l=>l.color+(l.dashed||l.style?'~':'')))].join(','),[...new Set(((x.cizim||{}).kutular||[]).map(l=>l.color))].join(',')]),svg:[...document.querySelectorAll('#chart svg text')].map(t=>t.textContent).slice(0,10),lg:[...document.querySelectorAll('#chart .malg i, .malg i')].map(i=>i.style.background).slice(0,4)}},tf);
console.log(' A',ad,JSON.stringify(d).slice(0,1800));
await p.screenshot({path:`../kv/ss/${ad}.jpg`,type:'jpeg',quality:72});await c.close()}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
