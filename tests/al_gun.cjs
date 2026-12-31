// #32 (erdem 30 Ara "32 ve 33ü yayına al"): İşlemler AL listesi ilk AL gününe göre. Sentetik takip verisiyle:
// üç ayrı gün + hafta sonu (Cuma → Pazartesi seansı), yeni AL olmayan gün, tekrarlı TUT (ilk AL günü değişmez), kapanıp yeniden AL (ayrı kayıt),
// aynı sembol iki vadede (karışmaz), eksik fiyat (—), +%10 ve −%10, H1/H2 sayımı (H2 tek isabet, sonradan stop isabeti silmez, açık sonuç paydada yok).
// Çalıştırma: node tests/al_gun.cjs
const fs=require('fs'),path=require('path'),http=require('http');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('ATLANDI: playwright yok, bu sınama çalışmadı (geçti sayılmaz)');process.exit(process.env.CI?1:0)}
const ROOT=path.join(__dirname,'..','docs');
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);fs.readFile(path.join(ROOT,u.endsWith('/')?u+'index.html':u),(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(0);
const K=(o)=>Object.assign({grp:'long',side:'LONG',name:'',sector:'Yazılım',tip:'Kırılım',entry:100,stop:90,t1:110,t2:120,rr:2,puan:50,giris:100,h1:false,cikis:null,durum:'acik',tavsiye:'TUT'},o);
const TAKIP={haftalik:{acik:[
  K({w:'haftalik',t:'AAA',giris_t:'2026-12-28',sinyal:'2026-12-28',tavsiye:'AL'}),           // bugünün AL'ı (Pzt 28 Ara seansı, hafta sonu + 25 Ara tatilinden sonra)
  K({w:'haftalik',t:'BBB',giris_t:'2026-12-24',sinyal:'2026-12-24'}),                         // Per 24 Ara: İzleme, tekrarlı TUT
  K({w:'haftalik',t:'CCC',giris_t:'2026-12-24',sinyal:'2026-12-24'}),
  K({w:'haftalik',t:'DDD',giris_t:'2026-12-23',sinyal:'2026-12-23',h1:true}),                 // açık ama H1 gördü → bilinen isabet
  K({w:'haftalik',t:'EEE',giris_t:'2026-12-22',sinyal:'2026-12-22'}),                         // fiyatı yok → —
  K({w:'haftalik',t:'FFF',giris_t:'2026-12-28',sinyal:'2026-12-28',tavsiye:'AL'}),           // kapanıp yeniden AL (eski kaydı geçmişte)
  K({w:'haftalik',t:'GGG',giris_t:'2026-12-18',sinyal:'2026-12-18',tavsiye:'KAPANDI',durum:'stop',cikis:90})],  // bugün kapandı → SAT satırı, İzleme'de yok
 gecmis:[K({w:'haftalik',t:'FFF',giris_t:'2026-12-18',sinyal:'2026-12-18',durum:'stop',cikis:90,tavsiye:'KAPANDI'}),
  K({w:'haftalik',t:'HHH',giris_t:'2026-12-18',sinyal:'2026-12-18',durum:'h2',h1:true,cikis:120,tavsiye:'KAPANDI'}),
  K({w:'haftalik',t:'III',giris_t:'2026-12-18',sinyal:'2026-12-18',durum:'stop',h1:true,cikis:90,tavsiye:'KAPANDI'}),
  K({w:'haftalik',t:'JJJ',giris:null,giris_t:null,sinyal:'2026-12-18',durum:'iptal',tavsiye:'KAPANDI'})],ozet:{n:0},sure:10},
 aylik:{acik:[K({w:'aylik',t:'AAA',giris_t:'2026-12-15',sinyal:'2026-12-15',entry:90,giris:90})],gecmis:[],ozet:{n:0},sure:60}};
(async()=>{const b=await chromium.launch(),PORT=srv.address().port,c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
  await pg.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"uzman"')});
  await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
  const r=await pg.evaluate(TK=>{const g=document.getElementById('gate');if(g)g.hidden=true;mktPhase=()=>'kapali';
    S={built:'2026-12-30T05:00Z',close_date:'2026-12-28',rows:[],macro:[],trades:{haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},takip:TK,longterm:{members:[]}};
    for(const k in ALL)delete ALL[k];for(const k in LIVE)delete LIVE[k];
    ({AAA:110,BBB:90,CCC:100,DDD:111,FFF:101,GGG:89}.__proto__,Object.entries({AAA:110,BBB:90,CCC:100,DDD:111,FFF:101,GGG:89})).forEach(([t,p])=>ALL[t]={t,close:p});TK.haftalik.acik.concat(TK.aylik.acik).forEach(x=>{if(ALL[x.t]){x.son=ALL[x.t].close;x.son_t='2026-12-28'}});
    side='long';go('haftalik');const V=document.getElementById('view'),secs=[...V.querySelectorAll('.sec')];
    const bugunBlok=[],izl=[];let cur=null;[...V.querySelectorAll('.sec,.row,.algk,.algun')].forEach(e=>{if(e.classList.contains('sec'))cur=/Bugünün/.test(e.textContent)?bugunBlok:izl;else if(e.classList.contains('row')&&cur===bugunBlok&&!e.closest('.algk'))bugunBlok.push(e.dataset.tr)});
    const gunler=[...V.querySelectorAll('.algk>summary,.algun')].map(x=>x.textContent.trim());
    const by=t=>{const e=[...V.querySelectorAll('.row')].find(x=>(x.dataset.tr||'').split('|')[1]===t);return e?(e.querySelector('.alby')||{}).textContent||'':null};
    const sat=[...V.querySelectorAll('.row')].filter(x=>/SAT/.test(x.textContent)).map(x=>x.dataset.tr.split('|')[1]);
    const izlT=[...V.querySelectorAll('.algk .row')].map(x=>x.dataset.tr.split('|')[1]);
    const oz=(V.querySelector('.alvoz')||{}).textContent||'',AAA=by('AAA'),BBB=by('BBB'),EEE=by('EEE'),BBBsek=/Yazılım/.test(([...V.querySelectorAll('.row')].find(x=>(x.dataset.tr||'').split('|')[1]==='BBB')||{}).textContent||'');
    go('aylik');const ay=document.getElementById('view').textContent;
    side='takip';go('haftalik');const tk=document.getElementById('view').textContent;side='long';
    return {secs:secs.map(x=>x.textContent),bugun:bugunBlok,gunler,izlT,sat,oz,AAA,BBB,EEE,BBBsek,ay,tk,listeFFF:izlT.filter(t=>t==='FFF').length}},TAKIP);
  const bt=r.bugun.map(x=>x.split('|')[1]);
  ok('Bugünün AL\'ları başlığında seans tarihi (28 Ara Pzt)',/Bugünün AL'ları.*28 Ara Pzt.*seansı/.test(r.secs[0]),r.secs[0]);
  ok('Bugünün AL\'ları yalnız 28 Ara ilk AL olanlar: AAA, FFF',bt.sort().join()==='AAA,FFF',bt.join());
  ok('İzleme gün gün, en yeni üstte (24 > 23 > 22 > 18 Ara); hafta sonu/tatil ayrı gün üretmez',r.gunler.length===4&&/^24 Ara/.test(r.gunler[0])&&/^23 Ara/.test(r.gunler[1])&&/^22 Ara/.test(r.gunler[2])&&/^18 Ara Cum/.test(r.gunler[3]),JSON.stringify(r.gunler));
  ok('Gün başlığında açık AL sayısı (24 Ara: 2)',/24 Ara.*2 açık AL/.test(r.gunler[0]),r.gunler[0]);
  ok('Kaybeden hisse gizlenmez (BBB −%10 İzleme\'de)',r.izlT.includes('BBB'),r.izlT.join());
  ok('Kapanan GGG İzleme\'de tekil satır değil, bugün SAT satırı',!r.izlT.includes('GGG')&&r.sat.includes('GGG'),JSON.stringify(r));
  ok('Kapanıp yeniden AL: FFF yeni kaydı bugünde bir kez, eski kaydı yalnız 18 Ara toplamında',r.listeFFF===0&&bt.filter(t=>t==='FFF').length===1,JSON.stringify(r.izlT));
  ok('18 Ara: açık AL yok, yalnız toplu sonuç; iptal paydada yok: 4 sonuç (FFF stop, HHH H2, III H1→stop, GGG stop) 2 isabet 1 H2',/18 Ara.*0 açık AL.*4 sonuç · 2 isabet \(%50\) · 1 H2/.test(r.gunler[3]),r.gunler[3]);
  ok('Açık ama H1 görmüş DDD isabet sayılır (23 Ara 1 sonuç 1 isabet)',/23 Ara.*1 sonuç · 1 isabet/.test(r.gunler[1]),r.gunler[1]);
  ok('Vade toplamı: 5 sonuç, 3 isabet, 1 H2',/Bilinen 5 sonuç: isabet 3 \(%60\), H2'ye ulaşan 1/.test(r.oz),r.oz);
  ok('+%10 satırı: AAA 100 → 110 · AL\'dan beri +10',/100,00 → 110,00/.test(r.AAA)&&/\+10/.test(r.AAA)&&/28 Ara Pzt kapanış/.test(r.AAA),r.AAA);
  ok('−%10 satırı: BBB 100 → 90 · −10',/100,00 → 90,00/.test(r.BBB)&&/-10|−10/.test(r.BBB),r.BBB);
  ok('Fiyatı AL fiyatının altına düşen satır bunu açıkça yazar (BBB), üstündeki yazmaz (AAA)',/AL fiyatının altında/.test(r.BBB)&&!/altında/.test(r.AAA),r.BBB+' | '+r.AAA);
  ok('Sektör satırda duruyor (BBB satırında Yazılım)',r.BBBsek,'');
  ok('Eksik fiyat: EEE → —',/100,00 → — /.test(r.EEE)&&/beri —/.test(r.EEE),r.EEE);
  ok('Aynı sembol iki vade: 2 aylıkta AAA ilk AL 15 Ara, 2 haftalık kayıtla karışmaz',/İlk AL 15 Ara/.test(r.ay)&&!/İlk AL 29 Ara/.test(r.ay),r.ay.slice(0,300));
  ok('Takip sekmesinde tekil "Listeden çıkanlar" yok, gün toplamı var',!/Listeden çıkanlar/.test(r.tk)&&/Sonuçlar · ilk AL gününe göre/.test(r.tk),'');
  // seans açıkken canlı fiyat yoksa uyarı, tarih bilinmiyorsa yazı
  const u=await pg.evaluate(()=>{mktPhase=()=>'acik';const a=alBy({t:'AAA',side:'LONG',giris:100,giris_t:'2026-12-28'});const n=alBy({t:'ZZZ',side:'LONG',giris:100});
    const sh=alBy({t:'AAA',side:'SHORT',giris:100,giris_t:'2026-12-28'});mktPhase=()=>'kapali';return {a,n,sh}});
  ok('Seans açık, canlı fiyat yok: eski fiyat uyarılı ve tarihli',/⚠/.test(u.a)&&/28 Ara Pzt kapanış/.test(u.a),u.a);
  ok('Tarih yoksa "Tarih bilinmiyor"',/Tarih bilinmiyor/.test(u.n),u.n);
  ok('SHORT\'ta yükseliş eksi işaretli (−10)',/-10|−10/.test(u.sh),u.sh);
  const v=await pg.evaluate(()=>{delete ALL['AAA'];const a=alBy({t:'AAA',side:'LONG',giris:100,giris_t:'2026-12-28',son:104,son_t:'2026-12-26'});ALL['AAA']={t:'AAA',close:110};return a.replace(/<[^>]+>/g,'')});
  ok('Özette kapanış yoksa takip kaydının son fiyatı kendi tarihiyle',/100,00 → 104,00/.test(v)&&/26 Ara.*kapanış/.test(v),v);
  // Sağlam oluşum · sınanmadı: AL değil, rozeti yok, sayıma girmez; günlük mum 2 haftada, haftalık mum 2 ayda (uzun hareket notu)
  const g=await pg.evaluate(()=>{S.saglam_tarama={gun:'2026-12-28',etiket:'sınanmadı',haftalik:[{t:'KKK',vade:'haftalik',aralik:'günlük',durum:'kırılmadı',direnc:52,bant_alti:48,fiyat:50,adr:4.2,etiket:'sınanmadı'},{t:'LLL',vade:'haftalik',aralik:'günlük',durum:'bugün kırdı',direnc:20,bant_alti:18,fiyat:20.5,adr:5,etiket:'sınanmadı'}],aylik:[{t:'MMM',vade:'aylik',aralik:'haftalık',durum:'kırılmadı',direnc:110,bant_alti:95,fiyat:100,adr:3.5,etiket:'sınanmadı'},{t:'NNN',vade:'aylik',aralik:'aylık',durum:'bu ay kırdı',direnc:50,bant_alti:40,fiyat:51,adr:3.1,etiket:'sınanmadı'}]};
    const txt=()=>document.getElementById('view').textContent,rows=()=>[...document.querySelectorAll('#view .row.sgl')];
    side='long';go('haftalik');const h={t:txt(),n:rows().length,rz:rows().some(r=>r.querySelector('.rz')),oz:(document.querySelector('#view .alvoz')||{}).textContent,k:(rows()[0]||{}).textContent||''};
    side='short';render();const sh=rows().length;side='long';go('aylik');const a={t:txt(),n:rows().length};S.saglam_tarama={gun:'2026-12-28',haftalik:[],aylik:[]};go('haftalik');const bos=txt();delete S.saglam_tarama;return {h,sh,a,bos}});
  ok('2 haftada sağlam oluşum bölümü: 2 satır, "bilgi · sınandı, mevcut kuraldan zayıf · AL değil", günlük mum',g.h.n===2&&/Sağlam oluşum · bilgi/.test(g.h.t)&&/Sınandı, mevcut AL kuralından zayıf/.test(g.h.t)&&/AL değil/.test(g.h.t)&&!/sınanmadı/.test(g.h.t)&&/günlük mum/.test(g.h.k),JSON.stringify(g.h).slice(0,300));
  ok('Sağlam oluşum satırında AL rozeti yok, durum yazılı (kırılmadı / bugün kırdı)',!g.h.rz&&/kırılmadı/.test(g.h.t)&&/bugün kırdı/.test(g.h.t),'');
  ok('Satırda direnç, bant altı, ADR',/Direnç\s*52,00/.test(g.h.k)&&/Bant altı\s*48,00/.test(g.h.k)&&/ADR\s*%4,2/.test(g.h.k),g.h.k);
  ok('Başarı sayımına girmez (vade toplamı aynı: 5 sonuç)',/Bilinen 5 sonuç/.test(g.h.oz),g.h.oz);
  ok('Short sekmesinde görünmez',g.sh===0,String(g.sh));
  ok('2 ayda haftalık ve aylık mum satırları (bu ay kırdı) + "2 aydan uzun sürebilir" notu; 2 haftada not yok',g.a.n===2&&/haftalık mum/.test(g.a.t)&&/aylık mum/.test(g.a.t)&&/bu ay kırdı/.test(g.a.t)&&/2 aydan uzun sürebilir/.test(g.a.t)&&!/2 aydan uzun/.test(g.h.t),'');
  ok('Liste boşsa bölüm yok',!/Sağlam oluşum/.test(g.bos),'');
  ok('sayfa hatası yok',!errs.length,errs.join(' | '));
  const days=await pg.evaluate(()=>{
    side='long';go('haftalik');
    const tabs=()=>[...document.querySelectorAll('#view .alDates [role=tab]')];
    const current=()=>tabs().find(t=>t.tabIndex===0)?.dataset.day;
    const visible=()=>[...document.querySelectorAll('#view .alDates [role=tabpanel]')].filter(p=>p.offsetWidth>0);
    const first=current();
    tabs()[1].click();
    const previous=visible().length===1&&visible()[0].textContent.includes('BBB')&&!visible()[0].textContent.includes('AAA');
    render();const redraw=current();
    go('aylik');const other=current();go('haftalik');const back=current();
    tabs()[1].dispatchEvent(new KeyboardEvent('keydown',{key:'Home'}));
    return {first,previous,redraw,other,back,home:current()}
  });
  ok('Bugün tek panel, tarih seçimi',days.first==='today'&&days.previous,JSON.stringify(days));
  ok('Yenileme ve vadeler bağımsız',days.redraw==='2026-12-24'&&days.other==='today'&&days.back===days.redraw,JSON.stringify(days));
  ok('Home ile bugün',days.home==='today');
  // #32 HUM: eski 40 günlük kayıt + seans sonrası fiyat. Kart taşmamalı.
  await pg.evaluate(TK=>{
    S.odak={acik:true,sure:60};S.takip=TK;
    const h=Object.assign({},TK.aylik.acik[0],{t:'HUM',sector:'Sağlık',giris:425.89,entry:425.89,stop:394.41,t1:455.53,t2:504.60,son:442.50,tavsiye:'AL'});
    TK.aylik.acik=[h];ALL.HUM={t:'HUM',close:442.5};side='long';go('aylik');
    document.querySelector('#view .alDates [role=tab]:nth-child(2)').click()
  },TAKIP);
  const card=pg.locator('#view .alCompact[data-tr="aylik|HUM|LONG"]').first();
  for(const width of [320,360,375,390,430]){
    await pg.setViewportSize({width,height:844});
    const result=await card.evaluate(e=>{
      const items=[...e.querySelectorAll('.alHead>*,.alLine>*,.alLevels>span')];
      const rect=items.map(x=>x.getBoundingClientRect());
      return e.offsetWidth>0&&e.scrollWidth<=e.clientWidth+1&&rect.every((a,i)=>rect.slice(i+1).every(b=>
        a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top))&&
        /425,89 → 442,50/.test(e.textContent)&&/\+3,90%/.test(e.textContent)&&
        !e.querySelector('.why,.px,.puan')&&e.querySelectorAll('.alLevels b').length===3
    });
    ok('HUM sade kart '+width+'px',result)
  }
  await pg.evaluate(()=>{LIVE.HUM={p:425.85,ts:Date.now()};paintQ.set('HUM',[442.50,425.85]);paint()});
  ok('Canlı fiyat ve toplam getiri birlikte değişir',/425,85/.test(await card.textContent())&&/-0,01%/.test(await card.textContent()));
  await pg.evaluate(()=>{LIVE.HUM={p:390,ts:Date.now()};paintQ.set('HUM',[425.85,390]);paint()});
  ok('Stop uyarısı korunur',/SAT/.test(await card.textContent()));
  // #34 telefon bulguları (30 Ara): gün seçicide kaydırma pencere değiştirmez; "AL fiyatının altında" görünür; taze canlı fiyatla (ABD, BIST, kripto) hata yok
  const cdp=await c.newCDPSession(pg);await cdp.send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5});await pg.setViewportSize({width:375,height:667});
  await pg.evaluate(TK=>{S.takip=JSON.parse(JSON.stringify(TK));const A=S.takip.haftalik.acik;
    A.push(Object.assign({},A[0],{t:'THYAO.IS',giris:300,entry:300,stop:270,t1:330,t2:360}),Object.assign({},A[0],{t:'BTC-USD',giris:90000,entry:90000,stop:81000,t1:99000,t2:108000}));
    ALL['THYAO.IS']={t:'THYAO.IS',close:310};ALL['BTC-USD']={t:'BTC-USD',close:95000};side='long';go('haftalik')},TAKIP);
  const kaydir=async(sel,dx)=>{const bb=await pg.locator(sel).first().boundingBox();const x=bb.x+bb.width/2,y=bb.y+Math.min(bb.height/2,20);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});for(let k=1;k<=8;k++)await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+dx*k/8,y}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await pg.waitForTimeout(350);return pg.evaluate(()=>view)};
  let v1=await kaydir('#view .alDates>[role=tablist]',-160);v1=v1==='haftalik'?await kaydir('#view .alDates>[role=tablist]',-160):v1;const v2=v1==='haftalik'?await kaydir('#view .alDates>[role=tablist]',160):v1;
  ok('Gün seçicide sola/sağa kaydırma pencere değiştirmez (ucunda da)',v1==='haftalik'&&v2==='haftalik',v1+' '+v2);
  const v3=await kaydir('#view .alvoz',-160);
  ok('Seçici dışında kaydırma yine pencere değiştirir (sınama boş geçmiyor)',v3!=='haftalik',v3);
  await pg.evaluate(()=>{side='long';go('haftalik');const t=[...document.querySelectorAll('#view .alDates [role=tab]')].find(x=>/24/.test(x.textContent));if(t)t.click()});
  const sr=await pg.evaluate(()=>{const row=document.querySelector('#view .alCompact[data-tr="haftalik|BBB|LONG"]');const e=row&&row.querySelector('.alSR');if(!e)return 'yok';const q=e.getBoundingClientRect(),r=row.getBoundingClientRect(),st=getComputedStyle(e);
    return q.width>40&&q.height>8&&q.left>=r.left-.5&&q.right<=r.right+.5&&q.top>=r.top&&q.bottom<=r.bottom&&(st.clipPath==='none'||!st.clipPath)&&st.position!=='absolute'?'tamam':JSON.stringify([q.left,q.right,q.width,r.left,r.right,st.clipPath,st.position])});
  ok('"AL fiyatının altında" kartın içinde görünür, kesilmez (375px)',sr==='tamam',sr);
  const tz=await pg.evaluate(()=>{mktPhase=()=>'acik';const n=Date.now();for(const [t,p] of [['AAA',111],['BBB',89],['THYAO.IS',305],['BTC-USD',96000]])LIVE[t]={p,ts:n-30000,pc:ALL[t].close};
    side='long';go('haftalik');const V=document.getElementById('view');const g=t=>(V.querySelector(`.alCompact[data-tr="haftalik|${t}|LONG"]`)||{}).textContent||'';
    return {aaa:/canlı/.test(g('AAA'))&&/111/.test(g('AAA')),bist:/canlı/.test(g('THYAO.IS')),kripto:/canlı/.test(g('BTC-USD'))}});
  ok('Taze canlı fiyatla ABD, BIST ve kripto kartları canlı fiyatı gösterir',tz.aaa&&tz.bist&&tz.kripto,JSON.stringify(tz));
  ok('#34 sınamasında sayfa hatası yok',!errs.length,errs.join(' | '));
  await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
