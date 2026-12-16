const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const U='https://erdeemmyy.github.io/piyasa-app/';
for(const [mkt,lang] of [['abd','tr']]){
 const c=await b.newContext({serviceWorkers:'block'});const p=await c.newPage();const errs=[];
 p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(([m,l])=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('view2','1');localStorage.setItem('mod','"uzman"')},[mkt,lang]);
 await p.goto(U);await p.waitForTimeout(3000);
 const info=await p.evaluate(()=>({v:APPV,pg:S&&S.puan_gizli,built:S&&S.built}));console.log('==',mkt,lang,JSON.stringify(info));
 await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();go('trade')});await p.waitForTimeout(1500);
 const t=await p.evaluate(()=>document.getElementById('view').innerText);
 console.log('trade:',t.slice(0,900).replace(/\n+/g,' | '));
 console.log('risk:',(t.match(/Risk[^\n]*/g)||[]).slice(0,3).join(' || '),' hacim:',(t.match(/(Hacim|Volume)[^\n]{0,12}/g)||[]).slice(0,2).join(' || '));
 for(const lab of ['ETF 7','Short 2','Riskli']){const e=await p.$('text="'+lab+'"')||await p.$('text='+lab);if(e){await e.click();await p.waitForTimeout(1000);const tt=await p.evaluate(()=>document.getElementById('view').innerText);console.log('['+lab+']',(tt.match(/Risk[^\n]*/g)||[]).slice(0,4).join(' || '),'|',tt.slice(tt.indexOf(lab),tt.indexOf(lab)+500).replace(/\n+/g,' | '))}else console.log('yok',lab)}
 await p.evaluate(()=>go('arac'));await p.waitForTimeout(1500);
 console.log('arac:',(await p.evaluate(()=>document.getElementById('view').innerText)).slice(0,250).replace(/\n+/g,' | '));
 console.log('errs',JSON.stringify(errs));await c.close();}
await b.close();})();
