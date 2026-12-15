const pw=require('playwright');(async()=>{
for(const eng of ['chromium','webkit']){const b=await pw[eng].launch();
for(const mkt of ['abd','bist']){const c=await b.newContext({...pw.devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/binance|451|analist.json|404/.test(m.text()))errs.push('CE '+m.text().slice(0,120))});
await p.addInitScript(m=>{localStorage.setItem('mkt',JSON.stringify(m))},mkt);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
const id=eng+'/'+mkt;console.log('U',id,'APPV',await p.evaluate(()=>APPV));
for(const v of ['home','trade','uzun','port','draw','news','analist','bildirim','settings','opsiyon']){if(mkt==='bist'&&v==='opsiyon')continue;
 await p.evaluate(v=>go(v),v).catch(e=>errs.push('go '+v+' '+e.message));await p.waitForTimeout(1200);
 const r=await p.evaluate(()=>{const V=document.querySelector('#view');const nav=document.querySelector('nav, .tabbar, #tabs, .bnav');const se=document.scrollingElement;
   if(V)V.scrollTop=V.scrollHeight;window.scrollTo(0,99999);const nb=nav?nav.getBoundingClientRect():null;
   return {len:(V||document.body).innerText.length,bozuk:((V||document.body).innerText.match(/undefined|NaN/g)||[]).length,viewKay:V?V.scrollTop:-1,bodyKay:se.scrollTop,navAlt:nb?Math.round(nb.bottom):null,ih:innerHeight}});
 console.log('U',id,v,JSON.stringify(r))}
await p.evaluate(()=>go('trade'));await p.waitForTimeout(800);
const s=await p.evaluate(()=>{const k=Object.keys(ALL||{});return k.find(t=>/^(AAPL|THYAO.IS)$/.test(t))||k[0]});
await p.evaluate(t=>openStock(t),s).catch(e=>errs.push('openStock '+e.message));await p.waitForTimeout(2000);
console.log('U',id,'hisse',s,JSON.stringify((await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,200)));
await p.evaluate(t=>tvAc(t,'d'),s).catch(e=>errs.push('tvAc '+e.message));await p.waitForTimeout(4000);
console.log('U',id,'grafik canvas',await p.evaluate(()=>document.querySelectorAll('#klw canvas').length));
if(mkt==='abd'){await p.evaluate(()=>{try{klKapat&&klKapat()}catch(e){};go('trade')});await p.evaluate(()=>openStock('METU')).catch(e=>errs.push('METU '+e.message));await p.waitForTimeout(2000);console.log('U',id,'METU',JSON.stringify((await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,160)))}
console.log('U',id,'errs',JSON.stringify(errs.slice(0,6)));await c.close()}
await b.close()}})();
