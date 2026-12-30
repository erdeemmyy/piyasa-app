// Grafik çizimi varsayılan seçimi (30 Ara, erdem "kırılımda önce gösteriyor"; Teknik analiz 28e635db):
// güncel, kırılmamış dar bant / bayrak / fincan varsayılan olur, Altın kesişim gibi eski kırılımların önüne geçer; diğerleri listede kalır.
// Çalıştırma: node tests/ts_sira.cjs
const fs=require('fs'),path=require('path'),http=require('http');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('ATLANDI: playwright yok, bu sınama çalışmadı (geçti sayılmaz)');process.exit(process.env.CI?1:0)}
const ROOT=path.join(__dirname,'..','docs');
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);fs.readFile(path.join(ROOT,u.endsWith('/')?u+'index.html':u),(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(0);
(async()=>{const b=await chromium.launch(),pg=await b.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
  await pg.goto(`http://localhost:${srv.address().port}/index.html`);await pg.waitForTimeout(800);
  const r=await pg.evaluate(()=>{const sec=(L,w)=>{const T={liste:L};detail=w?{tsW:T}:{ts:T};const i=tsSec(T);detail=null;return L[i]&&(L[i].tur+':'+L[i].durum)};
    const K={tur:'kesisim',durum:'kırılım'},F=d=>({tur:'fincan',durum:d}),B=d=>({tur:'bayrak',durum:d}),D=d=>({tur:'dar',durum:d});
    return {lscc:sec([K,B('oluşuyor')]),uc:sec([K,F('oluşuyor'),D('oluşuyor'),B('oluşuyor')]),fb:sec([K,F('oluşuyor'),B('oluşuyor')]),
      eski:sec([{tur:'kama',durum:'kırılım'},K]),bk:sec([B('kırılım'),K]),hafta:sec([{tur:'ortalama',durum:'temas'},B('oluşuyor')],1),
      haftaEski:sec([{tur:'ortalama',durum:'temas'},{tur:'kama',durum:'kırılım'}],1),ad:typeof TSAD==='object'?TSAD['Dar bant (zirveye yakın)']:''}});
  ok('LSCC örneği: kırılmamış bayrak, eski Altın kesişimin önüne geçer',r.lscc==='bayrak:oluşuyor',r.lscc);
  ok('Üçü birden: dar bant > bayrak > fincan',r.uc==='dar:oluşuyor',r.uc);
  ok('Fincan + bayrak: bayrak önce',r.fb==='bayrak:oluşuyor',r.fb);
  ok('Bu üçü yoksa eski sıra aynı (kama kırılımı > kesişim)',r.eski==='kama:kırılım',r.eski);
  ok('Kırılmış bayrak eski sırayla (kesişimden önce)',r.bk==='bayrak:kırılım',r.bk);
  ok('Haftalık: kırılmamış bayrak, uzun ortalama temasının önüne geçer',r.hafta==='bayrak:oluşuyor',r.hafta);
  ok('Haftalık: bu üçü yoksa uzun ortalama teması önce (eski kural)',r.haftaEski==='ortalama:temas',r.haftaEski);
  ok('Dar bant İngilizce adı var',r.ad==='Tight range (near high)',String(r.ad));
  ok('sayfa hatası yok',!errs.length,errs.join(' | '));
  await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})();
