const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
for(const [mkt,lang] of [['"abd"','"tr"'],['"bist"','"en"']]){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(([m,l])=>{localStorage.setItem('mkt',m);localStorage.setItem('lang',l);},[mkt,lang]);
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
console.log(' A',mkt,lang,await p.evaluate(()=>APPV));
for(const v of ['arac','kilavuz','settings','gurus']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(2500);console.log(' A',v,JSON.stringify(await p.evaluate(()=>document.getElementById('view').innerText.slice(0,140))));}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await c.close();}
await b.close();})();
