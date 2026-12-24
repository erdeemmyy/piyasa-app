const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
for(const m of ['abd','bist','kripto']){let c,p,v;for(let i=0;i<12;i++){c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(m=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt',m);s('lang','tr');s('mod','uzman');s('pkB',0);setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},m);
p=await c.newPage();p._e=[];p.on('pageerror',e=>p._e.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
v=await p.evaluate(()=>APPV);if(v==='257')break;await c.close();await new Promise(r=>setTimeout(r,30000))}
console.log(' A '+m+' APPV '+v+': '+(await p.evaluate(()=>{const t=document.querySelector('#view').innerText;const i=t.indexOf('Piyasa:'),j=t.indexOf('Piyasa nabzı');return 'ust['+t.slice(i,i+22)+'] nabiz['+t.slice(j,j+130)+'] Piyasa: sayisi '+(t.match(/Piyasa:/g)||[]).length})).replace(/\s+/g,' ')+' hata='+p._e.length);
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view .card')].find(x=>x.innerText.includes('Piyasa:'));if(e)e.scrollIntoView({block:'start'})});await p.waitForTimeout(1200);
await p.screenshot({path:'../kv/ss/257-'+m+'.jpg',type:'jpeg',quality:72});await c.close()}
await b.close()})().catch(e=>console.log(' A HATA '+e.message));
