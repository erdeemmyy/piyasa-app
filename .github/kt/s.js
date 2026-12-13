const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
console.log('APPV',await p.evaluate(()=>APPV));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('opsiyon')});await p.waitForTimeout(2500);
const t=await p.evaluate(()=>document.querySelector('#view').innerText);const i=t.indexOf('Riskli ucuz');console.log('UCUZ',i,t.slice(i,i+300).replace(/\n/g,' | '));
console.log('ERRS',JSON.stringify(errs.slice(0,8)));await b.close()})();
