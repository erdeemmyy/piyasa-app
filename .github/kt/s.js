const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
for(const mkt of ['abd','bist']){
const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(m=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},mkt);
const p=await c.newPage();const err=[];p.on('pageerror',e=>err.push(e.message));
let v='';for(let k=0;k<10;k++){await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);v=await p.evaluate(()=>APPV);if(v==='243')break;await p.waitForTimeout(60000)}
await p.evaluate(()=>go('uzun'));await p.waitForTimeout(3000);
const st=await p.evaluate(()=>({sek:[...document.querySelectorAll('.subtabs [data-v],.subtabs > *')].map(e=>e.textContent.trim()).slice(0,6),cip:[...document.querySelectorAll('[data-jump]')].map(e=>e.textContent),pf:document.querySelectorAll('.pftag').length,abdIcerik:/Haftalık uzun vade önerileri/.test(document.body.innerText)}));
console.log(' A '+mkt+' APPV='+v+' '+JSON.stringify(st)+' hata='+err.length+' '+err.slice(0,2).join('|'));
await p.screenshot({path:'../kv/ss/'+mkt+'-uzun.jpg',type:'jpeg',quality:70});
if(mkt==='abd'){await p.evaluate(()=>{const t=document.querySelector('.pftag');if(t)t.closest('.row').scrollIntoView({block:'center'})});await p.waitForTimeout(800);await p.screenshot({path:'../kv/ss/abd-pftag.jpg',type:'jpeg',quality:70})}
await c.close()}
await b.close()})();
