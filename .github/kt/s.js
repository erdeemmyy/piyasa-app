const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const lang of ['tr','en']){const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});p.on('requestfailed',r=>errs.push('RF '+r.url().slice(0,80)));p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url().slice(0,90))});
await p.addInitScript(l=>{localStorage.setItem('mkt',JSON.stringify('abd'));if(l==='en')localStorage.setItem('lang',JSON.stringify('en'))},lang);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('trade')});await p.waitForTimeout(1500);
console.log('U',lang,await p.evaluate(()=>APPV),JSON.stringify((await p.evaluate(()=>document.body.innerText)).slice(80,520)));
await p.evaluate(()=>go('home'));await p.waitForTimeout(1200);
const t=await p.evaluate(()=>document.body.innerText);console.log('U',lang,'ozet bozuk',(t.match(/undefined|NaN/g)||[]).length,'errs',JSON.stringify(errs.slice(0,6)));await c.close()}
await b.close()})();
