const {webkit,devices}=require('playwright');
const L=s=>console.log(' A '+String(s).replace(/\s+/g,' '));
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
for(let i=0;i<20;i++){await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);if(await p.evaluate(()=>APPV)==='270')break;await p.waitForTimeout(30000)}
L('APPV '+await p.evaluate(()=>APPV));await p.evaluate(()=>{detail=null;go('haftalik')});await p.waitForTimeout(2500);
const k=await p.evaluate(()=>{const e=[...document.querySelectorAll('#view [data-tr]')].find(x=>x.dataset.tr.split('|')[1]==='IRDM');if(e){e.click();return e.dataset.tr}return 'yok'});await p.waitForTimeout(4000);
L('IRDM '+k+' '+await p.evaluate(()=>JSON.stringify({kind:detail&&detail.kind,curD:!!curD,bars:curD&&curD.bars&&curD.bars.length,body:(document.querySelector('#dbody')||{}).textContent?.slice(0,200)})));
for(const u of ['tf/haftalik_IRDM.json','t/IRDM.json','mtf/IRDM.json'])L(u+' '+await p.evaluate(async u=>{try{const r=await fetch(DB+u+'?'+S.built);return r.status+' '+(await r.text()).slice(0,120)}catch(e){return 'err '+e.message}},u));
await p.screenshot({path:'../kv/ss/irdm.jpg',type:'jpeg',quality:72});
L('JS hata '+errs.length+' '+errs.slice(0,3).join(' / '));await b.close()})().catch(e=>L('HATA '+e.message)).finally(()=>process.exit(0));
