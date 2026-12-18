const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
for(const cur of ['₺','$']){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
await p.evaluate(()=>go('arac'));await p.waitForTimeout(3000);
try{await p.locator('#view').getByText(cur,{exact:true}).first().click();await p.locator('#view input').first().fill('100000');await p.locator('#view').getByText('Dağıt',{exact:true}).first().click();await p.waitForTimeout(2000);}catch(e){console.log(' A clickerr',e.message.slice(0,120))}
console.log(' A',cur,await p.evaluate(()=>APPV),JSON.stringify(await p.evaluate(()=>document.getElementById('view').innerText.slice(0,900))));
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await c.close();}
await b.close();})();
