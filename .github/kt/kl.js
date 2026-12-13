const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [mk,t] of [['abd','AAPL'],['bist','THYAO.IS'],['kripto','BTC-USD']]){
const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(/Security Policy|Refused/i.test(m.text()))errs.push(m.text().slice(0,200))});
await p.addInitScript(mk=>{localStorage.setItem('mkt',JSON.stringify(mk))},mk);
await p.goto('http://localhost:8765/',{waitUntil:'networkidle'});await p.waitForTimeout(2500);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
await p.evaluate(t=>tvAc(t,'d'),t);await p.waitForTimeout(4000);
const cv=await p.evaluate(()=>document.querySelectorAll('#tvfs canvas').length);
await p.click('#klind').catch(()=>{});await p.waitForTimeout(400);const n=await p.$$eval('[data-ki]',x=>x.length).catch(()=>0);
const rsi=await p.$('[data-ki="MACD"]');if(rsi){await rsi.click();await p.waitForTimeout(700)}
await p.evaluate(()=>{const pn=document.getElementById('klpan');if(pn)pn.hidden=false});const nc=await p.$$eval('[data-kc]',x=>x.length).catch(()=>0);
const seg=await p.$('[data-kc="segment"]');if(seg)await seg.click().catch(()=>{});const box=await (await p.$('#klw')).boundingBox();
await p.mouse.click(box.x+box.width*0.3,box.y+box.height*0.4);await p.waitForTimeout(300);await p.mouse.click(box.x+box.width*0.6,box.y+box.height*0.3);await p.waitForTimeout(800);
const ciz=await p.evaluate(t=>(localStorage.getItem('klCiz_'+t)||'').length,t);
await p.click('#tvx').catch(()=>{});await p.waitForTimeout(400);
await p.evaluate(()=>go('trade'));await p.waitForTimeout(600);
const tvl=await p.evaluate(()=>[...document.querySelectorAll('a[href*="tradingview"]')].map(a=>a.closest('#view')?'view':'other').length);
const frames=p.frames().filter(f=>/tradingview/.test(f.url())).length;
console.log('SON',mk,t,'canvas',cv,'gosterge',n,'cizimarac',nc,'kayitli_ciz',ciz,'tv_link',tvl,'tv_frame',frames,'errs',JSON.stringify(errs.slice(0,5)));
await c.close()}
await b.close()})();
