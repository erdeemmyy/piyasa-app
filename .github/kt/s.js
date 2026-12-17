const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')});
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(4000);await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove()});
 const hdr=await p.evaluate(()=>document.querySelector('header').innerHTML.match(/id="[^"]*"/g).join(' '));console.log('v',await p.evaluate(()=>APPV),'hdr ids',hdr);
 const ic=await p.$('header [data-v="draw"], header #grf, header button[aria-label*="rafik"], header a[aria-label*="rafik"]');console.log('header icon',!!ic);
 if(ic){await ic.tap();await p.waitForTimeout(1500);console.log('after header tap view=',await p.evaluate(()=>typeof view!=='undefined'?view:'?'),(await p.evaluate(()=>document.getElementById('view').innerText)).slice(0,80).replace(/\n/g,' | '))}
 await p.evaluate(()=>go('home'));await p.waitForTimeout(1200);const row=await p.$('#view >> text=Grafik ve çizim');console.log('home row',!!row);
 if(row){await row.tap();await p.waitForTimeout(1500);console.log('after row tap view=',await p.evaluate(()=>typeof view!=='undefined'?view:'?'))}
 console.log('errs',JSON.stringify(errs));await b.close()})();
