// Davet kodu canlı sınaması: gerçek üyelik verisine yazmaz. raw owner.json = gerçek (eski önbellek gibi, test kodu yok),
// API owner.json = gerçek + sahte test kodu. ntfy.sh istekleri yakalanır, dışarı gitmez.
const pw=require('playwright');const fs=require('fs');const crypto=require('crypto');fs.mkdirSync('../kv/ss',{recursive:true});
const KOD='TESTKOD'+crypto.randomBytes(5).toString('hex').toUpperCase();
(async()=>{const b=await pw.webkit.launch();
async function dene(apiTaze,ad){const c=await b.newContext({...pw.devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
  const real=await (await c.request.get('https://raw.githubusercontent.com/erdeemmyy/piyasa-app/main/docs/owner.json?x='+Date.now())).json();
  const h=crypto.createHash('sha256').update(real.topic+':'+('kod:'+KOD).toLowerCase()).digest().subarray(0,8).toString('hex');
  const taze=JSON.parse(JSON.stringify(real));taze.kodlar=[...(taze.kodlar||[]),h];taze.kodSon={...(taze.kodSon||{}),[h]:new Date(Date.now()+864e5).toISOString()};
  let api=0,ntfy=0;const csp=[],js=[],fail=[];
  await c.route(/raw\.githubusercontent\.com\/.*owner\.json/,r=>r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(real)}));
  await c.route(/api\.github\.com\/repos\/erdeemmyy\/piyasa-app\/contents\/docs\/owner\.json/,r=>{api++;r.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:JSON.stringify(apiTaze?taze:real)})});
  await c.route(/ntfy\.sh/,r=>{ntfy++;r.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:'{"id":"test"}'})});
  const p=await c.newPage();const istek=[];p.on('request',q=>{if(/api\.github|owner\.json/.test(q.url()))istek.push(q.method()+' '+q.url().replace(/\?.*/,'').slice(-60))});p.on('console',m=>{if(m.type()==='error')istek.push('konsol: '+m.text().slice(0,140))});p.on('console',m=>{if(/Content Security Policy|CSP/i.test(m.text()))csp.push(m.text().slice(0,160))});p.on('pageerror',e=>js.push(e.message.slice(0,160)));p.on('requestfailed',q=>fail.push(q.url().slice(0,80)+' '+(q.failure()||{}).errorText));
  await p.goto('https://erdeemmyy.github.io/piyasa-app/?davet='+KOD+'&v='+Date.now());await p.waitForTimeout(7000);
  const apv=await p.evaluate(()=>APPV);
  const alan=await p.evaluate(()=>({g:!!document.getElementById('gate')&&!document.getElementById('gate').hidden,n:!!document.getElementById('g_n'),k:(document.getElementById('g_k')||{}).value?'dolu':'bos'}));
  console.log(' A',ad,'gate',JSON.stringify(await p.evaluate(()=>{const g=document.getElementById('gate');return g?{hidden:g.hidden,txt:g.innerText.slice(0,500),ids:[...g.querySelectorAll('[id],button')].map(e=>e.id||e.textContent.trim().slice(0,30))}:null})));
  if(await p.$('#g_burada')){await p.click('#g_burada');await p.waitForTimeout(2500)}
  const alan2=await p.evaluate(()=>({n:!!document.getElementById('g_n'),k:(document.getElementById('g_k')||{}).value?'dolu':'bos',ids:[...document.querySelectorAll('#gate [id]')].map(e=>e.id)}));console.log(' A',ad,'form',JSON.stringify(alan2));
  if(alan2.n)await p.fill('#g_n','Deneme Kullanici');
  await p.screenshot({path:`../kv/ss/227_${ad}_once.jpg`,type:'jpeg',quality:72});
  if(await p.$('#g_go'))await p.click('#g_go');else console.log(' A',ad,'g_go yok');await p.waitForTimeout(4000);
  const son=await p.evaluate(()=>({err:(document.getElementById('g_err')||{}).textContent||'',gate:!document.getElementById('gate')||document.getElementById('gate').hidden,member:!!localStorage.getItem('member')}));
  await p.screenshot({path:`../kv/ss/227_${ad}_sonra.jpg`,type:'jpeg',quality:72});
  console.log(' A',ad,'istekler',JSON.stringify(istek),'fn',await p.evaluate(()=>typeof loadOwnerTaze));console.log(' A',ad,'APPV',apv,'alan',JSON.stringify(alan),'sonuc',JSON.stringify(son),'api',api,'ntfy(yakalandı)',ntfy,'csp',JSON.stringify(csp),'js',JSON.stringify(js),'fail',JSON.stringify(fail.filter(x=>!/ntfy|google|finnhub|binance|tradingview/.test(x)).slice(0,4)));
  await c.close()}
for(const [x,y] of [[false,'eski_onbellek'],[true,'taze_api']]){try{await dene(x,y)}catch(e){console.log(' A',y,'HATA',String(e).slice(0,200))}}await b.close()})();
