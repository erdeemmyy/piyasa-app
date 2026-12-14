const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('genel'));localStorage.setItem('lang',JSON.stringify('en'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
console.log('APPV',await p.evaluate(()=>APPV+' '+APPN));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('trade')});await p.waitForTimeout(1500);
const t=await p.evaluate(()=>document.querySelector('#view').innerText);console.log('KRIPTO',/KRİPTO/.test(t),'CRYPTO',/CRYPTO/.test(t));
console.log('ERRS',JSON.stringify(errs.slice(0,8)));await b.close()})();
