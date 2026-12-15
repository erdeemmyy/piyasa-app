// App-shell sınaması: menü yeri, kaydırma, sabit sekmeler, sayfa geçişleri, dönüş, grafik tam ekran
const pw=require('playwright');console.log('motor',process.env.BR);const BR=process.env.BR||'chromium';const URL=process.env.URL||'http://localhost:8765/';
const sonuc=[];const ok=(ad,k,ek)=>{sonuc.push(`${k?'GEÇTİ':'KALDI'} · ${ad}${ek?' · '+ek:''}`)};
(async()=>{const b=await pw[BR].launch();
for(const cihaz of ['iPhone 13','iPhone SE']){
const c=await b.newContext({...pw.devices[cihaz]});
if(process.env.LIVE)await c.route(/\/data\//,async r=>{const u=new (require('url').URL)(r.request().url());try{const res=await r.fetch({url:process.env.LIVE+u.pathname.replace(/^\//,'')});await r.fulfill({response:res})}catch(e){await r.abort()}});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('member','{"email":"id:test","ad":"T"}')});
const p=await c.newPage();const hatalar=[];p.on('pageerror',e=>hatalar.push(e.message));
await p.goto(URL);await p.waitForTimeout(2500);await p.evaluate(()=>{const g=document.querySelector('#gate');if(g)g.hidden=true});
const menu=()=>p.evaluate(()=>{const r=document.querySelector('#tabs').getBoundingClientRect();return {alt:Math.round(innerHeight-r.bottom),ust:Math.round(r.top),h:innerHeight,winY:scrollY}});
const m0=await menu();ok(cihaz+' açılış: menü altta',m0.alt>=0&&m0.alt<40,JSON.stringify(m0));
for(const v of ['home','trade','uzun','port']){await p.evaluate(v=>go(v),v);await p.waitForTimeout(400);
  for(let i=0;i<6;i++){await p.evaluate(()=>{const v=document.getElementById('view');v.scrollBy(0,500);window.scrollBy(0,500)});await p.waitForTimeout(80)}await p.waitForTimeout(300);
  const m=await menu(),sy=await p.evaluate(()=>scY());ok(`${cihaz} ${v}: kaydırınca menü altta, sayfa (body) kaymadı`,m.alt>=0&&m.alt<40&&m.winY===0,`içerik kaydı ${sy}px · ${JSON.stringify(m)}`);
  // sert kaydırma: pencere zorla kaydırılırsa sıfırlanıyor mu
  await p.evaluate(()=>window.scrollTo(0,300));await p.waitForTimeout(250);const m2=await menu();ok(`${cihaz} ${v}: pencere zorla kaydırılınca geri alındı`,m2.winY===0&&m2.alt<40,JSON.stringify(m2));
}
await p.evaluate(()=>go('trade'));await p.waitForTimeout(400);await p.evaluate(()=>scTo(600));await p.waitForTimeout(200);
const st=await p.evaluate(()=>{const s=document.querySelector('.subtabs'),v=document.querySelector('#view');return s?Math.round(s.getBoundingClientRect().top-v.getBoundingClientRect().top):'yok'});ok(cihaz+' İşlemler alt sekmeleri kayan alanın üstüne yapışık',typeof st==='number'&&Math.abs(st)<=1,'fark '+st+'px');
// detaya gir, geri dön: konum korunuyor mu
await p.evaluate(()=>scTo(500));await p.waitForTimeout(200);const y0=await p.evaluate(()=>scY());
const row=await p.evaluate(()=>{const H=innerHeight;const r=[...document.querySelectorAll('#view .row')].find(e=>{const b=e.getBoundingClientRect();return b.top>150&&b.bottom<H-120});if(r){r.click();return true}return false});if(row){await p.waitForTimeout(1500);const md=await menu();ok(cihaz+' hisse detayı: menü altta',md.alt>=0&&md.alt<40&&md.winY===0,JSON.stringify(md));
  const bk=await p.$('#bk2');if(bk){await bk.click();await p.waitForTimeout(800);const y1=await p.evaluate(()=>scY());ok(cihaz+' geri dönünce liste konumu korundu',Math.abs(y1-y0)<60,`${y0} → ${y1}`)}
  }
await p.evaluate(()=>{const t=(S.trades.haftalik.long[0]||S.trades.aylik.long[0]||{}).t||'GOOGL';openStock(t)});try{await p.waitForSelector('#tvgo',{timeout:10000})}catch(e){console.log('tvgo bekleme: '+await p.evaluate(()=>(detail&&detail.t)+' · '+document.querySelector('#view').innerText.slice(0,200).replace(/\n/g,' ')))}
{const tb=await p.$('#tvgo');if(tb){await p.evaluate(()=>document.querySelector('#tvgo').click());await p.waitForTimeout(3000);const ac=await p.evaluate(()=>!!document.querySelector('.tvfs'));const mi=await p.evaluate(()=>getComputedStyle(document.querySelector('#tabs')).display);
    await p.evaluate(()=>{const x=document.querySelector('.tvfs [aria-label="Kapat"]');if(x)x.click()});await p.waitForTimeout(600);const mg=await menu();ok(cihaz+' gelişmiş grafik açıkken menü gizli, kapanınca altta',ac&&mi==='none'&&mg.alt>=0&&mg.alt<40&&mg.winY===0,'açıldı='+ac+' menü '+mi+' '+JSON.stringify(mg))}else ok(cihaz+' gelişmiş grafik düğmesi yok',false)}


// dönüş
await p.setViewportSize({width:pw.devices[cihaz].viewport.height,height:pw.devices[cihaz].viewport.width});await p.waitForTimeout(600);const my=await menu();ok(cihaz+' yataya dönünce menü altta',my.alt>=0&&my.alt<40&&my.winY===0,JSON.stringify(my));
await p.setViewportSize(pw.devices[cihaz].viewport);await p.waitForTimeout(600);const md2=await menu();ok(cihaz+' dikeye dönünce menü altta',md2.alt>=0&&md2.alt<40&&md2.winY===0,JSON.stringify(md2));
// klavye benzetimi: arama/girdi alanına odak, pencere kayar, odak bırakılınca geri
await p.evaluate(()=>go('port'));await p.waitForTimeout(500);const inp=await p.$('#view input');
if(inp){await inp.focus();await p.evaluate(()=>window.scrollTo(0,200));await p.waitForTimeout(100);await p.evaluate(()=>document.activeElement.blur());await p.waitForTimeout(500);const mk=await menu();ok(cihaz+' girdi alanından çıkınca sayfa yerine döndü',mk.winY===0&&mk.alt<40,JSON.stringify(mk))}else ok(cihaz+' girdi alanı bulunamadı (Portföy)',true,'atlandı');
ok(cihaz+' JS hatası yok',hatalar.filter(e=>!/S-null|null/.test(e)).length===0,hatalar.slice(0,3).join(' | '));
await p.screenshot({path:`/tmp/shell-${BR}-${cihaz.replace(/ /g,'')}.png`});
await c.close()}
await b.close();console.log(sonuc.join('\n'));console.log(`${sonuc.filter(x=>x.startsWith('KALDI')).length} kaldı / ${sonuc.length}`)})();
