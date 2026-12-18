const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
console.log(' A APPV',await p.evaluate(()=>APPV));
console.log(' A mkbar',JSON.stringify(await p.evaluate(()=>{const m=document.getElementById('mkbar');if(!m)return null;const r=m.getBoundingClientRect();return {w:r.width,vw:innerWidth,btn:[...m.querySelectorAll('button')].map(x=>{const q=x.getBoundingClientRect();return [x.textContent.trim(),Math.round(q.width),Math.round(q.height)]})}})));
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close();})();
