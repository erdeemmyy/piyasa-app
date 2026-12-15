const pw=require('playwright');(async()=>{const b=await pw.webkit.launch();
for(const [lang,mkt] of [['tr','abd'],['en','abd'],['tr','bist']]){const c=await b.newContext({...pw.devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'&&!/451|binance/.test(m.text()))errs.push('CE '+m.text().slice(0,120))});
await p.addInitScript(([l,m])=>{if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('view2',JSON.stringify('home'));if(l==='en')localStorage.setItem('lang',JSON.stringify('en'));
 localStorage.setItem('pf',JSON.stringify([{id:'a1',t:'AAPL',side:'LONG',kind:'haftalik',entry:300,qty:1,date:'2026-12-01',stop:280,t1:320,t2:340,zones:[]}]))}},[lang,mkt]);
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(4000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;render()});await p.waitForTimeout(800);const id=lang+'/'+mkt;
for(const v of ['arac','analist','port']){await p.evaluate(v=>go(v),v).catch(e=>errs.push(v+' '+e.message));await p.waitForTimeout(2500);console.log('U',id,v,JSON.stringify((await p.evaluate(()=>document.querySelector('#view').innerText)).slice(0,500)))}
console.log('U',id,await p.evaluate(()=>APPV),'errs',JSON.stringify(errs.slice(0,5)));await c.close()}
await b.close()})();
