const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
for(const mkt of ['bist','abd']){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(m=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt',m);s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},mkt);
const p=await c.newPage();await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4500);
const r=await p.evaluate(()=>APPV+' '+[...document.querySelectorAll('#tabs button')].filter(b=>b.offsetWidth>0).map(b=>b.textContent.replace(/\s+/g,' ').trim()).join(' | '));
console.log(' A '+mkt+' nav: '+r.replace(/\n/g,' '));
if(mkt==='bist')await p.screenshot({path:'../kv/ss/252-9-bist-altmenu.jpg',type:'jpeg',quality:72});await c.close()}
await b.close()})().catch(e=>console.log(' A HATA '+e.message));
