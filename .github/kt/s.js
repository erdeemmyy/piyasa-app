const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
for(const mod of ['"uzman"','"basit"']){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(m=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('mod',m);},mod);
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(6000);
console.log(' A',mod,'APPV',await p.evaluate(()=>APPV),'odak',await p.evaluate(()=>JSON.stringify(S.odak||null).slice(0,150)));
if(mod==='"uzman"'){for(const v of ['trade','paper','home']){await p.evaluate(v=>{go(v);if(v==='trade'&&window.setTW)setTW('aylik')},v);await p.waitForTimeout(2000);
console.log(' A',v,JSON.stringify(await p.evaluate(()=>document.getElementById('view').innerText.slice(0,250))));}
const ay=await p.evaluate(()=>{go('trade');const e=[...document.querySelectorAll('[data-tw],[data-w],button')].find(x=>/^2 ay/.test(x.textContent.trim()));if(e)e.click();return !!e});await p.waitForTimeout(2000);
console.log(' A aylik',ay,JSON.stringify(await p.evaluate(()=>document.getElementById('view').innerText.slice(0,400))));}
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await c.close();}
await b.close();})();
