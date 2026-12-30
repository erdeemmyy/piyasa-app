const {webkit,devices}=require('playwright');let KOD=0;
const U='https://erdeemmyy.github.io/piyasa-app/';
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');});
const p=await c.newPage();const err=[];p.on('pageerror',e=>err.push(String(e).slice(0,150)));
await p.goto(U+'?t='+Date.now(),{waitUntil:'networkidle'});await p.addStyleTag({content:'#gate{display:none!important}'});
const v=await p.evaluate(()=>typeof APPV!=='undefined'?APPV:'?');console.log(' A APPV',v);if(v!=='277'){console.log(' A HATA eski surum');KOD=1}
for(const w of ['haftalik','aylik','risk']){await p.evaluate(w=>go(w),w);await p.waitForTimeout(2500);
 const r=await p.evaluate(w=>{const V=document.querySelector('#view');const sec=[...V.querySelectorAll('.sec')].map(e=>e.innerText.replace(/\s+/g,' ').trim());
  const gun=[...V.querySelectorAll('details.algk>summary, .algun')].map(e=>e.innerText.replace(/\s+/g,' ').trim());
  const by=[...V.querySelectorAll('.alby')].length;const rows=[...V.querySelectorAll('.alby')].slice(0,3).map(e=>e.innerText.replace(/\s+/g,' ').trim());
  const sgl=V.querySelector('.sglb');const voz=[...V.querySelectorAll('.alvoz')].map(e=>e.innerText.replace(/\s+/g,' ').slice(0,160));
  const tarihler=[...V.querySelectorAll('details.algk>summary span')].map(e=>e.innerText);
  return {sec,gun:gun.slice(0,12),by,rows,sgl:sgl?sgl.innerText.replace(/\s+/g,' '):null,voz,cikanlar:/Listeden çıkanlar/.test(V.innerText),tarihler}},w);
 console.log(' A',w,JSON.stringify(r));
 if(w!=='risk'&&!r.sec.some(s=>/Bugünün AL/.test(s))){console.log(' A HATA',w,'Bugünün AL bölümü yok');KOD=1}
 const el=await p.$('#view .sec');if(el){await el.scrollIntoViewIfNeeded()}await p.screenshot({path:'../kv/ss/'+w+'-1.jpg',type:'jpeg',quality:80});
 const iz=await p.$('#view details.algk, #view .algun');if(iz){await iz.evaluate(e=>e.scrollIntoView({block:'start'}));await p.waitForTimeout(300);await p.screenshot({path:'../kv/ss/'+w+'-2.jpg',type:'jpeg',quality:80})}
 const sg=await p.$('#view .sglb');if(sg){await sg.evaluate(e=>e.scrollIntoView({block:'start'}));await p.waitForTimeout(300);await p.screenshot({path:'../kv/ss/'+w+'-sgl.jpg',type:'jpeg',quality:80})}
}
console.log(' A JS hata',err.length,err.slice(0,3).join(' | '));if(err.length)KOD=1;
await b.close()})().catch(e=>{console.log(' A HATA',String(e).slice(0,200));KOD=1}).finally(()=>process.exit(KOD));
