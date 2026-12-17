const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
console.log(' A APPV',await p.evaluate(()=>APPV));
for(const t of ['IRDM','ATRO']){await p.evaluate(t=>openStock(t),t);await p.waitForTimeout(4000);
const tx=await p.evaluate(()=>document.getElementById('view').textContent);
const s=tx.split(/(?<=[.)])\s+/).filter(x=>/çizgi|satış fırsatı/i.test(x));console.log(' A',t,JSON.stringify(s.slice(0,6).map(x=>x.slice(0,220))));
await p.evaluate(()=>{detail=null;});}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close();})();
