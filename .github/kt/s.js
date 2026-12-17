const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
 for(const th of ['dark','light']){const c=await b.newContext({...pw.devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));const ff=[];p.on('requestfailed',r=>ff.push(r.url()));
 await p.addInitScript(t=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"');localStorage.setItem('theme',JSON.stringify(t))},th);
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(5000);
 const r=await p.evaluate(async()=>{await document.fonts.ready;const cs=getComputedStyle(document.body);return {v:APPV,font:cs.fontFamily.slice(0,40),loaded:document.fonts.check('16px Bricolage'),fstat:[...document.fonts].map(f=>f.family+':'+f.status).join(','),bg:cs.backgroundColor,acc:getComputedStyle(document.documentElement).getPropertyValue('--acc'),sw:!!navigator.serviceWorker.controller}});
 await p.reload();await p.waitForTimeout(4000);
 const cache=await p.evaluate(async()=>{const k=await caches.keys();const c=await caches.open(k.find(x=>x.startsWith('pf-v'))||'x');const ks=(await c.keys()).map(r=>r.url.split('/').pop());return {keys:k,fonts:ks.filter(x=>x.includes('woff2')),n:ks.length,sw:!!navigator.serviceWorker.controller}});
 await c.setOffline(true);await p.reload().catch(e=>console.log('offline reload err',e.message));await p.waitForTimeout(3000);
 const off=await p.evaluate(()=>({v:typeof APPV!=='undefined'?APPV:null,font:document.fonts.check('16px Bricolage'),txt:document.body.innerText.slice(0,80).replace(/\n/g,' ')})).catch(e=>({err:e.message}));
 console.log(th,JSON.stringify(r),'CACHE',JSON.stringify(cache),'OFFLINE',JSON.stringify(off),'errs',JSON.stringify(errs),'failed',JSON.stringify(ff.slice(0,5)));
 await p.screenshot({path:'/tmp/'+th+'.png'});await c.close()}
 await b.close()})();
