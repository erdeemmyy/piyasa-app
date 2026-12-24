const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
const one=s=>String(s).replace(/\s+/g,' ');
console.log(' A '+one(await p.evaluate(()=>'APPV '+APPV+' kkDur='+kkDur()+' | kkMetin: '+kkMetin()+' | motor satiri: '+JSON.stringify((S.swing&&(S.swing.kurallar||S.swing.rules||S.swing.liste))||Object.keys(S.swing||{})).slice(0,400))));
console.log(' A ozet piyasa: '+one(await p.evaluate(()=>{const t=document.querySelector('#view').innerText;const i=t.indexOf('Piyasa:');return t.slice(i,i+300)})));
for(const g of ['haftalik','aylik']){await p.evaluate(g=>go(g),g);await p.waitForTimeout(2500);await p.evaluate(()=>{const d=document.querySelector('#view details.pnot');if(d){d.open=true;d.scrollIntoView({block:'start'})}});await p.waitForTimeout(800);
console.log(' A '+g+': '+one(await p.evaluate(()=>{const e=[...document.querySelectorAll('#view .note')].find(x=>x.innerText.includes('AL kuralı'));return e?e.innerText:'YOK'})));
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view .note')].find(x=>x.innerText.includes('AL kuralı'));if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(500);await p.screenshot({path:'../kv/ss/255-'+g+'-not.jpg',type:'jpeg',quality:72})}
await p.evaluate(()=>openStock('LI'));await p.waitForTimeout(3000);
console.log(' A hisse sayfasi rejim: '+one(await p.evaluate(()=>{const t=document.body.innerText;const i=t.indexOf('Piyasa rejimi');return i<0?'YOK':t.slice(i,i+220)})));
await b.close()})().catch(e=>console.log(' A HATA '+e.message));
