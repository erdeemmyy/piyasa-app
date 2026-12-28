// Eski sembol fiyatı (ChatGPT #19, 8159922714): ilk yüklemede LIVE boşken fiyat dosyasında 24 saatlik XYZ=80 kaydı var, 85 alt alarmı kurulu.
// Beklenen: seans içinde alarm tetiklenmez, bildirim gitmez, liste fiyatı 80 olmaz; hisse sayfasında "son fiyat kaydı 80 · tarih · eski" görünür.
// Karşı sınama: aynı kayıt 2 dk önceki zamanla gelirse alarm tetiklenir (kontrol gerçekten çalışıyor). Kripto eşiği 15 dk, ABD 30 dk.
// Çalıştırma: node tests/fiyat_eski.cjs
const fs=require('fs'),path=require('path'),http=require('http');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('ATLANDI: playwright yok, bu sınama çalışmadı (geçti sayılmaz)');process.exit(process.env.CI?1:0)}
const ROOT=path.join(__dirname,'..','docs');
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);fs.readFile(path.join(ROOT,u.endsWith('/')?u+'index.html':u),(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(0);
(async()=>{const b=await chromium.launch(),PORT=srv.address().port;
  const calis=async(ad,sem,yasDk,beklenAlarm,mk='abd')=>{
    const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
    await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
    await pg.addInitScript(([m,t])=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('mod','"uzman"');localStorage.setItem('notif','true');
      localStorage.setItem('pfal',JSON.stringify([{id:'a1',t,p:85,yon:'alt'}]))},[mk,sem]);
    await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
    const o=await pg.evaluate(([t,yas])=>{const g=document.getElementById('gate');if(g)g.hidden=true;window.__bild=[];notify=(a,m)=>window.__bild.push(a+' '+m);mktPhase=()=>'acik';
      S=S||{built:'x',rows:[],macro:[],trades:{},takip:{}};for(const k in LIVE)delete LIVE[k];
      const ts=Math.floor(Date.now()/1000)-yas*60;qApply(t,[80,90,ts]);
      return {hit:!!(PFAL()[0]||{}).hit,bild:window.__bild.length,fiyat:price(t,100),live:!!LIVE[t],eski:typeof QESKI!=='undefined'&&!!QESKI[t]}},[sem,yasDk]);
    ok(`${ad}: alarm ${beklenAlarm?'tetiklenir':'tetiklenmez'}`,o.hit===beklenAlarm&&(o.bild>0)===beklenAlarm,JSON.stringify(o));
    if(!beklenAlarm){ok(`${ad}: liste fiyatı 80 değil, kayıt eski olarak tutuluyor`,o.fiyat!==80&&!o.live&&o.eski,JSON.stringify(o));
      await pg.evaluate(t=>openStock(t),sem);await pg.waitForTimeout(400);
      const h=await pg.evaluate(()=>(document.querySelector('#dh .qeski')||{}).textContent||'');
      ok(`${ad}: hisse sayfasında tarihli "son fiyat kaydı"`,/son fiyat kaydı/.test(h)&&/80/.test(h)&&/eski/.test(h),h)}
    ok(`${ad}: sayfa hatası yok`,!errs.length,errs.join(' | '));await c.close()};
  await calis('ABD 24 saatlik kayıt','XYZ',24*60,false);
  await calis('ABD 31 dk eski','XYZ',31,false);
  await calis('ABD 2 dk taze (karşı sınama)','XYZ',2,true);
  await calis('Kripto 16 dk eski','XYZ-USD',16,false,'kripto');
  await calis('Kripto 10 dk taze','XYZ-USD',10,true,'kripto');
  // 8161549972: açılış kontrolü son kapanışla alarm tetiklememeli (seans açık), taze fiyat gelince tetiklemeli; seans kapalıyken eski kural.
  const acilis=async(ad,acik)=>{
    const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
    await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
    await pg.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"uzman"');localStorage.setItem('notif','true');
      localStorage.setItem('pfal',JSON.stringify([{id:'a1',t:'XYZ',p:85,yon:'alt'}]))});
    await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
    const o=await pg.evaluate(ac=>{const g=document.getElementById('gate');if(g)g.hidden=true;window.__bild=[];notify=(a,m)=>window.__bild.push(a+' '+m);mktPhase=()=>ac?'acik':'kapali';
      for(const k in LIVE)delete LIVE[k];ALL['XYZ']=Object.assign(ALL['XYZ']||{},{close:80});
      const al=PFAL();al[0].hit=undefined;delete al[0].hit;store.set('pfal',al);
      acilisPf();const once={hit:!!(PFAL()[0]||{}).hit,bild:window.__bild.length,kapanis:price('XYZ')};
      qApply('XYZ',[80,90,Math.floor(Date.now()/1000)-60]);
      return {once,sonra:{hit:!!(PFAL()[0]||{}).hit,bild:window.__bild.length}}},acik);
    if(acik){ok(`${ad}: açılışta son kapanış 80 alarmı tetiklemez`,o.once.kapanis===80&&!o.once.hit&&!o.once.bild,JSON.stringify(o));
      ok(`${ad}: taze fiyat gelince yeniden değerlendirilir ve tetikler`,o.sonra.hit&&o.sonra.bild>0,JSON.stringify(o))}
    else ok(`${ad}: seans kapalıyken son fiyatla değerlendirilir (eski kural)`,o.once.hit&&o.once.bild>0,JSON.stringify(o));
    ok(`${ad}: sayfa hatası yok`,!errs.length,errs.join(' | '));await c.close()};
  await acilis('Açılış, seans açık',true);
  await acilis('Açılış, seans kapalı',false);
  // 8163107610 + 8164649440: pozisyon kaydında maliyet hiçbir zaman fiyat sayılmaz. Seans açık: taze LIVE beklenir. Seans kapalı: LIVE, yoksa kapanış; ikisi de yoksa ertelenir.
  const kayit=async(ad,acik,kapanis=null,beklen=false)=>{
    const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
    await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
    await pg.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"uzman"');localStorage.setItem('notif','true');
      localStorage.setItem('pfal',JSON.stringify([{id:'a1',t:'XYZ',p:85,yon:'alt'}]))});
    await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
    await pg.evaluate(([ac,kap])=>{const g=document.getElementById('gate');if(g)g.hidden=true;window.__bild=[];notify=(a,m)=>window.__bild.push(a+' '+m);mktPhase=()=>ac?'acik':'kapali';
      for(const k in LIVE)delete LIVE[k];if(ALL['XYZ'])delete ALL['XYZ'];if(kap!=null)ALL['XYZ']={close:kap};S=S||{built:'x',rows:[],macro:[],trades:{},takip:{},longterm:{members:[]}};pfEdit={};go('pfedit')},[acik,kapanis]);
    await pg.waitForTimeout(300);
    await pg.fill('#f_t','XYZ');await pg.fill('#f_entry','80');await pg.fill('#f_qty','1');
    await pg.evaluate(()=>document.getElementById('pfsave').click());await pg.waitForTimeout(500);
    const o=await pg.evaluate(()=>{const once={kayit:PF().some(x=>x.t==='XYZ'),hit:!!(PFAL()[0]||{}).hit,bild:window.__bild.filter(x=>/85/.test(x)).length,fiyat:price('XYZ',80)};
      qApply('XYZ',[80,90,Math.floor(Date.now()/1000)-60]);return {once,sonra:{hit:!!(PFAL()[0]||{}).hit,bild:window.__bild.filter(x=>/85/.test(x)).length}}});
    ok(`${ad}: pozisyon kaydedildi`,o.once.kayit,JSON.stringify(o));
    if(acik){ok(`${ad}: kayıtta maliyet 80 alarmı tetiklemez`,!o.once.hit&&!o.once.bild,JSON.stringify(o));
      ok(`${ad}: taze fiyat gelince değerlendirilir ve tetikler`,o.sonra.hit&&o.sonra.bild>0,JSON.stringify(o))}
    else ok(`${ad}: maliyet 80 fiyat sayılmaz; alarm ${beklen?'kapanışla tetiklenir':'tetiklenmez'}`,o.once.hit===beklen&&(o.once.bild>0)===beklen,JSON.stringify(o));
    ok(`${ad}: sayfa hatası yok`,!errs.length,errs.join(' | '));await c.close()};
  await kayit('Kayıt, seans açık',true);
  await kayit('Kayıt, seans kapalı, kapanış 100',false,100,false);
  await kayit('Kayıt, seans kapalı, kapanış yok (ertelenir)',false,null,false);
  await kayit('Kayıt, seans kapalı, kapanış 80 (karşı sınama)',false,80,true);
  // 8166162016: bilinen son kapanıştan eski kotasyon (seans kapalı) alarm/hedef/portföyde kullanılmaz, daha yeni kapanış geçerli. Tick ve kayıt yolu.
  const kapEski=async(ad,yol,yasDk,beklen)=>{
    const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
    await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
    await pg.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"uzman"');localStorage.setItem('notif','true');
      localStorage.setItem('pfal',JSON.stringify([{id:'a1',t:'XYZ',p:85,yon:'alt'}]))});
    await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
    await pg.evaluate(([yol,yas])=>{const g=document.getElementById('gate');if(g)g.hidden=true;window.__bild=[];notify=(a,m)=>window.__bild.push(a+' '+m);mktPhase=()=>'kapali';
      S=S||{built:'x',rows:[],macro:[],trades:{},takip:{},longterm:{members:[]}};const now=Date.now();
      S.close_date=new Date(now-24*3600e3).toISOString().slice(0,10);S.built=new Date(now-3600e3).toISOString().slice(0,16)+'Z';delete S.kapGun;delete S.kapBlt;
      for(const k in LIVE)delete LIVE[k];for(const k in QESKI)delete QESKI[k];ALL['XYZ']={close:100};
      if(yol==='kayit'){if(yas==null)tick('XYZ',80,0,90,'q');else LIVE['XYZ']={p:80,ts:now-yas*60e3,qf:1};pfEdit={};go('pfedit')}},[yol,yasDk]);
    let o;
    if(yol==='kayit'){await pg.waitForTimeout(300);await pg.fill('#f_t','XYZ');await pg.fill('#f_entry','90');await pg.fill('#f_qty','1');
      await pg.evaluate(()=>document.getElementById('pfsave').click());await pg.waitForTimeout(500)}
    o=await pg.evaluate(([yol,yas])=>{if(yol==='tick')qApply('XYZ',[80,90,yas==null?0:Math.floor(Date.now()/1000)-yas*60]);if(yol==='ws')tick('XYZ',80,undefined);if(yol==='bin')tick('XYZ',80,0,undefined,'b');
      return {hit:!!(PFAL()[0]||{}).hit,bild:window.__bild.filter(x=>/85/.test(x)).length,fiyat:price('XYZ'),live:LIVE['XYZ']?LIVE['XYZ'].p:null,eski:!!QESKI['XYZ']}},[yol,yasDk]);
    ok(`${ad}: alarm ${beklen?'tetiklenir':'tetiklenmez'}`,o.hit===beklen&&(o.bild>0)===beklen,JSON.stringify(o));
    if(!beklen)ok(`${ad}: geçerli fiyat kapanış 100`,o.fiyat===100&&(yol==='kayit'||(o.live==null&&o.eski)),JSON.stringify(o));
    ok(`${ad}: sayfa hatası yok`,!errs.length,errs.join(' | '));await c.close()};
  await kapEski('Tick, kotasyon 48 saat eski, kapanış 100','tick',48*60,false);
  await kapEski('Tick, kotasyon 10 dk önce, kapanıştan yeni (karşı sınama)','tick',10,true);
  await kapEski('Kayıt, LIVE 48 saat eski 80, kapanış 100','kayit',48*60,false);
  await kapEski('Kayıt, LIVE 10 dk önce 80 (karşı sınama)','kayit',10,true);
  // 8167591290: damgasız kotasyon seans kapalıyken kapanışın yerine geçmez (q dosyası v[2] yok, Finnhub WS d.t yok, damgasız kaynak) ve kayıtta da alarm vermez.
  await kapEski('Tick, damgasız q kaydı 80, kapanış 100','tick',null,false);
  await kapEski('Tick, damgasız WS fiyatı 80, kapanış 100','ws',null,false);
  await kapEski('Tick, damgasız Binance fiyatı 80, kapanış 100','bin',null,false);
  await kapEski('Kayıt, önce damgasız 80 geldi, kapanış 100','kayit',null,false);
  await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
