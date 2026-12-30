const {webkit,devices}=require('playwright');let KOD=0;
const U='https://erdeemmyy.github.io/piyasa-app/';
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');});
const p=await c.newPage();
await p.goto(U+'?t='+Date.now(),{waitUntil:'networkidle'});await p.addStyleTag({content:'#gate{display:none!important}'});
const css=await (await c.request.get(U+'style.css?t='+Date.now())).text();
console.log(' A APPV',await p.evaluate(()=>APPV),'canli style.css data-tr kurali',css.includes('.row[data-tr]>.mid'));
const css2=await p.evaluate(()=>[...document.styleSheets].some(s=>{try{return [...s.cssRules].some(r=>r.selectorText&&r.selectorText.includes('.row[data-tr] > .mid'))}catch(e){return false}}));
console.log(' A sayfaya yuklenen style.css data-tr kurali',css2);
for(const w of ['haftalik','aylik']){await p.evaluate(w=>go(w),w);await p.waitForTimeout(2500);
 await p.evaluate(()=>document.querySelectorAll('#view details.algk').forEach(d=>d.open=true));await p.waitForTimeout(500);
 const r=await p.evaluate(()=>{const ic=(a,b)=>a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1;const W=innerWidth;let n=0,cak=0,tas=0;const ornek=[];
  document.querySelectorAll('#view .row[data-tr]').forEach(row=>{n++;const t=row.dataset.tr.split('|')[1];
   const el=[...row.querySelectorAll('.tk .side,.tk .tag,.tk [class*="rz"],.tk span,.mid *,.px,.px b')].filter(e=>e.offsetParent&&e.getBoundingClientRect().width>0);
   const bx=el.map(e=>[e,e.getBoundingClientRect()]);let bu=false,tt=false;
   for(let i=0;i<bx.length;i++){if(bx[i][1].right>W+1||bx[i][1].left<-1)tt=true;for(let j=i+1;j<bx.length;j++){const a=bx[i],b2=bx[j];if(a[0].contains(b2[0])||b2[0].contains(a[0]))continue;if(ic(a[1],b2[1]))bu=true}}
   if(bu)cak++;if(tt)tas++;if((bu||tt)&&ornek.length<8)ornek.push(t+(bu?' ust-uste':'')+(tt?' tasma':''))});
  return {n,cak,tas,ornek}});
 console.log(' A',w,JSON.stringify(r));if(r.cak||r.tas)KOD=1;
 for(const t of ['ESTC','ZBRA','NVT','CSCO','GE']){const el=await p.$(`#view .row[data-tr*="|${t}|"]`);if(el){await el.evaluate(e=>e.scrollIntoView({block:'center'}));await p.waitForTimeout(250);await el.screenshot({path:`../kv/ss/${w}-${t}.jpg`,type:'jpeg',quality:85})}}
}
await b.close()})().catch(e=>{console.log(' A HATA',String(e).slice(0,200));KOD=1}).finally(()=>process.exit(KOD));
