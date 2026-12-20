const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const YAM=fs.readFileSync('/tmp/yamali.json','utf8');
async function sayfa(b,opt,lang,ad,act){const c=await b.newContext({...opt,serviceWorkers:'block'});
 await c.addInitScript(lang=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(lang));localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)},lang);
 await c.route('**/data/**',async r=>{const u=new URL(r.request().url());if(u.hostname!=='localhost')return r.continue();
   if(u.pathname.endsWith('/data/summary.json'))return r.fulfill({status:200,contentType:'application/json',body:YAM});
   try{const x=await fetch('https://erdeemmyy.github.io/piyasa-app'+u.pathname+u.search);const body=Buffer.from(await x.arrayBuffer());return r.fulfill({status:x.status,body,headers:{'content-type':x.headers.get('content-type')||'application/json'}})}catch(e){return r.fulfill({status:404,body:''})}});
 const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://localhost:8765/?v='+Date.now());await p.waitForTimeout(7000);
 await act(p);await p.waitForTimeout(2500);
 await p.screenshot({path:`../kv/ss/${ad}.jpg`,type:'jpeg',quality:80});
 const info=await p.evaluate(()=>({view:typeof view!=='undefined'?view:null,h2:[...document.querySelectorAll('#view h2')].map(x=>x.textContent).slice(0,2),rows:document.querySelectorAll('#view .row').length,ovf:[...document.querySelectorAll('#view *')].filter(e=>e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflowX==='visible'&&e.getBoundingClientRect().right>innerWidth+1).length}));
 console.log(' A',ad,JSON.stringify(info),'errs',JSON.stringify(errs.slice(0,3)));await c.close()}
const zip=j=>async p=>{await p.evaluate(v=>go(v),'radar');await p.waitForTimeout(1500);await p.click(`[data-jump="${j}"]`);await p.waitForTimeout(1500)};
const kay=(sel,dy)=>async p=>{await p.evaluate(v=>go(v),'radar');await p.waitForTimeout(1500);if(sel)await p.evaluate(([s,dy])=>{const e=document.querySelector(s),v=document.getElementById('view');if(e)v.scrollTop+=e.getBoundingClientRect().top-v.getBoundingClientRect().top-dy},[sel,dy])};
(async()=>{const w=await pw.webkit.launch(),ch=await pw.chromium.launch();const ip={...pw.devices['iPhone 13'],deviceScaleFactor:2};
 await sayfa(w,ip,'tr','radar_tel_ust',kay(null));
 await sayfa(w,ip,'tr','radar_tel_kart',zip('rd-guclu'));
 await sayfa(w,ip,'tr','radar_tel_yeni',kay('[data-jump="rd-guclu"]',-900));
 await sayfa(w,ip,'en','radar_tel_en',zip('rd-guclu'));
 await sayfa(ch,{viewport:{width:1280,height:900},deviceScaleFactor:1},'tr','radar_masaustu',kay('#rd-guclu',70));
 await sayfa(w,ip,'tr','yuksek_potansiyel_tel',async p=>{await p.evaluate(()=>go('agresif'));await p.waitForTimeout(1500);await p.evaluate(()=>{const e=document.querySelector('[data-ag]'),v=document.getElementById('view');if(e)v.scrollTop+=e.getBoundingClientRect().top-v.getBoundingClientRect().top-70})});
 await w.close();await ch.close()})();
// 1797733182
