const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
for(const mkt of ['"abd"','"bist"','"kripto"','"genel"']){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(m=>{localStorage.setItem('mkt',m);localStorage.setItem('lang','"tr"');},mkt);
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
await p.evaluate(()=>go('arac'));await p.waitForTimeout(2500);const t=await p.evaluate(()=>document.getElementById('view').innerText);
console.log(' A',mkt,await p.evaluate(()=>APPV),'borsa secenegi',/Hangi borsadan/.test(t),JSON.stringify(t.slice(0,90)),'errs',JSON.stringify(errs.slice(0,3)));await c.close();}
await b.close();})();
