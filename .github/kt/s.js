const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [ad,vp] of [['dikey',{width:390,height:844}],['yatay',{width:844,height:390}]]){
const c=await b.newContext({...devices['iPhone 13'],viewport:vp});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
const t=await p.evaluate(()=>S.trades.aylik.long[0]?.t||'AAPL');
await p.evaluate(t=>{const g=document.querySelector('#gate');if(g)g.hidden=true;tvAc(t,'d')},t);await p.waitForTimeout(5000);
const r=await p.evaluate(()=>{const w=document.getElementById('klw').getBoundingClientRect();return {appv:APPV,canvas:document.querySelectorAll('#tvfs canvas').length,w:Math.round(w.width),h:Math.round(w.height)}});
console.log('CANLI',ad,t,JSON.stringify(r),'errs',JSON.stringify(errs.slice(0,4)));await c.close()}
await b.close()})();
