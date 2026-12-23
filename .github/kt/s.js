const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
async function ac(mkt){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(m=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt',m);s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},mkt);
const p=await c.newPage();p._e=[];p.on('pageerror',e=>p._e.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4500);return [c,p]}
const ss=(p,n)=>p.screenshot({path:'../kv/ss/252-'+n+'.jpg',type:'jpeg',quality:72});
const tx=p=>p.evaluate(()=>document.querySelector('#view').innerText.replace(/\s+/g,' '));
let [c,p]=await ac('abd');
console.log(' A APPV '+await p.evaluate(()=>APPV+' built '+S.built+' agpf '+(S.agresif_pf?((S.agresif_pf.uye||[]).length+' uye, tema '+Object.keys(S.agresif_pf.tema||{}).length):'yok')));
console.log(' A etiketler '+await p.evaluate(()=>{const c={};(S.agresif_pf?.uye||[]).forEach(m=>{const e=(m.et||{}).e||'-';c[e]=(c[e]||0)+1});return JSON.stringify(c)}));
await p.evaluate(()=>go('cpf'));await p.waitForTimeout(3000);await ss(p,'1-portfoy-ust');
const t=await tx(p);for(const k of ['Agresif','Yarının işleri','Kâr zinciri','nakit','Hangisinden ne kadar','KADEMELİ','BEKLE']){const i=t.indexOf(k);console.log(' A ['+k+'] '+(i<0?'YOK':t.slice(i,i+140)))}
for(const [k,n] of [['Agresif','2-agresif'],['Hangisinden ne kadar','3-enaz'],['Kâr zinciri','4-zincir'],['Yarının işleri','5-yarin']]){await p.evaluate(k=>{const e=[...document.querySelectorAll('#view h2,#view h3,#view summary,#view .sec,#view b')].find(x=>x.innerText.includes(k));if(e)e.scrollIntoView({block:'start'})},k);await p.waitForTimeout(600);await ss(p,n)}
await p.evaluate(()=>go('agresif'));await p.waitForTimeout(2500);
console.log(' A HOS/AXTI '+await p.evaluate(()=>['HOS','AXTI'].map(t=>{const e=document.querySelector('[data-ag="'+t+'"]');return t+':'+(e?e.innerText.replace(/\s+/g,' ').slice(0,90):'yok')}).join(' | ')));
await p.evaluate(()=>{const e=document.querySelector('[data-ag="HOS"]');if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(500);await ss(p,'6-hos');
console.log(' A temel '+await p.evaluate(()=>['SNDK','SO','CMCSA'].map(t=>{const x=ALL[t]||{};return t+' fs2='+(x.fs2??x.fscore2??'?')+' cap='+(x.mcap??x.cap??'?')}).join(' | ')));
await p.evaluate(()=>openStock('SNDK'));await p.waitForTimeout(3000);await ss(p,'7-sndk');
console.log(' A abd hata='+p._e.length+' '+p._e.slice(0,2).join('|'));await c.close();
[c,p]=await ac('bist');console.log(' A bist nav: '+await p.evaluate(()=>[...document.querySelectorAll('#tabs button')].filter(e=>e.getBoundingClientRect().width>0).map(e=>e.innerText.trim()).join('|')));
await p.click('#menub');await p.waitForTimeout(1000);console.log(' A menu baslik: '+await p.evaluate(()=>(document.querySelector('#pnl h2,#pnl h3,#pnl b')||{}).innerText));await ss(p,'8-bist-menu');
console.log(' A bist hata='+p._e.length);await c.close();await b.close()})().catch(e=>console.log(' A HATA '+e.message));
