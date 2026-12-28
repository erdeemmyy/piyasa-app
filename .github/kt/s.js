const {webkit,devices}=require('playwright');let KOD=0;
const U='https://erdeemmyy.github.io/piyasa-app/';
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');});
const p=await c.newPage();const err=[];p.on('pageerror',e=>err.push(String(e).slice(0,120)));
await p.goto(U+'?t='+Date.now(),{waitUntil:'networkidle'});await p.addStyleTag({content:'#gate{display:none!important}'});
console.log(' A APPV',await p.evaluate(()=>typeof APPV!=='undefined'?APPV:'?'));
const al=async(n)=>{await p.evaluate(()=>{try{go('home')}catch(e){}});await p.waitForTimeout(4000);
 const r=await p.evaluate(()=>{const b=document.querySelector('#livebadge');const tx=document.body.innerText;const fs=(tx.match(/fiyat saati \d\d:\d\d|canlı · \d\d:\d\d/)||[''])[0];
  const pn=document.querySelector('#pkn');const nab=pn?pn.innerText.replace(/\s+/g,' ').slice(0,200):'';const cip=['QQQ','GLD','BTC'].map(k=>{const j=tx.indexOf(k);return j>=0?tx.slice(j,j+28).replace(/\s+/g,' '):k+' YOK'});
  return {rozet:b?b.textContent:'YOK',sinif:b?b.className:'',fs,nab,cip,qts:typeof QTS!=='undefined'?QTS:0,simdi:new Date().toISOString().slice(11,16)}});
 console.log(' A',n,JSON.stringify(r));await p.screenshot({path:'../kv/ss/ozet-'+n+'.jpg',type:'jpeg',quality:80});return r};
const r1=await al(1);await p.waitForTimeout(330000);await p.reload({waitUntil:'networkidle'});await p.addStyleTag({content:'#gate{display:none!important}'});const r2=await al(2);
const m=t=>{const x=(t.rozet.match(/(\d+) dk önce/)||[])[1];return x==null?null:+x};
if(m(r1)==null||m(r1)>7||m(r2)==null||m(r2)>7){console.log(' A HATA rozet 7 dk ustu ya da yok');KOD=1}
if(!(r2.qts>r1.qts)){console.log(' A HATA fiyat dosyasi 5,5 dk icinde yenilenmedi');KOD=1}
if(r1.nab===r2.nab)console.log(' A NOT nabiz metni ayni kaldi');
['QQQ','GLD','BTC'].forEach((k,i)=>{if(/YOK/.test(r2.cip[i])){console.log(' A HATA cip yok',k);KOD=1}});
console.log(' A JS hata',err.length,err.slice(0,3).join(' | '));if(err.length)KOD=1;
await b.close()})().catch(e=>{console.log(' A HATA',String(e).slice(0,200));KOD=1}).finally(()=>process.exit(KOD));
