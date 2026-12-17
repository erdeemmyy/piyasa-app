const pw=require('playwright');
(async()=>{for(const [bn,dev] of [['webkit','iPhone 13'],['chromium',null]]){const b=await pw[bn].launch();
 const c=await b.newContext({serviceWorkers:'block',...(dev?pw.devices[dev]:{})});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')});
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(4000);
 const res=[];
 for(const v of ['uzun','agresif','cpf']){await p.evaluate(v=>{const g=document.getElementById('gate');if(g)g.remove();go(v)},v);await p.waitForTimeout(1500);
  const n=await p.$$eval('[data-jump]',x=>x.length);let moved=[];
  const ids=await p.$$eval('[data-jump]',x=>x.map(e=>e.dataset.jump));
  for(const k of [ids.length-1,Math.floor(ids.length/2)]){if(k<0)continue;
   await p.evaluate(()=>{const v=document.getElementById('view');v.scrollTop=0;window.scrollTo(0,0)});await p.waitForTimeout(300);
   const el=(await p.$$('[data-jump]'))[k];await el.tap?.().catch(()=>{});if(!dev)await el.click();await p.waitForTimeout(1200);
   const r=await p.evaluate(id=>{const e=document.getElementById(id);const v=document.getElementById('view');const top=e?e.getBoundingClientRect().top:null;return {id,top:Math.round(top),scroll:Math.round(v.scrollTop)+Math.round(window.scrollY),vh:innerHeight}},ids[k]);moved.push(r)}
  res.push(v+' chips '+n+' '+JSON.stringify(moved))}
 await p.evaluate(()=>go('otuz'));await p.waitForTimeout(1500);
 const before=await p.$$eval('[data-ot],[data-lt],#view .row',x=>x.length);const f=await p.$('[data-otf]');let after='-',back='-';
 if(f){if(dev)await f.tap();else await f.click();await p.waitForTimeout(1000);after=await p.$$eval('#view .row',x=>x.length);
  const all=await p.$('text=Tümü');if(all){if(dev)await all.tap();else await all.click();await p.waitForTimeout(1000);back=await p.$$eval('#view .row',x=>x.length)}}
 res.push('otuz rows '+before+' -> filtre '+after+' -> Tümü '+back);
 console.log(bn,await p.evaluate(()=>APPV),res.join(' || '),'errs',JSON.stringify(errs));await b.close()}})();
