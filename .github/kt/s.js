const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const top=p=>p.evaluate(()=>{const c=document.getElementById('chart'),v=document.getElementById('view');if(!c)return;const r=c.getBoundingClientRect(),vr=v.getBoundingClientRect();v.scrollTop+=r.top-vr.top-90});
async function ctx(b,lang){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(l=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)},lang);
await c.addInitScript(fs.readFileSync('hook.js','utf8'));return c}
(async()=>{const b=await pw.webkit.launch();const errs=[];let c,p;
c=await ctx(b,'en');p=await c.newPage();p.on('pageerror',e=>errs.push('en:'+e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(8000);
await p.evaluate(()=>go('arac'));await p.waitForTimeout(4000);
const ok=await p.$('#pa_tl');if(ok){await p.evaluate(()=>{const b=[...document.querySelectorAll('#view button')].find(x=>x.textContent.trim()==='$');if(b)b.click()});await p.waitForTimeout(1500);await p.fill('#pa_tl','10,000');await p.evaluate(()=>{const b=[...document.querySelectorAll('#view button')].find(x=>/Allocate/.test(x.textContent));if(b)b.click()});await p.waitForTimeout(3000);
 const r=await p.evaluate(()=>({deger:(document.getElementById('pa_tl')||{}).value,oku:typeof girisAlt==='function'?girisAlt('10,000',true):'yok',metin:document.getElementById('view').innerText.match(/\$\s?[\d,.]+|[\d,.]+\s?\$/g)?.slice(0,8)}));console.log(' A para_plani',JSON.stringify(r));
 await p.evaluate(()=>{const e=document.getElementById('pa_tl');e.scrollIntoView();document.getElementById('view').scrollTop-=120});await p.waitForTimeout(800)}else console.log(' A para_plani pa_m yok');
await p.screenshot({path:'../kv/ss/228_para_plani_en.jpg',type:'jpeg',quality:75});
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
