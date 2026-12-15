const pw=require('playwright');const URL=process.env.URL||'http://localhost:8765/';(async()=>{const b=await pw[process.env.BR||'chromium'].launch();const c=await b.newContext({...pw.devices['iPhone 13']});
if(process.env.LIVE)await c.route(/\/data\//,async r=>{const u=new (require('url').URL)(r.request().url());try{await r.fulfill({response:await r.fetch({url:process.env.LIVE+u.pathname.replace(/^\//,'')})})}catch(e){await r.abort()}});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"uzman"')});const p=await c.newPage();const E=[];p.on('pageerror',e=>E.push(e.message));
await p.goto(URL);await p.waitForTimeout(2500);await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;go('draw')});await p.waitForTimeout(1500);
await p.tap('#dwpick');await p.waitForTimeout(500);await p.tap('#dwq');await p.keyboard.type('AMZ');await p.waitForTimeout(400);
const once=await p.evaluate(()=>({t:store.get('dwT')||document.querySelector('#dwpick b').innerText,odak:document.activeElement.id}));
await p.tap('#dwlist [data-pk]');await p.waitForTimeout(1500);
const sonra=await p.evaluate(()=>({hisse:document.querySelector('#dwpick b').innerText,panelAcik:!document.querySelector('#dwpanel').hidden,odak:document.activeElement.id||document.activeElement.tagName,kayma:typeof scY==='function'?scY():scrollY}));
console.log(URL,'önce',JSON.stringify(once),'sonra',JSON.stringify(sonra));
// Enter ile seçim
await p.tap('#dwpick');await p.waitForTimeout(400);await p.tap('#dwq');await p.keyboard.type('MSFT');await p.keyboard.press('Enter');await p.waitForTimeout(1500);
console.log('enter:',JSON.stringify(await p.evaluate(()=>({hisse:document.querySelector('#dwpick b').innerText,panelAcik:!document.querySelector('#dwpanel').hidden,odak:document.activeElement.id||document.activeElement.tagName}))));
// Özet arama: yaz, Enter → klavye iner; sonuca dokun → hisse sayfası, odak yok
await p.evaluate(()=>go('home'));await p.waitForTimeout(600);if(await p.$('#q')){await p.tap('#q');await p.keyboard.type('NVDA');await p.keyboard.press('Enter');await p.waitForTimeout(300);
console.log('özet enter odak:',await p.evaluate(()=>document.activeElement.id||document.activeElement.tagName));await p.tap('#q');await p.waitForTimeout(200);const r=await p.$('#sres [data-t],#sres [data-tr]');console.log('satır var',!!r);if(r){await r.evaluate(e=>e.click());await p.waitForTimeout(1200);console.log('özet seçim:',await p.evaluate(()=>({detay:!!detail,odak:document.activeElement.id||document.activeElement.tagName})))}}
console.log('E',E.join('|'));await b.close()})();
