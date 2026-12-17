const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
for(const [lang,mkt] of [['tr','abd'],['en','abd'],['tr','bist']]){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(([l,m])=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')},[lang,mkt]);
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(4000);
 const gate=await p.evaluate(()=>{const g=document.getElementById('gate');return g?g.innerText.slice(0,120).replace(/\n/g,' | '):'-'});
 await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove()});
 const hits=[];for(const v of ['home','trade','uzun','otuz','agresif','cpf','gurus','port','arac','more','settings','news','draw','bildirim']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(900);const t=await p.evaluate(()=>document.body.innerText+' '+document.title);const m=t.match(/.{0,40}(Phantom|P&F|PHANTOM).{0,40}/g);if(m)hits.push(v+': '+m.slice(0,3).join(' // '))}
 console.log(lang,mkt,await p.evaluate(()=>APPV),'title',await p.title(),'hdr',await p.evaluate(()=>document.querySelector('header').innerText.slice(0,40).replace(/\n/g,' ')),'gate',gate,'HITS',JSON.stringify(hits),'errs',JSON.stringify(errs));await c.close()}
await b.close()})();
