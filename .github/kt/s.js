const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();
const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('abd'))});
await p.goto('https://erdeemmyy.github.io/piyasa-app/?x='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(3000);
console.log('APPV',await p.evaluate(()=>APPV+' '+APPN));
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
await p.locator('text=İşlemler').first().click();await p.waitForTimeout(1500);
await p.locator('[data-sub="opsiyon"]').first().click();await p.waitForTimeout(2500);
const say=()=>p.evaluate(()=>{const t=(document.querySelector('#ops')||{}).innerText||'';return {kontrat:(t.match(/1 kontrat: [\d.,]+\$/g)||[]).slice(0,10),not:(t.match(/(Bu fiyat|En yakın)[^\n]*/g)||[]).slice(0,3)}});
console.log('KUTULAR',await p.evaluate(()=>!!document.querySelector('#opsmin')+' '+!!document.querySelector('#opsmax')));
for(const [mn,mx] of [['300','1000'],['2000',''],['5000','100'],['0','50']]){await p.fill('#opsmin',mn);await p.fill('#opsmax',mx);await p.press('#opsmax','Enter');await p.waitForTimeout(800);
 const v=await p.evaluate(()=>[document.querySelector('#opsmin').value,document.querySelector('#opsmax').value]);console.log('ARALIK',mn,mx,'->',JSON.stringify(v),JSON.stringify(await say()))}
console.log('errs',JSON.stringify(errs.slice(0,6)));await b.close()})();
