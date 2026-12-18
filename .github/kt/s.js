const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
console.log(' A APPV',await p.evaluate(()=>APPV));
await p.evaluate(()=>go('trade'));await p.waitForTimeout(1500);console.log(' A trade',JSON.stringify(await p.evaluate(()=>document.getElementById('view').innerText.slice(0,90))));
await p.evaluate(()=>go('kilavuz'));await p.waitForTimeout(2500);console.log(' A kilavuz formasyon',await p.evaluate(()=>/Formasyonlar sekmesi|Formasyonlar alt/.test(document.getElementById('view').innerText)));
await p.evaluate(()=>openStock('RKLB'));await p.waitForTimeout(3500);console.log(' A canvas',await p.evaluate(()=>document.querySelectorAll('canvas').length));
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close();})();
