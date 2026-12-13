const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
for(const mk of ['bist','abd']){
await p.goto('http://localhost:8080/');await p.evaluate(m=>{localStorage.clear();localStorage.setItem('mkt',JSON.stringify(m))},mk);
await p.reload();await p.waitForTimeout(3000);
await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.remove()});
const oz=await p.locator('#view [data-goops]').count();
await p.click('#gear');await p.waitForTimeout(800);
const gi=await p.locator('#view button[data-goops]').count();
await p.locator('#view button[data-goops]').first().click();await p.waitForTimeout(2500);
const kart=await p.locator('#ops [data-opsekle]').count();
const t=(await p.locator('#ops').innerText()).slice(0,400).replace(/\n/g,' | ');
console.log(`MK=${mk} ozet_giris=${oz} ayar_giris=${gi} oneri_kart=${kart}\n${t}`);
await p.screenshot({path:`/tmp/o_${mk}.png`});
await p.click('#opsbk');await p.waitForTimeout(800);console.log('geri sonrasi h2:',await p.locator('#view h2,#view .sec').first().innerText().catch(()=>'?'));
}
console.log('hatalar',errs.slice(0,5));await b.close()})();
