const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)});
const p=await c.newPage();await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(9000);
await p.evaluate(()=>{const s=[...document.querySelectorAll('#view summary')].find(x=>/Piyasa yönü ve modeller/.test(x.textContent));if(s)s.click()});await p.waitForTimeout(1500);
const t=await p.evaluate(()=>document.getElementById('view').innerText);
for(const k of ['Tam pozisyon','Pozisyon kuralı','Etkin tepe','dönüş','Dönüş']){const i=t.indexOf(k);console.log(' A',k,JSON.stringify(i>=0?t.slice(Math.max(0,i-120),i+260):'yok'))}
const ok=await p.evaluate(()=>{const e=[...document.querySelectorAll('#view *')].filter(x=>/Tam pozisyon|Pozisyon kuralı/.test(x.textContent)).pop();if(!e)return false;e.scrollIntoView();document.getElementById('view').scrollTop-=250;return true});await p.waitForTimeout(800);
await p.screenshot({path:'../kv/ss/233_diptepe2.jpg',type:'jpeg',quality:72});console.log(' A bulundu',ok);await b.close()})();
