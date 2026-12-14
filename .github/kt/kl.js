const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [ad,vp] of [['dikey',{width:390,height:844}],['yatay',{width:844,height:390}]]){
const c=await b.newContext({...devices['iPhone 13'],viewport:vp});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'))});
await p.goto('http://localhost:8765/',{waitUntil:'networkidle'});await p.waitForTimeout(2500);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;tvAc('AAPL','d')});await p.waitForTimeout(4000);
const r=await p.evaluate(()=>{const w=document.getElementById('klw').getBoundingClientRect();return {canvas:document.querySelectorAll('#tvfs canvas').length,w:Math.round(w.width),h:Math.round(w.height)}});
await p.click('#klind').catch(()=>{});await p.waitForTimeout(400);const n=await p.$$eval('[data-ki]',x=>x.length).catch(()=>0);
await p.screenshot({path:`kl_${ad}.png`});
console.log('KL',ad,JSON.stringify(r),'gosterge',n,'errs',JSON.stringify(errs.slice(0,4)));
if(ad==='dikey'){await p.setViewportSize({width:844,height:390});await p.waitForTimeout(1200);console.log('DONDUR',JSON.stringify(await p.evaluate(()=>{const w=document.getElementById('klw').getBoundingClientRect();return {w:Math.round(w.width),h:Math.round(w.height)}})))}
await c.close()}
await b.close()})();
