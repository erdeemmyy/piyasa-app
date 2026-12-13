const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'));localStorage.setItem('lang',JSON.stringify('en'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
console.log('APPV',await p.evaluate(()=>APPV+' '+APPN+' '+window.LANG));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('trade')});await p.waitForTimeout(1200);
const t=await p.evaluate(()=>document.querySelector('#view').innerText);console.log('EN',t.slice(0,400).replace(/\n/g,' | '));
const tr=(t.match(/[ğşıİçöüĞŞÇÖÜ]\w*/g)||[]).slice(0,15);console.log('TR_KALAN',JSON.stringify(tr));
console.log('ERRS',JSON.stringify(errs.slice(0,8)));await b.close()})();
