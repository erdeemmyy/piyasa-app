const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
console.log(' A APPV',await p.evaluate(()=>APPV));
for(const v of ['arac','opsiyon','paper']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(3500);console.log(' A',v,JSON.stringify(await p.evaluate(()=>document.getElementById('view').innerText.slice(0,150))));}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close();})();
