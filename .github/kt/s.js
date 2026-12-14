const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
console.log('APPV',await p.evaluate(()=>APPV+' '+APPN));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
await p.locator('text=İşlemler').first().click().catch(e=>console.log('nav',e.message));await p.waitForTimeout(1500);
await p.locator('[data-sub="opsiyon"]').first().click().catch(e=>console.log('sub',e.message));await p.waitForTimeout(2500);
const bt=await p.evaluate(()=>[...document.querySelectorAll('[data-opsar]')].map(b=>b.innerText.replace(/\s+/g,' ')));console.log('DUGMELER',JSON.stringify(bt));
for(const i of ['-1','1','3','7']){const el=await p.$(`[data-opsar="${i}"]`);if(!el){console.log('YOK',i);continue}await el.click();await p.waitForTimeout(800);
 const r=await p.evaluate(()=>{const o=document.querySelector('#ops');const t=o?o.innerText:'';return {kontrat:(t.match(/1 kontrat: [\d.,]+\$/g)||[]).slice(0,8),bos:(t.match(/Bu fiyat aralığında[^\n]*/g)||[]).slice(0,2)}});console.log('AR',i,JSON.stringify(r))}
console.log('errs',JSON.stringify(errs.slice(0,6)));await b.close()})();
