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

// --- sorular ---
const SURE=[['s1',L('1 yıldan az','Under 1 year'),20],['s2',L('1–3 yıl','1–3 years'),40],['s3',L('3–5 yıl','3–5 years'),60],['s4',L('5–10 yıl','5–10 years'),80],['s5',L('10+ yıl','10+ years'),100]];
const DUS=[['d1','%10',20,10],['d2','%20',60,20],['d3','%30',80,30],['d4',L('%40 ve üstü','40% or more'),100,null]];
const BEK=[[5,'%5'],[10,'%10'],[15,'%15'],[20,'%20+']];
const SEK=[['teknoloji',L('Teknoloji','Technology')],['saglik',L('Sağlık','Health')],['enerji',L('Enerji','Energy')],['finans',L('Finans','Financials')],['sanayi',L('Sanayi','Industrials')],['tuketim',L('Tüketim','Consumer')],['iletisim',L('İletişim','Communication')],['hammadde',L('Hammadde','Materials')],['gayrimenkul',L('Gayrimenkul','Real estate')],['kamu',L('Kamu hizmeti','Utilities')]];
const sekAd=k=>(SEK.find(x=>x[0]===k)||[0,L('Diğer','Other')])[1];
const ST=()=>Object.assign({sure:'s3',dus:'d2',bek:10,hisse:true,fon:false,alan:[],para:{},goster:false,mod:'',paraTL:0},st.get('pa',{}));
const kaydet=x=>st.set('pa',x);
const pzlar=()=>MK==='genel'?['abd','bist']:(MK==='abd'||MK==='bist')?[MK]:[];
function pzSec(){const a=pzlar();let p=st.get('paPz','abd');if(!a.includes(p))p=a[0];return p}
function yukle(){if(PJ||PP)return;PP=fetch('data/portfoy_araci.json?'+(S?S.built:'')).then(r=>r.ok?r.json():null).catch(()=>null).then(j=>{PJ=j||{yok:1};PP=null;if(view==='arac'&&!detail)render(true)})}

// --- hesap ---
// Uzun vade listesinden eşit tutarlı hisse seçimi: en çok 10 hisse (ABD hisse başına ≥500 $, BIST ≥10.000 ₺); aşağı yuvarla, artanla en düşük tutarlıya birer adet ekle.
function hisseSec(pz,tekP,alan,not){const P=PJ||{},Lst=((P.liste||{})[pz]||[]).filter(s=>s.px);let C=alan&&alan.length?Lst.filter(s=>alan.includes(s.sek)):Lst;
  if(alan&&alan.length&&!C.length){C=Lst;not.push(L('Seçtiğin alanlarda Uzun vade listesinde hisse yok; tüm liste kullanıldı.','No long-term list stocks in the chosen sectors; the whole list was used.'))}
  else if(alan&&alan.length&&C.length<3)not.push(L(`Seçtiğin alanlarda listede ${C.length} hisse var; hisse payı bu kadar hisseye bölündü.`,`Only ${C.length} list stocks in the chosen sectors.`));
  if(!C.length){not.push(pz==='abd'?L('ABD uzun vade listesi şu an boş; bu pay nakitte bekler.','The US long-term list is empty; this share stays in cash.'):L('BIST uzun vade listesi şu an boş; bu pay nakitte bekler.','The BIST long-term list is empty; this share stays in cash.'));return {K:[],art:tekP}}
  // en az 3, en çok 10 hisse; tutar büyüdükçe hisse sayısı artar (ABD ~300 $, BIST ~5.000 ₺ başına bir hisse)
  const min=pz==='bist'?5000:300,N=Math.min(10,C.length,Math.max(3,Math.floor(tekP/min))),her=tekP/N;
  // ABD: listenin ilk N hissesi; biri bile payından pahalıysa hepsi kesirli adet. BIST: pahalı hisse atlanır, sıradaki alınır (BIST'te kesirli adet yok).
  const tam=pz==='abd'?C.slice(0,N):C.filter(s=>fy(s.t,s.px)<=her);
  if(pz==='abd'&&tam.some(s=>fy(s.t,s.px)>her)){   // yalnız payından pahalı hisseler kesirli adet, diğerleri tam adet
    not.push(L('Payından pahalı hisselerde adet kesirli (ondalık). Kesirli ABD hissesi alınabilen aracı kurumlarda geçerli.','Shares pricier than their slot are fractional (brokers that offer fractional US shares).'));
    const K=tam.map(s=>{const px=fy(s.t,s.px),ks=px>her,n=ks?Math.floor(her/px*1000)/1000:Math.floor(her/px);return {g:'hisse',pz,t:s.t,ad:s.ad,sek:s.sek,px,n,kesir:ks,tut:n*px,kademe:s.kademe,stop:s.stop}});
    let art=tekP-K.reduce((a,k)=>a+k.tut,0);
    for(let i=0;i<500;i++){const k=K.filter(k=>!k.kesir&&k.px<=art).sort((a,b)=>a.tut-b.tut)[0];if(!k)break;k.n++;k.tut+=k.px;art-=k.px}
    return {K:K.filter(k=>k.n>0),art}}
  const K=tam.slice(0,N).map(s=>{const px=fy(s.t,s.px),n=Math.floor(her/px);return {g:'hisse',pz,t:s.t,ad:s.ad,sek:s.sek,px,n,tut:n*px,kademe:s.kademe,stop:s.stop}});
  if(K.length<3)not.push(L(`Bu tutarla listeden ${K.length} hisseye tam adet alınabiliyor.`,`Only ${K.length} list stocks can be bought in whole shares with this amount.`));
  let art=tekP-K.reduce((a,k)=>a+k.tut,0);
  for(let i=0;i<500;i++){const k=K.filter(k=>k.px<=art).sort((a,b)=>a.tut-b.tut)[0];if(!k)break;k.n++;k.tut+=k.px;art-=k.px}
  return {K:K.filter(k=>k.n>0),art}}
// Hisse payı = süre ve düşüş cevabının küçüğü. ABD: kalan %90 tahvil (IEF) + %10 nakit (SGOV); piyasa kuralı "Çık" iken hisse payı tahvile.
// BIST: herkese hisse %40, altın %60 (erdem kararı 15 Ara 2026); süre/düşüş cevabı BIST'te payı değiştirmez, düşüş sınırı uyarısı yine çalışır.
function hesap(x,pz){
  const P=PJ||{},sv=(SURE.find(s=>s[0]===x.sure)||SURE[2])[2],dv=(DUS.find(s=>s[0]===x.dus)||DUS[1])[2];let h=Math.min(sv,dv);
  if(pz==='bist')h=40;   // erdem kararı 15 Ara 17:17 TR: BIST'te herkese %40 hisse / %60 altın (2005-2026 en çok kazandıran karışım)
  const m=+(x.para[pz]||0),cik=pz==='abd'&&P.kural&&P.kural.cik;
  const pay=pz==='abd'?{hisse:h,tahvil:(100-h)*0.9,nakit:(100-h)*0.1}:{hisse:h,altin:100-h};
  const pr=((P.profil||{})[pz]||{})[h]||null;
  const o={h,pay,pr,m,cik,kalemler:[],not:[]};if(!m)return o;
  const hp=m*h/100;let kalan=0;
  // hisse payının içi
  const hisseP=cik?0:hp,fonP=x.fon&&x.hisse?hisseP/2:x.fon?hisseP:0,tekP=hisseP-fonP;
  if(fonP>0){if(pz==='abd'){const px=fy('SPY',(P.fon||{}).SPY),n=px?Math.floor(fonP/px):0;o.kalemler.push({g:'hisse',t:'SPY',ad:L('S&P 500 endeks fonu','S&P 500 index fund'),px,n,tut:n*px});kalan+=fonP-n*px}
    else o.kalemler.push({g:'hisse',t:'',ad:L('BIST 100 endeks fonu (borsa yatırım fonu)','BIST 100 index fund (ETF)'),tut:fonP})}
  if(tekP>0){const r=hisseSec(pz,tekP,x.alan,o.not);r.K.forEach(k=>o.kalemler.push(k));kalan+=r.art}
  if(pz==='abd'){const tp=m*pay.tahvil/100+(cik?hp:0),ipx=(P.fon||{}).IEF,n=ipx?Math.floor(tp/ipx):0;
    o.kalemler.push({g:'tahvil',t:'IEF',ad:L('ABD orta vade devlet tahvili fonu','US intermediate Treasury fund'),px:ipx,n,tut:n*ipx});kalan+=tp-n*ipx;
    o.kalemler.push({g:'nakit',t:'SGOV',ad:L('Kısa vade hazine bonosu fonu ya da nakit','Short-term T-bill fund or cash'),tut:m*pay.nakit/100+kalan})}
  else{const ap=m*pay.altin/100+kalan,g=(P.fon||{}).gram_altin_tl;o.kalemler.push({g:'altin',t:'',ad:L('Altın (gram altın ya da altın fonu)','Gold (gram gold or gold fund)'),tut:ap,gram:g?ap/g:null})}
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
  return `<div class="card"><b>1 · ${L('Ne kadar para yatıracaksın?','How much will you invest?')}</b><input id="pa_m" inputmode="decimal" placeholder="${pz==='bist'?'100000':'10000'}" value="${x.para[pz]?nf(x.para[pz],0):''}" style="margin:8px 0 4px"><div class="note" style="margin:0">${L(`Tutar ${pb} cinsinden. Bu bilgi yalnız bu telefonda kalır.`,`Amount in ${pb}. Stays on this phone only.`)}</div></div>
  <div class="card"><b>2 · ${L('Bu parayı ne kadar süre bekletebilirsin?','How long can you leave this money invested?')}</b><div style="margin-top:8px">${wrap(SURE.map(s=>chip(x.sure===s[0],`data-pas="${s[0]}"`,s[1])).join(''))}</div></div>
  <div class="card"><b>3 · ${L('Paran bir dönem en çok ne kadar düşerse satmadan beklersin?','What is the largest drop you would sit through without selling?')}</b><div style="margin-top:8px">${wrap(DUS.map(s=>chip(x.dus===s[0],`data-pad="${s[0]}"`,s[1])).join(''))}</div></div>
  <div class="card"><b>4 · ${L('Yıllık ne kadar getiri bekliyorsun?','What yearly return do you expect?')}</b><div style="margin-top:8px">${wrap(BEK.map(s=>chip(+x.bek===s[0],`data-pab="${s[0]}"`,s[1])).join(''))}</div></div>
  <div class="card"><b>5 · ${L('Hisse payını nasıl kuralım?','How should the stock share be built?')}</b> <small class="mt">${L('birden çok seçilebilir','multiple choice')}</small><div style="margin-top:8px">${wrap(chip(x.hisse,'data-pat="hisse"',L('Uzun vade listesinden hisseler','Stocks from the long-term list'))+chip(x.fon,'data-pat="fon"',pz==='abd'?L('Endeks fonu (SPY)','Index fund (SPY)'):L('BIST 100 endeks fonu','BIST 100 index fund')))}</div>
  ${x.hisse?`<div class="note" style="margin:4px 0 6px">${L('Alan (boş bırakırsan hepsi):','Sectors (empty = all):')}</div>${wrap(SEK.filter(([k])=>((PJ&&PJ.liste&&PJ.liste[pz])||[]).some(s=>s.sek===k)).map(([k,a])=>chip(x.alan.includes(k),`data-paa="${k}"`,a)).join(''))}`:''}</div>
  <button class="btn" id="pa_hes">${L('Portföyü hesapla','Build portfolio')}</button>`}
function sonucHTML(x,pz){const o=hesap(x,pz);lastO=o;const P=PJ,pb=PB[pz],sv=(SURE.find(s=>s[0]===x.sure)||[])[1],dv=(DUS.find(s=>s[0]===x.dus)||[])[1];
  const RN={hisse:'var(--b,#2962FF)',tahvil:'#7A5AF8',nakit:'#6b7280',altin:'#C9A227'},AD={hisse:L('Hisse','Stocks'),tahvil:L('Tahvil','Bonds'),nakit:L('Nakit','Cash'),altin:L('Altın','Gold')};
  const pay=Object.entries(o.pay).filter(([,v])=>v>0);
  let h=`<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><small class="mt">${es(sv)} · ${L('en çok','max')} ${es(dv)} ${L('düşüş','drop')} · ${para(o.m,pz)}</small><button class="chip" id="pa_deg" style="margin:0">${L('Değiştir','Edit')}</button></div>
  <h2 style="margin:8px 0 6px">${pay.map(([k,v])=>`${AD[k]} %${nf(v,0)}`).join(' · ')}</h2>
  <div style="display:flex;height:22px;border-radius:6px;overflow:hidden;margin:4px 0 2px">${pay.map(([k,v])=>`<div style="flex:${v};background:${RN[k]};color:#fff;font-size:11px;font-weight:700;display:grid;place-items:center;white-space:nowrap;overflow:hidden">${v>=15?AD[k]+' '+para(o.m*v/100,pz):''}</div>`).join('')}</div></div>`;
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
    K.forEach(k=>{h+=`<div class="lv" ${k.sek?`data-t="${es(k.t)}" style="cursor:pointer"`:''}><span>${k.t?`<b>${es(kod(k.t))}</b> `:''}<small class="mt">${altSatir(k,pb)}</small></span><span style="text-align:right">${k.n!=null?`<b>${k.kesir?nf(k.n,3):k.n} ${L('adet','sh')}</b><br>`:''}<small class="mt">${para(k.tut,pz)}${k.gram?' · ~'+nf(k.gram,1)+' gr':''}</small></span></div>`});
    h+=`</div>`});
  const kd=o.kalemler.filter(k=>k.kademe&&k.kademe.length);
  if(kd.length)h+=`<div class="note">${L('Uzun vade listesi kademeli alım planı veriyor (A1 %40 · A2 %35 · A3 %25). Kademeli alacaksan adetleri bu oranlarla böl: ','The long-term list gives a tranche plan (A1 40% · A2 35% · A3 25%). If buying in tranches split the shares: ')}${kd.map(k=>`${es(kod(k.t))} A1 ${nf(k.kademe[0],2)}`).join(' · ')}.</div>`;
  o.not.forEach(n=>h+=`<div class="note" style="color:var(--o)">${es(n)}</div>`);
  const k2=(P.profil||{}).kaldirac_2x;
  h+=`<div class="note">${L(`Yılda bir (Ocak) payları yeniden ${pay.map(([,v])=>'%'+nf(v,0)).join(' / ')} oranına getir. Hisseler Uzun vade listesinden; biri listeden çıkarsa sat, yerine listedeki sıradakini al. Kaldıraçlı (2x/3x) ETF eklenmez${k2?`: 2x S&P geçmişte ${yz(k2.en_buyuk_dusus,0)} düştü`:''}.`,`Once a year (January) bring the shares back to ${pay.map(([,v])=>nf(v,0)+'%').join(' / ')}. Stocks come from the long-term list; if one leaves the list, sell it and buy the next one. No leveraged (2x/3x) ETFs${k2?`: 2x S&P fell ${nf(-k2.en_buyuk_dusus,0)}% in the past`:''}.`)}</div>`;
  if(new Date().getMonth()===0)h+=`<div class="card" style="border-color:var(--o)"><span style="color:var(--o)">${L('Ocak: yıllık dengeleme zamanı.','January: time for the yearly rebalance.')}</span></div>`;
  if(o.kalemler.some(k=>k.g==='hisse'&&k.n))h+=`<button class="btn" id="pa_ekle">${L('Hisseleri Portföyüme ekle','Add stocks to my portfolio')}</button>`;
  return h+`<p class="note" style="text-align:center">${L('Bu bir hesaptır, yatırım tavsiyesi değildir.','This is a calculation, not investment advice.')}</p>`}

// --- TL modları (erdem onayı 15 Ara 2026; engine/portfoy_araci/modlar.py, 2005-2026, çıta TL mevduat) ---
// Genel ve ABD görünümünde. BIST görünümünde gösterilmez (BIST görünümünde ABD içeriği olmaz).
const MODAD={saglam:[L('Sağlam','Steady'),'#22AB94'],dengeli:[L('Dengeli','Balanced'),'#5B8CFF'],agresif:[L('Agresif','Aggressive'),'#F59E0B'],doviz_altin:[L('Dolar + Altın','Dollar + Gold'),'#C9A227']};
const VAD={mevduat:L('Mevduat','Deposit'),altin:L('Altın','Gold'),abd:L('ABD','US'),bist:'BIST'},VRN={mevduat:'#6b7280',altin:'#C9A227',abd:'#2962FF',bist:'#7A5AF8'};
const modVar=()=>(MK==='genel'||MK==='abd')&&PJ&&PJ.modlar&&PJ.modlar.liste;
const pc=n=>EN()?nf(n,0)+'%':'%'+nf(n,0);
const agr=w=>Object.entries(w).filter(([,v])=>v>0).map(([k,v])=>`${VAD[k]} ${pc(v*100)}`).join(' · ');
const art1=x=>x==null?'—':(x>0?'+':'')+yz(x,0);
const ayAd=a=>{if(!a)return'';const [y,m]=a.split('-');return (EN()?['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']:['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'])[+m-1]+' '+y};
// Tutar TL ya da $ girilir (erdem 18 Ara). İçeride TL'ye çevrilir: kuruşa yuvarlanır. Getiriler dolar cinsinden önde, TL yanında.
const r2=v=>Math.round(v*100)/100;
const KUR=()=>(PJ&&PJ.fon||{}).usdtry||null;
function tutarTL(x){const pb=x.pb||'TL',v=+(x.tutar!=null?x.tutar:x.paraTL||0);if(!v)return 0;if(pb==='USD'){const u=KUR();return u?r2(v*u):0}return r2(v)}
const gp=(x,tl)=>{const u=KUR();if((x.pb||'TL')==='USD'&&u)return `${nf(tl/u,0)} $`;return `${nf(tl,0)} ₺`};          // seçili para biriminde
const gp2=(x,tl)=>{const u=KUR();if(!u)return '';return (x.pb||'TL')==='USD'?`${nf(tl,0)} ₺`:`~${nf(tl/u,0)} $`};       // öteki birimde
function tutarHTML(x){const pb=x.pb||'TL',v=x.tutar!=null?x.tutar:x.paraTL;
  return `<div class="card"><label class="note" style="display:block;margin:0">${L('Yatıracağın tutar · yalnız bu telefonda kalır','Amount · stays on this phone')}</label>
  <div style="display:flex;gap:6px;align-items:center"><input id="pa_tl" inputmode="decimal" placeholder="${pb==='USD'?'10000':'500000'}" value="${v?nf(v,0):''}" style="margin:6px 0;flex:1"><div class="seg" style="margin:0;flex:0 0 96px">${['TL','USD'].map(c=>`<button data-papb="${c}" class="${pb===c?'on':''}">${c==='TL'?'₺':'$'}</button>`).join('')}</div></div>
  ${v&&KUR()?`<div class="note" style="margin:0">${pb==='USD'?`= ${nf(tutarTL(x),0)} ₺`:`≈ ${nf(tutarTL(x)/KUR(),0)} $`} · 1 $ = ${nf(KUR(),2)} ₺</div>`:''}
  <button class="btn" id="pa_tlhes" style="margin-top:6px">${L('Dağıt','Allocate')}</button></div>`}
const USD=o=>o&&o.usd?o.usd:null;
function modSecHTML(x){const M=PJ.modlar,F=M.faiz_bugun||{},mu=M.mevduat_usd,m=tutarTL(x);
  let h=tutarHTML(x)+`<div class="card"><b>${L('Çıta: TL mevduat','Benchmark: TL deposit')} ${mu?`${yz(mu.yillik,1)} ${L('/ yıl, dolar cinsinden','/ yr in dollars')} · `:''}${yz(M.mevduat.yillik,1)} ${L('/ yıl TL','/ yr in TL')}</b><div class="note" style="margin:2px 0 0">${L(`2005–2026 ortalaması (brüt). Bugün: politika faizi %${nf(F.politika,0)}, 1 ay vadeli mevduat %${nf(F.mevduat_1ay,1)} (${ayAd(F.mevduat_ay)}). Getiriler önce dolar, sonra TL cinsinden.`,`2005–2026 average (gross). Today: policy rate ${nf(F.politika,0)}%, 1-month deposit ${nf(F.mevduat_1ay,1)}%. Returns in dollars first, then TL.`)}</div></div><h2>${L('Mod seç','Pick a mode')}</h2>`;
  Object.entries(M.liste).forEach(([k,o])=>{const [ad,c]=MODAD[k]||[k,'var(--line)'];
    const d=USD(o)||o;
    h+=`<div class="card" data-pamod="${k}" style="border-left:3px solid ${c};cursor:pointer"><div class="lv" style="border:0;padding-top:0"><span><b style="font-size:16px">${ad}</b></span><span style="text-align:right"><b style="color:var(--g)">${USD(o)?'$ ':''}${yz(d.yillik,1)} ${L('/ yıl','/ yr')}</b>${USD(o)?`<br><small class="mt">₺ ${yz(o.yillik,1)} ${L('/ yıl','/ yr')}</small>`:''}</span></div>
    <div class="note" style="margin:0 0 4px">${m?Object.entries(o.agirlik).filter(([,v])=>v>0).map(([q,v])=>`${VAD[q]} ${gp(x,m*v)}`).join(' · '):agr(o.agirlik)}</div>
    <div class="lv"><span>${L('En büyük düşüş','Max drawdown')}${USD(o)?' ($)':''}</span><span><b style="color:var(--r)">${yz(d.en_buyuk_dusus,0)}</b></span></div>
    <div class="lv"><span>${L('En kötü 1 yıl','Worst 1 year')}${USD(o)?' ($)':''}</span><span><b>${art1(d.en_kotu_1y)}</b></span></div>
    <div class="lv" style="border:0"><span>${L('Mevduatı geçtiği dönemler: 1 / 5 yıl','Beat deposits: 1 / 5-year periods')}</span><span><b>${yz(o.mevduati_gecti_1y,0)} / ${yz(o.mevduati_gecti_5y,0)}</b></span></div></div>`});
  return h+`<button class="btn sec" data-pamod="kendim">${L('Kendim seçeyim (5 soru) →','Choose myself (5 questions) →')}</button>`}
function modHesap(x){const P=PJ,o0=P.modlar.liste[x.mod],w=o0.agirlik,m=tutarTL(x),u=(P.fon||{}).usdtry,g=(P.fon||{}).gram_altin_tl,cik=P.kural&&P.kural.cik;
  const o={w,m,o0,kalemler:[],not:[],cik};if(!m)return o;let dep=m*w.mevduat;
  if(w.abd>0){const abdTL=m*w.abd;
    if(!u){dep+=abdTL;o.not.push(L('Dolar kuru alınamadı; ABD payı şimdilik mevduatta.','No USD rate; the US share stays in deposits for now.'))}
    else if(cik){const usd=abdTL/u,ipx=(P.fon||{}).IEF,n=ipx?Math.floor(usd/ipx):0;o.kalemler.push({g:'abd',t:'IEF',ad:L('ABD orta vade devlet tahvili fonu (kural: Çık)','US intermediate Treasury fund (rule: exit)'),px:ipx,n,tut:n*ipx*u,usd:n*ipx});dep+=abdTL-n*ipx*u}
    else{const r=hisseSec('abd',abdTL/u,[],o.not);r.K.forEach(k=>{k.g='abd';k.usd=k.tut;k.tut=k.tut*u;o.kalemler.push(k)});dep+=r.art*u}}
  if(w.bist>0){const r=hisseSec('bist',m*w.bist,[],o.not);r.K.forEach(k=>{k.g='bist';o.kalemler.push(k)});dep+=r.art}
  if(w.altin>0)o.kalemler.push({g:'altin',ad:L('Gram altın ya da altın fonu','Gram gold or gold fund'),tut:m*w.altin,gram:g?m*w.altin/g:null});
  if(dep>0.5)o.kalemler.push({g:'mevduat',ad:L('TL mevduat (1 ay vadeli) ya da para piyasası fonu','TL deposit (1 month) or money market fund'),tut:dep});
  return o}
function modSonucHTML(x){const P=PJ,M=P.modlar,[ad]=MODAD[x.mod]||[x.mod];
  let h=`<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:17px">${ad}</b><button class="chip" id="pa_modgeri" style="margin:0">${L('Mod değiştir','Change mode')}</button></div>
  </div>`+tutarHTML(x);
  const o=modHesap(x),w=o.w,os=o.o0,mv=M.mevduat,ou=USD(os),mu=M.mevduat_usd;
  h+=`<div style="display:flex;height:22px;border-radius:6px;overflow:hidden;margin:0 0 10px">${Object.entries(w).filter(([,v])=>v>0).map(([k,v])=>`<div style="flex:${v};background:${VRN[k]};color:#fff;font-size:10.5px;font-weight:700;display:grid;place-items:center;white-space:nowrap;overflow:hidden;padding:0 2px">${v>=0.2?VAD[k]+' '+pc(v*100):pc(v*100)}</div>`).join('')}</div>`;
  const iki=(a,b,d)=>ou&&mu?`<b>$ ${yz(a,d)}</b> <small class="mt">· ₺ ${yz(b,d)}</small>`:`<b>${yz(b,d)}</b>`;
  h+=`<div class="card"><b>${L('Faize karşı (2005–2026)','Against deposits (2005–2026)')}</b> <small class="mt">${L('dolar · TL','dollars · TL')}</small>
    <div class="lv"><span>${L('Bu mod, yıllık','This mode, yearly')}</span><span style="color:var(--g)">${iki(ou&&ou.yillik,os.yillik,1)}</span></div>
    <div class="lv"><span>${L('TL mevduat (brüt), yıllık','TL deposit (gross), yearly')}</span><span>${iki(mu&&mu.yillik,mv.yillik,1)}</span></div>
    <div class="lv"><span>${L('Mevduatı geçtiği dönemler','Beat deposits in')}</span><span><b>${L(`1 yılda ${yz(os.mevduati_gecti_1y,0)} · 3 yılda ${yz(os.mevduati_gecti_3y,0)} · 5 yılda ${yz(os.mevduati_gecti_5y,0)}`,`1y ${nf(os.mevduati_gecti_1y,0)}% · 3y ${nf(os.mevduati_gecti_3y,0)}% · 5y ${nf(os.mevduati_gecti_5y,0)}%`)}</b></span></div>
    <div class="lv"><span>${L('En büyük düşüş','Max drawdown')}</span><span style="color:var(--r)">${iki(ou&&ou.en_buyuk_dusus,os.en_buyuk_dusus,0)}</span></div>
    <div class="lv"><span>${L('En kötü 1 yıl','Worst 1 year')}</span><span>${ou&&mu?`<b>$ ${art1(ou.en_kotu_1y)}</b> <small class="mt">· ₺ ${art1(os.en_kotu_1y)}</small>`:`<b>${art1(os.en_kotu_1y)}</b>`}</span></div>
    <div class="note" style="margin:6px 0 0">${L('Dolar sonucu: aynı portföyün her günkü TL değeri o günün kuruyla dolara çevrildi. Mevduat brüt faizle alındı (stopaj düşülmedi). ABD payı S&P 500 fonu ve kur artışıyla, ABD piyasa kuralı dahil; BIST payı BIST 100 (temettüsüz), altın gram altın TL ile sınandı. Bu dönemde TL hızlı değer kaybetti ve altın çok güçlüydü. Tek tek hisseler endeksten daha çok oynar.','Deposits at gross rates. US share tested with an S&P 500 fund in TL incl. the US market rule; BIST with BIST 100 (price index); gold in TL. The TL fell fast and gold was very strong in this period. Single stocks move more than the index.')}</div></div>`;
  if(P.kural&&w.abd>0)h+=`<div class="card"><div class="lv" style="border:0"><span><b style="color:${o.cik?'var(--r)':'var(--g)'}">● ${L('ABD piyasa kuralı','US market rule')}: ${o.cik?L('Çık','Exit'):L('İçeride kal','Stay in')}</b></span><span class="mt">${es((P.kural.tarih||'').split('-').reverse().join('.'))}</span></div><div class="note" style="margin:0">${o.cik?L('ABD payı şimdilik ABD tahvil fonunda (IEF). Kural "İçeride kal"a dönünce ABD hisselerini yeniden al.','The US share sits in the bond fund (IEF) for now.'):L('Kural "Çık" derse ABD hisselerini satıp ABD tahvil fonuna (IEF) geç; bu sayfa o gün bunu gösterir.','If the rule says exit, sell US stocks and move to the bond fund (IEF); this page shows it that day.')}</div></div>`;
  if(!o.m)return h;
  lastO=o;const u=(P.fon||{}).usdtry;
  h+=`<h2>${L('Ne alacaksın','What to buy')} <small>${L('bugünkü fiyatla','at today’s price')}${u?` · 1 $ = ${nf(u,2)} ₺`:''}</small></h2>`;
  [['mevduat',L('Mevduat','Deposit')],['altin',L('Altın','Gold')],['abd',L('ABD hisse','US stocks')],['bist',L('BIST hisse','BIST stocks')]].forEach(([g,a])=>{const K=o.kalemler.filter(k=>k.g===g);if(!K.length)return;
    const top=K.reduce((s,k)=>s+k.tut,0);
    h+=`<div class="sec">${a} · ${gp(x,top)}${KUR()?` <span style="text-transform:none;letter-spacing:0">(${gp2(x,top)})</span>`:''}${g==='mevduat'?' · '+L('adetten artan dahil','incl. leftovers'):''}</div><div class="card" style="padding:4px 14px">`;
    K.forEach(k=>{const pb=k.pz==='abd'||k.t==='IEF'?'$':'₺';h+=`<div class="lv" ${k.sek?`data-t="${es(k.t)}" style="cursor:pointer"`:''}><span>${k.t?`<b>${es(kod(k.t))}</b> `:''}<small class="mt">${altSatir(k,pb)}</small></span><span style="text-align:right">${k.n!=null?`<b>${k.kesir?nf(k.n,3):k.n} ${L('adet','sh')}</b><br>`:''}<small class="mt">${k.usd!=null?nf(k.usd,0)+' $ · ':''}${nf(k.tut,0)} ₺${k.gram?' · ~'+nf(k.gram,1)+' gr':''}</small></span></div>`});
    h+=`</div>`});
  o.not.forEach(n=>h+=`<div class="note" style="color:var(--o)">${es(n)}</div>`);
  h+=`<div class="note">${L(`Yılda bir (Ocak) payları yeniden ${agr(w)} oranına getir. Hisseler Uzun vade listelerinden; biri listeden çıkarsa sat, yerine listedeki sıradakini al. Kaldıraçlı (2x/3x) ETF eklenmez.`,`Once a year (January) rebalance to ${agr(w)}. Stocks come from the long-term lists. No leveraged ETFs.`)}</div>`;
  if(new Date().getMonth()===0)h+=`<div class="card" style="border-color:var(--o)"><span style="color:var(--o)">${L('Ocak: yıllık dengeleme zamanı.','January: time for the yearly rebalance.')}</span></div>`;
  if(o.kalemler.some(k=>(k.g==='abd'||k.g==='bist')&&k.n&&k.t&&k.t!=='IEF'))h+=`<button class="btn" id="pa_ekle">${L('Hisseleri Portföyüme ekle','Add stocks to my portfolio')}</button>`;
  return h+`<p class="note" style="text-align:center">${L('Bu bir hesaptır, yatırım tavsiyesi değildir.','This is a calculation, not investment advice.')}</p>`}
let lastO=null;
window.paHTML=function(){
  const a=pzlar();let h=`<h2>${L('Para planı','Money plan')} <small>${L('hesap telefonda yapılır','calculated on this phone')}</small></h2>`;
  if(!a.length)return h+`<div class="empty">${L('Araç ABD ve BIST için. Kripto için portföy dağılımı sınanmadı.','The tool covers US and BIST. No tested allocation for crypto.')}</div>`;
  yukle();const pz=pzSec(),x=ST();
  if(!PJ)return h+`<div class="empty">${L('Yükleniyor…','Loading…')}</div>`;
  if(PJ.yok||!PJ.profil)return h+`<div class="empty">${L('Araç verisi bir sonraki analizde gelecek.','Tool data arrives with the next analysis.')}</div>`;
  if(modVar()&&!x.mod)return h+modSecHTML(x);
  if(modVar()&&x.mod&&x.mod!=='kendim'&&PJ.modlar.liste[x.mod])return h+modSonucHTML(x);
  const gb=modVar()?`<button class="chip" id="pa_modlar" style="margin:0 0 10px">‹ ${L('Modlar','Modes')}</button>`:'';
  return h+gb+(a.length>1?`<div class="seg">${a.map(z=>`<button data-papz="${z}" class="${z===pz?'on':''}">${z==='abd'?'ABD':'BIST'}</button>`).join('')}</div>`:'')+(x.goster&&x.para[pz]?sonucHTML(x,pz):soruHTML(x,pz))};
window.paBind=function(){
  const x=ST(),up=f=>{f(x);kaydet(x);render(true)},$=s=>document.querySelector(s);
  const okuM=()=>{const e=$('#pa_m');if(!e)return;const v=parseFloat(String(e.value).replace(/[^\d,.]/g,'').replace(/\./g,'').replace(',','.'));const pz=pzSec();if(v>0)x.para[pz]=v;else delete x.para[pz];kaydet(x)};
  const m=$('#pa_m');if(m)m.onchange=okuM;
  document.querySelectorAll('[data-papz]').forEach(e=>e.onclick=()=>{okuM();st.set('paPz',e.dataset.papz);render(true)});
  document.querySelectorAll('[data-pas]').forEach(e=>e.onclick=()=>{okuM();up(x=>x.sure=e.dataset.pas)});
  document.querySelectorAll('[data-pad]').forEach(e=>e.onclick=()=>{okuM();up(x=>x.dus=e.dataset.pad)});
  document.querySelectorAll('[data-pab]').forEach(e=>e.onclick=()=>{okuM();up(x=>x.bek=+e.dataset.pab)});
  document.querySelectorAll('[data-pat]').forEach(e=>e.onclick=()=>{okuM();up(x=>{const k=e.dataset.pat;x[k]=!x[k];if(!x.hisse&&!x.fon)x[k==='hisse'?'fon':'hisse']=true})});
  document.querySelectorAll('[data-paa]').forEach(e=>e.onclick=()=>{okuM();up(x=>{const k=e.dataset.paa;x.alan=x.alan.includes(k)?x.alan.filter(a=>a!==k):[...x.alan,k]})});
  const hb=$('#pa_hes');if(hb)hb.onclick=()=>{okuM();const y=ST();if(!y.para[pzSec()])return toast(L('Önce tutarı gir','Enter an amount first'));y.goster=true;kaydet(y);render()};
  const dg=$('#pa_deg');if(dg)dg.onclick=()=>up(x=>x.goster=false);
  document.querySelectorAll('[data-pamod]').forEach(e=>e.onclick=()=>up(x=>x.mod=e.dataset.pamod));
  const mg=$('#pa_modgeri')||$('#pa_modlar');if(mg)mg.onclick=()=>up(x=>x.mod='');
  const okuTL=()=>{const e=$('#pa_tl');if(!e)return;const v=parseFloat(String(e.value).replace(/[^\d,.]/g,'').replace(/\./g,'').replace(',','.'));x.tutar=v>0?v:0;x.pb=x.pb||'TL';kaydet(x)};
  const tl=$('#pa_tl');if(tl)tl.onchange=okuTL;const th=$('#pa_tlhes');if(th)th.onclick=()=>{okuTL();if(!x.tutar)return toast(L('Önce tutarı gir','Enter an amount first'));if(x.pb==='USD'&&!KUR())return toast(L('Dolar kuru yok; tutarı ₺ gir','No USD rate; enter ₺'));render(true)};
  document.querySelectorAll('[data-papb]').forEach(e=>e.onclick=()=>{okuTL();const yeni=e.dataset.papb,u=KUR();up(x=>{if(x.pb!==yeni&&x.tutar&&u)x.tutar=Math.round(yeni==='USD'?x.tutar/u:x.tutar*u);x.pb=yeni})});
  const ek=$('#pa_ekle');if(ek)ek.onclick=()=>{const o=lastO||{kalemler:[]},L0=PF(),bugun=new Date().toISOString().slice(0,10);let n=0,var_=[];
    o.kalemler.filter(k=>(k.g==='hisse'||k.g==='abd'||k.g==='bist')&&k.n&&k.t&&k.t!=='IEF'&&k.t!=='SPY'||(k.g==='hisse'&&k.t==='SPY'&&k.n)).forEach(k=>{if(L0.some(p=>p.t===k.t)){var_.push(kod(k.t));return}
      let sg=null;try{sg=suggest(k.t,'uzun')}catch(e){}
      const d={t:k.t,side:'LONG',kind:'uzun',entry:+k.px.toFixed(4),qty:k.n,date:bugun,stop:sg?sg.stop:(k.stop??null),t1:sg?sg.t1:null,t2:sg?sg.t2:null,zones:sg?sg.zones:(k.kademe||[]),src:L('Portföy aracı','Portfolio tool'),note:L('Portföy aracı','Portfolio tool'),hit:{}};
      d.srcStop=d.stop;d.stop0=d.stop;d.id=(Date.now()+n).toString(36);L0.push(d);n++});
    if(n){store.set('pf',L0);if(typeof syncPF==='function')syncPF(true)}
    toast(n?L(`${n} hisse Portföy'e eklendi`,`${n} stocks added`)+(var_.length?L(` · zaten vardı: ${var_.join(', ')}`,` · already there: ${var_.join(', ')}`):''):L('Hepsi Portföy’de zaten var','All already in your portfolio'))};};
})();
