const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const mkt of ['abd','bist']){const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.addInitScript(m=>{localStorage.setItem('mkt',JSON.stringify(m))},mkt);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('trade')});await p.waitForTimeout(1500);
const t=await p.evaluate(()=>document.body.innerText);await p.evaluate(()=>go('home'));await p.waitForTimeout(1200);const h=await p.evaluate(()=>document.body.innerText);
console.log('U',mkt,await p.evaluate(()=>APPV),'bozuk',(t+h).match(/undefined|NaN/g)?.length||0,'hacim',(t.match(/Hacim [\d,]+×/g)||[]).length,'errs',JSON.stringify(errs.slice(0,5)));await c.close()}
await b.close()})();
