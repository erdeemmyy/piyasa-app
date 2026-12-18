const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(7000);
console.log(' A APPV',await p.evaluate(()=>APPV));
await p.evaluate(()=>openStock('IRDM'));await p.waitForTimeout(4000);
const rg=await p.evaluate(()=>[...document.querySelectorAll('[data-rg]')].map(e=>e.dataset.rg+':'+e.textContent.trim()));console.log(' A rg',JSON.stringify(rg));
for(const r of rg.map(x=>x.split(':')[0])){await p.evaluate(r=>{const e=document.querySelector(`[data-rg="${r}"]`);if(e)e.click()},r);await p.waitForTimeout(2500);
const on=await p.evaluate(()=>{const e=document.querySelector('[data-rg].on');const cv=document.querySelectorAll('canvas').length;return (e?e.dataset.rg:'-')+' canvas '+cv});console.log(' A',r,on);}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close();})();
