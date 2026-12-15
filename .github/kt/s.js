const pw=require('playwright');(async()=>{
for(const eng of ['webkit','chromium']){const b=await pw[eng].launch();
for(const kim of ['yeni','mevcut']){const c=await b.newContext({...pw.devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/404|analist/.test(m.text()))errs.push('CE '+m.text().slice(0,120))});
await p.addInitScript(k=>{if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('mkt',JSON.stringify('abd'));if(k==='mevcut')localStorage.setItem('view2',JSON.stringify('home'))}},kim);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;render()});await p.waitForTimeout(1200);
const id=eng+'/'+kim;console.log('U',id,await p.evaluate(()=>APPV),'mod',await p.evaluate(()=>store.get('mod')),'nav',JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('[data-v]')].filter(x=>x.offsetParent).map(x=>x.innerText.replace(/\s+/g,' ')).slice(0,8))));
console.log('U',id,'ana',JSON.stringify((await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,300)));
if(kim==='mevcut'){await p.evaluate(()=>go('draw'));await p.waitForTimeout(1500);
 const inp=await p.$('#view input[type=search], #view input:not([type=checkbox]):not([type=range])');
 if(!inp){console.log('U',id,'arama kutusu yok')}else{await inp.click();await inp.fill('MSFT');await p.waitForTimeout(1200);
  const pk=await p.$('[data-pk]');console.log('U',id,'sonuc',pk?await pk.getAttribute('data-pk'):'yok');
  if(pk){await pk.click();await p.waitForTimeout(1500);console.log('U',id,'secim sonrasi',JSON.stringify(await p.evaluate(()=>({liste:!!document.querySelector('[data-pk]')&&document.querySelector('[data-pk]').offsetParent!==null,odak:document.activeElement&&document.activeElement.tagName,bas:document.querySelector('#view').innerText.slice(0,120)}))))}}}
console.log('U',id,'errs',JSON.stringify(errs.slice(0,5)));await c.close()}
await b.close()}})();
