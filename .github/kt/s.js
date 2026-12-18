const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(7000);
console.log(' A APPV',await p.evaluate(()=>APPV));
await p.evaluate(()=>go('trade'));await p.waitForTimeout(1500);
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view button,#view [data-tw],#view a,#view div')].find(x=>/^2 ay\s*\d*$/.test(x.textContent.trim()));if(e)e.click();});await p.waitForTimeout(2000);
const t=await p.evaluate(()=>document.getElementById('view').innerText);const i=t.indexOf('Odaklı kural\n');console.log(' A list',JSON.stringify(t.slice(i,i+1300)));
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close();})();
