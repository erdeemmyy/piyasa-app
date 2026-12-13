const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(/Security Policy/i.test(m.text()))errs.push(m.text().slice(0,160))});
await p.goto('http://localhost:8765/',{waitUntil:'networkidle'});await p.waitForTimeout(2500);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
const tabs=await p.$$('#tabs button');for(const t of tabs){await t.click().catch(()=>{});await p.waitForTimeout(400)}
await p.evaluate(()=>go('trade'));await p.waitForTimeout(800);
const row=await p.$('[data-t]');if(row){await row.click();await p.waitForTimeout(1500);console.log('HISSE',(await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,300).replace(/\n/g,' | '))}
await p.evaluate(()=>{localStorage.setItem('lang',JSON.stringify('en'))});
console.log('ERRS',JSON.stringify(errs.slice(0,10)));await b.close()})();
