const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
async function ac(mkt){let c,p,v;for(let i=0;i<12;i++){c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(m=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt',m);s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},mkt);
p=await c.newPage();p._e=[];p.on('pageerror',e=>p._e.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
v=await p.evaluate(()=>APPV);if(v==='256')break;await c.close();await new Promise(r=>setTimeout(r,30000))}return [c,p,v]}
const one=s=>String(s).replace(/\s+/g,' ');
let [c,p,v]=await ac('abd');const ss=n=>p.screenshot({path:'../kv/ss/'+n+'.jpg',type:'jpeg',quality:72});
console.log(' A APPV '+v+' built '+await p.evaluate(()=>S.built));
console.log(' A ozet rejim: '+one(await p.evaluate(()=>{const t=document.querySelector('#view').innerText;const i=t.indexOf('SPY');return t.slice(Math.max(0,i-40),i+200)})));
console.log(' A pk: '+one(await p.evaluate(()=>{const e=document.querySelector('#pkn');return e?e.innerText.slice(0,200):'YOK'})));
await p.evaluate(()=>{const e=document.querySelector('.pk');if(e)e.scrollIntoView({block:'start'})});await p.waitForTimeout(1500);await ss('256-1-abd-nabiz');
await p.tap('[data-pkb="1"]');await p.waitForTimeout(1800);
console.log(' A harita: '+await p.evaluate(()=>{const D=[...document.querySelectorAll('#pkh .fk-hm>div')];return D.length+' kutu, tasan '+D.filter(d=>d.scrollWidth>d.clientWidth+1||d.scrollHeight>d.clientHeight+1).length+', gizli yazi '+D.filter(d=>d.classList.contains('k3')).length}));
await ss('256-2-abd-harita');
for(const [g,n] of [['haftalik','255-1-2hafta'],['aylik','255-2-2ay']]){await p.evaluate(g=>go(g),g);await p.waitForTimeout(2500);
console.log(' A '+g+': '+one(await p.evaluate(()=>{const e=[...document.querySelectorAll('#view p.note,#view .note')].find(x=>x.innerText.includes('SPY'));return e?e.innerText.slice(0,260):'SPY notu YOK'})));await p.evaluate(()=>document.querySelector('#view').scrollTop=0);await ss(n)}
await p.evaluate(()=>go('home'));await p.waitForTimeout(2000);
console.log(' A ozet rejim satiri: '+one(await p.evaluate(()=>{const e=[...document.querySelectorAll('#view *')].find(x=>x.children.length<3&&/Piyasa rejimi/.test(x.innerText||''));return e?e.innerText.slice(0,250):'yok'})));
await p.evaluate(()=>go('agresif'));await p.waitForTimeout(2500);
console.log(' A ANGX: '+one(await p.evaluate(()=>{const e=document.querySelector('[data-ag="ANGX"]');return e?e.innerText.slice(0,120):'YOK'})));
await p.evaluate(()=>{const e=document.querySelector('[data-ag="ANGX"]');if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(600);await ss('255-3-angx');
console.log(' A abd hata='+p._e.length+' '+p._e.slice(0,2).join('|'));await c.close();
for(const m of ['bist','kripto']){[c,p,v]=await ac(m);
console.log(' A '+m+' pk: '+one(await p.evaluate(()=>{const e=document.querySelector('#pkn');return e?e.innerText.slice(0,160)+' | svg '+!!e.querySelector('svg'):'YOK'})));
console.log(' A '+m+' harita: '+await p.evaluate(()=>{const D=[...document.querySelectorAll('#pkh .fk-hm>div')];return D.length+' kutu, tasan '+D.filter(d=>d.scrollWidth>d.clientWidth+1||d.scrollHeight>d.clientHeight+1).length}));
await p.evaluate(()=>{const e=document.querySelector('.pk');if(e)e.scrollIntoView({block:'start'})});await p.waitForTimeout(1500);await p.screenshot({path:'../kv/ss/256-3-'+m+'-nabiz.jpg',type:'jpeg',quality:72});
console.log(' A '+m+' hata='+p._e.length+' '+p._e.slice(0,2).join('|'));await c.close()}
await b.close()})().catch(e=>console.log(' A HATA '+e.message));
