const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
for(const [lang,mod] of [['"tr"','"uzman"'],['"en"','"basit"']]){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(([l,m])=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',l);localStorage.setItem('mod',m);},[lang,mod]);
const p=await c.newPage();const errs=[],bad=[];p.on('pageerror',e=>errs.push(e.message));p.on('response',r=>{if(r.url().includes('kilavuz')&&r.status()>=400)bad.push(r.url())});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(7000);
console.log(' A',lang,mod,await p.evaluate(()=>APPV),'home has guide',await p.evaluate(()=>/Kullanım kılavuzu|User guide|guide/i.test(document.getElementById('view').innerText)));
await p.evaluate(()=>go('kilavuz'));await p.waitForTimeout(4000);
const r=await p.evaluate(()=>({t:document.getElementById('view').innerText.slice(0,200),imgs:[...document.querySelectorAll('#view img')].map(i=>i.complete&&i.naturalWidth>0).filter(x=>x).length,all:document.querySelectorAll('#view img').length}));
console.log(' A',JSON.stringify(r));console.log(' A bad',JSON.stringify(bad),'errs',JSON.stringify(errs.slice(0,5)));await c.close();}
await b.close();})();
