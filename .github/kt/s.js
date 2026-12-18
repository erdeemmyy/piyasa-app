const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(7000);
console.log(' A APPV',await p.evaluate(()=>APPV));
await p.evaluate(()=>go('trade'));await p.waitForTimeout(1500);console.log(' A trade',JSON.stringify(await p.evaluate(()=>document.getElementById('view').innerText.slice(0,80))));
await p.evaluate(()=>openStock('RKLB'));await p.waitForTimeout(4000);console.log(' A canvas',await p.evaluate(()=>document.querySelectorAll('canvas').length));
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close();})();
