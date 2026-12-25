const {webkit,devices}=require('playwright');
const L=s=>console.log(' A '+String(s).replace(/\s+/g,' '));
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
for(let i=0;i<10;i++){await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);if(await p.evaluate(()=>APPV)==='265')break;await p.waitForTimeout(30000)}
L('APPV '+await p.evaluate(()=>APPV));
let i=1;for(const v of ['haftalik','aylik']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(2500);
 L(v+' gruplar: '+await p.evaluate(()=>[...document.querySelectorAll('#view .alsek')].map(e=>e.innerText).join(' | ')));
 await p.evaluate(()=>{const e=document.querySelector('#view .alsek');if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(600);
 await p.screenshot({path:`../kv/ss/0${i++}-${v}.jpg`,type:'jpeg',quality:72});}
L('JS hata '+errs.length+' '+errs.slice(0,3).join(' / '));await b.close()})().catch(e=>L('HATA '+e.message));
// r2
