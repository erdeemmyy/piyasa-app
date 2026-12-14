const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
const U='https://erdeemmyy.github.io/piyasa-app/';
async function bak(ad,dev,q){const c=await b.newContext(dev);const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.goto(U+q,{waitUntil:'networkidle'});await p.waitForTimeout(3500);
 const r=await p.evaluate(()=>{const g=document.querySelector('#gate');return {appv:window.APPV,gorunur:g&&!g.hidden,metin:g?g.innerText.replace(/\s+/g,' ').slice(0,420):'',inputs:g?[...g.querySelectorAll('input')].map(i=>i.id+':'+i.type):[]}});
 console.log('G',ad,JSON.stringify(r),'errs',JSON.stringify(errs.slice(0,4)));
 if(ad==='ios-davet'){const x=await p.$('#g_burada');if(x){await x.click();await p.waitForTimeout(800);console.log('G ios-safari-devam',JSON.stringify(await p.evaluate(()=>{const g=document.querySelector('#gate');return {metin:g.innerText.replace(/\s+/g,' ').slice(0,300),inputs:[...g.querySelectorAll('input')].map(i=>i.id+':'+i.type)}})))}}
 if(ad==='android-davet'){await p.fill('#g_n','Ab');await p.click('#g_go');await p.waitForTimeout(500);console.log('G kisa-ad',await p.evaluate(()=>document.querySelector('#g_err').innerText));
  await p.fill('#g_n','Deneme Kisi');await p.click('#g_go');await p.waitForTimeout(2500);console.log('G sahte-kod',await p.evaluate(()=>document.querySelector('#g_err').innerText))}
 await c.close()}
await bak('normal',{...devices['Pixel 7']},'?x='+Date.now());
await bak('android-davet',{...devices['Pixel 7']},'?davet=ABCDEFGHJKLMNPQR&x='+Date.now());
await bak('ios-davet',{...devices['iPhone 13']},'?davet=ABCDEFGHJKLMNPQR&x='+Date.now());
await b.close()})();
