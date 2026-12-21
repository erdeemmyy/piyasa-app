// Basit mod + takip kartı fiyat/kâr-zarar sınaması (denetim #19, Tasarım). Çalıştırma: node tests/basit_portfoy.cjs
// Basit "Aldıklarım" ve Uzman Portföy aynı fiyatı (pfFiyat) ve aynı yüzdeyi (kzYuz) göstermeli; canlı fiyat yoksa girişe düşülmez.
// Dip/tepe kartı: "Tam pozisyon" yalnız ağırlık %100 iken; motor etiketi pz[4] varsa o kullanılır.
const fs=require('fs'),path=require('path'),http=require('http');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('playwright yok: sınama atlandı');process.exit(0)}
const ROOT=path.join(__dirname,'..','docs'),PORT=8800+Math.floor(Math.random()*90);
const srv=http.createServer((q,r)=>{let f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(PORT);
(async()=>{const b=await chromium.launch();const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}});const pg=await c.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.route(/finnhub|ntfy\.sh|api\.github|yahoo|binance|tradingview/,r=>r.abort());await pg.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"basit"')});
 await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1500);
 const r=await pg.evaluate(()=>{const g=document.getElementById('gate');if(g)g.hidden=true;
  S={built:'x',trades:{haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},longterm:{members:[]},macro:[],takip:{}};window.mktPhase=()=>'acik';
  ALL.AAA={t:'AAA',close:80};ALL.SSS={t:'SSS',close:120};LIVE={};LIVE.SSS={p:80,ts:Date.now()};
  store.set('pf',[{id:'a',t:'AAA',kind:'serbest',entry:100,qty:1,date:'2026-12-18'},{id:'s',t:'SSS',kind:'serbest',side:'SHORT',entry:100,qty:1,date:'2026-12-18'},{id:'y',t:'YOKK',kind:'serbest',entry:10,qty:1,date:'2026-12-18'}]);
  const T=h=>{const d=document.createElement('div');d.innerHTML=h;return d.innerText.replace(/\s+/g,' ')};const o={};
  o.basit=T(bsAldik());
  S.takip={haftalik:{acik:[{t:'CCC',w:'haftalik',side:'LONG',durum:'acik',tavsiye:'TUT',entry:50,giris:50,giris_t:'2026-12-15',stop:45,t1:56,t2:62,acildi:'2026-12-14',bitis:'2027-01-01',son:52}]}};o.tk=T(bsAldik());
  o.tkL=T(takipRow({t:'AAA',w:'haftalik',side:'LONG',durum:'acik',tavsiye:'TUT',entry:100,giris:100,giris_t:'2026-12-10',stop:90,t1:120,t2:140,acildi:'2026-12-09',bitis:'2027-02-01',son:80}));
  o.tkS=T(takipRow({t:'SSS',w:'haftalik',side:'SHORT',durum:'acik',tavsiye:'TUT',entry:100,giris:100,giris_t:'2026-12-10',stop:130,t1:70,t2:60,acildi:'2026-12-09',bitis:'2027-02-01',son:80}));
  const par={a:.3,b:.5,c:.5};o.d1=T(dtPoz([0.6,'dip_al',false,false],par));o.d2=T(dtPoz([0.6,'dip_al',false,false,'tepe_dusus'],par));o.d3=T(dtPoz([1,'dip_al',false,false],par));o.d4=T(dtPoz([1,'tam',false,false,'tam'],par));
  return o});
 const kart=(t)=>{const i=r.basit.indexOf(t);return i<0?'':r.basit.slice(i,i+120)};
 ok('Basit: canlı yoksa son kapanış 80 ve −%20 (100 ve %0 değil)',/^AAA ?80,00 \$ −%20,0/.test(kart('AAA')),kart('AAA'));
 ok('Basit: "son kapanış · güncel değil" işareti',/son kapanış · güncel değil/.test(kart('AAA')),kart('AAA'));
 ok('Basit: SHORT 100→80 +%20 (Uzman ile aynı; +%25 değil)',/\+%20/.test(kart('SSS'))&&!/%25/.test(kart('SSS')),kart('SSS'));
 ok('Basit: fiyatsız pozisyon "Fiyat yok", girişe düşmez',/^YOKK ?Fiyat yok/.test(kart('YOKK'))&&!/fiyat yok Fiyat yok/i.test(kart('YOKK')),kart('YOKK'));
 ok('Takip LONG 100→80: girişe göre −%20',/girişe göre -20,00%/.test(r.tkL),r.tkL.slice(0,300));
 ok('Takip SHORT 100→80: +%20 (+%25 değil)',/girişe göre \+20,00%/.test(r.tkS),r.tkS.slice(0,300));
 ok('Dip/tepe eski kayıt w=%60: "Tam pozisyon" yazmaz, %60 yazar',!/Tam pozisyon/.test(r.d1)&&/%60 yatırımda/.test(r.d1),r.d1);
 ok('Dip/tepe motor etiketi pz[4] kullanılır',/%60 yatırımda/.test(r.d2)&&/50 günlük ortalamanın altında/.test(r.d2),r.d2);
 ok('Dip/tepe w=%100, uyarı yok: Tam pozisyon',/Tam pozisyon/.test(r.d3)&&/Tam pozisyon/.test(r.d4));
 ok('Basit takip TUT kartı: giriş, zarar kes, 1. ve 2. hedef görünür',/CCC[\s\S]*Elinde tut[\s\S]*Giriş ?50,00 ?Zarar kes ?45,00 ?1\. hedef ?56,00 ?2\. hedef ?62,00/.test(r.tk),r.tk.slice(r.tk.indexOf('CCC'),r.tk.indexOf('CCC')+300));
 ok('sayfa hatası yok',!errs.filter(e=>!/null/.test(e)).length,errs.join(' | '));
 await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
