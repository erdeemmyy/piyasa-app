const {webkit,devices}=require('playwright');
const L=s=>console.log(' A '+String(s).replace(/\s+/g,' '));
(async()=>{const b=await webkit.launch();
for(const lang of ['tr','en']){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(l=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang',l);s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},lang);
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
L(lang+' APPV '+await p.evaluate(()=>APPV)+' built '+await p.evaluate(()=>S.built));
for(const v of ['haftalik','aylik']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(2500);
 L(lang+' '+v+' gruplar: '+await p.evaluate(()=>[...document.querySelectorAll('#view .alsek')].map(e=>e.innerText).join(' | ')));
 L(lang+' '+v+' MIR sektor: '+await p.evaluate(()=>{const A=[...(S.trades?.haftalik||[]),...(S.trades?.aylik||[])];const m=A.find(s=>s.t==='MIR');return m?m.sector:'listede yok'}));
 if(lang==='tr'){await p.evaluate(()=>{const e=document.querySelector('#view .alsek');if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(500);await p.screenshot({path:`../kv/ss/${v}-${lang}.jpg`,type:'jpeg',quality:72});}}
if(lang==='en'){await p.evaluate(()=>go('haftalik'));await p.waitForTimeout(2000);const e=await p.$('#view .alsek');if(e){await e.scrollIntoViewIfNeeded();await p.screenshot({path:'../kv/ss/haftalik-en.jpg',type:'jpeg',quality:72})}}
if(lang==='tr'){await p.evaluate(()=>{detail=null;go('home')});await p.waitForTimeout(800);await p.evaluate(()=>openStock('AXTI'));await p.waitForTimeout(5000);
 const lv=await p.evaluate(()=>JSON.stringify((curD.spec?.levels||[]).map(l=>l.title))+' markers '+JSON.stringify((curD.spec?.markers||[]).map(m=>m.text)));L('AXTI spec: '+lv);
 await p.evaluate(()=>{const e=[...document.querySelectorAll('button')].find(x=>x.innerText.includes('Detaylı'));if(e)e.click()});await p.waitForTimeout(2500);
 await p.evaluate(()=>{const e=document.querySelector('canvas');if(e)e.scrollIntoView({block:'start'});const v=document.querySelector('#view');if(v)v.scrollTop=Math.max(0,v.scrollTop-60)});await p.waitForTimeout(800);
 await p.screenshot({path:'../kv/ss/axti-detayli.jpg',type:'jpeg',quality:72});}
L(lang+' JS hata '+errs.length+' '+errs.slice(0,2).join(' / '));await c.close()}
await b.close()})().catch(e=>L('HATA '+e.message));
