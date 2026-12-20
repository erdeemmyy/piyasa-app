const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const U='https://erdeemmyy.github.io/piyasa-app/?v='+Date.now();
(async()=>{const b=await pw.webkit.launch();const errs=[];
// 1) Yeni kullanıcı: kapı açık, baloncuk olmamalı
let c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
let p=await c.newPage();p.on('pageerror',e=>errs.push('kapi:'+e.message));
await p.route(/ntfy\.sh/,r=>r.abort());await p.goto(U);await p.waitForTimeout(9000);
let r=await p.evaluate(()=>{const t=document.getElementById('toast'),g=document.getElementById('gate');return{v:APPV,kapi:!!(g&&!g.hidden),toast:t?{gorunur:getComputedStyle(t).opacity!=='0'&&getComputedStyle(t).display!=='none'&&t.textContent.trim()!=='',metin:t.textContent.slice(0,200)}:null,kirSeen2:localStorage.getItem('kirSeen2'),tetik:(S&&S.takip&&S.takip.tetiklenen||[]).length}});
console.log(' A kapi',JSON.stringify(r));await p.screenshot({path:'../kv/ss/235_kapi.jpg',type:'jpeg',quality:72});await c.close();
// 2) Giriş yapılmış gibi: kapı kapanınca bildirim baloncuğu normal
c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');const H=()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true};setInterval(H,200)});
p=await c.newPage();p.on('pageerror',e=>errs.push('giris:'+e.message));await p.route(/ntfy\.sh/,r=>r.abort());
let son=null;await p.exposeFunction('__tk',x=>{son=x});
await p.addInitScript(()=>{new MutationObserver(()=>{const t=document.getElementById('toast');if(t&&t.textContent.trim())window.__tk(t.textContent+' | ws='+t.style.whiteSpace)}).observe(document,{subtree:true,childList:true,characterData:true})});
await p.goto(U);await p.waitForTimeout(4500);await p.screenshot({path:'../kv/ss/235_giris_baloncuk.jpg',type:'jpeg',quality:72});await p.waitForTimeout(5000);
r=await p.evaluate(()=>({kirSeen2:Object.keys(JSON.parse(localStorage.getItem('kirSeen2')||'{}')).length}));
console.log(' A giris',JSON.stringify({son,...r}));
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
