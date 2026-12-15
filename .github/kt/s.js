const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
console.log('U APPV',await p.evaluate(()=>APPV+' '+APPN));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('portfolio')});await p.waitForTimeout(1500);
const t0=await p.evaluate(()=>document.body.innerText);const i=t0.indexOf('Bildirimler');console.log('U PORTFOY link',i<0?'YOK':JSON.stringify(t0.slice(i-4,i+40)));
await p.evaluate(()=>go('bildirim'));await p.waitForTimeout(1500);
console.log('U BILDIRIM',JSON.stringify((await p.evaluate(()=>document.body.innerText)).slice(0,700)));
const row=await p.$('[data-t], .bdr [onclick], .bdr');if(row){await row.click().catch(()=>{});await p.waitForTimeout(1200);console.log('U tik ->',await p.evaluate(()=>location.hash+' | '+document.body.innerText.slice(0,80).replace(/\s+/g,' ')))}
console.log('U errs',JSON.stringify(errs.filter(e=>!/404/.test(e)).slice(0,6)),'404:',errs.filter(e=>/404/.test(e)).length);await b.close()})();
