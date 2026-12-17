const pw=require('playwright');
(async()=>{const b=await pw.webkit.launch();
for(const [mod,pf] of [['uzman',true],['uzman',false],['basit',true]]){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(([m,f])=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('view2','1');localStorage.setItem('mod',JSON.stringify(m));if(f)localStorage.setItem('pf',JSON.stringify([{id:'p1',t:'KDP',kind:'trade',w:'haftalik',buy:30,qty:10,date:'2026-12-10'}]))},[mod,pf]);
 await p.goto('https://erdeemmyy.github.io/piyasa-app/');await p.waitForTimeout(4000);await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove()});
 const navs=await p.evaluate(()=>[...document.querySelectorAll('nav button')].map(b=>b.innerText.replace(/\n/g,' ').trim()+'='+b.dataset.v).join(' · '));
 await p.evaluate(()=>go('port'));await p.waitForTimeout(1500);
 const info=await p.evaluate(()=>{const v=document.getElementById('view');const t=v.innerText;const btn=[...v.querySelectorAll('button,a,label')].filter(e=>/Yedek/i.test(e.innerText));const i=t.search(/Yedek/);
  const secs=[...v.querySelectorAll('.sec,h2,h3,b')].map(e=>e.innerText.trim()).filter(x=>x&&x.length<40);
  return {btns:btn.map(e=>e.innerText.trim()),ctx:i<0?'YOK':t.slice(Math.max(0,i-250),i+300).replace(/\n+/g,' | '),secs:secs.slice(0,25),viewH:v.scrollHeight,btnY:btn.map(e=>Math.round(e.getBoundingClientRect().top+v.scrollTop))}});
 console.log(mod,'pf='+pf,'APPV',await p.evaluate(()=>APPV),'NAV',navs);console.log('  ',JSON.stringify(info));
 if(mod==='basit'){const t=await p.evaluate(()=>document.getElementById('view').innerText.slice(0,200).replace(/\n+/g,' | '));console.log('   basit port view:',t)}
 console.log('   errs',JSON.stringify(errs));await c.close()}
await b.close()})();
