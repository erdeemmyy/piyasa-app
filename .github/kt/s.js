const {webkit,devices}=require('playwright');
const L=s=>console.log(' A '+String(s).replace(/\s+/g,' '));
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
for(let i=0;i<20;i++){await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);if(await p.evaluate(()=>APPV)==='272')break;await p.waitForTimeout(30000)}
L('APPV '+await p.evaluate(()=>APPV));
L('dip/tepe notu: '+await p.evaluate(async()=>{const t=await (await fetch('app.js?'+Date.now())).text();return t.includes('%38’i doğru')?'yeni metin var':'YOK'}));
// ayni hisse: once 2 hafta sonra 2 ay hizla
const both=await p.evaluate(()=>{const h=(S.trades.haftalik&&Object.values(S.trades.haftalik).flat())||[],a=(S.trades.aylik&&Object.values(S.trades.aylik).flat())||[];const x=h.find(s=>a.some(y=>y.t===s.t&&y.side===s.side));return x?x.t+'|'+x.side:null});
if(both){const [t,sd]=both.split('|');await p.evaluate(([t,sd])=>{const s1=Object.values(S.trades.haftalik).flat().find(x=>x.t===t&&x.side===sd),s2=Object.values(S.trades.aylik).flat().find(x=>x.t===t&&x.side===sd);openTrade('haftalik',s1);setTimeout(()=>openTrade('aylik',s2),30)},[t,sd]);await p.waitForTimeout(5000);
 L('ayni hisse '+t+': acik sayfa '+await p.evaluate(()=>detail&&detail.w)+' grafik '+await p.evaluate(()=>!!(curD&&curD.bars&&curD.bars.length)));
 await p.screenshot({path:`../kv/ss/01-ayni-${t}.jpg`,type:'jpeg',quality:72})} else L('iki listede ortak hisse yok');
let tot=0,ok=0;for(const v of ['haftalik','aylik']){await p.evaluate(v=>{detail=null;go(v)},v);await p.waitForTimeout(2500);
 const keys=await p.evaluate(()=>[...document.querySelectorAll('#view [data-tr]')].map(e=>e.dataset.tr));
 for(const k of keys){tot++;const e0=errs.length;await p.evaluate(k=>{const e=[...document.querySelectorAll('#view [data-tr]')].find(x=>x.dataset.tr===k);if(e)e.click()},k);await p.waitForTimeout(2000);
  if(await p.evaluate(()=>!!(detail&&detail.kind==='trade'&&curD&&curD.bars&&curD.bars.length))&&errs.length===e0)ok++;
  await p.evaluate(v=>{detail=null;go(v)},v);await p.waitForTimeout(1000)}}
L(`satirlar ${ok}/${tot} acildi`);
L('JS hata '+errs.length+' '+errs.slice(0,3).join(' / '));await b.close()})().catch(e=>L('HATA '+e.message)).finally(()=>process.exit(0));
