const pw=require('playwright');(async()=>{const b=await pw.chromium.launch();
for(const lang of ['tr','en']){const c=await b.newContext({...pw.devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/404|analist/.test(m.text()))errs.push('CE '+m.text().slice(0,120))});
await p.addInitScript(l=>{localStorage.setItem('mkt',JSON.stringify('abd'));if(l==='en')localStorage.setItem('lang',JSON.stringify('en'));
 localStorage.setItem('pf',JSON.stringify([{id:'a1',t:'AAPL',side:'LONG',kind:'haftalik',entry:300,qty:1,date:'2026-12-01',stop:280,t1:320,t2:340,zones:[]},{id:'a2',t:'MSFT',side:'LONG',kind:'aylik',entry:600,qty:1,date:'2026-12-01',stop:550,t1:650,t2:700,zones:[]}]))},lang);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('port')});await p.waitForTimeout(1500);
console.log('U',lang,await p.evaluate(()=>APPV),'pozisyon',await p.evaluate(()=>PF().length),JSON.stringify((await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,900)));
console.log('U',lang,'bozuk',((await p.evaluate(()=>document.querySelector('#view').innerText)).match(/undefined|NaN/g)||[]).length,'errs',JSON.stringify(errs.slice(0,5)));await c.close()}
await b.close()})();
