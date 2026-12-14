const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
const snap=async l=>console.log('T',l,JSON.stringify(await p.evaluate(()=>{const g=document.querySelector('#gate');return {gate:!!g&&!g.hidden,gtxt:g&&!g.hidden?g.innerText.slice(0,80).replace(/\n/g,' '):''}})));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'commit'});
for(const ms of [300,800,1500,3000,6000]){await p.waitForTimeout(ms/2);await snap(ms)}
console.log('APPV',await p.evaluate(()=>APPV+' '+APPN));
const gm=await p.$$('[data-gm]');for(const x of gm){await x.click();await p.waitForTimeout(150);await snap('mod')}
console.log('ERRS',JSON.stringify(errs.slice(0,6)));await b.close()})();
