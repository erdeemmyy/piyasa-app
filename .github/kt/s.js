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
 for(const t of (w==='haftalik'?['ESTC','ZBRA']:['CSCO','GE'])){
  const r=await p.evaluate(t=>{const row=document.querySelector(`#view .row[data-tr*="|${t}|"]`);if(!row)return null;row.scrollIntoView({block:'center'});
   const ic=(a,b)=>a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1;
   const el=[...row.querySelectorAll('*')].filter(e=>e.children.length===0&&e.offsetParent&&e.getBoundingClientRect().width>0&&e.innerText.trim());
   const ad=e=>e.tagName.toLowerCase()+'.'+[...e.classList].join('.')+'['+e.innerText.trim().slice(0,14)+']'+' <'+(e.parentElement.className||'')+'>';
   const R=e=>{const b=e.getBoundingClientRect();return [Math.round(b.left),Math.round(b.top),Math.round(b.right),Math.round(b.bottom)]};
   const pairs=[];for(let i=0;i<el.length;i++)for(let j=i+1;j<el.length;j++)if(ic(el[i].getBoundingClientRect(),el[j].getBoundingClientRect()))pairs.push(ad(el[i])+R(el[i])+' X '+ad(el[j])+R(el[j]));
   const ust=[...row.children].map(e=>e.className+' '+R(e)+' fs='+getComputedStyle(e).flex);
   return {ust,pairs:pairs.slice(0,6),html:row.outerHTML.slice(0,900)}},t);
  console.log(' A',w,t,JSON.stringify(r));
  const el=await p.$(`#view .row[data-tr*="|${t}|"]`);if(el)try{await el.screenshot({path:`../kv/ss/${w}-${t}.jpg`,type:'jpeg',quality:85})}catch(e){}
 }
}
await b.close()})().catch(e=>{console.log(' A HATA',String(e).slice(0,200));KOD=1}).finally(()=>process.exit(KOD));
