const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(/Security Policy|Refused/i.test(m.text()))errs.push(m.text().slice(0,200))});
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
console.log('APPV',await p.evaluate(()=>APPV+' '+APPN));
const t=await p.evaluate(()=>S.trades.aylik.long[0]?.t||'AAPL');
await p.evaluate(t=>{const g=document.querySelector('#gate');if(g)g.hidden=true;tvAc(t,'d')},t);await p.waitForTimeout(5000);
console.log('CANLI',t,'canvas',await p.evaluate(()=>document.querySelectorAll('#tvfs canvas').length),'tvframe',p.frames().filter(f=>/tradingview/.test(f.url())).length);
console.log('ERRS',JSON.stringify(errs.slice(0,8)));await b.close()})();
