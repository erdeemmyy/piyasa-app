// Gelişmiş grafik düğmesi (#tvgo) hisse sayfasında çıkıyor mu: main ve kol/tasarim karşılaştırması
const pw=require('playwright');(async()=>{const b=await pw[process.env.BR||'webkit'].launch();const c=await b.newContext({...pw.devices['iPhone 13']});
await c.route(/\/data\//,async r=>{const u=new (require('url').URL)(r.request().url());try{await r.fulfill({response:await r.fetch({url:process.env.LIVE+u.pathname.replace(/^\//,'')})})}catch(e){await r.abort()}});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"')});const p=await c.newPage();const E=[];p.on('pageerror',e=>E.push(e.message));p.on('console',m=>{if(m.type()==='error')E.push('console: '+m.text())});
await p.goto(process.env.URL);await p.waitForTimeout(3000);await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true;openStock('GOOGL')});
let v=false;try{await p.waitForSelector('#tvgo',{timeout:10000});v=true}catch(e){}
console.log(process.env.URL,'tvgo:',v,'chart canvas:',await p.evaluate(()=>document.querySelectorAll('#chart canvas').length),'hatalar:',E.slice(0,5).join(' | '));await b.close()})();
