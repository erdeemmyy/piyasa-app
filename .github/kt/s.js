const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const c=await b.newContext({serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"en"');localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')});
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(3500);
 for(const v of ['cpf','gurus']){await p.evaluate(v=>{const g=document.getElementById('gate');if(g)g.remove();go(v)},v);await p.waitForTimeout(1500);const t=await p.evaluate(()=>document.getElementById('view').innerText);
  console.log(v,await p.evaluate(()=>APPV),t.slice(100,400).replace(/\n+/g,' | '),' TR:',[...new Set(t.match(/\b\S*[ışğİ]\S*\b/g)||[])].slice(0,12).join(','))}
 console.log('errs',JSON.stringify(errs));await b.close()})();
