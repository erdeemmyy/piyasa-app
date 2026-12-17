const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
console.log(' A APPV',await p.evaluate(()=>APPV));
const home=await p.evaluate(()=>document.body.innerText);const m=home.match(/2 hafta: [^\n]{0,80}/g);console.log(' A ozet',JSON.stringify((m||[]).slice(0,3)));
for(const t of ['IRDM','ATRO']){await p.evaluate(t=>openStock(t),t);await p.waitForTimeout(3500);
const tx=await p.evaluate(()=>{const k=document.querySelector('.now.karar');return k?k.innerText:'YOK'});console.log(' A',t,JSON.stringify(tx.slice(0,400)));
const tr=await p.evaluate(()=>document.body.innerText);console.log(' A',t,'satis firsati:',/satış fırsatı/i.test(tr),'kiriliyor:',/kırılıyor/i.test(tr));
await p.evaluate(()=>{detail=null;});}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close();})();
