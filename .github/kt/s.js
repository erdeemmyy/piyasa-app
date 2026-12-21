const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
for(const [mkt,ad] of [['abd','abd'],['bist','bist']]){
const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(m=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},mkt);
const p=await c.newPage();const err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
const v=await p.evaluate(()=>APPV+' '+APPN);
const sw=await p.evaluate(async()=>{const t=await (await fetch('sw.js?x='+Date.now(),{cache:'no-store'})).text();return [t.match(/pf-v\d+/)[0],/registration\.scope/.test(t)].join(' ')});
const ks=await p.evaluate(()=>/APP_SC/.test(document.documentElement.outerHTML)||typeof kabukSil);
console.log(' A '+mkt+' APPV='+v+' sw='+sw+' kabukSil='+ks+' hata='+err.length+' '+err.slice(0,2).join('|'));
await p.screenshot({path:'../kv/ss/'+ad+'.jpg',type:'jpeg',quality:70});await c.close()}
await b.close()})();
