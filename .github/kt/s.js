const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
console.log('APPV',await p.evaluate(()=>APPV));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('trade')});await p.waitForTimeout(1200);
console.log('SUB',await p.evaluate(()=>document.querySelector('#view').innerText.slice(0,200).replace(/\n/g,' | ')));
await p.evaluate(()=>go('opsiyon'));await p.waitForTimeout(2000);
console.log('OPS',await p.evaluate(()=>document.querySelector('#view').innerText.slice(0,250).replace(/\n/g,' | ')));
console.log('ERRS',JSON.stringify(errs.slice(0,8)));await b.close()})();
