const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
const c=await b.newContext({...devices['iPhone 13'],viewport:{width:390,height:844}});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'));localStorage.setItem('klInd',JSON.stringify(['MA','VOL','OBV','PVI','AVP','RSI']))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
console.log('APPV',await p.evaluate(()=>APPV+' '+APPN));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;tvAc('AAPL','d')});await p.waitForTimeout(5000);
await p.click('#klind');await p.waitForTimeout(800);
const n=await p.evaluate(()=>document.querySelectorAll('[data-kinfo]').length+' / '+document.querySelectorAll('#klpan [data-ki]').length);console.log('INFO butonlari / gostergeler',n);
for(const k of ['RSI','OBV','PVI','MACD']){const el=await p.$(`[data-kinfo="${k}"]`);if(!el){console.log('YOK',k);continue}await el.click();await p.waitForTimeout(500);
 const t=await p.evaluate(()=>{const xs=[...document.querySelectorAll('.klinfo,.klik,[class*="kinfo"],.kart,.pop')].filter(e=>e.offsetParent);return xs.map(e=>e.innerText.slice(0,220)).join(' || ')||document.getElementById('klpan').innerText.slice(0,300)});console.log('KART',k,JSON.stringify(t));await p.screenshot({path:`b_${k}.png`})}
await p.click('#klind').catch(()=>{});await p.waitForTimeout(500);
const lg=await p.evaluate(()=>[...document.querySelectorAll('#klw *')].filter(e=>e.children.length===0&&/OBV|PVI|AVP/.test(e.textContent)).map(e=>e.textContent).slice(0,8));console.log('LEGEND',JSON.stringify(lg));
await p.screenshot({path:'b_son.png'});console.log('errs',JSON.stringify(errs.slice(0,6)));await b.close()})();
