const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();let c,p,v='';
for(let i=0;i<12;i++){c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt','abd');s('lang','tr');s('mod','uzman');['agpf','agaz_tema','agaz_ag'].forEach(k=>s('k_'+k,true));setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
p=await c.newPage();p._e=[];p.on('pageerror',e=>p._e.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
v=await p.evaluate(()=>APPV);if(v==='253')break;await c.close();await new Promise(r=>setTimeout(r,30000))}
console.log(' A APPV '+v);
await p.evaluate(()=>go('cpf'));await p.waitForTimeout(3000);
const r=await p.evaluate(()=>{const o=[];document.querySelectorAll('#view .card').forEach(k=>{const t=k.innerText.replace(/\s+/g,' ');if(t.startsWith('En az gereken para'))o.push(t.slice(0,60))});
const T=document.querySelector('#view').innerText;return{enaz:o,veriyok:(T.match(/VERİ YOK/g)||[]).length,yarin:T.includes('Yarının işleri'),et:(T.match(/Bugünkü etiketler[^\n]*\n?[^\n]*/)||[''])[0]}});
console.log(' A '+JSON.stringify(r).replace(/\n/g,' '));
const yer=async(sel,n)=>{await p.evaluate(s=>{const e=[...document.querySelectorAll('#view summary,#view b,#view span')].find(x=>x.innerText.trim().startsWith(s));if(e)e.scrollIntoView({block:'start'})},sel);await p.waitForTimeout(600);await p.screenshot({path:'../kv/ss/253-'+n+'.jpg',type:'jpeg',quality:72})};
await yer('Agresif portföy','1-agresif');await yer('Bugünkü etiketler','2-etiket');
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view small')].find(x=>x.innerText.includes('VERİ YOK'));if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(500);await p.screenshot({path:'../kv/ss/253-3-veriyok.jpg',type:'jpeg',quality:72});
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view .card')].filter(k=>k.innerText.startsWith('En az gereken para'));const x=e[e.length-1];if(x)x.scrollIntoView({block:'start'})});await p.waitForTimeout(500);await p.screenshot({path:'../kv/ss/253-4-tema-enaz.jpg',type:'jpeg',quality:72});
console.log(' A hata='+p._e.length+' '+p._e.slice(0,2).join('|'));await b.close()})().catch(e=>console.log(' A HATA '+e.message));
