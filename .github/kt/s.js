const {webkit,devices}=require('playwright');
const L=s=>console.log(' A '+String(s).replace(/\s+/g,' '));
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
for(let i=0;i<8;i++){await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);if(await p.evaluate(()=>APPV)==='264')break;await p.waitForTimeout(30000)}
L('APPV '+await p.evaluate(()=>APPV)+' built '+await p.evaluate(()=>S.built));
// 1) aylik hacim
await p.evaluate(()=>{const o=alAyir;window.alAyir=function(x){window.__L=window.__L||{};window.__L[view]=x;return o(x)}});
for(const v of ['haftalik','aylik']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(2500);
 const r=await p.evaluate(v=>{const A=(window.__L||{})[v]||[];const n=A.length,nul=A.filter(s=>s.hacim_kat==null).length,h=A.filter(s=>s.hacim_kat!=null&&s.hacim_kat>=1.3);const ust=h.filter(s=>{const q=price(s.t,s.close),e=s.entry??s.giris;return q>0&&e>0&&q>=e});return `${v}: AL ${n}, hacim_kat yok ${nul}, >=1.3 ${h.length}, bunlardan giris ustu ${ust.length} | `+A.slice(0,25).map(s=>s.t+':'+(s.hacim_kat??'-')+':'+(s.entry??s.giris??'-')+'/'+price(s.t,s.close)).join(' ')},v);L(r);
 L(v+' not: '+await p.evaluate(()=>{const e=document.querySelector('#view p.note');return e?e.innerText:'yok'}));}
// 2) cizimler
const res=await p.evaluate(async()=>{const T=Object.keys(ALL);const K=['İkili dip','İkili tepe','Üçlü dip','Üçlü tepe','Boğa flaması','Çizgi teması'];const H={};K.forEach(k=>H[k]=[]);
 for(let i=0;i<T.length;i+=25){await Promise.all(T.slice(i,i+25).map(async t=>{try{const r=await fetch(`${DBT(t)}t/${encodeURIComponent(t)}.json?`+S.built);const x=await r.text();K.forEach(k=>{if(x.includes(k))H[k].push(t)})}catch(e){}}))}
 return {n:T.length,H}});
L('taranan '+res.n+' | '+Object.entries(res.H).map(([k,v])=>k+' '+v.length+' ('+v.slice(0,6).join(',')+')').join(' | '));
const pick=[['cift',res.H['İkili dip'][0]||res.H['İkili tepe'][0]||res.H['Üçlü dip'][0]||res.H['Üçlü tepe'][0]],['flama',res.H['Boğa flaması'][0]],['cizgi',res.H['Çizgi teması'][0]]];
let i=1;for(const [ad,t] of pick){if(!t){L(ad+' ornek YOK');continue}
 await p.evaluate(()=>{detail=null;go('home')});await p.waitForTimeout(800);await p.evaluate(t=>openStock(t),t);await p.waitForTimeout(5000);
 const tx=await p.evaluate(()=>{const K=['İkili dip','İkili tepe','Üçlü','Boğa flaması','Çizgi teması'];const t=document.body.innerText;return K.filter(k=>t.includes(k)).join(',')||'metinde yok'});
 L(ad+' '+t+' ekranda: '+tx);
 await p.evaluate(()=>{const e=document.querySelector('canvas');if(e)e.scrollIntoView({block:'start'})});await p.evaluate(()=>{const v=document.querySelector('#view');if(v)v.scrollTop=Math.max(0,v.scrollTop-60)});await p.waitForTimeout(800);
 await p.screenshot({path:`../kv/ss/0${i++}-${ad}-${t}.jpg`,type:'jpeg',quality:72});}
L('JS hata '+errs.length+' '+errs.slice(0,3).join(' / '));await b.close()})().catch(e=>L('HATA '+e.message));
