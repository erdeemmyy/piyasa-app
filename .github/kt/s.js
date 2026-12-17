const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')});
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(4000);await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();go('trade')});await p.waitForTimeout(1500);
 const rows=await p.evaluate(()=>[...document.querySelectorAll('#view .row[data-t]')].slice(0,40).map(r=>r.dataset.t+':'+(r.querySelector('.act')||{}).innerText));console.log('v',await p.evaluate(()=>APPV),'rows',rows.join(' '));
 for(const t of ['IRDM','ATRO']){const has=await p.evaluate(t=>!!ALL[t],t);if(!has){console.log(t,'yok');continue}
  const lr=await p.evaluate(t=>{const r=document.querySelector('#view .row[data-t="'+t+'"]');return r?(r.querySelector('.act')||{}).innerText:'listede değil'},t);
  await p.evaluate(t=>openStock(t),t);await p.waitForTimeout(2000);const d=await p.evaluate(()=>document.getElementById('view').innerText);
  console.log(t,'liste:',lr,'| sayfa:',d.slice(0,400).replace(/\n+/g,' | '),'| satış fırsatı:',/satış fırsatı/.test(d),'| kırılıyor:',(d.match(/[^|\n]{0,60}kırılıyor[^|\n]{0,40}/)||[''])[0]);
  await p.evaluate(()=>go('trade'));await p.waitForTimeout(1000)}
 console.log('errs',JSON.stringify(errs));await b.close()})();
