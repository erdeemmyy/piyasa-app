const {webkit,devices}=require('playwright');
const L=s=>console.log(' A '+String(s).replace(/\s+/g,' '));let KOD=0;const BAS=m=>{KOD=1;L('BASARISIZ '+m)};
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
const ap=await p.evaluate(()=>APPV);L('APPV '+ap+' built '+await p.evaluate(()=>S.built));if(ap!=='275')BAS('APPV '+ap);
const U=await p.evaluate(()=>{const g=S.agresif_pf;if(!g||!Array.isArray(g.uye))return null;return g.uye.map(x=>typeof x==='string'?x:(x.t||x.sembol))});
if(!U){BAS('agresif_pf.uye yok: anahtarlar '+await p.evaluate(()=>Object.keys(S.agresif_pf||{}).join(',')));}
else{L('agresif_pf.uye '+U.length+' hisse');if(U.length!==54)BAS('uye sayisi '+U.length);
 await p.evaluate(()=>go('cpf'));await p.waitForTimeout(2000);await p.evaluate(()=>pfTabSec('ag'));await p.waitForTimeout(2500);
 const tab=await p.evaluate(()=>(document.querySelector('[data-pftab="ag"]')||{}).innerText||'');L('sekme: '+tab);
 const t=await p.evaluate(()=>document.querySelector('#view').innerText);
 const eksik=U.filter(x=>!new RegExp('(^|[^A-Z])'+x.replace(/[.^$]/g,'\\$&')+'([^A-Z]|$)').test(t));
 L('ekranda gorunen '+(U.length-eksik.length)+'/'+U.length+(eksik.length?' eksik: '+eksik.join(','):''));if(eksik.length)BAS('ekranda olmayan: '+eksik.join(','));
 const YENI=['GH','GMAB','PLTR','SNOW','SHOP','DASH','TWST','BLLN','HNGE','HTFL','CBLL','ALMR','LIFE','PTRN'];
 const yu=YENI.filter(x=>!U.includes(x)),ye=YENI.filter(x=>eksik.includes(x));L('yeni 14: uye listesinde '+(14-yu.length)+'/14, ekranda '+(14-yu.length-ye.length)+'/14'+(yu.length?' uyede yok: '+yu.join(','):''));if(yu.length)BAS('yeni hisse uyede yok '+yu.join(','));
 // bolumleri tek tek ac, her hissenin satiri
 const n=await p.evaluate(()=>document.querySelectorAll('#view [data-agsek],#view .agsek').length);L('bolum karti '+n);
}
L('JS hata '+errs.length+' '+errs.slice(0,3).join(' / '));if(errs.length)BAS('JS hata');
await b.close()})().catch(e=>{BAS('HATA '+e.message)}).finally(()=>{L('CIKIS KODU '+KOD);process.exit(KOD)});
