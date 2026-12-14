const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const mk of ['abd','bist','kripto']){const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
await p.addInitScript(mk=>{localStorage.setItem('mkt',JSON.stringify(mk));localStorage.setItem('lang',JSON.stringify('en'))},mk);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
const h=await p.evaluate(()=>document.querySelector('#view').innerText);
await p.evaluate(()=>go('news'));await p.waitForTimeout(2000);const n=await p.evaluate(()=>document.querySelector('#view').innerText);
const trw=s=>(s.match(/\S*[ğşıİçöüĞŞÇÖÜ]\S*/g)||[]).slice(0,10);
console.log('M',mk,await p.evaluate(()=>APPV),'OZET_TR',JSON.stringify(trw(h)),'HABER',n.slice(0,200).replace(/\n/g,' | '),'errs',JSON.stringify(errs.slice(0,4)));await c.close()}
await b.close()})();
