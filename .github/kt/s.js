const {webkit,devices}=require('playwright');
const L=s=>console.log(' A '+String(s).replace(/\s+/g,' '));
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
for(let i=0;i<20;i++){await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);if(await p.evaluate(()=>APPV)==='270')break;await p.waitForTimeout(30000)}
L('APPV '+await p.evaluate(()=>APPV));let shot=0;
for(const v of ['haftalik','aylik','risk']){await p.evaluate(v=>{detail=null;go(v)},v);await p.waitForTimeout(2500);
 const keys=await p.evaluate(()=>[...document.querySelectorAll('#view [data-tr]')].map(e=>e.dataset.tr));let ok=0,bad=[];
 for(const k of keys){const e0=errs.length;
  await p.evaluate(k=>{const e=[...document.querySelectorAll('#view [data-tr]')].find(x=>x.dataset.tr===k);if(e)e.click()},k);await p.waitForTimeout(2200);
  const r=await p.evaluate(()=>!!(detail&&detail.kind==='trade'&&curD&&curD.bars&&curD.bars.length&&!document.body.innerText.includes('Grafik verisi yok')));
  if(r&&errs.length===e0)ok++;else bad.push(k.split('|')[1]);
  if(r&&shot<2&&k===keys[keys.length-1]){await p.screenshot({path:`../kv/ss/0${++shot}-${v}-${k.split('|')[1]}.jpg`,type:'jpeg',quality:72})}
  await p.evaluate(v=>{detail=null;go(v)},v);await p.waitForTimeout(1200)}
 L(`${v}: ${ok}/${keys.length} açıldı; açılmayan: ${bad.join(',')||'-'}`)}
L('JS hata '+errs.length+' '+errs.slice(0,3).join(' / '));await b.close()})().catch(e=>L('HATA '+e.message)).finally(()=>process.exit(0));
