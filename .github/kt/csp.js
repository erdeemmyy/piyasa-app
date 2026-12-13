const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[],req=[];
p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'||/Security Policy/i.test(m.text()))errs.push(m.text().slice(0,200))});
p.on('requestfailed',r=>req.push('FAIL '+new URL(r.url()).host+' '+(r.failure()||{}).errorText));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(8000);
console.log('APPV',await p.evaluate(()=>typeof APPV!=='undefined'?APPV+' '+APPN:'?'));
console.log('gate visible',await p.evaluate(()=>{const g=document.querySelector('#gate');return g&&!g.hidden}));
console.log('body text',(await p.evaluate(()=>document.body.innerText)).slice(0,300).replace(/\n/g,' | '));
console.log('CSP/err',JSON.stringify(errs.slice(0,15)));console.log('reqfail',JSON.stringify([...new Set(req)].slice(0,15)));await b.close()})();
