const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const U='https://erdeemmyy.github.io/piyasa-app/';
for(const lang of ['tr','en']){const c=await b.newContext({serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(l=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"');localStorage.setItem('pf',JSON.stringify([{t:'KDP',kind:'trade',w:'haftalik',buy:30,qty:10,date:'2026-12-10'}]))},lang);
 await p.goto(U);await p.waitForTimeout(3500);
 const inf=await p.evaluate(()=>{const A=S.longterm.agresif||{};const O=A.otuz||{};return {v:APPV,n:S.longterm.members.length,acik:S.longterm.members.filter(m=>m.aciklama).length,ag:(A.liste||[]).length,sek:(A.sektorler||[]).map(x=>x.ad+':'+(A.liste||[]).filter(y=>y.sektor===x.k).length),hubs:(A.liste||[]).some(x=>['HUBS','VIA'].includes(x.t)),s_aten:(A.liste||[]).filter(x=>['S','ATEN'].includes(x.t)).map(x=>x.t),akis:(A.liste||[]).filter(x=>x.akis_tr).length,otuz:(O.liste||[]).length,erken:(O.erken||[]).length,oneri:(O.liste||[]).reduce((a,x)=>(a[x.oneri]=(a[x.oneri]||0)+1,a),{}),top:(O.liste||[]).slice(0,10).map(x=>x.t+' '+(x.puan!=null?Math.round(x.puan):'')+' '+(x.oneri||'')),erk:(O.erken||[]).slice(0,8).map(x=>x.t)}});
 console.log('==',lang,JSON.stringify(inf));
 await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();go('uzun')});await p.waitForTimeout(1500);
 let t=await p.evaluate(()=>document.getElementById('view').innerText);console.log('sub:',t.slice(0,160).replace(/\n+/g,' | '),' cigir:',/[çÇ]ığır|Breakthrough/.test(t));
 for(const v of ['otuz','agresif']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(1500);t=await p.evaluate(()=>document.getElementById('view').innerText);console.log(v+':',t.slice(t.search(/Haftalık|Weekly|Agresif hisseler|Aggressive/),t.search(/Haftalık|Weekly|Agresif hisseler|Aggressive/)+700).replace(/\n+/g,' | '),' cigir:',/[çÇ]ığır|Breakthrough/.test(t),' sonnot:',/tavsiyesi değildir|Not investment advice/.test(t.slice(-200)))}
 await p.evaluate(()=>go('port'));await p.waitForTimeout(1200);t=await p.evaluate(()=>document.getElementById('view').innerText);const k=t.search(/Hisse \| Fiyat|Stock\s*\|?\s*Price|Hisse\nFiyat|Stock\nPrice/);console.log('alarm form:',t.slice(k,k+30).replace(/\n/g,' | '));
 console.log('errs',JSON.stringify(errs));await c.close()}
await b.close()})();
