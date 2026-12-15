const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const mkt of ['abd','bist']){
const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[],notes=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.addInitScript(m=>{localStorage.setItem('mkt',JSON.stringify(m));window.__n=[];window.Notification=function(t,o){window.__n.push(t)};window.Notification.permission='granted';window.Notification.requestPermission=async()=>'granted'},mkt);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
console.log('U',mkt,'APPV',await p.evaluate(()=>APPV+' '+APPN));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
await p.locator('text=İşlemler').first().click().catch(e=>console.log('nav',e.message.slice(0,60)));await p.waitForTimeout(1500);
console.log('U',mkt,'SUB',await p.evaluate(()=>[...document.querySelectorAll('.subtabs [data-sub]')].map(x=>x.innerText.replace(/\s+/g,' ')).join(' | ')));
const t=await p.evaluate(()=>document.querySelector('#v,main,body').innerText);
const i=t.search(/İZLEME|İzleme/);console.log('U',mkt,'IZLEME',i<0?'YOK':JSON.stringify(t.slice(Math.max(0,i-60),i+260)));
const j=t.search(/gün içi AL/i);console.log('U',mkt,'GUNICI',j<0?'YOK':JSON.stringify(t.slice(j,j+160)));
const tk=await p.$('[data-sub="takip"]');if(tk){await tk.click();await p.waitForTimeout(1500);const x=await p.evaluate(()=>document.body.innerText);const r=(x.match(/\b(BEKLE|AL|TUT|KAPANDI)\b/g)||[]);console.log('U',mkt,'TAKIP rozet',JSON.stringify(Object.fromEntries([...new Set(r)].map(k=>[k,r.filter(y=>y===k).length]))))}
console.log('U',mkt,'bildirim',JSON.stringify(await p.evaluate(()=>window.__n)),'errs',JSON.stringify(errs.slice(0,5)));await c.close()}
await b.close()})();
