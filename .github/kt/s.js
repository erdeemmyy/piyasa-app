const {webkit,devices}=require('playwright');
const U='https://erdeemmyy.github.io/piyasa-app/';
async function ac(b,mkt,o={}){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
 await c.addInitScript(([m,mod,th])=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt',m);s('lang','tr');s('mod',mod);s('theme',th);s('k_uvkur',true);setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},[mkt,o.mod||'uzman',o.th||'dark']);
 const p=await c.newPage();p._err=[];p.on('pageerror',e=>p._err.push(e.message));
 let v='';for(let k=0;k<12;k++){await p.goto(U+'?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);v=await p.evaluate(()=>APPV);if(v==='244')break;await p.waitForTimeout(50000)}
 p._v=v;return [c,p]}
const ss=(p,n)=>p.screenshot({path:'../kv/ss/'+n+'.jpg',type:'jpeg',quality:70});
const satir=p=>p.evaluate(()=>[...document.querySelectorAll('#uvk .lv')].map(e=>e.innerText.replace(/\s+/g,' ')).join(' | '));
async function hesap(p,t){await p.fill('#uvk_t',t);await p.click('#uvk_h');await p.waitForTimeout(800)}
(async()=>{const b=await webkit.launch();
 let [c,p]=await ac(b,'abd');console.log(' A APPV '+p._v);await ss(p,'1-ozet-uzman');
 await p.evaluate(()=>go('haftalik'));await p.waitForTimeout(2000);await ss(p,'3-islemler');
 await p.evaluate(()=>openStock('NVDA'));await p.waitForTimeout(3000);await ss(p,'4-hisse');
 await p.evaluate(()=>{detail=null;go('port')});await p.waitForTimeout(2000);await ss(p,'5-portfoy');
 await p.evaluate(()=>go('uzun'));await p.waitForTimeout(2500);await ss(p,'6-uzun');
 await p.evaluate(()=>document.querySelector('[data-katla="uvkur"]').scrollIntoView({block:'start'}));
 await hesap(p,'5000');console.log(' A 5000$ tam: '+await satir(p));await p.evaluate(()=>document.querySelector('[data-katla="uvkur"]').scrollIntoView({block:'start'}));await ss(p,'7-kur-5000');
 await p.click('[data-uvkes="1"]');await p.waitForTimeout(800);console.log(' A 5000$ kesirli: '+await satir(p));
 await p.click('[data-uvkes="0"]');await p.click('[data-uvpb="TL"]');await p.waitForTimeout(500);await hesap(p,'200000');console.log(' A 200000TL: '+await satir(p));
 await p.evaluate(()=>document.querySelector('[data-katla="uvkur"]').scrollIntoView({block:'start'}));await ss(p,'8-kur-200000tl');
 console.log(' A abd hata='+p._err.length+' '+p._err.slice(0,2).join('|'));await c.close();
 [c,p]=await ac(b,'abd',{mod:'basit'});await ss(p,'2-ozet-basit');console.log(' A basit hata='+p._err.length);await c.close();
 [c,p]=await ac(b,'abd',{th:'light'});await ss(p,'9-ozet-acik');console.log(' A acik hata='+p._err.length);await c.close();
 [c,p]=await ac(b,'bist');await p.evaluate(()=>go('uzun'));await p.waitForTimeout(2500);await p.evaluate(()=>document.querySelector('[data-katla="uvkur"]').scrollIntoView({block:'start'}));
 await hesap(p,'10000');console.log(' A BIST 10000: '+await satir(p));await ss(p,'10-bist-kur');console.log(' A bist hata='+p._err.length+' '+p._err.slice(0,2).join('|'));await c.close();
 await b.close()})().catch(e=>{console.log(' A HATA '+e.message);process.exit(0)});
