const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const U='https://erdeemmyy.github.io/piyasa-app/';
for(const lang of ['tr','en']){const c=await b.newContext({serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(l=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"');
  localStorage.setItem('pf',JSON.stringify([{t:'KDP',kind:'trade',w:'haftalik',buy:30,qty:10,date:'2026-12-10'}]))},lang);
 await p.goto(U);await p.waitForTimeout(3500);
 const inf=await p.evaluate(()=>({v:APPV,n:S.longterm.members.length,ag:((S.longterm.agresif||{}).liste||[]).length,sek:(S.longterm.agresif||{}).sektorler&&S.longterm.agresif.sektorler.map(x=>x.ad),en:S.longterm.members.filter(m=>m.aciklama_en).length,tr:S.longterm.members.filter(m=>m.aciklama).length}));
 console.log('==',lang,JSON.stringify(inf));
 await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();go('uzun')});await p.waitForTimeout(1500);
 let t=await p.evaluate(()=>document.getElementById('view').innerText);console.log('uzun:',t.slice(0,700).replace(/\n+/g,' | '));
 const chips=await p.$$('#view [data-sk], #view .chip');console.log('chips',chips.length);
 if(chips.length>1){const y0=await p.evaluate(()=>document.getElementById('view').scrollTop);await chips[chips.length-1].click();await p.waitForTimeout(800);console.log('scroll',y0,'->',await p.evaluate(()=>document.getElementById('view').scrollTop))}
 const r=await p.$('[data-lt]');if(r){await r.click();await p.waitForTimeout(2000);const d=await p.evaluate(()=>document.getElementById('view').innerText);const i=d.search(/Ne yapıyor|What it does/);console.log('detay:',i<0?'YOK':d.slice(i,i+500).replace(/\n+/g,' | '))}
 await p.evaluate(()=>go('agresif'));await p.waitForTimeout(1500);t=await p.evaluate(()=>document.getElementById('view').innerText);console.log('agresif:',t.slice(0,600).replace(/\n+/g,' | '),' rows',await p.$$eval('[data-ag]',x=>x.length));
 await p.evaluate(()=>go('port'));await p.waitForTimeout(1500);t=await p.evaluate(()=>document.getElementById('view').innerText);const k=t.search(/KDP/);console.log('port:',t.slice(Math.max(0,k-50),k+400).replace(/\n+/g,' | '));
 console.log('errs',JSON.stringify(errs));await c.close()}
await b.close()})();
