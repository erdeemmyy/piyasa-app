const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(7000);
console.log(' A APPV',await p.evaluate(()=>APPV),'built',await p.evaluate(()=>S.built));
const gor=async()=>{await p.evaluate(()=>{const c=document.getElementById('chart'),v=document.getElementById('view');const r=c.getBoundingClientRect(),vr=v.getBoundingClientRect();v.scrollTop+=r.top-vr.top-90});await p.waitForTimeout(900)};
const sh=async n=>{await p.screenshot({path:`../kv/ss/${n}.jpg`,type:'jpeg',quality:70})};
const yay=async()=>console.log(' A yay',JSON.stringify(await p.evaluate(()=>{const T=detail&&detail.ts;if(!T||!T.liste)return null;const f=T.liste.find(x=>/Fincan/.test(x.ad));if(!f)return {yok:T.liste.map(x=>x.ad)};const L=f.cizim.lines||[];const pts=L.map(l=>l.p1).concat(L.length?[L[L.length-1].p2]:[]);const m=pts.reduce((a,b)=>b[1]<a[1]?b:a,[0,1e9]);const B=(draw.last&&draw.last[0].bars)||[];const lo=B.reduce((a,b)=>b[3]<a[3]?b:a,[0,0,0,1e9]);return {ad:f.ad,yayDip:m,barDip:[lo[0],lo[3]],ilk:pts[0]}})));
await p.evaluate(()=>openStock('CCL'));await p.waitForTimeout(5000);await gor();await yay();await sh('220_1_ccl_hisse_G');
for(const tf of ['w','mo']){await p.evaluate(tf=>setTF(tf),tf);await p.waitForTimeout(3000);await gor();console.log(' A malg',tf,JSON.stringify(await p.evaluate(()=>(document.querySelector('#chart .malg')||{}).textContent)));await sh('220_2_ccl_'+tf)}
await p.evaluate(()=>{detail=null;go('haftalik')});await p.waitForTimeout(2500);
const t=await p.evaluate(()=>{const s=(S.trades.haftalik.long||[]).find(x=>x.t==='CCL')||S.trades.haftalik.long[0];openTrade('haftalik',s);return s.t});await p.waitForTimeout(5000);await gor();await yay();await sh('220_3_islem_'+t);
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
