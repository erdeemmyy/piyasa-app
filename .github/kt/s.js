const {webkit,devices}=require('playwright');
(async()=>{const b=await webkit.launch();
async function ac(mkt,dev){const c=await b.newContext({...devices[dev||'iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(m=>{const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));s('mkt',m);s('lang','tr');s('mod','uzman');setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)},mkt);
const p=await c.newPage();p._e=[];p.on('pageerror',e=>p._e.push(e.message));
let v='';for(let k=0;k<12;k++){await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);v=await p.evaluate(()=>APPV);if(v==='250')break;await p.waitForTimeout(50000)}
p._v=v;return [c,p]}
const ss=(p,n)=>p.screenshot({path:'../kv/ss/250-'+n+'.jpg',type:'jpeg',quality:72});
let [c,p]=await ac('abd');console.log(' A APPV '+p._v);await ss(p,'1-ozet');
await p.click('#menub');await p.waitForTimeout(1200);console.log(' A menu: '+await p.evaluate(()=>($('#pnl')||{}).innerText?.replace(/\s+/g,' ').slice(0,200)));await ss(p,'2-menu');
await p.keyboard.press('Escape');await p.evaluate(()=>{const o=document.getElementById('pnlo');if(o)o.click()});await p.waitForTimeout(500);
await p.evaluate(()=>go('cpf'));await p.waitForTimeout(3000);console.log(' A portfoy: '+await p.evaluate(()=>document.querySelector('#view').innerText.replace(/\s+/g,' ').slice(0,400)));await ss(p,'3-portfoy');
await p.evaluate(()=>{const v=document.querySelector('#view');v.scrollTop=v.scrollHeight*0.4});await p.waitForTimeout(600);await ss(p,'4-portfoy-orta');
await p.evaluate(()=>go('uzun'));await p.waitForTimeout(2500);await ss(p,'5-uzun');
console.log(' A abd hata='+p._e.length+' '+p._e.slice(0,2).join('|'));await c.close();
[c,p]=await ac('bist');await ss(p,'6-bist');console.log(' A bist nav: '+await p.evaluate(()=>[...document.querySelectorAll('nav button, nav a')].filter(e=>e.offsetParent).map(e=>e.innerText.trim()).join('|'))+' hata='+p._e.length);await c.close();
[c,p]=await ac('abd','iPhone SE');await ss(p,'7-se');console.log(' A se hata='+p._e.length);await c.close();
await b.close()})().catch(e=>console.log(' A HATA '+e.message));
