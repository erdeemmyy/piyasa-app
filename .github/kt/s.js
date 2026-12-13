const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'||/Security Policy/i.test(m.text()))errs.push(m.text().slice(0,160))});
await p.goto('http://localhost:8765/',{waitUntil:'networkidle'});await p.waitForTimeout(2500);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
const tabs=await p.$$('#tabs button');for(const t of tabs){await t.click().catch(()=>{});await p.waitForTimeout(500)}
for(const v of ['opsiyon','settings','news','home']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(900);console.log('V',v,(await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,160).replace(/\n/g,' | '))}
await p.evaluate(()=>go('settings'));await p.waitForTimeout(600);console.log('UYE',(await p.evaluate(()=>document.querySelector('#view').innerText.match(/Davet[^\n]*/g)||[])).slice(0,5));
console.log('ERRS',JSON.stringify(errs.slice(0,12)));await b.close()})();
