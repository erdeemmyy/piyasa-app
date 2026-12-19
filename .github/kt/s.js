const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const CASES=[['abd','CCL','w',/Weinstein/,'226_ccl_haftalik_evre'],['kripto','GOMINING-USD','d',/üssel/,'226_gomining_ussel']];
(async()=>{const b=await pw.webkit.launch();const errs=[];
for(const [mk,T,tf,re,ad] of CASES){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(mk=>{localStorage.setItem('mkt',JSON.stringify(mk));localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)},mk);
await c.addInitScript(fs.readFileSync('hook.js','utf8'));
const p=await c.newPage();p.on('pageerror',e=>errs.push(ad+':'+e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(8000);
console.log(' A',ad,'APPV',await p.evaluate(()=>APPV),'built',await p.evaluate(()=>S.built));
await p.evaluate(T=>openStock(T),T);await p.waitForTimeout(6000);if(tf!=='d'){await p.evaluate(tf=>setTF(tf),tf);await p.waitForTimeout(4000)}
const sec=await p.evaluate(src=>{const re=new RegExp(src);const e=[...document.querySelectorAll('[data-tsi]')].find(x=>re.test(x.textContent));if(!e)return null;e.click();return e.textContent.trim()},re.source);await p.waitForTimeout(2500);
await p.evaluate(()=>{const c=document.getElementById('chart'),v=document.getElementById('view');const r=c.getBoundingClientRect(),vr=v.getBoundingClientRect();v.scrollTop+=r.top-vr.top-90});await p.waitForTimeout(1500);
const d=await p.evaluate(()=>({svg:[...document.querySelectorAll('#chart svg text, #chart .tsov *')].filter(e=>!e.children.length&&e.textContent.trim()).map(t=>t.textContent.trim()).slice(0,10),on:[...document.querySelectorAll('[data-tsi].on')].map(x=>x.textContent.trim())}));
console.log(' A',ad,'secilen',sec,JSON.stringify(d));
await p.screenshot({path:`../kv/ss/${ad}.jpg`,type:'jpeg',quality:75});await c.close()}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
