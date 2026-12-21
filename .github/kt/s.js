const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
for(const [d,ad] of [['iPhone 13','i13'],['iPhone SE','ise']]){
const c=await b.newContext({...devices[d],serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const err=[];p.on('pageerror',e=>err.push(e.message));
let v='';for(let k=0;k<12;k++){await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);v=await p.evaluate(()=>APPV);if(v==='246')break;await p.waitForTimeout(50000)}
console.log(' A '+ad+' APPV='+v+' hata='+err.length);
await p.screenshot({path:'../kv/ss/246-'+ad+'.jpg',type:'jpeg',quality:75});await c.close()}
await b.close()})().catch(e=>{console.log(' A HATA '+e.message)});
