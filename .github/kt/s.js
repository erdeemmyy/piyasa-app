const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [mkt,lang] of [['abd','tr'],['genel','tr'],['bist','tr'],['abd','en']]){
 const c=await b.newContext({serviceWorkers:'block'});const p=await c.newPage();const errs=[];
 p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(([m,l])=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')},[mkt,lang]);
 await p.goto('http://localhost:8765/index.html');await p.waitForTimeout(1500);
 await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();go('arac')});await p.waitForTimeout(1500);
 const t=await p.evaluate(()=>document.getElementById('view').innerText.slice(0,700));
 console.log('==',mkt,lang,'\n',t.replace(/\n+/g,' | '));
 // click first mode card if present
 const k=await p.$('text=Dengeli')||await p.$('text=Balanced');
 if(k){await k.click();await p.waitForTimeout(800);const inp=await p.$('#view input');if(inp){await inp.fill('100000');const hb=await p.$('text=Hesapla')||await p.$('text=Calculate');if(hb){await hb.click();await p.waitForTimeout(800)}}console.log('-- after click:',(await p.evaluate(()=>document.getElementById('view').innerText.slice(0,2500))).replace(/\n+/g,' | '));}
 console.log('errs',errs.filter(e=>!/null/.test(e)));await c.close();}
await b.close();})();
