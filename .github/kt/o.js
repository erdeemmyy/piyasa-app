const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
for(const mk of ['abd','bist','genel']){
await p.goto('http://localhost:8080/');await p.evaluate(m=>{localStorage.clear();localStorage.setItem('mkt',JSON.stringify(m))},mk);
await p.reload();await p.waitForTimeout(3500);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.remove()});
await p.click('#tabs button[data-v="trade"]');await p.waitForTimeout(1500);
const subs=await p.locator('.subtabs button').allInnerTexts();
console.log(`MK=${mk} alt sekmeler: ${subs.map(x=>x.replace(/\n/g,' ')).join(' / ')}`);
if(subs.some(x=>x.startsWith('Opsiyon'))){
 await p.click('.subtabs button[data-sub="opsiyon"]');await p.waitForTimeout(2500);
 const kart=await p.locator('#ops [data-opsekle]').count(),sub2=await p.locator('.subtabs button.on').innerText().catch(()=>'yok'),geri=await p.locator('#opsbk').count();
 console.log(`  opsiyon: kart=${kart} secili_alt=${sub2.replace(/\n/g,' ')} geri=${geri} trade_on=${await p.locator('#tabs button[data-v="trade"].on').count()}`);
 await p.locator('#ops [data-opsekle]').first().click();await p.waitForTimeout(500);
 console.log('  portfoye ekle sonrasi poz:',await p.evaluate(()=>JSON.parse(localStorage.getItem('opf')||'[]').length),'altsekme hala:',await p.locator('.subtabs').count());
 await p.screenshot({path:`/tmp/o_${mk}.png`});
 await p.click('#tabs button[data-v="home"]');await p.waitForTimeout(800);await p.click('#tabs button[data-v="trade"]');await p.waitForTimeout(1500);
 console.log('  tekrar islemler ->',await p.locator('.subtabs button.on').innerText().catch(()=>'?'));
}
await p.click('#gear');await p.waitForTimeout(800);await p.locator('#view button[data-goops]').first().click();await p.waitForTimeout(2000);
console.log(`  ayar->opsiyon kart=${await p.locator('#ops [data-opsekle]').count()} geri=${await p.locator('#opsbk').count()}`);
}
// BIST'e geçince tradeWin=opsiyon kalırsa
await p.evaluate(()=>{localStorage.setItem('mkt','"bist"');localStorage.setItem('tradeWin','"opsiyon"');localStorage.setItem('view2','"home"')});await p.reload();await p.waitForTimeout(3500);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.remove()});await p.click('#tabs button[data-v="trade"]');await p.waitForTimeout(1500);
console.log('BIST tradeWin=opsiyon ->',await p.locator('.subtabs button.on').innerText().catch(()=>'?'),'ops var mi',await p.locator('#ops').count());
console.log('hatalar',errs.slice(0,5));await b.close()})();
// 2
