const pw=require('playwright');const fs=require('fs');const U='https://erdeemmyy.github.io/piyasa-app/';const OUT='../kv/ss';fs.mkdirSync(OUT,{recursive:true});let KOD=0;
(async()=>{const b=await pw.webkit.launch();try{const ctx=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
 await ctx.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');localStorage.setItem('ilkAcilis','false');localStorage.setItem('tema','"koyu"')});
 const p=await ctx.newPage();const hata=[];p.on('pageerror',e=>hata.push(e.message));
 let apv='?';for(let k=0;k<12;k++){await p.goto(U+'?kt='+Date.now(),{waitUntil:'load'});await p.waitForTimeout(6000);apv=await p.evaluate(()=>APPV);if(+apv>=281)break;console.log(' A eski APPV',apv);await p.waitForTimeout(40000)}
 await p.evaluate(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'});console.log(' A APPV',apv);if(+apv<281)KOD=1;
 for(const v of ['haftalik','aylik','risk']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(4500);await p.screenshot({path:`${OUT}/${v}_1.jpg`,type:'jpeg',quality:70});
  const sec=await p.$$('[role=tab][data-day]');console.log(' A',v,'gün düğmesi',sec.length,'kart',await p.$$eval('.row.alCompact',e=>e.length),'JS hata',hata.length,hata.slice(0,2).join(' | '));
  if(sec.length>2){const i=sec.length-1;await sec[i].evaluate(e=>e.click());await p.waitForTimeout(1500);
   const r=await p.evaluate(()=>{const s=[...document.querySelectorAll('[role=tab][data-day]')].filter(e=>e.getAttribute('aria-selected')==='true');return s.map(e=>{const q=e.getBoundingClientRect();return {t:e.textContent.trim(),sol:Math.round(q.left),sag:Math.round(q.right),ekran:innerWidth}})});
   console.log(' A',v,'son gün seçildi →',JSON.stringify(r));if(!r.length||r.some(x=>x.sol<0||x.sag>x.ekran))KOD=1;
   await (await p.$('[role=tab][aria-selected=true][data-day]')).evaluate(e=>e.scrollIntoView({block:'center'}));await p.waitForTimeout(500);await p.screenshot({path:`${OUT}/${v}_2_secili_gun.jpg`,type:'jpeg',quality:70})}
  if(v==='haftalik'){const row=await p.$('.row.alCompact');const tr=await row.getAttribute('data-tr');await row.evaluate(e=>e.click());await p.waitForTimeout(5000);
   const d=await p.evaluate(()=>{const tx=document.getElementById('view').innerText.replace(/\s+/g,' ');return {view,uz:tx.length,puan:/puan/i.test(tx),gunluk:/(günlük|bugün)[^%]{0,40}[+\-−]?\d+[,.]\d+ ?%|[+\-−]\d+[,.]\d+ ?%[^.]{0,20}(bugün|gün)/i.test(tx),neden:/(neden|gerekçe|kırılım|karar)/i.test(tx),bas:tx.slice(0,700)}});
   console.log(' A ayrıntı',tr,'görünüm',d.view,'puan',d.puan,'günlük %',d.gunluk,'gerekçe',d.neden);console.log(' A ayrıntı metni:',d.bas);if(!d.puan||!d.neden)KOD=1;
   await p.screenshot({path:`${OUT}/haftalik_3_ayrinti.jpg`,type:'jpeg',quality:70});await p.evaluate(()=>document.getElementById('view').scrollTop=600);await p.waitForTimeout(500);await p.screenshot({path:`${OUT}/haftalik_4_ayrinti_alt.jpg`,type:'jpeg',quality:70});await p.evaluate(()=>{detail=null;go('haftalik')});await p.waitForTimeout(2000)}}
 if(hata.length)KOD=1}catch(e){console.log(' A HATA',e.message);KOD=1}await b.close()})().finally(()=>{console.log(' A KOD',KOD);process.exit(KOD)});
// 2
