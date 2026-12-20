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
 const info=await p.evaluate(()=>({view:typeof view!=='undefined'?view:null,rd:!!document.querySelector('#dbody')&&/hızlanıyor|speeding up/.test(document.querySelector('#dbody').textContent),h2:[...document.querySelectorAll('#view h2')].map(x=>x.textContent).slice(0,2),rows:document.querySelectorAll('#view .row').length,ovf:[...document.querySelectorAll('#view *')].filter(e=>e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflowX==='visible'&&e.getBoundingClientRect().right>innerWidth+1).length}));
 console.log(' A',ad,JSON.stringify(info),'errs',JSON.stringify(errs.slice(0,3)));await c.close()}
const hs=(t,tab)=>async p=>{await p.evaluate(t=>openStock(t),t);await p.waitForTimeout(4000);await p.click(`[data-dtab="${tab}"]`);await p.waitForTimeout(1500);await p.evaluate(()=>{const e=[...document.querySelectorAll('#dbody .card')].find(c=>/hızlanıyor|speeding up/.test(c.textContent))||[...document.querySelectorAll('#dbody .dpane:not([hidden]) .card')][0];if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(800)};
(async()=>{const w=await pw.webkit.launch(),ch=await pw.chromium.launch();const ip={...pw.devices['iPhone 13'],deviceScaleFactor:2};
 await sayfa(w,ip,'tr','radar_hisse_onto',hs('ONTO','temel'));
 await sayfa(w,ip,'tr','radar_hisse_lrcx',hs('LRCX','temel'));
 await sayfa(w,ip,'en','radar_hisse_en',hs('ONTO','temel'));
 await sayfa(w,ip,'tr','radar_hisse_yok_aapl',hs('AAPL','temel'));
 await sayfa(ch,{viewport:{width:1280,height:900},deviceScaleFactor:1},'tr','radar_hisse_masaustu',hs('ONTO','temel'));
 await w.close();await ch.close()})();
// 1797761520
