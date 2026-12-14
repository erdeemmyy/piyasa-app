const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [ad,vp] of [['dikey',{width:390,height:844}],['yatay',{width:844,height:390}]]){
const c=await b.newContext({...devices['iPhone 13'],viewport:vp});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'));localStorage.setItem('klInd',JSON.stringify(['MA','VOL','MACD','RSI','KDJ','CCI','OBV']))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;tvAc('AAPL','d')});await p.waitForTimeout(5000);
const r=await p.evaluate(()=>{const W=document.getElementById('klw').getBoundingClientRect();const tops={};document.querySelectorAll('#klw canvas').forEach(cv=>{const b=cv.getBoundingClientRect();if(b.width>W.width*0.5){const k=Math.round(b.top);tops[k]=Math.max(tops[k]||0,Math.round(b.height))}});return {appv:APPV,W:Math.round(W.height),panes:tops}});
await p.screenshot({path:`b_${ad}.png`});
console.log('B',ad,JSON.stringify(r),'errs',JSON.stringify(errs.slice(0,4)));await c.close()}
await b.close()})();
