const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();let c,p,v;
for(let i=0;i<12;i++){c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt','abd');s('lang','tr');s('mod','uzman');s('pkB',0);setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
p=await c.newPage();p._e=[];p.on('pageerror',e=>p._e.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(6000);
v=await p.evaluate(()=>APPV);if(v==='259')break;await c.close();await new Promise(r=>setTimeout(r,30000))}
const oku=()=>p.evaluate(()=>{const e=document.querySelector('#pkn');const px=e.querySelector('.fk-px');const lv=['SPY','QQQ','GLD','BTC-USD'].map(t=>{const L=LIVE[t]||{};return t+'='+L.p+'@'+(L.ts?new Date(L.ts).toISOString().slice(11,16):'-')+' pc'+L.pc}).join(' ');return 'QTS='+(typeof QTS!=='undefined'&&QTS?new Date(QTS*1000).toISOString().slice(11,16):'-')+' rozet='+((document.querySelector('#livebadge')||{}).textContent)+' '+lv+' faz='+mktPhase('SPY')+' anahtar='+(typeof key==='function'&&!!key())+' sinif='+e.className+' fiyatRenk='+getComputedStyle(px).color+' zemin='+getComputedStyle(e).backgroundImage.slice(0,60)+getComputedStyle(e).backgroundColor+' | '+e.innerText.replace(/\s+/g,' ').slice(0,260)});
const ss=async n=>{await p.evaluate(()=>{const e=document.querySelector('.pk');if(e)e.scrollIntoView({block:'start'})});await p.waitForTimeout(800);await p.screenshot({path:'../kv/ss/258-'+n+'.jpg',type:'jpeg',quality:72})};
console.log(' A APPV '+v+' '+(await oku()));await ss('1');
const faz=await p.evaluate(()=>mktPhase('SPY'));
if(faz==='acik'){await p.waitForTimeout(330000);console.log(' A 5,5 dk sonra '+(await oku()));await ss('2')}
else{await p.tap('[data-fkar="1y"]');await p.waitForTimeout(1200);console.log(' A 1Y '+(await oku()));await ss('2-1y')}
console.log(' A hata='+p._e.length+' '+p._e.slice(0,2).join('|'));await b.close()})().catch(e=>console.log(' A HATA '+e.message));
