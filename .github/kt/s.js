const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const U='https://erdeemmyy.github.io/piyasa-app/';
for(const lang of ['en','tr']){const c=await b.newContext({serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(l=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')},lang);
 await p.goto(U);await p.waitForTimeout(3000);
 await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();go('trade')});await p.waitForTimeout(1500);
 const t=await p.evaluate(()=>document.getElementById('view').innerText);
 console.log(lang,await p.evaluate(()=>APPV),'|',(t.match(/(Swing [^\n]*|Market direction[^\n]*|Piyasa yönü[^\n]*)/g)||[]).join(' || ').slice(0,600),'| AYI:',/AYI/.test(t)&&lang==='en','errs',JSON.stringify(errs));await c.close()}
await b.close()})();
