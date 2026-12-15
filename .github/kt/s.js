const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [lang,mkt] of [['tr','abd'],['en','abd'],['tr','bist'],['tr','kripto']]){const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.addInitScript(([l,m])=>{localStorage.setItem('mkt',JSON.stringify(m));if(l==='en')localStorage.setItem('lang',JSON.stringify('en'))},[lang,mkt]);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('trade')});await p.waitForTimeout(1800);
const id=lang+'/'+mkt;const sub=await p.evaluate(()=>[...document.querySelectorAll('.subtabs [data-sub]')].map(x=>x.innerText.replace(/\s+/g,' ')).join(' | '));
const t=await p.evaluate(()=>document.body.innerText);const i=t.search(/Kısa vade|Short term|Short-term/);
console.log('U',id,await p.evaluate(()=>APPV),'SUB',sub);console.log('U',id,'BAS',JSON.stringify(t.slice(i<0?0:i,(i<0?0:i)+420)));
console.log('U',id,'hacim',(t.match(/(Hacim|Volume) [\d.,]+×/g)||[]).length,'risk',(t.match(/(Düşük|Orta|Yüksek|Çok yüksek|Low|Medium|High|Very high) risk|Risk: /g)||[]).length,'bozuk',(t.match(/undefined|NaN/g)||[]).length,'errs',JSON.stringify(errs.slice(0,4)));await c.close()}
await b.close()})();
