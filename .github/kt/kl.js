const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'||/Security Policy/i.test(m.text()))errs.push(m.text().slice(0,200))});
await p.addInitScript(()=>{localStorage.setItem('mkt',JSON.stringify('bist'))});
await p.goto('http://localhost:8765/',{waitUntil:'networkidle'});await p.waitForTimeout(2500);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
const ac=async()=>{await p.evaluate(()=>tvAc('THYAO.IS','d'));await p.waitForTimeout(4000)};
await ac();
console.log('KL canvas',await p.evaluate(()=>document.querySelectorAll('#tvfs canvas').length),'metin',await p.evaluate(()=>(document.getElementById('tvfs')||{}).innerText?.slice(0,160).replace(/\n/g,' ')));
await p.click('#klind').catch(e=>console.log('klind yok'));await p.waitForTimeout(500);
const rsi=await p.$('[data-ki="RSI"]');if(rsi){await rsi.check().catch(()=>rsi.click());await p.waitForTimeout(800)}
console.log('klInd',await p.evaluate(()=>localStorage.getItem('klInd')),'canvas',await p.evaluate(()=>document.querySelectorAll('#tvfs canvas').length));
await p.evaluate(()=>{const pn=document.getElementById('klpan');if(pn)pn.hidden=true});
const seg=await p.$('[data-kc="segment"]');if(seg){await p.evaluate(()=>{const pn=document.getElementById('klpan');if(pn)pn.hidden=false});await seg.click().catch(e=>console.log('seg click',e.message))}
const box=await (await p.$('#klw')).boundingBox();console.log('box',JSON.stringify(box));
await p.mouse.click(box.x+box.width*0.3,box.y+box.height*0.4);await p.waitForTimeout(300);await p.mouse.click(box.x+box.width*0.6,box.y+box.height*0.3);await p.waitForTimeout(800);
console.log('ciz',await p.evaluate(()=>localStorage.getItem('klCiz_THYAO.IS')));
await p.screenshot({path:'kl1.png'});
await p.click('#tvx');await p.waitForTimeout(500);await ac();
console.log('yeniden ciz',await p.evaluate(()=>localStorage.getItem('klCiz_THYAO.IS')?.length));await p.screenshot({path:'kl2.png'});
console.log('ERRS',JSON.stringify(errs.slice(0,10)));await b.close()})();
