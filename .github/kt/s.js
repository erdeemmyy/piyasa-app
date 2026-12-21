const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
for(const [d,ad] of [['iPhone 13','i13'],['iPhone SE','ise']]){
const c=await b.newContext({...devices[d],serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt','abd');s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const err=[];p.on('pageerror',e=>err.push(e.message));
let v='';for(let k=0;k<12;k++){await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);v=await p.evaluate(()=>APPV);if(v==='245')break;await p.waitForTimeout(50000)}
const bos=await p.evaluate(()=>{const n=document.querySelector('nav, #nav, .nav, .bottom, #tabbar');const L=[...document.querySelectorAll('nav span, #nav span, .nav span, .bottom span, #tabbar span')].filter(e=>e.textContent.trim()&&e.getBoundingClientRect().width);let m=999;for(let i=1;i<L.length;i++){const a=L[i-1].getBoundingClientRect(),c=L[i].getBoundingClientRect();if(Math.abs(a.top-c.top)<5)m=Math.min(m,c.left-a.right)}return L.length+' etiket, en küçük boşluk '+m.toFixed(1)+'px, kesilen '+L.filter(e=>e.scrollWidth>e.clientWidth).length});
console.log(' A '+ad+' APPV='+v+' '+bos+' hata='+err.length);
await p.screenshot({path:'../kv/ss/245-'+ad+'.jpg',type:'jpeg',quality:75,clip:{x:0,y:c._options?0:0,width:p.viewportSize().width,height:p.viewportSize().height}});await c.close()}
await b.close()})().catch(e=>{console.log(' A HATA '+e.message)});
