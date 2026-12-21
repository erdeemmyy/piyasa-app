const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const U='https://erdeemmyy.github.io/piyasa-app/';const yaz=(...a)=>console.log(' A',...a);
(async()=>{const b=await pw.webkit.launch();const errs=[];
for(const [mkt,mod] of [['abd','uzman'],['abd','basit'],['bist','basit'],['kripto','uzman']]){
 const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
 await c.addInitScript(([k,m])=>{localStorage.setItem('mkt',JSON.stringify(k));localStorage.setItem('lang','"tr"');localStorage.setItem('mod',JSON.stringify(m));setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},200)},[mkt,mod]);
 const p=await c.newPage();p.on('pageerror',e=>errs.push(mkt+mod+':'+e.message));await p.goto(U+'?v='+Date.now());await p.waitForTimeout(8000);
 yaz(mkt,mod,JSON.stringify(await p.evaluate(()=>({v:APPV,kilavuz:/Kullanım kılavuzu/.test(document.getElementById('view').innerText),soru:!!([...document.querySelectorAll('#top button, #top a')].find(x=>x.textContent.trim()==='?'))}))));
 await p.screenshot({path:'../kv/ss/240_'+mkt+'_'+mod+'.jpg',type:'jpeg',quality:72,clip:{x:0,y:0,width:390,height:460}});await c.close()}
// Güncelleme: sw.js daha yüksek numara gösterirse bir kez yenilenmeli
const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(()=>{localStorage.setItem('mkt','"bist"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},200)});
const p=await c.newPage();let nav=0;p.on('framenavigated',f=>{if(f===p.mainFrame())nav++});
await p.route(/\/sw\.js\?/,async r=>{const res=await r.fetch();const t=(await res.text()).replace(/pf-v\d+/,'pf-v999');r.fulfill({response:res,body:t})});
await p.goto(U+'?v='+Date.now());await p.waitForTimeout(15000);
yaz('guncelleme',JSON.stringify({gezinme:nav,upd:await p.evaluate(()=>sessionStorage.getItem('upd'))}));
yaz('errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
