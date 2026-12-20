const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
(async()=>{const b=await pw.webkit.launch();const errs=[];
for(const lang of ['en','tr']){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(l=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)},lang);
const p=await c.newPage();p.on('pageerror',e=>errs.push(lang+':'+e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(8000);
const r=await p.evaluate(()=>({v:typeof APPV!=='undefined'?APPV:'?',mk:[...document.querySelectorAll('#mkbar button')].map(x=>x.textContent.trim())}));
console.log(' A',lang,JSON.stringify(r));
await p.screenshot({path:'../kv/ss/229_pazar_'+lang+'.jpg',type:'jpeg',quality:75,clip:{x:0,y:0,width:390,height:300}});await c.close()}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
