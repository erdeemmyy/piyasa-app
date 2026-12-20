const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const top=p=>p.evaluate(()=>{const c=document.getElementById('chart'),v=document.getElementById('view');if(!c)return;const r=c.getBoundingClientRect(),vr=v.getBoundingClientRect();v.scrollTop+=r.top-vr.top-90});
async function ctx(b,lang){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(l=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)},lang);
await c.addInitScript(fs.readFileSync('hook.js','utf8'));return c}
(async()=>{const b=await pw.webkit.launch();const errs=[];
let c=await ctx(b,'tr');let p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(8000);
console.log(' A APPV',await p.evaluate(()=>APPV),'built',await p.evaluate(()=>S.built),'bayat',await p.evaluate(()=>!!document.querySelector('.bayat')),await p.evaluate(()=>typeof veriBayat==='function'?JSON.stringify(veriBayat()):'yok'));
await p.screenshot({path:'../kv/ss/228_ozet_ust.jpg',type:'jpeg',quality:72});
const F=await p.evaluate(async()=>{const o=[];for(const t of Object.keys(ALL)){try{const r=await fetch(`${DBT(t)}t/${encodeURIComponent(t)}.json?`+S.built);if(!r.ok)continue;const D=await r.json();const L=(D.ts&&(D.ts.liste||D.ts))||[];const i=L.findIndex(x=>x.tur==='fincan');if(i>=0)o.push([t,i,L[i].ad,L[i].durum])}catch(e){}}return o});
console.log(' A fincan',F.length,JSON.stringify(F.slice(0,40)));
for(const t of F.sort((a,b)=>a[1]-b[1]).slice(0,3).map(x=>x[0])){await p.evaluate(t=>openStock(t),t);await p.waitForTimeout(6000);
 await p.evaluate(()=>{const L=(detail.ts&&(detail.ts.liste||detail.ts))||[];const i=L.findIndex(x=>x.tur==='fincan');const e=document.querySelector(`[data-tsi="${i}"]`);if(e)e.click()});await p.waitForTimeout(2500);await top(p);await p.waitForTimeout(1000);
 await p.screenshot({path:`../kv/ss/228_fincan_${t}.jpg`,type:'jpeg',quality:75})}
await p.evaluate(()=>openStock('CCL'));await p.waitForTimeout(6000);await p.evaluate(()=>setTF('w'));await p.waitForTimeout(4000);
await p.evaluate(()=>{const e=[...document.querySelectorAll('[data-tsi]')].find(x=>/Weinstein/.test(x.textContent));if(e)e.click()});await p.waitForTimeout(2500);await top(p);await p.waitForTimeout(1000);
await p.screenshot({path:'../kv/ss/228_ccl_haftalik.jpg',type:'jpeg',quality:75});
await p.evaluate(()=>{detail=null;go('paper')});await p.waitForTimeout(5000);
const pk=await p.evaluate(()=>{const v=document.getElementById('view');const e=[...v.querySelectorAll('*')].find(x=>x.children.length<3&&/ileri sınama/i.test(x.textContent));if(!e)return {var:false,txt:v.innerText.slice(0,600)};const card=e.closest('.card')||e;card.scrollIntoView();v.scrollTop-=80;const tas=[...card.querySelectorAll('*')].filter(x=>x.scrollWidth>x.clientWidth+2&&getComputedStyle(x).overflowX!=='auto').map(x=>x.tagName+':'+x.textContent.trim().slice(0,40)).slice(0,5);return {var:true,baslik:e.textContent.trim().slice(0,120),tas,kart:card.innerText.slice(0,500)}});
console.log(' A paper',JSON.stringify(pk));await p.waitForTimeout(1200);await p.screenshot({path:'../kv/ss/228_sanal_ileri.jpg',type:'jpeg',quality:75});await c.close();
c=await ctx(b,'en');p=await c.newPage();p.on('pageerror',e=>errs.push('en:'+e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(8000);
await p.evaluate(()=>go('arac'));await p.waitForTimeout(4000);
const ok=await p.$('#pa_m');if(ok){await p.fill('#pa_m','10,000');await p.dispatchEvent('#pa_m','change');await p.press('#pa_m','Tab');await p.waitForTimeout(2000);
 const r=await p.evaluate(()=>({deger:(document.getElementById('pa_m')||{}).value,oku:typeof girisAlt==='function'?girisAlt('10,000',true):'yok',metin:document.getElementById('view').innerText.match(/\$\s?[\d,.]+/g)?.slice(0,6)}));console.log(' A para_plani',JSON.stringify(r));
 await p.evaluate(()=>{const e=document.getElementById('pa_m');e.scrollIntoView();document.getElementById('view').scrollTop-=120});await p.waitForTimeout(800)}else console.log(' A para_plani pa_m yok');
await p.screenshot({path:'../kv/ss/228_para_plani_en.jpg',type:'jpeg',quality:75});
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
