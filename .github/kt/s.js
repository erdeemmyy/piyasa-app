const pw=require('playwright');(async()=>{
for(const eng of ['webkit','chromium']){const b=await pw[eng].launch();
for(const [kim,mkt] of [['mevcut','abd'],['yeni','abd'],['mevcut','bist']]){const c=await b.newContext({...pw.devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/404|analist|portfoy_araci/.test(m.text()))errs.push('CE '+m.text().slice(0,120))});
await p.addInitScript(([k,m])=>{if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('mkt',JSON.stringify(m));if(k==='mevcut')localStorage.setItem('view2',JSON.stringify('home'))}},[kim,mkt]);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;render()});await p.waitForTimeout(1000);
const id=eng+'/'+kim+'/'+mkt;const nav=await p.evaluate(()=>[...document.querySelectorAll('[data-v]')].filter(x=>x.offsetParent&&x.closest('nav,.nav,#nav,.tabbar,footer')).map(x=>x.innerText.replace(/\s+/g,' ')));
console.log('U',id,await p.evaluate(()=>APPV),'nav',JSON.stringify(nav));
for(const lab of ['Araç','Daha fazla']){const el=p.locator(`[data-v]:visible`,{hasText:lab}).first();if(await el.count()){await el.click();await p.waitForTimeout(1500);console.log('U',id,lab,JSON.stringify((await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,350)))}else console.log('U',id,lab,'YOK')}
console.log('U',id,'errs',JSON.stringify(errs.slice(0,5)));await c.close()}
await b.close()}})();
