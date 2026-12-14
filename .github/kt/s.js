const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [lang,mkt] of [['tr','abd'],['en','abd'],['tr','bist']]){
const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.addInitScript(([l,m])=>{localStorage.setItem('mkt',JSON.stringify(m));if(l==='en')localStorage.setItem('lang',JSON.stringify('en'))},[lang,mkt]);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3500);
const id=lang+'/'+mkt;console.log('APPV',id,await p.evaluate(()=>APPV+' '+APPN));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
await p.locator(lang==='en'?'text=Trades':'text=İşlemler').first().click().catch(e=>console.log('nav',e.message.slice(0,80)));await p.waitForTimeout(1500);
console.log('SUBTABS',id,await p.evaluate(()=>[...document.querySelectorAll('.subtabs [data-sub]')].map(x=>x.innerText.replace(/\s+/g,' ')).join(' | ')));
if(mkt==='abd'){await p.locator('[data-sub="opsiyon"]').first().click().catch(e=>console.log('sub',e.message.slice(0,80)));await p.waitForTimeout(2500);
 const t=await p.evaluate(()=>(document.querySelector('#ops')||{}).innerText||'');const i=t.search(/Bilanço öncesi|Before earnings|earnings/i);console.log('BIL',id,i<0?'YOK':JSON.stringify(t.slice(i,i+330)));
 console.log('RISK',id,JSON.stringify((t.match(/[^\n]{0,30}(Risk|risk)[^\n]{0,30}/g)||[]).slice(0,5)))}
else{const tk=await p.$('[data-sub="takip"]');if(tk){await tk.click();await p.waitForTimeout(1500)}
 const t=await p.evaluate(()=>{const x=document.querySelector('.tkbox');return x?x.innerText:'tkbox yok'});console.log('TAKIP',id,JSON.stringify(t.slice(0,500)))}
console.log('errs',id,JSON.stringify(errs.slice(0,6)));await c.close()}
await b.close()})();
