// Davet kodu canlı sınaması: gerçek üyelik verisine yazmaz. raw owner.json = gerçek (eski önbellek gibi, test kodu yok),
// API owner.json = gerçek + sahte test kodu. ntfy.sh istekleri yakalanır, dışarı gitmez.
const pw=require('playwright');const fs=require('fs');const crypto=require('crypto');fs.mkdirSync('../kv/ss',{recursive:true});
const KOD='TESTKOD'+crypto.randomBytes(5).toString('hex').toUpperCase();
(async()=>{const b=await pw.webkit.launch();
async function dene(apiTaze,ad){const c=await b.newContext({...pw.devices['iPhone 13'],deviceScaleFactor:2});
  const real=await (await c.request.get('https://raw.githubusercontent.com/erdeemmyy/piyasa-app/main/docs/owner.json?x='+Date.now())).json();
  const h=crypto.createHash('sha256').update(real.topic+':'+('kod:'+KOD).toLowerCase()).digest().subarray(0,8).toString('hex');
  const taze=JSON.parse(JSON.stringify(real));taze.kodlar=[...(taze.kodlar||[]),h];taze.kodSon={...(taze.kodSon||{}),[h]:new Date(Date.now()+864e5).toISOString()};
  let api=0,ntfy=0;const csp=[],js=[],fail=[];
  await c.route(/raw\.githubusercontent\.com\/.*owner\.json/,r=>r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(real)}));
  await c.route(/api\.github\.com\/repos\/erdeemmyy\/piyasa-app\/contents\/docs\/owner\.json/,r=>{api++;r.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:JSON.stringify(apiTaze?taze:real)})});
  await c.route(/ntfy\.sh/,r=>{ntfy++;r.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:'{"id":"test"}'})});
  const p=await c.newPage();p.on('console',m=>{if(/Content Security Policy|CSP/i.test(m.text()))csp.push(m.text().slice(0,160))});p.on('pageerror',e=>js.push(e.message.slice(0,160)));p.on('requestfailed',q=>fail.push(q.url().slice(0,80)+' '+(q.failure()||{}).errorText));
  await p.goto('https://erdeemmyy.github.io/piyasa-app/?davet='+KOD+'&v='+Date.now());await p.waitForTimeout(7000);
  const apv=await p.evaluate(()=>APPV);
  const alan=await p.evaluate(()=>({g:!!document.getElementById('gate')&&!document.getElementById('gate').hidden,n:!!document.getElementById('g_n'),k:(document.getElementById('g_k')||{}).value?'dolu':'bos'}));
  if(alan.n)await p.fill('#g_n','Deneme Kullanici');
  await p.screenshot({path:`../kv/ss/227_${ad}_once.jpg`,type:'jpeg',quality:72});
  await p.click('#g_go');await p.waitForTimeout(4000);
  const son=await p.evaluate(()=>({err:(document.getElementById('g_err')||{}).textContent||'',gate:!document.getElementById('gate')||document.getElementById('gate').hidden,member:!!localStorage.getItem('member')}));
  await p.screenshot({path:`../kv/ss/227_${ad}_sonra.jpg`,type:'jpeg',quality:72});
  console.log(' A',ad,'APPV',apv,'alan',JSON.stringify(alan),'sonuc',JSON.stringify(son),'api',api,'ntfy(yakalandı)',ntfy,'csp',JSON.stringify(csp),'js',JSON.stringify(js),'fail',JSON.stringify(fail.filter(x=>!/ntfy|google|finnhub|binance|tradingview/.test(x)).slice(0,4)));
  await c.close()}
await dene(false,'eski_onbellek');await dene(true,'taze_api');await b.close()})();
