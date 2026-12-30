const pw=require('playwright');const fs=require('fs');const U='https://erdeemmyy.github.io/piyasa-app/';const OUT='../kv/ss';fs.mkdirSync(OUT,{recursive:true});let KOD=0;
const CAK=()=>{const sonuc=[];document.querySelectorAll('.row[data-tr]').forEach(r=>{const el=[...r.querySelectorAll('*')].filter(e=>{const q=e.getBoundingClientRect();return q.width>1&&q.height>1&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())});let c=0;for(let i=0;i<el.length;i++)for(let j=i+1;j<el.length;j++){if(el[i].contains(el[j])||el[j].contains(el[i]))continue;const a=el[i].getBoundingClientRect(),b=el[j].getBoundingClientRect();const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(w>2&&h>2)c++}sonuc.push({tr:r.dataset.tr,c})});return sonuc};
async function tur(b,pz,ekran){const ctx=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
 await ctx.addInitScript(m=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');localStorage.setItem('ilkAcilis','false')},pz);
 const p=await ctx.newPage();const hata=[];p.on('pageerror',e=>hata.push(e.message));
 let apv='?';for(let k=0;k<10;k++){await p.goto(U+'?kt='+Date.now(),{waitUntil:'load'});await p.waitForTimeout(6000);apv=await p.evaluate(()=>APPV);if(+apv>=280)break;console.log(' A eski APPV',apv,'bekle');await p.waitForTimeout(45000)}
 await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'});console.log(' A',pz,'APPV',apv);if(+apv<280)KOD=1;
 for(const v of ekran){hata.length=0;await p.evaluate(v=>go(v),v);await p.waitForTimeout(4500);
  const r=await p.evaluate(()=>{const rows=[...document.querySelectorAll('.row[data-tr]')];const L=typeof LIVE!=='undefined'?LIVE:{};const now=Date.now();const ts=Object.values(L).map(x=>x&&x.ts).filter(Boolean);return {view,rows:rows.length,canli:rows.filter(e=>/canlı \d/.test(e.textContent)).length,live:ts.length,yas:ts.length?Math.round((now-Math.max(...ts))/60000):null,bas:(document.querySelector('#view .sec')||{}).textContent||''}});
  const c=await p.evaluate(CAK);const cak=c.filter(x=>x.c>0);
  console.log(' A',pz,v,'görünüm',r.view,'satır',r.rows,'"canlı hh:mm" satır',r.canli,'LIVE fiyat',r.live,'en yeni fiyat yaşı dk',r.yas,'çakışan satır',cak.length,cak.slice(0,6).map(x=>x.tr+':'+x.c).join(' '),'JS hata',hata.length,hata.slice(0,2).join(' | '));
  for(const t of ['CSCO','GE','ESTC'])c.filter(x=>x.tr.split('|')[1]===t).forEach(x=>console.log(' A   ',v,x.tr,'çakışma',x.c));
  if(hata.length||r.view!==v||!r.rows||cak.length)KOD=1;if(pz==='kripto'&&!r.canli)KOD=1;
  await p.screenshot({path:`${OUT}/${pz}_${v}.jpg`,type:'jpeg',quality:70});
  if(pz==='abd'){for(const t of ['CSCO','GE','ESTC']){const el=await p.$(`.row[data-tr*="|${t}|"]`);if(el){await el.scrollIntoViewIfNeeded();await p.waitForTimeout(300);await el.screenshot({path:`${OUT}/${pz}_${v}_${t}.jpg`,type:'jpeg',quality:80})}}}}
 await ctx.close()}
(async()=>{const b=await pw.webkit.launch();try{await tur(b,'kripto',['haftalik','aylik','risk']);await tur(b,'abd',['haftalik','aylik','risk'])}catch(e){console.log(' A HATA',e.message);KOD=1}await b.close()})().finally(()=>{console.log(' A KOD',KOD);process.exit(KOD)});
