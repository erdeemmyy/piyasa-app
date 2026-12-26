// Kişiye özel portföy aracı (kol/portfoy-araci). Sekme: view==='arac' · window.paHTML() / window.paBind().
// Veri: data/portfoy_araci.json (engine/portfoy_araci/veri.py). Dağılım kuralı ve geçmiş rakamlar engine/portfoy_araci/sinama.py sınamasından (erdem onayı 15 Ara 2026).
// Kullanıcının girdiği para ve cevaplar yalnız bu telefonda (localStorage 'pa') kalır; sunucuya gönderilmez.
(function(){
let PJ=null,PP=null;
const es=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const EN=()=>window.LANG==='en',L=(a,b)=>EN()?b:a;
const st={get:(k,d)=>{try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
const nf=(x,d)=>x==null||isNaN(x)?'—':Number(x).toLocaleString(EN()?'en-US':'tr-TR',{minimumFractionDigits:d,maximumFractionDigits:d});
const yz=(x,d)=>x==null?'—':(x<0?'−':'')+(EN()?nf(Math.abs(x),d)+'%':'%'+nf(Math.abs(x),d));
const kod=t=>String(t).replace(/\.IS$/,'');
const PB={abd:'$',bist:'₺'},para=(x,pz)=>pz==='bist'?nf(x,0)+' ₺':nf(x,0)+' $';
const fy=(t,p)=>typeof price==='function'?(price(t,p)||p):p;

// --- para kuralı (erdem 18 Ara 2026): parasal hesapta kayan nokta yok ---
// Tutarlar tamsayı alt birimde tutulur: kuruş (₺) ve cent ($). Çarpma/bölme BigInt ile yapılır.
// Yuvarlama: oranla bölüştürmede ROUND_HALF_EVEN (banker's rounding); bölüştürmede artan kuruş en büyük paya yazılır, paylar toplamı girilen tutara tam eşittir.
// Kur çevirisi ve adet hesabı AŞAĞI yuvarlanır (eldeki paradan fazlası harcanmaz); artan kuruş mevduat/nakit kalemine yazılır.
// Fiyat 2 hane (cent/kuruş), kur 4 hane (1/10000) tamsayıya half-even çevrilir. Kur ya da fiyat yok, sıfır, negatif ya da NaN ise o kalem alınmaz.
const BI=BigInt,UST=10n**14n;   // üst sınır: 1 trilyon ₺/$ (alt birimde 10^14); Number güvenli aralığının içinde
// a/b, half-even. a,b tamsayı (Number ya da BigInt), b>0; sonuç Number.
function bolHE(a,b){a=BI(a);b=BI(b);if(b<=0n)throw new Error('bolHE: b<=0');let q=a/b,r=a%b;if(r<0n){q-=1n;r+=b}const r2=2n*r;if(r2>b||(r2===b&&(q&1n)))q+=1n;return Number(q)}
// a/b, aşağı (taban). a>=0, b>0.
function bolAs(a,b){a=BI(a);b=BI(b);if(b<=0n)throw new Error('bolAs: b<=0');let q=a/b;if(a%b<0n)q-=1n;return Number(q)}
// ondalık metni alt birime: '1234.565' → hane=2 → 123456 (half-even). Geçersizse null.
function metinAlt(t,hane){t=String(t).trim();if(!/^\d+(\.\d+)?$/.test(t))return null;const [a,b='']=t.split('.'),k=(b+'0'.repeat(hane+1)).slice(0,hane+1),geri=b.length>hane+1&&/[1-9]/.test(b.slice(hane+1));
  let v=BI(a)*10n**BI(hane)+BI(k.slice(0,hane)||'0');const d=+k[hane];if(d>5||(d===5&&(geri||(v&1n))))v+=1n;return v>UST*100n?null:Number(v)}
// sayı (JSON fiyat/kur) → alt birim; >0 değilse null
function sayiAlt(x,hane){if(typeof x!=='number'||!isFinite(x)||x<=0)return null;let t=String(x);if(/e/i.test(t))t=x.toFixed(12);const v=metinAlt(t,hane);return v>0?v:null}
// kullanıcı girişi ('500.000', '10.000,50', '1250.5') → alt birim (kuruş/cent). Boş/negatif/geçersiz → 0, çok büyük → -1.
// Dile göre okunur (19 Ara, denetim: EN'de "1,250" 1,25 okunuyordu; kutuya yazılan "10,000" yeniden okununca 10 oluyordu).
// TR: nokta binlik, virgül ondalık (500.000 · 10.000,50 · 1250,5; tek nokta ve 3'lü grup değilse ondalık: 1250.5).
// EN: virgül binlik, nokta ondalık (500,000 · 10,000.50 · 1250.5; tek virgül ve 3'lü grup değilse ondalık: 1250,5).
// Kendi dilinde geçersizse (ör. TR'de 1,250.50) öteki dilin kuralı denenir; kendi dilinde geçerli olan (TR'de 1,250 = 1,25) değiştirilmez.
// İkisinde de geçersiz (birden çok ondalık işareti, karışık gruplama) → 0; boş/negatif → 0; çok büyük → -1.
function girisAlt(s,en){en=en==null?EN():en;const v=girisDil(s,en);return v===0&&/\d/.test(String(s||''))&&!/-/.test(String(s))?girisDil(s,!en):v}
function girisDil(s,en){s=String(s==null?'':s).trim();if(!s||/-/.test(s))return 0;s=s.replace(/[^\d,.]/g,'');if(!s)return 0;
  const B=en?',':'.',O=en?'.':',',bs=s.split(B).length-1,os=s.split(O).length-1,grup=new RegExp('^\\d{1,3}(\\'+B+'\\d{3})+$');
  if(os>1)return 0;
  if(os===1){const [t,k]=s.split(O);if(bs&&!grup.test(t))return 0;s=t.split(B).join('')+'.'+k}
  else if(bs){if(grup.test(s))s=s.split(B).join('');else if(bs===1)s=s.replace(B,'.');else return 0}
  const v=metinAlt(s,2);if(v==null)return /^\d/.test(s)&&s.replace(/\..*/,'').length>13?-1:0;return v>0?v:0}
// pay bölüştürme: toplam T (alt birim), ağırlıklar {k: tamsayı}; artan kuruş en büyük ağırlıklıya. Toplam = T.
function bolustur(T,W){const k=Object.keys(W).filter(a=>W[a]>0),S=k.reduce((s,a)=>s+W[a],0),o={};if(!T||!S){k.forEach(a=>o[a]=0);return o}
  const en=k.reduce((m,a)=>W[a]>W[m]?a:m,k[0]);let top=0;k.forEach(a=>{if(a!==en){o[a]=bolHE(BI(T)*BI(W[a]),S);top+=o[a]}});o[en]=T-top;return o}
const altG=v=>v==null?null:v/100;   // yalnız ekranda göstermek için (nf)
// giriş kutusuna geri yazılan tutar: kuruş varsa 2 hane, yoksa tam; girisAlt ile geri okununca aynı alt birimi verir
const gAlt=v=>nf(v/100,v%100?2:0);

// --- sorular ---
const SURE=[['s1',L('1 yıldan az','Under 1 year'),20],['s2',L('1–3 yıl','1–3 years'),40],['s3',L('3–5 yıl','3–5 years'),60],['s4',L('5–10 yıl','5–10 years'),80],['s5',L('10+ yıl','10+ years'),100]];
const DUS=[['d1','%10',20,10],['d2','%20',60,20],['d3','%30',80,30],['d4',L('%40 ve üstü','40% or more'),100,null]];
const BEK=[[5,'%5'],[10,'%10'],[15,'%15'],[20,'%20+']];
const SEK=[['teknoloji',L('Teknoloji','Technology')],['saglik',L('Sağlık','Health')],['enerji',L('Enerji','Energy')],['finans',L('Finans','Financials')],['sanayi',L('Sanayi','Industrials')],['tuketim',L('Tüketim','Consumer')],['iletisim',L('İletişim','Communication')],['hammadde',L('Hammadde','Materials')],['gayrimenkul',L('Gayrimenkul','Real estate')],['kamu',L('Kamu hizmeti','Utilities')]];
const sekAd=k=>(SEK.find(x=>x[0]===k)||[0,L('Diğer','Other')])[1];
const ST=()=>Object.assign({sure:'s3',dus:'d2',bek:10,hisse:true,fon:false,alan:[],para:{},goster:false,mod:'',paraTL:0},st.get('pa',{}));
const kaydet=x=>st.set('pa',x);
// kendim akışı tutarı: x.paraA[pz] alt birim (kuruş/cent). Eski kayıt x.para[pz] (ana birim) bir kez çevrilir.
const paraAlt=(x,pz)=>{const a=(x.paraA||{})[pz];if(Number.isSafeInteger(a)&&a>0)return a;const e=(x.para||{})[pz];return sayiAlt(+e,2)||0};
const paraA=(v,pz)=>para(altG(v),pz);
const pzlar=()=>(MK==='abd'||MK==='bist')?[MK]:['abd','bist'];   // kendim (5 soru) akışı; modlar her piyasada tek sayfa
function pzSec(){const a=pzlar();let p=st.get('paPz','abd');if(!a.includes(p))p=a[0];return p}
function yukle(){if(PJ||PP)return;PP=fetch('data/portfoy_araci.json?'+(S?S.built:'')).then(r=>r.ok?r.json():null).catch(()=>null).then(j=>{PJ=j||{yok:1};PP=null;if(view==='arac'&&!detail)render(true);else{if(document.getElementById('uvk'))uvYenile();if(typeof agParaYenile==='function')agParaYenile()}})}

// --- hesap ---
// Uzun vade listesinden eşit tutarlı hisse seçimi (tamsayı alt birim: ABD cent, BIST kuruş). tekP: bu paya ayrılan tutar.
// En az 3, en çok 10 hisse; tutar büyüdükçe sayı artar (ABD ~300 $, BIST ~5.000 ₺ başına bir hisse). Adet aşağı yuvarlanır; artanla en düşük tutarlıya birer adet eklenir.
// Denetim #8 (20 Ara): canlı fiyatı stop'un altına inmiş liste hissesi seçilmez (uzun vade kuralı bir sonraki analizde onu listeden çıkarır).
// Stop'a eşit fiyat da STOP sayılır (uzun vade ltStatus ile aynı: p <= stop). st verilirse o stop kullanılır.
function stopAlti(s,st0){const px=sayiAlt(fy(s.t,s.px),2),st=sayiAlt(+(st0??s.stop),2);return !!(px&&st&&px<=st)}
function hisseSec(pz,tekP,alan,not){const P=PJ||{},Ham=((P.liste||{})[pz]||[]),Sa=Ham.filter(s=>stopAlti(s)),Lst=Ham.filter(s=>!stopAlti(s)).map(s=>Object.assign({},s,{pxA:sayiAlt(fy(s.t,s.px),2)})).filter(s=>s.pxA);
  if(Sa.length)not.push(L(`Stop seviyesine ya da altına inen ${Sa.map(s=>kod(s.t)).join(', ')} seçilmedi.`,`${Sa.map(s=>kod(s.t)).join(', ')} hit or fell below stop and was skipped.`));let C=alan&&alan.length?Lst.filter(s=>alan.includes(s.sek)):Lst;
  if(alan&&alan.length&&!C.length){C=Lst;not.push(L('Seçtiğin alanlarda Uzun vade listesinde hisse yok; tüm liste kullanıldı.','No long-term list stocks in the chosen sectors; the whole list was used.'))}
  else if(alan&&alan.length&&C.length<3)not.push(L(`Seçtiğin alanlarda listede ${C.length} hisse var; hisse payı bu kadar hisseye bölündü.`,`Only ${C.length} list stocks in the chosen sectors.`));
  if(!C.length||!(tekP>0)){if(!C.length)not.push(pz==='abd'?L('ABD uzun vade listesi şu an boş; bu pay nakitte bekler.','The US long-term list is empty; this share stays in cash.'):L('BIST uzun vade listesi şu an boş; bu pay nakitte bekler.','The BIST long-term list is empty; this share stays in cash.'));return {K:[],art:tekP>0?tekP:0}}
  const min=pz==='bist'?500000:30000,N=Math.min(10,C.length,Math.max(3,Math.floor(tekP/min))),her=bolAs(tekP,N);
  const kalem=(s,n,bin,ks)=>({g:'hisse',pz,t:s.t,ad:s.ad,sek:s.sek,px:altG(s.pxA),pxA:s.pxA,nBin:bin,n,kesir:ks,tut:ks?bolAs(BI(bin)*BI(s.pxA),1000):n*s.pxA,kademe:s.kademe,stop:s.stop,hedef:s.hedef||[]});
  // ABD: listenin ilk N hissesi; payından pahalı olan kesirli adet (binde bir hassasiyet, aşağı yuvarlanır). BIST: pahalı hisse atlanır (BIST'te kesirli adet yok).
  const tam=pz==='abd'?C.slice(0,N):C.filter(s=>s.pxA<=her);
  let K;
  if(pz==='abd'&&tam.some(s=>s.pxA>her)){
    not.push(L('Payından pahalı hisselerde adet kesirli (ondalık). Kesirli ABD hissesi alınabilen aracı kurumlarda geçerli.','Shares pricier than their slot are fractional (brokers that offer fractional US shares).'));
    K=tam.map(s=>{if(s.pxA>her){const bin=bolAs(BI(her)*1000n,s.pxA);return kalem(s,bin/1000,bin,true)}const n=bolAs(her,s.pxA);return kalem(s,n,n*1000,false)})}
  else{K=tam.slice(0,N).map(s=>{const n=bolAs(her,s.pxA);return kalem(s,n,n*1000,false)});
    if(K.length<3)not.push(L(`Bu tutarla listeden ${K.length} hisseye tam adet alınabiliyor.`,`Only ${K.length} list stocks can be bought in whole shares with this amount.`))}
  let art=tekP-K.reduce((a,k)=>a+k.tut,0);
  for(let i=0;i<500;i++){const k=K.filter(k=>!k.kesir&&k.pxA<=art).sort((a,b)=>a.tut-b.tut)[0];if(!k)break;k.n++;k.nBin+=1000;k.tut+=k.pxA;art-=k.pxA}
  return {K:K.filter(k=>k.nBin>0),art}}
// Hisse payı = süre ve düşüş cevabının küçüğü. ABD: kalan %90 tahvil (IEF) + %10 nakit (SGOV); piyasa kuralı "Çık" iken hisse payı tahvile.
// BIST: herkese hisse %40, altın %60 (erdem kararı 15 Ara 2026); süre/düşüş cevabı BIST'te payı değiştirmez, düşüş sınırı uyarısı yine çalışır.
function hesap(x,pz){
  const P=PJ||{},sv=(SURE.find(s=>s[0]===x.sure)||SURE[2])[2],dv=(DUS.find(s=>s[0]===x.dus)||DUS[1])[2];let h=Math.min(sv,dv);
  if(pz==='bist')h=40;   // erdem kararı 15 Ara 17:17 TR: BIST'te herkese %40 hisse / %60 altın (2005-2026 en çok kazandıran karışım)
  const m=paraAlt(x,pz),cik=pz==='abd'&&P.kural&&P.kural.cik;
  const pay=pz==='abd'?{hisse:h,tahvil:(100-h)*0.9,nakit:(100-h)*0.1}:{hisse:h,altin:100-h};   // yalnız ekranda yüzde
  const pr=((P.profil||{})[pz]||{})[h]||null;
  const o={h,pay,pr,m,cik,kalemler:[],not:[]};if(!m)return o;
  // binde ağırlık: ABD hisse h*10, tahvil (100-h)*9, nakit (100-h)*1; BIST hisse h*10, altın (100-h)*10
  const B=pz==='abd'?bolustur(m,{hisse:h*10,tahvil:(100-h)*9,nakit:100-h}):bolustur(m,{hisse:h*10,altin:(100-h)*10});
  const hp=B.hisse||0;let kalan=0;
  const hisseP=cik?0:hp,fonP=x.fon&&x.hisse?bolAs(hisseP,2):x.fon?hisseP:0,tekP=hisseP-fonP;
  if(fonP>0){if(pz==='abd'){const px=sayiAlt(fy('SPY',(P.fon||{}).SPY),2),n=px?bolAs(fonP,px):0;o.kalemler.push({g:'hisse',t:'SPY',ad:L('S&P 500 endeks fonu','S&P 500 index fund'),px:altG(px),pxA:px,n,nBin:n*1000,tut:n*(px||0)});kalan+=fonP-n*(px||0)}
    else o.kalemler.push({g:'hisse',t:'',ad:L('BIST 100 endeks fonu (borsa yatırım fonu)','BIST 100 index fund (ETF)'),tut:fonP})}
  if(tekP>0){const r=hisseSec(pz,tekP,x.alan,o.not);r.K.forEach(k=>o.kalemler.push(k));kalan+=r.art}
  if(pz==='abd'){const tp=(B.tahvil||0)+(cik?hp:0),ipx=sayiAlt((P.fon||{}).IEF,2),n=ipx?bolAs(tp,ipx):0;
    if(!ipx)o.not.push(L('Tahvil fonu fiyatı yok; tahvil payı şimdilik nakitte.','No bond fund price; the bond share stays in cash for now.'));
    o.kalemler.push({g:'tahvil',t:'IEF',ad:L('ABD orta vade devlet tahvili fonu','US intermediate Treasury fund'),px:altG(ipx),pxA:ipx,n,nBin:n*1000,tut:n*(ipx||0)});kalan+=tp-n*(ipx||0);
    o.kalemler.push({g:'nakit',t:'SGOV',ad:L('Kısa vade hazine bonosu fonu ya da nakit','Short-term T-bill fund or cash'),tut:(B.nakit||0)+kalan})}
  else{const ap=(B.altin||0)+kalan,g=sayiAlt((P.fon||{}).gram_altin_tl,2);o.kalemler.push({g:'altin',t:'',ad:L('Altın (gram altın ya da altın fonu)','Gold (gram gold or gold fund)'),tut:ap,mg:g?bolAs(BI(ap)*1000n,g):null})}
  o.kalemler=o.kalemler.filter(k=>k.tut>0||k.nBin>0);
  return o}
// beklenti karşılanmıyorsa: geçmişte beklentiyi karşılayan en küçük düşüşlü dağılım
function bekNot(x,pz,o){if(!o.pr)return'';const pr=(PJ.profil||{})[pz]||{},b=+x.bek;if(o.pr.yillik>=b)return'';
  const ok=Object.entries(pr).filter(([k,v])=>v.yillik>=b).sort((a,c)=>c[1].en_buyuk_dusus-a[1].en_buyuk_dusus)[0];
  const dg=k=>pz==='abd'?L(`hisse %${k}`,`${k}% stocks`):L(`BIST %${k} / altın %${100-k}`,`BIST ${k}% / gold ${100-k}%`);
  if(ok)return L(`Beklentin yıllık %${b}. Bu dağılım geçmişte yıllık ${yz(o.pr.yillik,1)} getirdi. ${yz(ok[1].yillik,1)} için ${dg(ok[0])} ve ${yz(ok[1].en_buyuk_dusus,0)} düşüşe dayanmak gerekirdi.`,`You expect ${b}% a year. This mix returned ${nf(o.pr.yillik,1)}% a year. ${nf(ok[1].yillik,1)}% needed ${dg(ok[0])} and a ${nf(-ok[1].en_buyuk_dusus,0)}% drawdown.`);
  const en=Object.entries(pr).sort((a,c)=>c[1].yillik-a[1].yillik)[0];
  return L(`Beklentin yıllık %${b}. Geçmişte hiçbir dağılım buna ulaşmadı; en yüksek ${yz(en[1].yillik,1)} (${dg(en[0])}, en büyük düşüş ${yz(en[1].en_buyuk_dusus,0)}).`,`You expect ${b}% a year. No mix reached it; the highest was ${nf(en[1].yillik,1)}% (${dg(en[0])}, max drawdown ${nf(-en[1].en_buyuk_dusus,0)}%).`)}

// --- görünüm ---
const altSatir=(k,pb)=>[k.ad&&k.ad!==kod(k.t)&&k.ad!==k.t?es(k.ad):'',k.sek?sekAd(k.sek):'',k.px?nf(k.px,2)+' '+pb:''].filter(Boolean).join(' · ');
const chip=(on,attr,txt)=>`<button class="chip ${on?'on':''}" ${attr} style="margin:0 6px 6px 0">${txt}</button>`;
const wrap=s=>`<div style="display:flex;flex-wrap:wrap">${s}</div>`;
function soruHTML(x,pz){const pb=PB[pz];
  return `<div class="card"><b>1 · ${L('Ne kadar para yatıracaksın?','How much will you invest?')}</b><input id="pa_m" inputmode="decimal" placeholder="${pz==='bist'?'100000':'10000'}" value="${paraAlt(x,pz)?gAlt(paraAlt(x,pz)):''}" style="margin:8px 0 4px"><div class="note" style="margin:0">${L(`Tutar ${pb} cinsinden. Bu bilgi yalnız bu telefonda kalır.`,`Amount in ${pb}. Stays on this phone only.`)}</div></div>
  <div class="card"><b>2 · ${L('Bu parayı ne kadar süre bekletebilirsin?','How long can you leave this money invested?')}</b><div style="margin-top:8px">${wrap(SURE.map(s=>chip(x.sure===s[0],`data-pas="${s[0]}"`,s[1])).join(''))}</div></div>
  <div class="card"><b>3 · ${L('Paran bir dönem en çok ne kadar düşerse satmadan beklersin?','What is the largest drop you would sit through without selling?')}</b><div style="margin-top:8px">${wrap(DUS.map(s=>chip(x.dus===s[0],`data-pad="${s[0]}"`,s[1])).join(''))}</div></div>
  <div class="card"><b>4 · ${L('Yıllık ne kadar getiri bekliyorsun?','What yearly return do you expect?')}</b><div style="margin-top:8px">${wrap(BEK.map(s=>chip(+x.bek===s[0],`data-pab="${s[0]}"`,s[1])).join(''))}</div></div>
  <div class="card"><b>5 · ${L('Hisse payını nasıl kuralım?','How should the stock share be built?')}</b> <small class="mt">${L('birden çok seçilebilir','multiple choice')}</small><div style="margin-top:8px">${wrap(chip(x.hisse,'data-pat="hisse"',L('Uzun vade listesinden hisseler','Stocks from the long-term list'))+chip(x.fon,'data-pat="fon"',pz==='abd'?L('Endeks fonu (SPY)','Index fund (SPY)'):L('BIST 100 endeks fonu','BIST 100 index fund')))}</div>
  ${x.hisse?`<div class="note" style="margin:4px 0 6px">${L('Alan (boş bırakırsan hepsi):','Sectors (empty = all):')}</div>${wrap(SEK.filter(([k])=>((PJ&&PJ.liste&&PJ.liste[pz])||[]).some(s=>s.sek===k)).map(([k,a])=>chip(x.alan.includes(k),`data-paa="${k}"`,a)).join(''))}`:''}</div>
  <button class="btn" id="pa_hes">${L('Portföyü hesapla','Build portfolio')}</button>`}
function sonucHTML(x,pz){const o=hesap(x,pz);lastO=o;const P=PJ,pb=PB[pz],sv=(SURE.find(s=>s[0]===x.sure)||[])[1],dv=(DUS.find(s=>s[0]===x.dus)||[])[1];
  const RN={hisse:'var(--b,#2962FF)',tahvil:'#7A5AF8',nakit:'#6b7280',altin:'#C9A227'},AD={hisse:L('Hisse','Stocks'),tahvil:L('Tahvil','Bonds'),nakit:L('Nakit','Cash'),altin:L('Altın','Gold')};
  const pay=Object.entries(o.pay).filter(([,v])=>v>0);
  let h=`<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><small class="mt">${es(sv)} · ${L('en çok','max')} ${es(dv)} ${L('düşüş','drop')} · ${paraA(o.m,pz)}</small><button class="chip" id="pa_deg" style="margin:0">${L('Değiştir','Edit')}</button></div>
  <h2 style="margin:8px 0 6px">${pay.map(([k,v])=>`${AD[k]} %${nf(v,0)}`).join(' · ')}</h2>
  <div style="display:flex;height:22px;border-radius:6px;overflow:hidden;margin:4px 0 2px">${pay.map(([k,v])=>`<div style="flex:${v};background:${RN[k]};color:#fff;font-size:11px;font-weight:700;display:grid;place-items:center;white-space:nowrap;overflow:hidden">${v>=15?AD[k]+' '+paraA(bolHE(BI(o.m)*BI(Math.round(v*10)),1000),pz):''}</div>`).join('')}</div></div>`;
  if(o.pr){const z=o.pr.zarar_olasiligi_3y;h+=`<div class="card"><b>${L('Bu dağılım geçmişte','This mix in the past')} (${pz==='abd'?'1991–2026':'2005–2026, TL'})</b>
    <div class="lv"><span>${L('Yıllık getiri','Yearly return')}</span><span><b style="color:var(--g)">${yz(o.pr.yillik,1)}</b></span></div>
    <div class="lv"><span>${L('En büyük düşüş','Max drawdown')}</span><span><b style="color:var(--r)">${yz(o.pr.en_buyuk_dusus,0)}</b></span></div>
    <div class="lv"><span>${L('En kötü 1 yıl','Worst 1 year')}</span><span><b>${yz(o.pr.en_kotu_1y,0)}</b></span></div>
    <div class="lv"><span>${L('3 yıl tutunca zarar','Loss after 3 years')}</span><span><b>${z?L(`dönemlerin ${yz(z,1)}'inde`,`${nf(z,1)}% of periods`):L('hiç olmadı','never')}</b></span></div>
    <div class="note" style="margin:6px 0 0">${pz==='abd'?L('Hisse payı S&P 500 fonu ve ABD piyasa kuralıyla, tahvil payı orta vade hazine fonuyla sınandı. Tek tek hisseler endeksten daha çok oynar.','Stock share tested with an S&P 500 fund and the US market rule, bonds with an intermediate Treasury fund. Single stocks move more than the index.'):L('BIST 100 (temettüsüz) ve TL altın ile sınandı; TL mevduat faizi verisi yok. Tek tek hisseler endeksten daha çok oynar.','Tested with BIST 100 (price index) and gold in TL; no TL deposit rate data. Single stocks move more than the index.')}</div></div>`}
  const tol=(DUS.find(s=>s[0]===x.dus)||[])[3];
  if(o.pr&&tol&&-o.pr.en_buyuk_dusus>tol){const pr=(P.profil||{})[pz]||{},alt=Object.values(pr).some(v=>-v.en_buyuk_dusus<=tol);
    h+=`<div class="card" style="border-color:var(--o)"><span style="color:var(--o)">${L(`Bu dağılımın geçmişteki en büyük düşüşü ${yz(o.pr.en_buyuk_dusus,0)}, senin sınırın %${tol}. `,`This mix's largest past drop was ${nf(-o.pr.en_buyuk_dusus,0)}%, your limit is ${tol}%. `)}${alt?'':(pz==='abd'?L('Sınanan dağılımların hiçbiri bu sınırın içinde kalmadı; en düşük hisse payı gösterildi.','No tested mix stayed inside this limit; the lowest stock share is shown.'):L('BIST sınamasında (2005–2026) hiçbir karışım bu sınırın içinde kalmadı.','No BIST mix (2005–2026) stayed inside this limit.'))}</span></div>`}
  const bn=bekNot(x,pz,o);if(bn)h+=`<div class="card" style="border-color:var(--o)"><span style="color:var(--o)">${bn}</span></div>`;
  if(pz==='abd'&&P.kural){const c=P.kural.cik;h+=`<div class="card"><div class="lv" style="border:0"><span><b style="color:${c?'var(--r)':'var(--g)'}">● ${L('ABD piyasa kuralı','US market rule')}: ${c?L('Çık','Exit'):L('İçeride kal','Stay in')}</b></span><span class="mt">${es((P.kural.tarih||'').split('-').reverse().join('.'))}</span></div><div class="note" style="margin:0">${c?L('Kural "Çık" diyor: hisse payı şimdilik tahvil fonunda (IEF). Kural "İçeride kal"a dönünce hisse payını yeniden kur.','The rule says exit: the stock share sits in the bond fund (IEF) for now. Rebuild it when the rule turns back to stay in.'):L('Kural "Çık" derse hisse payını tahvil fonuna (IEF) geçir; bu sayfa o gün bunu gösterir.','If the rule says exit, move the stock share to the bond fund (IEF); this page shows it that day.')}</div></div>`}
  if(!o.m)return h+`<div class="empty">${L('Tutar girilmedi.','No amount entered.')}</div>`;
  // ne alacaksın
  const GR=[['hisse',L('Hisse','Stocks')],['tahvil',L('Tahvil','Bonds')],['nakit',L('Nakit','Cash')],['altin',L('Altın','Gold')]];
  h+=`<h2>${L('Ne alacaksın','What to buy')} <small>${L('bugünkü fiyatla','at today’s price')}</small></h2>`;
  GR.forEach(([g,a])=>{const K=o.kalemler.filter(k=>k.g===g);if(!K.length)return;
    h+=`<div class="sec">${a} · %${nf(g==='hisse'?o.pay.hisse:o.pay[g]||0,0)}${g==='hisse'&&K.some(k=>k.sek)?' · '+L('eşit tutar','equal amounts'):''}${g==='nakit'?' · '+L('adetten artan dahil','incl. leftovers'):''}${g==='tahvil'&&o.cik?' · '+L('hisse payı dahil (kural: Çık)','incl. stock share (rule: exit)'):''}</div><div class="card" style="padding:4px 14px">`;
    K.forEach(k=>{h+=`<div class="lv" ${k.sek?`data-t="${es(k.t)}" style="cursor:pointer"`:''}><span>${k.t?`<b>${es(kod(k.t))}</b> `:''}<small class="mt">${altSatir(k,pb)}</small></span><span style="text-align:right">${k.nBin!=null?`<b>${k.kesir?nf(k.nBin/1000,3):k.nBin/1000} ${L('adet','sh')}</b><br>`:''}<small class="mt">${paraA(k.tut,pz)}${k.mg!=null?' · ~'+nf(k.mg/1000,1)+' gr':''}</small></span></div>`});
    h+=`</div>`});
  const kd=o.kalemler.filter(k=>k.kademe&&k.kademe.length);
  if(kd.length)h+=`<div class="note">${L('Uzun vade listesi kademeli alım planı veriyor (A1 %40 · A2 %35 · A3 %25). Kademeli alacaksan adetleri bu oranlarla böl: ','The long-term list gives a tranche plan (A1 40% · A2 35% · A3 25%). If buying in tranches split the shares: ')}${kd.map(k=>`${es(kod(k.t))} A1 ${nf(k.kademe[0],2)}`).join(' · ')}.</div>`;
  o.not.forEach(n=>h+=`<div class="note" style="color:var(--o)">${es(n)}</div>`);
  const k2=(P.profil||{}).kaldirac_2x;
  h+=`<div class="note">${L(`Yılda bir (Ocak) payları yeniden ${pay.map(([,v])=>'%'+nf(v,0)).join(' / ')} oranına getir. Hisseler Uzun vade listesinden; biri listeden çıkarsa sat, yerine listedeki sıradakini al. Kaldıraçlı (2x/3x) ETF eklenmez${k2?`: 2x S&P geçmişte ${yz(k2.en_buyuk_dusus,0)} düştü`:''}.`,`Once a year (January) bring the shares back to ${pay.map(([,v])=>nf(v,0)+'%').join(' / ')}. Stocks come from the long-term list; if one leaves the list, sell it and buy the next one. No leveraged (2x/3x) ETFs${k2?`: 2x S&P fell ${nf(-k2.en_buyuk_dusus,0)}% in the past`:''}.`)}</div>`;
  h+=bostaHTML();
  if(new Date().getMonth()===0)h+=`<div class="card" style="border-color:var(--o)"><span style="color:var(--o)">${L('Ocak: yıllık dengeleme zamanı.','January: time for the yearly rebalance.')}</span></div>`;
  if(o.kalemler.some(k=>k.g==='hisse'&&k.nBin))h+=`<button class="btn" id="pa_ekle">${L('Hisseleri Portföyüme ekle','Add stocks to my portfolio')}</button>`;
  return h+`<p class="note" style="text-align:center">${L('Bu bir hesaptır, yatırım tavsiyesi değildir.','This is a calculation, not investment advice.')}</p>`}

// --- TL modları (erdem onayı 15 Ara 2026; engine/portfoy_araci/modlar.py, 2005-2026, çıta TL mevduat) ---
// Genel ve ABD görünümünde. BIST görünümünde gösterilmez (BIST görünümünde ABD içeriği olmaz).
const MODAD={saglam:[L('Sağlam','Steady'),'#22AB94'],dengeli:[L('Dengeli','Balanced'),'#5B8CFF'],agresif:[L('Agresif','Aggressive'),'#F59E0B'],doviz_altin:[L('Dolar + Altın','Dollar + Gold'),'#C9A227']};
const VAD={mevduat:L('Mevduat','Deposit'),altin:L('Altın','Gold'),abd:L('ABD','US'),bist:'BIST',gumus:L('Gümüş','Silver')},VRN={mevduat:'#6b7280',altin:'#C9A227',abd:'#2962FF',bist:'#7A5AF8',gumus:'#9AA4B2'};
// erdem 19 Ara 00:18 TR: Para planı her piyasa görünümünde tek ve aynı sayfa; ABD + BIST karışık önerebilir ("BIST görünümünde ABD içeriği yok" kuralına erdem'in istisnası).
const modVar=()=>PJ&&PJ.modlar&&PJ.modlar.liste&&IZ();
const pc=n=>EN()?nf(n,0)+'%':'%'+nf(n,0),pcB=n=>{const d=Math.round(n*100)%100?(Math.round(n*100)%10?2:1):0;return EN()?nf(n,d)+'%':'%'+nf(n,d)};
const agr=w=>Object.entries(w).filter(([,v])=>v>0).map(([k,v])=>`${VAD[k]} ${pc(v*100)}`).join(' · ');
const art1=x=>x==null?'—':(x>0?'+':'')+yz(x,0);
const ayAd=a=>{if(!a)return'';const [y,m]=a.split('-');return (EN()?['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']:['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'])[+m-1]+' '+y};
// Tutar TL ya da $ girilir (erdem 18 Ara). İçeride TL kuruşa çevrilir (aşağı yuvarlanır). Getiriler dolar cinsinden önde, TL yanında.
const KUR=()=>sayiAlt((PJ&&PJ.fon||{}).usdtry,4);   // 1 $ kaç ₺, 1/10000 birimde; yoksa/geçersizse null
const tutarAlt=x=>{const a=x.tutarA;if(Number.isSafeInteger(a)&&a>0)return a;const e=x.tutar!=null?x.tutar:x.paraTL;return sayiAlt(+e,2)||0};
const usd2tl=c=>{const u=KUR();return u?bolAs(BI(c)*BI(u),10000):null};   // cent → kuruş
const tl2usd=k=>{const u=KUR();return u?bolAs(BI(k)*10000n,u):null};      // kuruş → cent
function tutarTL(x){const v=tutarAlt(x);if(!v)return 0;if((x.pb||'TL')==='USD')return usd2tl(v)||0;return v}
const gp=(x,tl)=>{const c=tl2usd(tl);if((x.pb||'TL')==='USD'&&c!=null)return `${nf(altG(c),0)} $`;return `${nf(altG(tl),0)} ₺`};          // seçili para biriminde
const gp2=(x,tl)=>{const c=tl2usd(tl);if(c==null)return '';return (x.pb||'TL')==='USD'?`${nf(altG(tl),0)} ₺`:`~${nf(altG(c),0)} $`};       // öteki birimde
function tutarHTML(x){const pb=x.pb||'TL',v=altG(tutarAlt(x));
  return `<div class="card"><label class="note" style="display:block;margin:0">${L('Yatıracağın tutar · yalnız bu telefonda kalır','Amount · stays on this phone')}</label>
  <div style="display:flex;gap:6px;align-items:center"><input id="pa_tl" inputmode="decimal" placeholder="${pb==='USD'?'10000':'500000'}" value="${v?gAlt(tutarAlt(x)):''}" style="margin:6px 0;flex:1"><div class="seg" style="margin:0;flex:0 0 96px">${['TL','USD'].map(c=>`<button data-papb="${c}" class="${pb===c?'on':''}">${c==='TL'?'₺':'$'}</button>`).join('')}</div></div>
  ${v&&KUR()?`<div class="note" style="margin:0">${pb==='USD'?`= ${nf(altG(tutarTL(x)),0)} ₺`:`≈ ${nf(altG(tl2usd(tutarTL(x))),0)} $`} · 1 $ = ${nf(KUR()/10000,2)} ₺</div>`:''}
  <button class="btn" id="pa_tlhes" style="margin-top:6px">${L('Dağıt','Allocate')}</button></div>`}
const USD=o=>o&&o.usd?o.usd:null;
// --- süre + beklenti seçimi (erdem onayı 18 Ara 2026; ızgara: engine/portfoy_araci/izgara.py, 286 karışım, 2005–2026) ---
// Süre hisse payının (ABD+BIST) tavanını verir: <1y %20, 1–3y %40, 3–5y %60, 5–10y %80, 10+y %100 (kendim akışındaki sınanmış kural).
// Beklenti (dolar, yıllık): tavanın içinde getirisi beklentiyi karşılayan karışımlardan en büyük düşüşü (dolar ve TL'nin kötüsü) en az olan.
// Hiçbiri karşılamıyorsa tavanın içindeki en yüksek getirili karışım ve açık uyarı. Tutar oranı değiştirmez; yalnız hisse sayısını / fonu.
// 3 yıldan kısa sürede hisse payı endeks fonunda. Dolar + Altın modu yalnız ABD ve altın karışımlarından seçer.
const SV={s1:[2,1],s2:[4,1],s3:[6,3],s4:[8,5],s5:[10,10]},MODBEK={saglam:8,dengeli:9,agresif:11,doviz_altin:12},MODBEKT={saglam:26,dengeli:28,agresif:31,doviz_altin:32};
// Para birimi (erdem 18 Ara): tutar ₺ girilirse hedef, ihtimal ve kayıp ₺ cinsinden; $ girilirse $ cinsinden. Kur yoksa ₺. Ekranda birim hep yazılır.
// Modların varsayılan beklentisi: $ 8/9/11/12, ₺ 26/28/31/32 (modların 2005–2026 TL ortalamaları).
const CUR=x=>(x.pb||'TL')==='USD'&&KUR()?'usd':'tl',CS=c=>c==='usd'?'$':'₺',CAD=c=>c==='usd'?L('dolar','dollars'):L('TL','TL');
const FA=r=>c=>c==='usd'?'usd_'+r:(r==='yillik'||r==='en_buyuk_dusus'||r==='en_kotu_1y'?r:'tl_'+r);   // alan adı para birimine göre
const fYil=FA('yillik'),fDd=FA('en_buyuk_dusus'),fK1=FA('en_kotu_1y');
const IZ=()=>PJ&&PJ.izgara&&PJ.izgara.k&&PJ.izgara.alanlar?PJ.izgara:null;
const IA=(r,ad)=>{const i=IZ().alanlar.indexOf(ad);return i<0?null:r[i]};
// Beklenti kullanıcının yazdığı yüzde (erdem 18 Ara 23:53 TR): x.bekP yüzdenin yüzde biri (1150 = %11,5), 0 < bekP ≤ 10000. Eski x.bekU (tam yüzde) okunur.
const bekP=(x,mod)=>{const c=CUR(x),a=c==='usd'?x.bekP:x.bekPT;if(!mod||mod===x.mod){if(Number.isSafeInteger(a)&&a>0&&a<=10000)return a;if(c==='usd'&&+x.bekU>0&&+x.bekU<=100)return Math.round(+x.bekU*100)}return ((c==='usd'?MODBEK:MODBEKT)[mod||x.mod]||10)*100};
const sureU=x=>SV[x.sureU]?x.sureU:'s4',bekU=(x,mod)=>bekP(x,mod)/100;   // yüzde (istatistik eşiği, para değil)
// Gerçekleşme ihtimali: 2005–2026'da n yıl tutulan, her ay başında başlayan dönemlerin yüzde kaçında karışımın yıllık getirisi (dolar) B'ye ulaştı ya da geçti.
// izgara.olas / olas_tl [k][n] = [dönem sayısı, P(≥%0), …, P(≥%60)]; aradaki yüzde doğrusal ara değer. Son eşiğin üstü: o eşiğin oranı üst sınırdır.
function olas(k,n,B,c){const O=IZ()&&(c==='tl'?IZ().olas_tl:IZ().olas),a=O&&O[k]&&O[k][String(n)];if(!a)return null;const E=a.length-2;if(B>=E)return {p:a[E+1],n:a[0],ust:B>E};const t=Math.floor(B),f=B-t;return {p:a[1+t]+(a[2+t]-a[1+t])*f,n:a[0]}}
// Seçim (KURAL B, erdem 18 Ara 23:57 TR: "verilen kazancı elde etmek için elinden geleni yap … sonrasına riskli de"; hisse tavanı yok, BIST'e öncelik yok): tüm karışımlarda ortalaması B'ye yeten karışım varsa, ihtimali en yüksek olana 5 puan yakın olanlar arasından en büyük düşüşü (dolar ve TL'nin kötüsü) en az olan; eşitlikte ihtimali yüksek olan.
// Hiçbir karışımın ortalaması B'ye yetmiyorsa tavan içindeki en yüksek getirili karışım ve açık uyarı. KURAL 'A' = eski kural (ortalama yeten, düşüşü en az).
const SECKURAL='B';
// Anahtar m-a-u-b-g (onluk: mevduat, altın, ABD, BIST, gümüş). Dolar + Altın modu yalnız ABD ve altın karışımları.
const kp=k=>{const a=k.split('-').map(Number);return [a[0]||0,a[1]||0,a[2]||0,a[3]||0,a[4]||0]};
// Piyasa seçeneği x.pzf: 'kar' (karışık, veri seçer; varsayılan) · 'abd' (yalnız ABD hissesi) · 'bist' (yalnız BIST hissesi). Dolar + Altın modunda uygulanmaz.
const PZF=x=>['kar','abd','bist'].includes(x.pzf)?x.pzf:'kar';
const modUy=(k,mod,pzf)=>{const [m,,u,b,g]=kp(k);if(mod==='doviz_altin')return m===0&&b===0&&g===0;return pzf==='abd'?b===0:pzf==='bist'?u===0:true};
// Bugünkü faiz (erdem 18 Ara "sadece faize koysa %35-40 kazanıyor"): ₺ hedef ve süre 3 yıldan kısa iken hedef ≤ bugünkü 1 ay vadeli mevduat faizi (FAIZ_BUGUN) ise
// riskli karışım önerilmez, TL mevduat %100 seçilir (geçmiş ihtimal değil, bugünkü faizle). 3 yıl ve üstünde faizin sürmesi varsayılmaz, geçmiş veri kullanılır.
const faizB=()=>{const F=(PJ&&PJ.modlar&&PJ.modlar.faiz_bugun)||{};return +F.mevduat_1ay>0?+F.mevduat_1ay:null};
function secK(sure,B,mod,cur,pzf){cur=cur||'usd';pzf=pzf||'kar';const Z=IZ();if(!Z)return null;
  if(cur==='tl'&&mod!=='doviz_altin'&&SV[sure][1]<3&&faizB()&&B<=faizB()&&Z.k['10-0-0-0-0'])return {k:'10-0-0-0-0',r:Z.k['10-0-0-0-0'],ulasti:true,faiz:true,cur,yil:SV[sure][1],w:{mevduat:1,altin:0,abd:0,bist:0,gumus:0},wB:{mevduat:1000}};
  const c=Object.keys(Z.k).filter(k=>modUy(k,mod,pzf));if(!c.length)return null;
  const R=k=>Z.k[k],yu=k=>IA(R(k),fYil(cur)),ri=k=>Math.min(IA(R(k),'usd_en_buyuk_dusus'),IA(R(k),'en_buyuk_dusus'));
  const ok=c.filter(k=>yu(k)>=B),n=SV[sure][1];let k;
  if(!ok.length)k=c.reduce((a,b)=>yu(b)>yu(a)?b:a);
  else if(SECKURAL==='B'&&IZ().olas){const P=q=>{const o=olas(q,n,B,cur);return o?o.p:0},mx=Math.max(...c.map(P)),h=c.filter(q=>P(q)>=mx-5);k=h.reduce((a,b)=>ri(b)>ri(a)||(ri(b)===ri(a)&&P(b)>P(a))?b:a)}
  else k=ok.reduce((a,b)=>ri(b)>ri(a)||(ri(b)===ri(a)&&yu(b)>yu(a))?b:a);
  const [m,a,u,b,g]=kp(k);return {k,r:R(k),ulasti:ok.length>0,cur,yil:SV[sure][1],w:{mevduat:m/10,altin:a/10,abd:u/10,bist:b/10,gumus:g/10},wB:{mevduat:m*100,altin:a*100,abd:u*100,bist:b*100,gumus:g*100}}}
const SUREAD=s=>(SURE.find(z=>z[0]===s)||[])[1];
function sbHTML(x,bek){return `<div class="card"><b>${L('Hangi borsadan hisse?','Which stock market?')}</b><div style="margin-top:8px">${wrap([['kar',L('Karışık (veri seçer)','Mixed (data picks)')],['abd',L('Yalnız ABD','US only')],['bist',L('Yalnız BIST','BIST only')]].map(([k,t])=>chip(PZF(x)===k,`data-papf="${k}"`,t)).join(''))}</div><b>${L('Ne kadar süre yatıracaksın?','How long will you invest?')}</b><div style="margin-top:8px">${wrap(SURE.map(s=>chip(sureU(x)===s[0],`data-pasu="${s[0]}"`,s[1])).join(''))}</div>`+
  (bek?`<b>${L('Yıllık ne kadar bekliyorsun?','What yearly return do you expect?')}</b> <small class="mt">${CUR(x)==='usd'?L('dolar cinsinden, yüzde','in dollars, percent'):L('TL cinsinden, yüzde','in TL, percent')}</small><div style="display:flex;gap:6px;align-items:center;margin-top:8px"><span style="font-size:17px">%</span><input id="pa_bek" inputmode="decimal" value="${nf(bekU(x),bekP(x)%100?2:0)}" style="margin:0;flex:1"><button class="btn" id="pa_bekhes" style="margin:0;flex:0 0 110px">${L('Hesapla','Calculate')}</button></div><div class="note" style="margin:4px 0 0">${L(`${(MODAD[x.mod]||[''])[0]} modunda varsayılan ${CS(CUR(x))} ${pc((CUR(x)==='usd'?MODBEK:MODBEKT)[x.mod]||10)}. Tutarı $ girersen hedef ve ihtimal dolar, ₺ girersen TL cinsinden hesaplanır.`,`Default for ${(MODAD[x.mod]||[''])[0]}: ${CS(CUR(x))} ${pc((CUR(x)==='usd'?MODBEK:MODBEKT)[x.mod]||10)}. Enter $ for dollar targets, ₺ for TL.`)}</div>`:'')+`</div>`}
function modSecHTML(x){const M=PJ.modlar,F=M.faiz_bugun||{},mu=M.mevduat_usd,m=tutarTL(x),s=sureU(x);
  let h=tutarHTML(x)+`<div class="card"><b>${L('Çıta: TL mevduat','Benchmark: TL deposit')} ${mu?`${yz(mu.yillik,1)} ${L('/ yıl, dolar cinsinden','/ yr in dollars')} · `:''}${yz(M.mevduat.yillik,1)} ${L('/ yıl TL','/ yr in TL')}</b><div class="note" style="margin:2px 0 0">${L(`2005–2026 ortalaması (brüt). Bugün: politika faizi %${nf(F.politika,0)}, 1 ay vadeli mevduat %${nf(F.mevduat_1ay,1)} (${ayAd(F.mevduat_ay)}). Getiriler önce dolar, sonra TL cinsinden.`,`2005–2026 average (gross). Today: policy rate ${nf(F.politika,0)}%, 1-month deposit ${nf(F.mevduat_1ay,1)}%. Returns in dollars first, then TL.`)}</div></div>`+sbHTML(x,false)+`<h2>${L('Mod seç','Pick a mode')} <small>${es(SUREAD(s))}</small></h2>`;
  Object.keys(M.liste).forEach(k=>{const [ad,c]=MODAD[k]||[k,'var(--line)'],B=bekU(x,k),z=secK(s,B,k,CUR(x),PZF(x));if(!z)return;const r=z.r;
    h+=`<div class="card" data-pamod="${k}" style="border-left:3px solid ${c};cursor:pointer"><div class="lv" style="border:0;padding-top:0"><span><b style="font-size:16px">${ad}</b><br><small class="mt">${L('beklenti','target')} ${CS(CUR(x))} ${pcB(B)}</small></span><span style="text-align:right"><b style="color:var(--g)">$ ${yz(IA(r,'usd_yillik'),1)} ${L('/ yıl','/ yr')}</b><br><small class="mt">₺ ${yz(IA(r,'yillik'),1)} ${L('/ yıl','/ yr')}</small></span></div>
    <div class="note" style="margin:0 0 4px">${m?Object.entries(z.w).filter(([,v])=>v>0).map(([q])=>`${VAD[q]} ${gp(x,bolustur(m,z.wB)[q]||0)}`).join(' · '):agr(z.w)}</div>
    ${z.ulasti?'':`<div class="note" style="margin:0 0 4px;color:var(--o)">${L(`Hiçbir karışımın ortalaması ${pcB(B)} beklentiye ulaşmadı.`,`No mix averaged ${pcB(B)}.`)}</div>`}
    <div class="lv"><span>${L('En büyük düşüş','Max drawdown')} (${CS(CUR(x))})</span><span><b style="color:var(--r)">${yz(IA(r,fDd(CUR(x))),0)}</b></span></div>
    <div class="lv" style="border:0"><span>${L('En kötü 1 yıl','Worst 1 year')} (${CS(CUR(x))})</span><span><b>${art1(IA(r,fK1(CUR(x))))}</b></span></div></div>`});
  return h+`<button class="btn sec" data-pamod="kendim">${L('Kendim seçeyim (5 soru) →','Choose myself (5 questions) →')}</button>`}
function agB(w){const o={};let t=0;Object.entries(w).forEach(([k,v])=>{const b=Math.round((+v||0)*1000);if(b>0){o[k]=b;t+=b}});if(t&&t!==1000){const en=Object.keys(o).reduce((m,k)=>o[k]>o[m]?k:m);o[en]+=1000-t}return o}
function modHesap(x){const P=PJ,z=secK(sureU(x),bekU(x),x.mod,CUR(x),PZF(x)),m=tutarTL(x),u=KUR(),g=sayiAlt((P.fon||{}).gram_altin_tl,2),cik=P.kural&&P.kural.cik,kisa=SV[sureU(x)][1]<3;
  const o={z,w:z?z.w:{},m,kalemler:[],not:[],cik};if(!m||!z)return o;
  const B=bolustur(m,z.wB);let dep=B.mevduat||0;   // paylar toplamı = m (kuruş)
  if(B.abd>0){const abdTL=B.abd,usd=u?tl2usd(abdTL):null;
    if(!usd){dep+=abdTL;o.not.push(L('Dolar kuru alınamadı; ABD payı şimdilik mevduatta.','No USD rate; the US share stays in deposits for now.'))}
    else if(cik){const ipx=sayiAlt((P.fon||{}).IEF,2),n=ipx?bolAs(usd,ipx):0,c=n*(ipx||0),t=usd2tl(c);
      if(n)o.kalemler.push({g:'abd',t:'IEF',ad:L('ABD orta vade devlet tahvili fonu (kural: Çık)','US intermediate Treasury fund (rule: exit)'),px:altG(ipx),pxA:ipx,n,nBin:n*1000,usd:c,tut:t});else o.not.push(L('Tahvil fonu fiyatı yok; ABD payı şimdilik mevduatta.','No bond fund price; the US share stays in deposits.'));dep+=abdTL-t}
    else if(kisa||usd<90000){const px=sayiAlt(fy('SPY',(P.fon||{}).SPY),2);
      if(px){const bin=bolAs(BI(usd)*1000n,px),c=bolAs(BI(bin)*BI(px),1000),t=usd2tl(c);o.kalemler.push({g:'abd',t:'SPY',ad:L('S&P 500 endeks fonu','S&P 500 index fund'),px:altG(px),pxA:px,nBin:bin,kesir:bin%1000!==0,usd:c,tut:t});dep+=abdTL-t;
        o.not.push(kisa?L('Süre 3 yıldan kısa: ABD payı tek hisse yerine S&P 500 endeks fonunda.','Under 3 years: the US share is in an S&P 500 index fund, not single stocks.'):L('ABD payı 900 $’dan az: 3 hisseye bölmek yerine S&P 500 endeks fonunda.','US share under $900: held in an S&P 500 index fund instead of 3 stocks.'))}
      else{dep+=abdTL;o.not.push(L('Endeks fonu fiyatı yok; ABD payı şimdilik mevduatta.','No index fund price; the US share stays in deposits.'))}}
    else{const r=hisseSec('abd',usd,[],o.not);let har=0;r.K.forEach(k=>{k.g='abd';k.usd=k.tut;k.tut=usd2tl(k.usd);har+=k.tut;o.kalemler.push(k)});dep+=abdTL-har}}   // dolar→TL aşağı yuvarlanır, artan kuruş mevduata
  if(B.bist>0){if(kisa||B.bist<1500000){o.kalemler.push({g:'bist',ad:L('BIST 100 endeks fonu (borsa yatırım fonu)','BIST 100 index fund (ETF)'),tut:B.bist});
      o.not.push(kisa?L('Süre 3 yıldan kısa: BIST payı tek hisse yerine BIST 100 endeks fonunda.','Under 3 years: the BIST share is in a BIST 100 index fund.'):L('BIST payı 15.000 ₺’den az: 3 hisseye bölmek yerine BIST 100 endeks fonunda.','BIST share under ₺15,000: held in a BIST 100 index fund.'))}
    else{const r=hisseSec('bist',B.bist,[],o.not);r.K.forEach(k=>{k.g='bist';o.kalemler.push(k)});dep+=r.art}}
  if(B.altin>0)o.kalemler.push({g:'altin',ad:L('Gram altın ya da altın fonu','Gram gold or gold fund'),tut:B.altin,mg:g?bolAs(BI(B.altin)*1000n,g):null});
  if(B.gumus>0){const gg=sayiAlt((P.fon||{}).gram_gumus_tl,2);o.kalemler.push({g:'gumus',ad:L('Gram gümüş ya da gümüş fonu','Gram silver or silver fund'),tut:B.gumus,mg:gg?bolAs(BI(B.gumus)*1000n,gg):null})}
  if(dep>0)o.kalemler.push({g:'mevduat',ad:L('TL mevduat (1 ay vadeli) ya da para piyasası fonu','TL deposit (1 month) or money market fund'),tut:dep});
  o.top=o.kalemler.reduce((s,k)=>s+k.tut,0);   // = m (kuruş); sınamada denetlenir
  return o}
// yüzde (ondalık, ör. −22,4) × tutar (alt birim) → alt birim; yüzde binde tamsayıya çevrilip half-even
const yuzTut=(v,p)=>bolHE(BI(v)*BI(Math.round(p*10)),1000);
function kayipHTML(x,o){const z=o.z,r=z.r,m=o.m,N=z.yil,c=z.cur,ot=c==='usd'?'tl':'usd';if(!m)return '';
  const v0=c==='usd'?tl2usd(m):m;if(v0==null)return '';   // hedef birimde tutar (cent ya da kuruş)
  const sg=v=>`${v<0?'−':'+'}${nf(Math.abs(altG(v)),0)} ${CS(c)}`,F=a=>IA(r,FA(a)(c));
  const dd=F('en_buyuk_dusus'),k1=F('kotu_1y_tut'),z1=F('zarar_1y');
  let h=`<div class="card" style="border-color:var(--r)"><b>${L('Ne kadar kaybedebilirsin?','How much could you lose?')}</b> <small class="mt">${L(`bu karışım, ${PJ.izgara.donem||'2005–2026'}, ${CAD(c)}`,`this mix, ${PJ.izgara.donem||'2005–2026'}, in ${CAD(c)}`)}</small>
    <div class="lv"><span>${L('En kötü dönem','Worst stretch')}<br><small class="mt">${L('tepeden dibe','peak to trough')}</small></span><span style="text-align:right"><b style="color:var(--r);font-size:20px">${sg(yuzTut(v0,dd))}</b><br><small class="mt">${yz(dd,1)} · ${CS(ot)} ${L('olarak','in')} ${yz(IA(r,FA('en_buyuk_dusus')(ot)),1)}</small></span></div>
    <div class="lv"><span>${L('En kötü 1 yıl','Worst 1 year')}</span><span style="text-align:right"><b style="color:${k1<0?'var(--r)':'var(--g)'}">${sg(yuzTut(v0,k1))}</b><br><small class="mt">${yz(k1,1)} · ${L(`zararla biten 1 yıllık dönem: ${yz(z1,0)}`,`1-year periods ending in a loss: ${nf(z1,0)}%`)}</small></span></div>`;
  [3,5,10].filter(n=>n<=N).forEach(n=>{const kt=F(`kotu_${n}y_tut`),zz=F(`zarar_${n}y`);if(kt==null)return;
    h+=`<div class="lv"><span><b>${L(`${n} yıl tutarsan`,`If held ${n} years`)}</b></span><span style="text-align:right"><b style="color:${kt<0?'var(--r)':'var(--g)'}">${L('en kötü','worst')} ${sg(yuzTut(v0,kt))}</b><br><small class="mt">${yz(kt,1)} · ${zz?L(`zararla biten ${n} yıllık dönem: ${yz(zz,0)}`,`${n}-year periods ending in a loss: ${nf(zz,0)}%`):L(`${n} yıllık dönemlerde zarar olmadı`,`no loss in any ${n}-year period`)}</small></span></div>`});
  if(c==='tl')h+=`<div class="note" style="margin:4px 0 0">${L(`Dolar cinsinden aynı karışım: en kötü dönem ${yz(IA(r,'usd_en_buyuk_dusus'),1)}, yıllık ${yz(IA(r,'usd_yillik'),1)}.`,`Same mix in dollars: worst stretch ${nf(IA(r,'usd_en_buyuk_dusus'),1)}%, ${nf(IA(r,'usd_yillik'),1)}% a year.`)}</div>`;
  return h+`<div class="note" style="margin:6px 0 0">${L('Sınama endekslerle yapıldı (S&P 500 + ABD piyasa kuralı, BIST 100, gram altın, gümüş, TL mevduat). Tek tek hisseler daha çok oynar; gerçek düşüş daha büyük olabilir. Karışım aynı dönemin verisinden seçildi; ileride getiri daha düşük olabilir.','Tested with indices (S&P 500 + US market rule, BIST 100, gold, silver, TL deposits). Single stocks move more; real drops can be larger. The mix was picked on the same period’s data; future returns may be lower.')}</div></div>`}
function olasHTML(x,z){const B=bekU(x),n=z.yil,c=z.cur,F=a=>IA(z.r,FA(a)(c));
  if(z.faiz){const Fb=PJ.modlar.faiz_bugun||{},mu=PJ.modlar.mevduat_usd;
    return `<div class="card" style="border-color:var(--g)"><b>${L('Bugünkü faiz bu hedefi veriyor','Today’s deposit rate meets this target')}</b><div class="note" style="margin:4px 0 0">${L(`Bugün 1 ay vadeli TL mevduat yıllık %${nf(Fb.mevduat_1ay,1)} (TCMB, ${ayAd(Fb.mevduat_ay)}, brüt; stopaj düşülmedi). Beklentin ₺ ${pcB(B)} bunun altında, bu yüzden riskli karışım önerilmiyor: ${SUREAD(sureU(x))} için TL mevduat. Faiz düşerse getiri azalır; nominal TL zararı yok. Dolar cinsinden: ${IZ().donem||'2005–2026'} arasında TL mevduat yılda ${mu?yz(mu.yillik,1):'—'} getirdi, en kötü dönemde ${mu?yz(mu.en_buyuk_dusus,0):'—'}.`,`Today a 1-month TL deposit pays ${nf(Fb.mevduat_1ay,1)}% a year (CBRT, ${ayAd(Fb.mevduat_ay)}, gross). Your ₺ ${nf(B,1)}% target is below it, so no risky mix is suggested. In dollars TL deposits returned ${mu?nf(mu.yillik,1):'—'}% a year, worst stretch ${mu?nf(mu.en_buyuk_dusus,0):'—'}%.`)}</div></div>`}
  const o=olas(z.k,n,B,c),dd=F('en_buyuk_dusus'),zr=F(`zarar_${n}y`);if(!o)return '';
  const p=Math.round(o.p),cok=p<50||dd<=-30,ren=p>=75?'var(--g)':p>=50?'var(--o)':'var(--r)';
  return `<div class="card" style="border-color:${cok?'var(--r)':'var(--line)'}"><div class="lv" style="border:0;padding-top:0"><span><b>${L('Kazanma ihtimali','Chance of reaching it')}</b><br><small class="mt">${L(`yıllık ${CS(c)} ${pcB(B)} ya da üstü, ${n} yıl tutunca`,`${CS(c)} ${nf(B,1)}%+ a year, held ${n} years`)}</small></span><span style="text-align:right"><b style="font-size:24px;color:${ren}">${o.ust?'≤ ':''}${pc(p)}</b></span></div>
  ${zr!=null?`<div class="lv"><span>${L('Kaybetme ihtimali','Chance of a loss')}<br><small class="mt">${L(`${n} yıl sonunda başladığından az (${CS(c)})`,`below the start after ${n} years (${CS(c)})`)}</small></span><span style="text-align:right"><b style="font-size:20px;color:${zr>0?'var(--r)':'var(--g)'}">${pc(zr)}</b></span></div>`:''}
  ${cok?`<div style="color:var(--r);font-weight:700;margin:0 0 4px">${L('Riskli','Risky')}: ${[p<50?L(`dönemlerin yarısından azında tuttu`,`reached in under half of periods`):'',dd<=-30?L(`en kötü dönemde ${yz(dd,0)} (${CS(c)})`,`worst stretch ${nf(dd,0)}% (${CS(c)})`):''].filter(Boolean).join(' · ')}</div>`:''}
  <div class="note" style="margin:0">${L(`Hesap: ${IZ().donem||'2005–2026'} arasında ${n} yıl tutulan, her ay başında başlayan ${o.n} dönem, ${CAD(c)} cinsinden. Yıllık getirisi ${pcB(B)} ya da üstü olan dönem oranı ${pc(p)}; zararla biten dönem oranı ${pc(zr||0)}. En kötü dönem kaybı ${yz(dd,1)}. Dönemler birbiriyle örtüşür; ileride oran farklı olabilir.`,`${o.n} overlapping ${n}-year periods (monthly starts, ${IZ().donem||'2005–2026'}) in ${CAD(c)}: ${nf(p,0)}% returned ${nf(B,1)}%+ a year, ${nf(zr||0,0)}% ended in a loss. Worst stretch ${nf(dd,1)}%. Periods overlap; the future may differ.`)}</div></div>`}
function modSonucHTML(x){const P=PJ,M=P.modlar,[ad]=MODAD[x.mod]||[x.mod];
  let h=`<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:17px">${ad}</b><button class="chip" id="pa_modgeri" style="margin:0">${L('Mod değiştir','Change mode')}</button></div></div>`+tutarHTML(x)+sbHTML(x,true);
  const o=modHesap(x),z=o.z;if(!z)return h+`<div class="empty">${L('Karışım verisi bir sonraki analizde gelecek.','Mix data arrives with the next analysis.')}</div>`;
  const w=z.w,r=z.r,mv=M.mevduat,mu=M.mevduat_usd,B=bekU(x);
  if(!z.ulasti)h+=`<div class="card" style="border-color:var(--o)"><span style="color:var(--o)"><b>${L(`2005–2026'da hiçbir karışımın ${CAD(z.cur)} cinsinden yıllık ortalaması ${pcB(B)} ya da üstü olmadı.`,`No mix averaged ${pcB(B)} a year in ${CAD(z.cur)} in 2005–2026.`)}</b> ${L(`En yüksek getirili karışım gösteriliyor: ${CS(z.cur)} yıllık ${yz(IA(r,fYil(z.cur)),1)}, en büyük düşüş ${yz(IA(r,fDd(z.cur)),0)}. Kaldıraç önerilmez.`,`Showing the highest-return mix: ${nf(IA(r,fYil(z.cur)),1)}% a year (${CS(z.cur)}), max drop ${nf(-IA(r,fDd(z.cur)),0)}%. No leverage.`)}</span></div>`;
  h+=`<div style="display:flex;height:22px;border-radius:6px;overflow:hidden;margin:0 0 10px">${Object.entries(w).filter(([,v])=>v>0).map(([k,v])=>`<div style="flex:${v};background:${VRN[k]};color:#fff;font-size:10.5px;font-weight:700;display:grid;place-items:center;white-space:nowrap;overflow:hidden;padding:0 2px">${v>=0.2?VAD[k]+' '+pc(v*100):pc(v*100)}</div>`).join('')}</div>`;
  h+=`<div class="card"><b>${L('Faize karşı','Against deposits')} (${es(P.izgara.donem||'2005–2026')})</b> <small class="mt">${L('dolar · TL','dollars · TL')}</small>
    <div class="lv"><span>${L('Bu karışım, yıllık','This mix, yearly')}</span><span style="color:var(--g)"><b>$ ${yz(IA(r,'usd_yillik'),1)}</b> <small class="mt">· ₺ ${yz(IA(r,'yillik'),1)}</small></span></div>
    <div class="lv"><span>${L('TL mevduat (brüt), yıllık','TL deposit (gross), yearly')}</span><span>${mu?`<b>$ ${yz(mu.yillik,1)}</b> <small class="mt">· ₺ ${yz(mv.yillik,1)}</small>`:`<b>${yz(mv.yillik,1)}</b>`}</span></div>
    <div class="lv"><span>${L('Mevduatı geçtiği dönemler (TL)','Beat deposits (TL)')}</span><span><b>${L(`1 yılda ${yz(IA(r,'mevduati_gecti_1y'),0)} · 5 yılda ${yz(IA(r,'mevduati_gecti_5y'),0)}`,`1y ${nf(IA(r,'mevduati_gecti_1y'),0)}% · 5y ${nf(IA(r,'mevduati_gecti_5y'),0)}%`)}</b></span></div>
    <div class="note" style="margin:6px 0 0">${L('Mevduat brüt faizle alındı (stopaj düşülmedi). Dolar cinsinden TL mevduat bu dönemde çok değer kaybetti; bu yüzden düşük beklenti dolar bazında daha az risk demek değil.','Deposits at gross rates. In dollars TL deposits lost a lot in this period, so a lower target is not lower risk in dollars.')}</div></div>`;
  h+=olasHTML(x,z)+kayipHTML(x,o);
  if(P.kural&&w.abd>0)h+=`<div class="card"><div class="lv" style="border:0"><span><b style="color:${o.cik?'var(--r)':'var(--g)'}">● ${L('ABD piyasa kuralı','US market rule')}: ${o.cik?L('Çık','Exit'):L('İçeride kal','Stay in')}</b></span><span class="mt">${es((P.kural.tarih||'').split('-').reverse().join('.'))}</span></div><div class="note" style="margin:0">${o.cik?L('ABD payı şimdilik ABD tahvil fonunda (IEF). Kural "İçeride kal"a dönünce ABD hisselerini yeniden al.','The US share sits in the bond fund (IEF) for now.'):L('Kural "Çık" derse ABD hisselerini satıp ABD tahvil fonuna (IEF) geç; bu sayfa o gün bunu gösterir.','If the rule says exit, sell US stocks and move to the bond fund (IEF); this page shows it that day.')}</div></div>`;
  if(!o.m)return h;
  lastO=o;const u=KUR();
  h+=`<h2>${L('Ne alacaksın','What to buy')} <small>${L('bugünkü fiyatla','at today’s price')}${u?` · 1 $ = ${nf(u/10000,2)} ₺`:''}</small></h2>`;
  [['mevduat',L('Mevduat','Deposit')],['altin',L('Altın','Gold')],['gumus',L('Gümüş','Silver')],['abd',L('ABD hisse','US stocks')],['bist',L('BIST hisse','BIST stocks')]].forEach(([g,a])=>{const K=o.kalemler.filter(k=>k.g===g);if(!K.length)return;
    const top=K.reduce((s,k)=>s+k.tut,0);
    h+=`<div class="sec">${a} · ${gp(x,top)}${KUR()?` <span style="text-transform:none;letter-spacing:0">(${gp2(x,top)})</span>`:''}${g==='mevduat'?' · '+L('adetten artan dahil','incl. leftovers'):''}</div><div class="card" style="padding:4px 14px">`;
    K.forEach(k=>{const pb=k.g==='abd'?'$':'₺';h+=`<div class="lv" ${k.sek?`data-t="${es(k.t)}" style="cursor:pointer"`:''}><span>${k.t?`<b>${es(kod(k.t))}</b> `:''}<small class="mt">${altSatir(k,pb)}</small></span><span style="text-align:right">${k.nBin!=null?`<b>${k.kesir?nf(k.nBin/1000,3):k.nBin/1000} ${L('adet','sh')}</b><br>`:''}<small class="mt">${k.usd!=null?nf(altG(k.usd),0)+' $ · ':''}${nf(altG(k.tut),0)} ₺${k.mg!=null?' · ~'+nf(k.mg/1000,1)+' gr':''}</small></span></div>`});
    h+=`</div>`});
  o.not.forEach(n=>h+=`<div class="note" style="color:var(--o)">${es(n)}</div>`);
  h+=`<div class="note">${L(`Yılda bir (Ocak) payları yeniden ${agr(w)} oranına getir. Hisseler Uzun vade listelerinden; biri listeden çıkarsa sat, yerine listedeki sıradakini al. Kaldıraçlı (2x/3x) ETF eklenmez.`,`Once a year (January) rebalance to ${agr(w)}. Stocks come from the long-term lists. No leveraged ETFs.`)}</div>`;
  h+=bostaHTML();
  if(new Date().getMonth()===0)h+=`<div class="card" style="border-color:var(--o)"><span style="color:var(--o)">${L('Ocak: yıllık dengeleme zamanı.','January: time for the yearly rebalance.')}</span></div>`;
  if(o.kalemler.some(k=>(k.g==='abd'||k.g==='bist')&&k.nBin&&k.t&&k.t!=='IEF'))h+=`<button class="btn" id="pa_ekle">${L('Hisseleri Portföyüme ekle','Add stocks to my portfolio')}</button>`;
  return h+`<p class="note" style="text-align:center">${L('Bu bir hesaptır, yatırım tavsiyesi değildir.','This is a calculation, not investment advice.')}</p>`}
// Boştaki işlem parası (erdem onayı 19 Ara 10:36 TR; Motor ABD sınaması 1993–2026, 2 aylık kural, kaba portföy hesabı: hazine bonosunda yıllık %29,8 → %30,7, en büyük düşüş −%26,3 → −%25,8).
const bostaHTML=()=>`<div class="note">${L('İşlem için ayırıp boşta beklettiğin parayı para piyasası fonunda ya da hazine bonosunda tut (₺ için para piyasası fonu ya da mevduat). 1993–2026 sınamasında 2 aylık kurala yıllık yaklaşık 0,9 puan ekledi, en büyük düşüşü −%26,3’ten −%25,8’e indirdi.','Keep cash set aside for trades in a money market fund or T-bills (in ₺: a money market fund or deposit). In the 1993–2026 test it added about 0.9 points a year to the 2-month rule and cut the max drawdown from −26.3% to −25.8%.')}</div>`;
let lastO=null;
window.paHTML=function(){
  const a=pzlar();let h=`<h2>${L('Para planı','Money plan')} <small>${L('hesap telefonda yapılır','calculated on this phone')}</small></h2>`;
  if(!a.length)return h+`<div class="empty">${L('Araç ABD ve BIST için. Kripto için portföy dağılımı sınanmadı.','The tool covers US and BIST. No tested allocation for crypto.')}</div>`;
  yukle();const pz=pzSec(),x=ST();
  if(!PJ)return h+`<div class="empty">${L('Yükleniyor…','Loading…')}</div>`;
  if(PJ.yok||!PJ.profil)return h+`<div class="empty">${L('Araç verisi bir sonraki analizde gelecek.','Tool data arrives with the next analysis.')}</div>`;
  if(modVar()&&!x.mod)return h+modSecHTML(x);
  if(modVar()&&x.mod&&x.mod!=='kendim'&&PJ.modlar.liste[x.mod]&&IZ())return h+modSonucHTML(x);
  const gb=modVar()?`<button class="chip" id="pa_modlar" style="margin:0 0 10px">‹ ${L('Modlar','Modes')}</button>`:'';
  return h+gb+(a.length>1?`<div class="seg">${a.map(z=>`<button data-papz="${z}" class="${z===pz?'on':''}">${z==='abd'?'ABD':'BIST'}</button>`).join('')}</div>`:'')+(x.goster&&paraAlt(x,pz)?sonucHTML(x,pz):soruHTML(x,pz))};
window.paBind=function(){
  const x=ST(),up=f=>{f(x);kaydet(x);render(true)},$=s=>document.querySelector(s);
  const cokB=()=>toast(L('Tutar çok büyük (en çok 1 trilyon)','Amount too large (max 1 trillion)'));
  const okuM=()=>{const e=$('#pa_m');if(!e)return;const v=girisAlt(e.value),pz=pzSec();if(v<0)cokB();x.paraA=x.paraA||{};x.para=x.para||{};delete x.para[pz];if(v>0)x.paraA[pz]=v;else delete x.paraA[pz];kaydet(x)};
  const m=$('#pa_m');if(m)m.onchange=okuM;
  document.querySelectorAll('[data-papz]').forEach(e=>e.onclick=()=>{okuM();st.set('paPz',e.dataset.papz);render(true)});
  document.querySelectorAll('[data-pas]').forEach(e=>e.onclick=()=>{okuM();up(x=>x.sure=e.dataset.pas)});
  document.querySelectorAll('[data-pad]').forEach(e=>e.onclick=()=>{okuM();up(x=>x.dus=e.dataset.pad)});
  document.querySelectorAll('[data-pab]').forEach(e=>e.onclick=()=>{okuM();up(x=>x.bek=+e.dataset.pab)});
  document.querySelectorAll('[data-pat]').forEach(e=>e.onclick=()=>{okuM();up(x=>{const k=e.dataset.pat;x[k]=!x[k];if(!x.hisse&&!x.fon)x[k==='hisse'?'fon':'hisse']=true})});
  document.querySelectorAll('[data-paa]').forEach(e=>e.onclick=()=>{okuM();up(x=>{const k=e.dataset.paa;x.alan=x.alan.includes(k)?x.alan.filter(a=>a!==k):[...x.alan,k]})});
  const hb=$('#pa_hes');if(hb)hb.onclick=()=>{okuM();const y=ST();if(!paraAlt(y,pzSec()))return toast(L('Önce tutarı gir','Enter an amount first'));y.goster=true;kaydet(y);render()};
  const dg=$('#pa_deg');if(dg)dg.onclick=()=>up(x=>x.goster=false);
  document.querySelectorAll('[data-pamod]').forEach(e=>e.onclick=()=>up(x=>{x.mod=e.dataset.pamod;if(MODBEK[x.mod]){x.bekP=MODBEK[x.mod]*100;x.bekPT=MODBEKT[x.mod]*100;delete x.bekU}}));
  document.querySelectorAll('[data-papf]').forEach(e=>e.onclick=()=>{okuTL();up(x=>x.pzf=e.dataset.papf)});
  document.querySelectorAll('[data-pasu]').forEach(e=>e.onclick=()=>{okuTL();up(x=>x.sureU=e.dataset.pasu)});
  const okuBek=()=>{const e=$('#pa_bek');if(!e)return true;const v=girisAlt(e.value);if(v<=0){toast(L('Yıllık beklentiyi yüzde olarak gir (ör. 12)','Enter the yearly target in percent (e.g. 12)'));return false}if(v>10000){toast(L('Beklenti en çok %100 olabilir','Target can be at most 100%'));return false}if(CUR(x)==='usd')x.bekP=v;else x.bekPT=v;delete x.bekU;kaydet(x);return true};
  const bk=$('#pa_bek');if(bk)bk.onchange=()=>{if(okuBek())render(true)};const bh=$('#pa_bekhes');if(bh)bh.onclick=()=>{okuTL();if(okuBek())render(true)};
  const mg=$('#pa_modgeri')||$('#pa_modlar');if(mg)mg.onclick=()=>up(x=>x.mod='');
  const okuTL=()=>{const e=$('#pa_tl');if(!e)return;const v=girisAlt(e.value);if(v<0)cokB();x.tutarA=v>0?v:0;delete x.tutar;delete x.paraTL;x.pb=x.pb||'TL';kaydet(x)};
  const tl=$('#pa_tl');if(tl)tl.onchange=okuTL;const th=$('#pa_tlhes');if(th)th.onclick=()=>{okuTL();if(!x.tutarA)return toast(L('Önce tutarı gir','Enter an amount first'));if(x.pb==='USD'&&!KUR())return toast(L('Dolar kuru yok; tutarı ₺ gir','No USD rate; enter ₺'));render(true)};
  document.querySelectorAll('[data-papb]').forEach(e=>e.onclick=()=>{okuTL();const yeni=e.dataset.papb,u=KUR();up(x=>{const v=tutarAlt(x);if(x.pb!==yeni&&v&&u)x.tutarA=yeni==='USD'?tl2usd(v):usd2tl(v);delete x.tutar;x.pb=yeni})});
  const ek=$('#pa_ekle');if(ek)ek.onclick=()=>{const o=lastO||{kalemler:[]},L0=PF(),bugun=new Date().toISOString().slice(0,10);let n=0,var_=[];
    let sa=[];o.kalemler.filter(k=>(k.g==='hisse'||k.g==='abd'||k.g==='bist')&&k.nBin&&k.t&&k.t!=='IEF').forEach(k=>{if(L0.some(p=>p.t===k.t)){var_.push(kod(k.t));return}
      if(k.stop!=null&&stopAlti(k)){sa.push(kod(k.t));return}   // ekleme anında stop altındaysa LONG kaydı açılmaz
      let sg=null;try{sg=suggest(k.t,'uzun')}catch(e){}
      if(sg&&sg.stop!=null&&stopAlti(k,sg.stop)){sa.push(kod(k.t));return}   // suggest() başka stop verirse son stop da denetlenir
      const d={t:k.t,side:'LONG',kind:'uzun',entry:altG(k.pxA),qty:k.nBin/1000,date:bugun,stop:sg?sg.stop:(k.stop??null),t1:sg&&sg.t1!=null?sg.t1:((k.hedef||[])[0]??null),t2:sg&&sg.t2!=null?sg.t2:((k.hedef||[])[1]??null),zones:sg?sg.zones:(k.kademe||[]),src:L('Portföy aracı','Portfolio tool'),note:L('Portföy aracı','Portfolio tool'),hit:{}};
      d.srcStop=d.stop;d.stop0=d.stop;d.id=(Date.now()+n).toString(36);L0.push(d);n++});
    if(n){store.set('pf',L0);if(typeof syncPF==='function')syncPF(true)}
    const sx=sa.length?L(`stop seviyesinde ya da altında, eklenmedi: ${sa.join(', ')}`,`at or below stop, not added: ${sa.join(', ')}`):'';
    toast(n?L(`${n} hisse Portföy'e eklendi`,`${n} stocks added`)+(var_.length?L(` · zaten vardı: ${var_.join(', ')}`,` · already there: ${var_.join(', ')}`):'')+(sx?' · '+sx:''):(var_.length?L('Hepsi Portföy’de zaten var','All already in your portfolio')+(sx?' · '+sx:''):(sx||L('Eklenecek hisse yok','Nothing to add'))))};};

// --- Uzun vade portföyünü kur (erdem 21 Ara 2026: "min para miktarı ve elimizdeki para ile ne kadar ne almamız gerekiyor") ---
// Uzun vade ekranındaki Portföy listesinin altında katlanır kart: window.uvKurHTML(members, pz). Olaylar belge düzeyinde, app.js render'ına bağlı değil.
// Hedef: listedeki her hisseye eşit tutar (Para planı ile aynı kural). Para alt birimde (cent/kuruş) tamsayı; payların yüzdesi yalnız ekranda.
// Tam adet: her hisseye taban(pay/fiyat) adet; artan para, o an tutarı en düşük ve fiyatı artana sığan hisseye birer adet eklenerek harcanır (aşağı yuvarlama, eldeki paradan fazlası harcanmaz).
// Kesirli (yalnız ABD): adet binde bir hassasiyetle aşağı yuvarlanır. BIST'te kesirli yok.
// Stop'ta ya da altında olan, fiyatı olmayan hisse alınmaz (notta yazılır).
const UVSAP=20;   // "eşit paya yakın": her hissenin payı eşit payın ±%20'si içinde (en az para hesabı bu tanımla)
function uvAday(M,pz){const ok=[],sa=[],yok=[];(M||[]).forEach(m=>{const p=fy(m.t,m.close),s={t:m.t,px:p,stop:m.stop,sek:m.sector||''};
  const pxA=sayiAlt(p,2);if(!pxA){yok.push(kod(m.t));return}if(m.stop!=null&&stopAlti(s)){sa.push(kod(m.t));return}ok.push({t:m.t,pxA})});return {C:ok,sa,yok}}
// T: alt birim tutar; C: [{t,pxA,w?}], w tamsayı ağırlık, yoksa eşit (1). Döner {K:[{t,pxA,w,nBin,tut}], art}
function uvDagit(T,C,kesir){if(!(T>0)||!C.length)return {K:C.map(c=>({t:c.t,pxA:c.pxA,nBin:0,tut:0})),art:T>0?T:0};
  const W={};C.forEach((c,i)=>W[i]=c.w||1);const P=bolustur(T,W);
  const K=C.map((c,i)=>{const pay=P[i];if(kesir){const bin=bolAs(BI(pay)*1000n,c.pxA);return {t:c.t,pxA:c.pxA,w:c.w||1,nBin:bin,tut:bolAs(BI(bin)*BI(c.pxA),1000)}}const n=bolAs(pay,c.pxA);return {t:c.t,pxA:c.pxA,w:c.w||1,nBin:n*1000,tut:n*c.pxA}});
  let art=T-K.reduce((a,k)=>a+k.tut,0);
  // Ağırlıklı portföyde artan para, payı hedefinin +%UVSAP'ını aşacak hisseye verilmez, nakit kalır (yoksa en az tutar küçük fiyat oynamasında ikiye katlanıyordu). Eşit ağırlıkta eski davranış.
  const S=C.reduce((a,c)=>a+BI(c.w||0),0n),sig=k=>!S||!k.tut||BI(k.tut+k.pxA)*100n*S<=BI(T)*BI(k.w)*BI(100+UVSAP);
  if(!kesir)for(let i=0;i<20000;i++){let b=null;for(const k of K)if(k.pxA<=art&&sig(k)&&(!b||k.tut*b.w<b.tut*k.w||(k.tut*b.w===b.tut*k.w&&k.pxA<b.pxA)))b=k;if(!b)break;b.nBin+=1000;b.tut+=b.pxA;art-=b.pxA}
  return {K,art}}
// en büyük sapma: her hissenin tutarının eşit paya (harcanabilir T/N) oranı, yüzde puan değil göreli %. Yalnız göstermek için Number.
function uvSap(K,T){const N=K.length;if(!N||!(T>0))return null;const S=K.reduce((a,k)=>a+(k.w||1),0);return Math.max(...K.map(k=>{const e=T*(k.w||1)/S;return Math.abs(k.tut-e)/e*100}))}
// en az para: (1) her hisseden 1 adet = fiyatlar toplamı; (2) tam adetle her hisse eşit payın ±UVSAP içinde kalan en küçük tutar (%1 adımlarla taranır, yukarı 10'a yuvarlanır)
function uvEnAz(C){if(!C.length)return null;const top=C.reduce((a,c)=>a+c.pxA,0),agirlikli=C.some(c=>c.w);let T=top,yak=null;
  for(let i=0;i<800;i++){if(agirlikli)T=Math.ceil(T/1000)*1000;const r=uvDagit(T,C,false);if(r.K.every(k=>k.nBin>0)&&uvSap(r.K,T)<=UVSAP){yak=T;break}T=Math.max(T+1,bolAs(BI(T)*101n,100))}
  const yuk=v=>v==null?null:Math.ceil(v/1000)*1000;   // 10 $/₺'ye yukarı (alt birimde 1000)
  return {bir:top,yak:yuk(yak)}}
// Ağırlıklı portföyün en az parası (Tema ve Agresif portföy satırı): M [{t,close,weight}], ağırlık % (binde bire yuvarlı tamsayı). Tutarlar cent, yukarı yuvarlı.
// Döner {n, yak: tam adet ±UVSAP, zor: tutarı en çok yükselten hisse, kes(enAz): en küçük paya en az emir düşen toplam, yok: fiyatı olmayanlar} ya da null
// Portföy sekmesindeki tutar önerisi (agresif-pf.js) aynı para fonksiyonlarını kullanır; ikinci bir hesap yok.
window.uvPara={giris:s=>girisAlt(s),kutu:gAlt,tl2usd,kur:KUR,bolustur,bolAs,fiyat:(t,c)=>sayiAlt(fy(t,c),2),dagit:uvDagit,enAz:uvEnAz,kural:()=>{yukle();return PJ&&PJ.kural||null}};
const uvPE={};
window.uvPortfoyEnAz=function(M){const yok=[],C=[];(M||[]).forEach(m=>{const pxA=sayiAlt(fy(m.t,m.close),2),w=Math.round(Number(m.weight)*10);if(!pxA||!(w>0)){yok.push(kod(m.t));return}C.push({t:m.t,pxA,w})});
  if(!C.length)return null;const ad=C.map(c=>c.t).join(),ak=C.map(c=>c.pxA+':'+c.w).join()+'|'+yok.join();if(uvPE[ad]&&uvPE[ad].ak===ak)return uvPE[ad].E;
  const z=C.reduce((a,c)=>c.pxA*a.w>a.pxA*c.w?c:a,C[0]),T=C.reduce((a,c)=>a+c.w,0),mw=Math.min(...C.map(c=>c.w));
  const E={n:C.length,yak:uvEnAz(C).yak,zor:kod(z.t),kes:enAz=>Math.ceil(enAz*T/mw),yok};uvPE[ad]={ak,E};return E};
const UVK=()=>Object.assign({uvA:{},uvPb:'USD',uvKes:false},ST());
let uvM=null,uvPz='abd';
function uvKurIc(){const x=UVK(),pz=uvPz,{C,sa,yok}=uvAday(uvM,pz),B=pz==='bist'?'₺':'$',pb=pz==='bist'?'TL':(x.uvPb==='TL'&&KUR()?'TL':'USD'),kes=pz==='abd'&&!!x.uvKes;
  const pr=v=>nf(altG(v),v%100?2:0)+' '+B;
  if(!C.length)return `<div class="empty">${L('Listede alınabilecek hisse yok.','No buyable stock in the list.')}</div>`;
  const E=uvEnAz(C),mx=C.reduce((a,c)=>c.pxA>a.pxA?c:a,C[0]),mn=C.reduce((a,c)=>c.pxA<a.pxA?c:a,C[0]);
  let h=`<div class="lv"><span>${L(`Her hisseden 1 adet (${C.length} hisse)`,`1 share of each (${C.length} stocks)`)}</span><b style="white-space:nowrap">${pr(E.bir)}</b></div>
  <div class="note" style="margin:0 0 6px">${L(`Paylar eşit olmaz: en pahalı ${kod(mx.t)} ${pr(mx.pxA)}, en ucuz ${kod(mn.t)} ${pr(mn.pxA)}.`,`Weights are not equal: priciest ${kod(mx.t)} ${pr(mx.pxA)}, cheapest ${kod(mn.t)} ${pr(mn.pxA)}.`)}</div>
  <div class="lv"><span>${L(`Eşit paya yakın, tam adet`,`Near-equal, whole shares`)}</span><b style="white-space:nowrap">${E.yak?pr(E.yak):'—'}</b></div>`+
  `<div class="note" style="margin:0 0 6px">${L(`Her hissenin tutarı eşit payın ±%${UVSAP}'si içinde kalır.`,`Each stock stays within ±${UVSAP}% of an equal share.`)}</div>`+(pz==='abd'?`<div class="note" style="margin:0 0 6px">${L('Kesirli hisse alınabilen aracı kurumda alt sınırı aracı kurum belirler; hesap her tutarda çalışır.','With a broker that sells fractional shares the minimum is set by the broker; the calculation works for any amount.')}</div>`:'');
  const v=(x.uvA||{})[pz+pb]||0;
  h+=`<div style="display:flex;gap:6px;align-items:center;margin-top:8px"><input id="uvk_t" inputmode="decimal" placeholder="${L('Elindeki para','Your amount')}" value="${v?gAlt(v):''}" style="margin:0;flex:1">${pz==='abd'?`<div class="seg" style="margin:0;flex:0 0 96px">${['USD','TL'].map(c=>`<button data-uvpb="${c}" class="${pb===c?'on':''}">${c==='TL'?'₺':'$'}</button>`).join('')}</div>`:''}</div>
  <div style="display:flex;gap:6px;margin-top:6px">${pz==='abd'?`<button class="chip ${kes?'':'on'}" data-uvkes="0" style="margin:0">${L('Tam adet','Whole shares')}</button><button class="chip ${kes?'on':''}" data-uvkes="1" style="margin:0">${L('Kesirli adet','Fractional')}</button>`:''}<button class="btn" id="uvk_h" style="margin:0 0 0 auto;flex:0 0 110px">${L('Hesapla','Calculate')}</button></div>`;
  if(pz==='abd'&&x.uvPb==='TL'&&!KUR())h+=`<div class="note">${L('Dolar kuru yüklenemedi; tutarı $ gir.','USD rate not loaded; enter $.')}</div>`;
  if(v>0){let T=v;if(pb==='TL'&&pz==='abd')T=tl2usd(v);
    if(!(T>0))h+=`<div class="note">${L('Tutar çevrilemedi.','Amount could not be converted.')}</div>`;
    else{const r=uvDagit(T,C,kes),har=T-r.art,sp=uvSap(r.K,T),ad=k=>kes?nf(k.nBin/1000,3):String(k.nBin/1000);
      h+=`<div class="lv" style="margin-top:10px"><span>${L('Hisse · fiyat','Stock · price')}</span><span>${L('adet · tutar · pay','shares · amount · weight')}</span></div>`+
        r.K.map(k=>`<div class="lv"><span><b>${es(kod(k.t))}</b> <small class="mt">${pr(k.pxA)}</small></span><span>${k.nBin?`${ad(k)} · ${pr(k.tut)} · ${yz(har?k.tut/har*100:0,1)}`:`<small class="mt">${L('alınamadı','not bought')}</small>`}</span></div>`).join('')+
        `<div class="lv"><span>${L('Harcanan','Spent')}</span><b>${pr(har)}</b></div><div class="lv"><span>${L('Artan nakit','Cash left')}</span><b>${pr(r.art)}</b></div>`+
        (pb==='TL'&&pz==='abd'?`<div class="note" style="margin:0">${L(`${nf(altG(v),0)} ₺ = ${pr(T)} (1 $ = ${nf(KUR()/10000,4)} ₺, aşağı yuvarlandı)`,`${nf(altG(v),0)} ₺ = ${pr(T)} (1 $ = ${nf(KUR()/10000,4)} ₺, rounded down)`)}</div>`:'')+
        (r.K.some(k=>!k.nBin)?`<div class="note" style="margin:0">${L(`Bu tutarla ${r.K.filter(k=>!k.nBin).length} hisseye tam adet alınamıyor; en az ${pr(E.bir)} gerekir${pz==='abd'?' ya da kesirli adet seç':''}.`,`${r.K.filter(k=>!k.nBin).length} stocks can't be bought in whole shares; you need at least ${pr(E.bir)}${pz==='abd'?' or pick fractional':''}.`)}</div>`:
          sp!=null?`<div class="note" style="margin:0">${L(`Eşit paydan en büyük sapma %${nf(sp,0)}.`,`Largest gap from an equal share: ${nf(sp,0)}%.`)}</div>`:'')}}
  if(sa.length)h+=`<div class="note" style="margin:6px 0 0">${L(`Stop seviyesinde ya da altında olduğu için alınmadı: ${sa.join(', ')}.`,`Not bought, at or below stop: ${sa.join(', ')}.`)}</div>`;
  if(yok.length)h+=`<div class="note" style="margin:6px 0 0">${L(`Fiyatı olmadığı için alınmadı: ${yok.join(', ')}.`,`Not bought, no price: ${yok.join(', ')}.`)}</div>`;
  return h+`<div class="note" style="margin:8px 0 0">${L('Eşit tutar, bugünkü fiyat, komisyon hariç. Bu bir tutar hesabıdır; listenin getiri üstünlüğü kanıtlanmadı. Tutar yalnız bu telefonda kalır.','Equal amounts, today\'s price, before commission. This is an amount calculation; the list has no proven return edge. The amount stays on this phone.')}</div>`}
window.uvKurHTML=function(M,pz){uvM=M||[];uvPz=pz==='bist'?'bist':'abd';if(uvPz==='abd')yukle();return `<div id="uvk">${uvKurIc()}</div>`};
const uvYenile=()=>{const b=document.getElementById('uvk');if(b)b.innerHTML=uvKurIc()};
const uvOku=()=>{const e=document.getElementById('uvk_t');if(!e)return;const x=UVK(),pz=uvPz,pb=pz==='bist'?'TL':(x.uvPb==='TL'&&KUR()?'TL':'USD');let v=girisAlt(e.value);if(v<0){toast(L('Tutar çok büyük','Amount too large'));v=0}
  x.uvA=Object.assign({},x.uvA,{[pz+pb]:v>0?v:0});kaydet(x);uvYenile()};
if(typeof document!=='undefined'){document.addEventListener('click',e=>{const t=e.target;if(!t.closest||!t.closest('#uvk'))return;
  if(t.closest('#uvk_h'))return uvOku();
  const pb=t.closest('[data-uvpb]');if(pb){const x=UVK(),yeni=pb.dataset.uvpb;if(yeni==='TL'&&!KUR()){toast(L('Dolar kuru yok; tutarı $ gir','No USD rate; enter $'));return}x.uvPb=yeni;kaydet(x);return uvYenile()}
  const ks=t.closest('[data-uvkes]');if(ks){const x=UVK();x.uvKes=ks.dataset.uvkes==='1';kaydet(x);return uvYenile()}});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target&&e.target.id==='uvk_t')uvOku()});
document.addEventListener('change',e=>{if(e.target&&e.target.id==='uvk_t')uvOku()})}
})();
