const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
async function ac(m,ek){let c,p,v;for(let i=0;i<12;i++){c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(([m,ek])=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt',m);s('lang','tr');s('mod','uzman');for(const k in ek)s(k,ek[k]);setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},[m,ek||{}]);
p=await c.newPage();p._e=[];p.on('pageerror',e=>p._e.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
v=await p.evaluate(()=>APPV);if(v==='264')break;await c.close();await new Promise(r=>setTimeout(r,30000))}return [c,p,v]}
const one=s=>String(s).replace(/\s+/g,' ');let n=0;
const ss=async(p,ad)=>{await p.waitForTimeout(700);await p.screenshot({path:'../kv/ss/'+(++n<10?'0'+n:n)+'-'+ad+'.jpg',type:'jpeg',quality:72})};
const T=p=>p.evaluate(()=>document.querySelector('#view').innerText);
const git=(p,s)=>p.evaluate(s=>{const e=[...document.querySelectorAll('#view *')].find(x=>x.children.length<4&&(x.innerText||'').includes(s));if(e)e.scrollIntoView({block:'center'});return !!e},s);
let [c,p,v]=await ac('abd',{pkB:0});
let t=await T(p);console.log(' A APPV '+v+' rozet='+await p.evaluate(()=>(document.querySelector('#livebadge')||{}).textContent)+' | EnIyi='+t.includes('En iyi kurulumlar')+' YuksekRisk='+t.includes('Yüksek risk / yüksek getiri')+' | sira: Piyasa:'+t.indexOf('Piyasa:')+' Makro:'+t.indexOf('Makro')+' nabiz:'+t.indexOf('Piyasa nabzı')+' Haber:'+t.indexOf('Haber'));
await git(p,'Makro');await ss(p,'ozet-makro');
await p.evaluate(()=>{const e=document.querySelector('.pk');if(e)e.scrollIntoView({block:'start'})});await p.tap('[data-pkb="2"]');await p.waitForTimeout(2500);
console.log(' A iliski: '+one(await p.evaluate(()=>{const s=[...document.querySelectorAll('#pkkay section')].at(-1);return 'dugum '+s.querySelectorAll('.n').length+' kenar '+s.querySelectorAll('.e').length+' | '+s.innerText.slice(0,200)})));await ss(p,'iliski');
const nd=await p.$('#pkkay section:last-child .n');if(nd){await nd.tap().catch(async()=>{await nd.click({force:true})});await p.waitForTimeout(1200);console.log(' A iliski dokun: '+one(await p.evaluate(()=>{const s=[...document.querySelectorAll('#pkkay section')].at(-1);return s.innerText.slice(-300)})));await ss(p,'iliski-dokun')}
for(const g of ['haftalik','aylik','risk']){await p.evaluate(g=>go(g),g);await p.waitForTimeout(2500);t=await T(p);
console.log(' A '+g+': AL='+(t.match(/\bAL\b/g)||[]).length+' BEKLE='+(t.match(/BEKLE/g)||[]).length+' SAT='+(t.match(/\bSAT\b/g)||[]).length+' IZLEME='+(t.match(/İZLEME/g)||[]).length+' TUT='+(t.match(/\bTUT\b/g)||[]).length+' | Diger: '+one((t.match(/Diğer \d+ AL[^\n]*/)||['yok'])[0])+' | RiskliKatli='+t.includes('Kurulumu olmayan riskli')+' | sektorler: '+one(await p.evaluate(()=>[...document.querySelectorAll('#view .sec,#view h3,#view .sk,#view [class*=sektor]')].map(x=>x.innerText.trim()).filter(Boolean).slice(0,12).join(' / '))));
await p.evaluate(()=>document.querySelector('#view').scrollTop=0);await ss(p,g)}
await p.evaluate(()=>go('cpf'));await p.waitForTimeout(2500);t=await T(p);console.log(' A portfoy benzer: '+one((t.match(/Tema ve Agresif birlikte[^\n]*/)||['YOK'])[0]));await git(p,'birlikte inip');await ss(p,'portfoy-benzer');
await p.evaluate(()=>go('agresif'));await p.waitForTimeout(2500);console.log(' A SNDA: '+one(await p.evaluate(()=>{const e=document.querySelector('[data-ag="SNDA"]');if(e)e.scrollIntoView({block:'center'});return e?e.innerText.slice(0,100):'YOK'})));await ss(p,'snda');
for(const s of ['EOSE','USAR']){await p.evaluate(s=>openStock(s),s);await p.waitForTimeout(3500);const a=await p.evaluate(()=>{const e=document.getElementById('aciga');if(e)e.scrollIntoView({block:'center'});return e?e.innerText:'YOK'});console.log(' A aciga '+s+': '+one(a).slice(0,220));if(a!=='YOK'){await ss(p,'aciga-'+s);break}}
await p.evaluate(()=>go('opsiyon'));await p.waitForTimeout(3000);t=await T(p);console.log(' A opsiyon: destek='+t.includes('3 aylık destek')+' cikis='+t.includes('çıkış planı')+' | '+one((t.match(/3 aylık destek[^\n]*/)||[''])[0]).slice(0,160));await git(p,'3 aylık destek');await ss(p,'opsiyon');
console.log(' A abd hata='+p._e.length+' '+p._e.slice(0,3).join('|'));await c.close();
[c,p,v]=await ac('bist');t=await T(p);console.log(' A bist uyari: '+one((t.match(/2012'den beri[^\n]*/)||['YOK'])[0]).slice(0,260)+' | hata='+p._e.length);await git(p,"2012'den beri");await ss(p,'bist-uyari');await c.close();
await b.close()})().catch(e=>console.log(' A HATA '+e.message));
