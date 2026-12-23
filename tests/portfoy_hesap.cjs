// Portföy hesap sınaması (denetim #19). Çalıştırma: node tests/portfoy_hesap.cjs
// 1) Birim: docs/app.js içindeki PF-HESAP bloğu (kzYuz, pfKZ, pfFiyat, pfToplam, pfPara) ayrı çalıştırılır.
// 2) Tarayıcı (playwright chromium): tick sıra dışı eski fiyatı yazmaz; Portföy kartı ve toplamı eksik/eski fiyatı işaretler.
const fs=require('fs'),path=require('path'),http=require('http');
const SRC=fs.readFileSync(path.join(__dirname,'..','docs','app.js'),'utf8');
const blk=SRC.slice(SRC.indexOf('// ==== PF-HESAP başla'),SRC.indexOf('// ==== PF-HESAP bit'));
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
const ortam=(LIVE={},ALL={},faz='acik',loc='tr-TR')=>new Function('LIVE','ALL','mktPhase','bL','LOC','pfCur',blk+';return{pfD8,pfBol,kzYuz,pfKZ,pfKZk,pfFiyat,pfFiyatNot,pfPara,pfToplam,pfBp}')(LIVE,ALL,()=>faz,(a,b)=>a,loc,t=>/\.IS$/.test(t)?'₺':'$');
const H=ortam();
// yuvarlama ve bölme
ok('yarım sıfırdan uzağa (+)',H.pfBol(5n,10n)===1n&&H.pfBol(4n,10n)===0n);
ok('yarım sıfırdan uzağa (−)',H.pfBol(-5n,10n)===-1n&&H.pfBol(-4n,10n)===0n);
ok('sıfıra bölme null',H.pfBol(1n,0n)===null);
ok('ondalık dönüşüm 0,1+0,2 tam',H.pfD8(0.1)+H.pfD8(0.2)===H.pfD8(0.3));
ok('geçersiz girdi null',[null,undefined,'',NaN,Infinity,'abc',true,1e16].every(v=>H.pfD8(v)===null));
// yüzde
ok('LONG 100→80 = −%20',H.kzYuz('LONG',100,80)===-20);
ok('SHORT 100→80 = +%20 (giriş tutarına göre, Uzman ile aynı)',H.kzYuz('SHORT',100,80)===20);
ok('SHORT 100→125 = −%25',H.kzYuz('SHORT',100,125)===-25);
ok('yüzde 2 hane, yarım yukarı: 3→3,0001 bp',H.kzYuz('LONG',3,3.00015)===0.01);
ok('giriş 0 / eksi / fiyat yok → null',[H.kzYuz('LONG',0,5),H.kzYuz('LONG',-1,5),H.kzYuz('LONG',5,null),H.kzYuz('LONG',5,0)].every(v=>v===null));
// tutar (kuruş)
let k=H.pfKZ({entry:19.51,qty:7,side:'LONG'},21.95);
ok('kuruş tam: 7×19,51=136,57 maliyet, +17,08 kz',k.maliyet===13657n&&k.kz===1708n&&k.deger===15365n,JSON.stringify(k,(a,b)=>typeof b==='bigint'?String(b):b));
k=H.pfKZ({entry:100,qty:10,side:'SHORT'},80);ok('SHORT tutar +200,00, %+20',k.kz===20000n&&k.yuzde_bp===2000n);
k=H.pfKZ({entry:0.00001234,qty:1000000,side:'LONG'},0.00001300);ok('kripto küçük fiyat: 12,34 → 13,00',k.maliyet===1234n&&k.kz===66n);
k=H.pfKZ({entry:3.335,qty:1,side:'LONG'},3.345);ok('kuruş yuvarlama 0,01',k.kz===1n&&k.maliyet===334n);
k=H.pfKZ({entry:100,qty:null},90);ok('adet yok: tutar null, yüzde var',k.maliyet===null&&k.kz===null&&k.yuzde_bp===-1000n);
k=H.pfKZ({entry:100,qty:5},null);ok('fiyat yok: eksik, kz null, maliyet var',k.eksik&&k.kz===null&&k.maliyet===50000n&&k.yuzde_bp===null);
k=H.pfKZ({entry:0,qty:5},10);ok('giriş 0: hepsi null',k.maliyet===null&&k.yuzde_bp===null);
ok('kapanan pozisyon (çıkış fiyatı)',H.pfKZk({entry:50,exit:55,qty:2}).kz===1000n);
// para metni
ok('para metni TR',H.pfPara(123456n,'$',true)==='+1.234,56 $'&&H.pfPara(-5n)==='−0,05'&&H.pfPara(null)==='—',H.pfPara(123456n,'$',true));
ok('para metni EN',ortam({},{},'acik','en-US').pfPara(123456n)==='1,234.56');
// fiyat kaynağı
const now=Date.now();
let F=ortam({A:{p:99,ts:now}},{A:{close:80}}).pfFiyat('A');ok('canlı fiyat güncel',F.p===99&&F.kaynak==='canli'&&F.guncel);
F=ortam({},{A:{close:80}}).pfFiyat('A');ok('canlı yok → son kapanış, güncel değil (girişe düşmez)',F.p===80&&F.kaynak==='kapanis'&&!F.guncel);
F=ortam({},{}).pfFiyat('A');ok('kapanış da yok → fiyat yok',F.p===null&&F.kaynak==='yok');
F=ortam({A:{p:99,ts:now-30*60e3}},{},'acik').pfFiyat('A');ok('piyasa açık, 30 dk eski canlı → güncel değil',F.p===99&&!F.guncel);
F=ortam({A:{p:99,ts:now-30*60e3}},{},'kapali').pfFiyat('A');ok('piyasa kapalı, eski canlı → güncel',F.guncel);
// toplam
const T=ortam({A:{p:110,ts:now}},{B:{close:50}}).pfToplam([{t:'A',entry:100,qty:1},{t:'B',entry:40,qty:2},{t:'C',entry:10,qty:3},{t:'D',entry:10}]);
ok('toplam: fiyatsız dışarıda ve sayılı, eski fiyat sayılı',T.$.n===3&&T.$.yok===1&&T.$.eski===1&&T.$.maliyet===18000n&&T.$.kz===3000n&&T.$.yuzde_bp===1667n,JSON.stringify(T,(a,b)=>typeof b==='bigint'?String(b):b));
// ---- tarayıcı ----
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('playwright yok: tarayıcı sınaması atlandı');process.exit(fail?1:0)}
const ROOT=path.join(__dirname,'..','docs'),PORT=8900+Math.floor(Math.random()*90);
const srv=http.createServer((q,r)=>{let f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(PORT);
(async()=>{const b=await chromium.launch();const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844}});const pg=await c.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.route(/finnhub|ntfy\.sh|api\.github|yahoo|binance|tradingview/,r=>r.abort());await pg.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('ghtok','"x"')});
 await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1500);
 const r=await pg.evaluate(()=>{const g=document.getElementById('gate');if(g)g.hidden=true;
  S={built:'x',trades:{haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},longterm:{members:[]},macro:[],takip:{}};
  window.mktPhase=()=>'acik';const o={};let n=0;const pc0=window.pfCheck;
  LIVE={};tick('ZZ1',80,2000);tick('ZZ1',99,1000);o.sira=LIVE.ZZ1.p;
  tick('ZZ1',81,3000);o.yeni=LIVE.ZZ1.p;
  ALL.AAA={t:'AAA',close:80};ALL.SSS={t:'SSS',close:120};delete LIVE.AAA;
  store.set('pf',[{id:'a',t:'AAA',kind:'serbest',entry:100,qty:1,date:'2026-12-18'},{id:'s',t:'SSS',kind:'serbest',side:'SHORT',entry:100,qty:1,date:'2026-12-18'},{id:'y',t:'YOKK',kind:'serbest',entry:10,qty:1,date:'2026-12-18'}]);
  LIVE.SSS={p:80,ts:Date.now()};go('port');const t=document.getElementById('pfl').innerText;o.txt=t;return o});
 ok('eski zaman damgalı fiyat yeninin üstüne yazılmaz',r.sira===80,r.sira);ok('daha yeni fiyat yazılır',r.yeni===81);
 ok('canlı yoksa kart son kapanış 80 ve "güncel değil" (100/%0 değil)',/80,00[\s\S]*son kapanış · güncel değil[\s\S]*[−-]20,00%/.test(r.txt),r.txt.slice(0,400));
 ok('SHORT 100→80 kart +%20',/SSS[\s\S]*?\+20,00%/.test(r.txt));
 ok('fiyatsız pozisyon "Fiyat yok", toplam uyarısı',/Fiyat yok/.test(r.txt)&&/1 pozisyonun fiyatı yok, toplama girmedi/.test(r.txt)&&/1 pozisyonun fiyatı güncel değil/.test(r.txt));
 ok('sayfa hatası yok',!errs.filter(e=>!/null/.test(e)).length,errs.join(' | '));
 await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
