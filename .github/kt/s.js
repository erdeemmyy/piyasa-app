const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
async function tur(b,mkt,isim,t,tf){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(m=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)},mkt);
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(7000);
if(!t)t=await p.evaluate(()=>{const L=(S.trades.haftalik.long||[]).concat(S.trades.aylik.long||[]);return (L[0]||{}).t||((S.longterm||{}).members||[{}])[0].t});
console.log(' A',isim,mkt,t,'APPV',await p.evaluate(()=>APPV),'built',await p.evaluate(()=>S.built));
await p.evaluate(t=>openStock(t),t);await p.waitForTimeout(5000);if(tf){await p.evaluate(tf=>setTF(tf),tf);await p.waitForTimeout(3500)}
await p.evaluate(()=>{const c=document.getElementById('chart'),v=document.getElementById('view');const r=c.getBoundingClientRect(),vr=v.getBoundingClientRect();v.scrollTop+=r.top-vr.top-90});await p.waitForTimeout(1000);
console.log(' A ts',isim,JSON.stringify(await p.evaluate(()=>{const T=detail&&detail.ts;return {leg:(document.getElementById('tsleg')||{}).textContent,malg:(document.querySelector('#chart .malg')||{}).textContent,n:T&&T.liste?T.liste.length:0}})));
await p.screenshot({path:`../kv/ss/221_${isim}.jpg`,type:'jpeg',quality:72});console.log(' A errs',isim,JSON.stringify(errs.slice(0,3)));await c.close()}
(async()=>{const b=await pw.webkit.launch();try{
await tur(b,'abd','1_ccl_gunluk','CCL',null);await tur(b,'abd','2_ccl_haftalik','CCL','w');await tur(b,'bist','3_bist',null,null);await tur(b,'kripto','4_kripto','BTC-USD',null);}catch(e){console.log(' A HATA',String(e).slice(0,200))}await b.close()})();
