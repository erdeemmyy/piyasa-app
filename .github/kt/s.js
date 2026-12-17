const pw=require('playwright');
(async()=>{for(const [bn,dev,lang] of [['webkit','iPhone 13','tr'],['chromium',null,'en']]){const b=await pw[bn].launch();
 const c=await b.newContext({serviceWorkers:'block',...(dev?pw.devices[dev]:{})});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(l=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')},lang);
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(4000);
 await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove()});
 const nav=await p.evaluate(()=>[...document.querySelectorAll('nav button, #nav button, .nav button')].map(b=>b.innerText.replace(/\n/g,' ')).join(' · '));
 const out=[];for(const v of ['trade','uzun','otuz','agresif','cpf','gurus','more','arac']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(1200);out.push(v+': '+(await p.evaluate(()=>document.getElementById('view').innerText)).slice(0,170).replace(/\n+/g,' | '))}
 console.log(bn,lang,await p.evaluate(()=>APPV),'NAV',nav);out.forEach(x=>console.log('  ',x));console.log('  errs',JSON.stringify(errs));await b.close()}})();
