const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(/Security Policy|Refused/i.test(m.text()))errs.push(m.text().slice(0,220))});
await p.goto('http://localhost:8765/',{waitUntil:'networkidle'});await p.waitForTimeout(2000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
for(const t of ['AAPL','THYAO.IS']){
  await p.evaluate(t=>tvAc(t,'d'),t);await p.waitForTimeout(12000);
  const fr=p.frames().map(f=>f.url()).filter(u=>/tradingview/.test(u));
  let txt='';for(const f of p.frames()){if(/tradingview/.test(f.url())){try{txt=(await f.evaluate(()=>document.body.innerText)).slice(0,150).replace(/\n/g,' ')}catch(e){txt='ERR '+e.message}}}
  const cv=await Promise.all(p.frames().filter(f=>/tradingview/.test(f.url())).map(f=>f.evaluate(()=>document.querySelectorAll('canvas').length).catch(()=>-1)));
  console.log('TV',t,'frames',JSON.stringify(fr.map(u=>u.slice(0,90))),'canvas',cv,'txt',txt);
  await p.screenshot({path:'tv_'+t+'.png'});
  await p.evaluate(()=>{const o=document.getElementById('tvfs');if(o)o.remove()});}
// iframe yöntemi (sayfaya üçüncü taraf betik girmeden)
await p.evaluate(()=>{const f=document.createElement('iframe');f.id='tvif';f.style='position:fixed;inset:0;width:100%;height:100%;border:0;z-index:999';f.src='https://s.tradingview.com/widgetembed/?symbol=NASDAQ%3AAAPL&interval=D&theme=dark&style=1&locale=tr&toolbarbg=f1f3f6&withdateranges=1&hide_side_toolbar=0&allow_symbol_change=1&saveimage=0';document.body.appendChild(f)});
await p.waitForTimeout(12000);
const f2=p.frames().find(f=>/widgetembed/.test(f.url()));const cv2=f2?await f2.evaluate(()=>document.querySelectorAll('canvas').length).catch(()=>-1):null;
console.log('IFRAME',f2?f2.url().slice(0,80):'yok','canvas',cv2);await p.screenshot({path:'tv_iframe.png'});
console.log('ERRS',JSON.stringify(errs.slice(0,12)));await b.close()})();
