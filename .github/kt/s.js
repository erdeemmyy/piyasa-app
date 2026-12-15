const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const lang of ['tr','en']){const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/404/.test(m.text()))errs.push('CE '+m.text())});
await p.addInitScript(l=>{localStorage.setItem('mkt',JSON.stringify('abd'));if(l==='en')localStorage.setItem('lang',JSON.stringify('en'))},lang);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
console.log('U',lang,'APPV',await p.evaluate(()=>APPV+' '+APPN+' puan_gizli='+S.puan_gizli));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('trade')});await p.waitForTimeout(1800);
const t=await p.evaluate(()=>document.body.innerText);console.log('U',lang,'LISTE',JSON.stringify(t.slice(0,900)));
console.log('U',lang,'undefined/NaN',(t.match(/undefined|NaN|null/g)||[]).length,'errs',JSON.stringify(errs.slice(0,5)));await c.close()}
await b.close()})();
