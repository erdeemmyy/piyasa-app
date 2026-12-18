const pw=require('playwright');
async function run(b,lang){const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block'});
await c.addInitScript(l=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang',JSON.stringify(l));},lang);
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(7000);
console.log(' A',lang,await p.evaluate(()=>APPV));
const r=await p.evaluate(()=>{const L=(S.trades.haftalik.long||[]);const ag=S.longterm&&S.longterm.agresif;return {n:L.length,form:L.filter(x=>x.formasyon).map(x=>x.t),ag:ag?(ag.liste||ag.list||ag.hisseler||[]).length:null,agk:ag?Object.keys(ag).slice(0,8):null,first:L[0]&&L[0].t}});console.log(' A 2h',JSON.stringify(r));
if(r.first){await p.evaluate(t=>{const s=S.trades.haftalik.long.find(x=>x.t===t);openTrade('haftalik',s)},r.first);await p.waitForTimeout(5000);const d=await p.evaluate(()=>document.getElementById('view').textContent);const i=d.search(/Grafik analizi|Chart analysis/);console.log(' A trade',JSON.stringify(d.slice(i,i+300)));
const tr=(d.replace(/<[^>]*>/g,'').match(/[^\n]*(kesti|fiyat SMA|altında kapandı|üstünde kapandı|kırılıyor)[^\n]*/g)||[]).slice(0,4);console.log(' A trTR',lang,JSON.stringify(tr))}
await p.evaluate(()=>go('opsiyon'));await p.waitForTimeout(3500);const o=await p.evaluate(()=>document.getElementById('view').textContent);console.log(' A ops len',o.length,/hedefli|targeted/i.test(o),/ihtimal|probab/i.test(o));
await p.evaluate(()=>go('paper'));await p.waitForTimeout(2500);console.log(' A paper',JSON.stringify(await p.evaluate(()=>document.getElementById('view').textContent.slice(0,300))));
await p.evaluate(()=>go('arac'));await p.waitForTimeout(2500);console.log(' A arac',/Hangi borsadan|Which exchange/.test(await p.evaluate(()=>document.getElementById('view').textContent)));
console.log(' A errs',lang,JSON.stringify(errs.slice(0,5)));await c.close()}
(async()=>{const b=await pw.webkit.launch();await run(b,'tr');await run(b,'en');await b.close()})();
