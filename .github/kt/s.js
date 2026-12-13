const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(/Security Policy|Refused/i.test(m.text()))errs.push(m.text().slice(0,200))});
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
console.log('APPV',await p.evaluate(()=>APPV));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;tvAc('NVDA','d')});await p.waitForTimeout(10000);
const fs=p.frames().filter(f=>/tradingview/.test(f.url()));let cv=-1;for(const f of fs){cv=await f.evaluate(()=>document.querySelectorAll('canvas').length).catch(()=>-2)}
console.log('TV frames',fs.length,'canvas',cv);
console.log('ERRS',JSON.stringify(errs.slice(0,8)));await b.close()})();
