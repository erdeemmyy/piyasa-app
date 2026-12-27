const {webkit,devices}=require('playwright');
const L=s=>console.log(' A '+String(s).replace(/\s+/g,' '));let KOD=0;const BAS=m=>{KOD=1;L('BASARISIZ '+m)};
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
const ap=await p.evaluate(()=>APPV);L('APPV '+ap+' built '+await p.evaluate(()=>S.built));if(ap!=='275')BAS('APPV '+ap);
const U=await p.evaluate(()=>{const g=S.agresif_pf;return g&&Array.isArray(g.uye)?g.uye.map(x=>typeof x==='string'?x:x.t):null});
if(!U)BAS('agresif_pf.uye yok');else{
 const us=new Set(U),udup=U.filter((x,i)=>U.indexOf(x)!==i);L(`uye kayit ${U.length}, farkli ${us.size}`+(udup.length?' tekrar: '+udup.join(','):''));if(U.length!==54||us.size!==54)BAS('uye 54 farkli degil');
 await p.evaluate(()=>go('cpf'));await p.waitForTimeout(2000);await p.evaluate(()=>pfTabSec('ag'));await p.waitForTimeout(2500);
 await p.evaluate(()=>document.querySelectorAll('#view details.katla').forEach(d=>d.open=true));await p.waitForTimeout(1000);
 const R=await p.evaluate(()=>[...document.querySelectorAll('#view .row.cpf[data-t]')].map(e=>{const r=e.getBoundingClientRect();return [e.dataset.t,r.width>0&&r.height>0]}));
 const vis=R.filter(x=>x[1]).map(x=>x[0]),vs=new Set(vis),rdup=vis.filter((x,i)=>vis.indexOf(x)!==i);
 L(`ekrandaki .row.cpf satiri ${R.length}, gorunur ${vis.length}, farkli ${vs.size}`+(rdup.length?' tekrar: '+rdup.join(','):''));
 const eks=[...us].filter(x=>!vs.has(x)),faz=[...vs].filter(x=>!us.has(x));
 L('uyede olup satiri olmayan: '+(eks.join(',')||'0')+' | satiri olup uyede olmayan: '+(faz.join(',')||'0'));
 if(vis.length!==54||vs.size!==54||eks.length||faz.length||rdup.length)BAS('satir/uye uyusmazligi');
 const YENI=['GH','GMAB','PLTR','SNOW','SHOP','DASH','TWST','BLLN','HNGE','HTFL','CBLL','ALMR','LIFE','PTRN'];const ye=YENI.filter(x=>!vs.has(x)||!us.has(x));L('yeni 14: satir+uye '+(14-ye.length)+'/14'+(ye.length?' eksik '+ye.join(','):''));if(ye.length)BAS('yeni eksik');
 await p.evaluate(()=>{const e=document.querySelector('#view .row.cpf[data-t="PLTR"]');if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(600);await p.screenshot({path:'../kv/ss/pltr-satir.jpg',type:'jpeg',quality:72});
}
L('JS hata '+errs.length+' '+errs.slice(0,3).join(' / '));if(errs.length)BAS('JS hata');
await b.close()})().catch(e=>{BAS('HATA '+e.message)}).finally(()=>{L('CIKIS KODU '+KOD);process.exit(KOD)});
