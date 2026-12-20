const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const U='https://erdeemmyy.github.io/piyasa-app/?v='+Date.now();const yaz=(...a)=>console.log(' A',...a);
(async()=>{const b=await pw.webkit.launch();const errs=[];
const ctx=async(mod)=>{const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
 await c.addInitScript(m=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('mod',JSON.stringify(m));setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},200)},mod);return c};
// Basit: test pozisyonları (yalnız bu tarayıcıda, canlı fiyat kaynakları kapalı)
let c=await ctx('basit'),p=await c.newPage();p.on('pageerror',e=>errs.push('basit:'+e.message));await p.route(/finnhub|ntfy\.sh|binance|yahoo/,r=>r.abort());
await p.goto(U);await p.waitForTimeout(9000);
const kur=await p.evaluate(()=>{const a=ALL.NVDA?.close,s=ALL.AAPL?.close;store.set('pf',[{id:'a',t:'NVDA',kind:'serbest',entry:+(a*1.25).toFixed(2),qty:1,date:'2026-12-18'},{id:'s',t:'AAPL',kind:'serbest',side:'SHORT',entry:+(s*1.25).toFixed(2),qty:1,date:'2026-12-18'}]);return {v:APPV,nvda:a,aapl:s}});
yaz('kurulum',JSON.stringify(kur));await p.reload();await p.waitForTimeout(9000);
let t=await p.evaluate(()=>document.getElementById('view').innerText);let i=t.indexOf('NVDA');yaz('basit',JSON.stringify(i>=0?t.slice(Math.max(0,i-60),i+260):t.slice(0,300)));
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view *')].find(x=>/NVDA/.test(x.textContent)&&x.children.length<4);if(e){e.scrollIntoView();document.getElementById('view').scrollTop-=200}});await p.waitForTimeout(800);
await p.screenshot({path:'../kv/ss/236_basit_aldiklarim.jpg',type:'jpeg',quality:72});await c.close();
// Uzman: dip/tepe kartı
c=await ctx('uzman');p=await c.newPage();p.on('pageerror',e=>errs.push('uzman:'+e.message));await p.route(/finnhub|ntfy\.sh|binance/,r=>r.abort());
await p.goto(U);await p.waitForTimeout(9000);
yaz('poz',JSON.stringify(await p.evaluate(()=>S.yon&&S.yon.dt&&S.yon.dt.piyasa_poz)));
await p.evaluate(()=>{const s=[...document.querySelectorAll('#view summary')].find(x=>/Piyasa yönü ve modeller/.test(x.textContent));if(s)s.click()});await p.waitForTimeout(1500);
t=await p.evaluate(()=>document.getElementById('view').innerText);i=t.indexOf('Pozisyon kuralı');yaz('diptepe',JSON.stringify(i>=0?t.slice(i,i+300):'yok'));
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view *')].filter(x=>/Pozisyon kuralı/.test(x.textContent)).pop();if(e){e.scrollIntoView();document.getElementById('view').scrollTop-=250}});await p.waitForTimeout(800);
await p.screenshot({path:'../kv/ss/236_diptepe.jpg',type:'jpeg',quality:72});
yaz('errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
