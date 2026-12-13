const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(/Security Policy|Refused/i.test(m.text()))errs.push(m.text().slice(0,220))});
await p.goto('http://localhost:8765/',{waitUntil:'networkidle'});await p.waitForTimeout(2000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
for(const t of ['AAPL','BTC-USD','THYAO.IS']){
  await p.evaluate(t=>tvAc(t,'d'),t);await p.waitForTimeout(10000);
  const fs=p.frames().filter(f=>/tradingview/.test(f.url()));let txt='',cv=-1;
  for(const f of fs){try{txt=(await f.evaluate(()=>document.body.innerText)).slice(0,120).replace(/\n/g,' ');cv=await f.evaluate(()=>document.querySelectorAll('canvas').length)}catch(e){txt='ERR'}}
  const own=await p.evaluate(()=>document.getElementById('tvw').innerText.slice(0,80));
  console.log('TV',t,'frames',fs.length,'canvas',cv,'txt',txt,'own',own);
  await p.click('#tvx');await p.waitForTimeout(500);console.log('KAPANDI',await p.evaluate(()=>!document.getElementById('tvfs')));}
await p.evaluate(()=>go('trade'));await p.waitForTimeout(800);
const row=await p.$('#view [data-t]');if(row){await row.click();await p.waitForTimeout(2000);console.log('HISSE',(await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,250).replace(/\n/g,' | '),'tvgo',!!(await p.$('#tvgo')))}else console.log('satir yok');
await p.evaluate(()=>go('home'));await p.waitForTimeout(800);console.log('OZET',(await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,250).replace(/\n/g,' | '));
console.log('ERRS',JSON.stringify(errs.slice(0,12)));await b.close()})();
