const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
(async()=>{const b=await pw.webkit.launch();const errs=[];
for(const [lang,tema] of [['en','dark'],['tr','light']]){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(([l,t])=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('mod','"uzman"');localStorage.setItem('theme',JSON.stringify(t));setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)},[lang,tema]);
const p=await c.newPage();p.on('pageerror',e=>errs.push(lang+':'+e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(8000);
const r=await p.evaluate(()=>{const e=document.querySelector('#mkbar .on');const s=e&&getComputedStyle(e);return{v:typeof APPV!=='undefined'?APPV:'?',dugme:e&&e.textContent,renk:s&&s.color,zemin:s&&s.backgroundColor}});
console.log(' A',lang,tema,JSON.stringify(r));
await p.screenshot({path:'../kv/ss/231_pazar_'+lang+'_'+tema+'.jpg',type:'jpeg',quality:75,clip:{x:0,y:0,width:390,height:300}});await c.close()}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
