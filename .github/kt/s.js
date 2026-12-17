const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const c=await b.newContext({serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"en"');localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')});
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(3500);
 for(const v of ['uzun','cpf']){await p.evaluate(v=>{const g=document.getElementById('gate');if(g)g.remove();go(v)},v);await p.waitForTimeout(1500);const t=await p.evaluate(()=>document.getElementById('view').innerText);const i=t.search(/Recent changes|Son değişiklikler/);console.log(v,await p.evaluate(()=>APPV),i<0?'no log section':t.slice(i,i+500).replace(/\n+/g,' | '),' TRwords:',(t.slice(i,i+3000).match(/(ı|ş|ğ|ç)[a-zıöüşğç]*/gi)||[]).slice(0,8).join(','))}
 console.log('errs',JSON.stringify(errs));await b.close()})();
