const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const lang of ['tr','en']){
const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.addInitScript(l=>{localStorage.setItem('mkt',JSON.stringify('abd'));if(l==='en')localStorage.setItem('lang',JSON.stringify('en'))},lang);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
console.log('APPV',lang,await p.evaluate(()=>APPV+' '+APPN));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
await p.locator('[data-v="trades"], text=İşlemler, text=Trades').first().click().catch(e=>console.log('nav',e.message.slice(0,80)));await p.waitForTimeout(1500);
console.log('SUBTABS',lang,await p.evaluate(()=>[...document.querySelectorAll('.subtabs [data-sub]')].map(x=>x.innerText.replace(/\s+/g,' ')).join(' | ')));
await p.locator('[data-sub="opsiyon"]').first().click().catch(e=>console.log('sub',e.message.slice(0,80)));await p.waitForTimeout(2500);
const t=await p.evaluate(()=>(document.querySelector('#ops')||{}).innerText||'');
const i=t.search(/Bilanço öncesi|Before earnings/i);console.log('BIL',lang,i<0?'YOK':JSON.stringify(t.slice(i,i+380)));
console.log('RISK',lang,JSON.stringify((t.match(/(Risk[^\n]{0,40})/g)||[]).slice(0,6)));
console.log('errs',lang,JSON.stringify(errs.slice(0,6)));await c.close()}
await b.close()})();
