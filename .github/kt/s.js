const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
for(const mod of ['uzman','basit']){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(m=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('view2','1');localStorage.setItem('mod',JSON.stringify(m));localStorage.setItem('pf',JSON.stringify([{id:'p1',t:'KDP',kind:'trade',w:'haftalik',buy:30,qty:10,date:'2026-12-10'},{id:'p2',t:'MU',kind:'long',buy:90,qty:5,date:'2026-11-01'}]))},mod);
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(4000);await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();go('port')});await p.waitForTimeout(1500);
 const r=await p.$('#view [data-pf]');console.log(mod,'v',await p.evaluate(()=>APPV),'row',!!r);
 if(r){await r.tap();await p.waitForTimeout(2000);const t=await p.evaluate(()=>document.getElementById('view').innerText);const i=t.indexOf('Pozisyonun');console.log('  sayfa:',t.slice(0,60).replace(/\n/g,' | '),' || kutu:',i<0?'YOK':t.slice(i,i+350).replace(/\n+/g,' | '))}
 console.log('  errs',JSON.stringify(errs));await c.close()}
await b.close()})();
