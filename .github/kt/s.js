const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
for(const cur of ['₺','$']){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
await p.evaluate(()=>go('arac'));await p.waitForTimeout(3000);
try{const h=await p.$(`[data-papb="${cur==='$'?'USD':'TL'}"]`);const bb=await h.boundingBox();const top=await p.evaluate(b=>{const e=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);return e?e.outerHTML.slice(0,120):'yok'},bb);console.log(' A ustteki',JSON.stringify(bb),top);await h.click({force:true});await p.waitForTimeout(800);await p.fill('#pa_tl','100000',{force:true});await p.click('#pa_tlhes',{force:true});await p.waitForTimeout(2000);}catch(e){console.log(' A clickerr',e.message.slice(0,120))}
console.log(' A',cur,await p.evaluate(()=>APPV),JSON.stringify(await p.evaluate(()=>document.getElementById('view').innerText.slice(0,900))));
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await c.close();}
await b.close();})();
