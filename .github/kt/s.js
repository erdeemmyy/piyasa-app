const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt','bist');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
console.log(' A bmom.dt='+await p.evaluate(()=>!!(S.bmom&&S.bmom.dt)));
await p.evaluate(()=>document.querySelectorAll('#view details').forEach(d=>d.open=true));await p.waitForTimeout(800);
const r=await p.evaluate(()=>{const t=document.querySelector('#view').innerText;const i=t.indexOf('2012’den beri');return i<0?'YOK':t.slice(i-120,i+330)});console.log(' A '+r.replace(/\s+/g,' '));
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view *')].find(x=>x.children.length<3&&(x.innerText||'').includes('2012’den beri'));if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(600);
await p.screenshot({path:'../kv/ss/11-bist-uyari.jpg',type:'jpeg',quality:72});await b.close()})().catch(e=>console.log(' A HATA '+e.message));
