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
const ST=()=>Object.assign({sure:'s3',dus:'d2',bek:10,hisse:true,fon:false,alan:[],para:{},goster:false},st.get('pa',{}));
const kaydet=x=>st.set('pa',x);
const pzlar=()=>MK==='genel'?['abd','bist']:(MK==='abd'||MK==='bist')?[MK]:[];
function pzSec(){const a=pzlar();let p=st.get('paPz','abd');if(!a.includes(p))p=a[0];return p}
function yukle(){if(PJ||PP)return;PP=fetch('data/portfoy_araci.json?'+(S?S.built:'')).then(r=>r.ok?r.json():null).catch(()=>null).then(j=>{PJ=j||{yok:1};PP=null;if(view==='arac'&&!detail)render(true)})}

// --- hesap ---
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
  if(tekP>0){const Lst=((P.liste||{})[pz]||[]).filter(s=>s.px);let C=x.alan.length?Lst.filter(s=>x.alan.includes(s.sek)):Lst;
    if(x.alan.length&&!C.length){C=Lst;o.not.push(L('Seçtiğin alanlarda Uzun vade listesinde hisse yok; tüm liste kullanıldı.','No long-term list stocks in the chosen sectors; the whole list was used.'))}
    else if(x.alan.length&&C.length<3)o.not.push(L(`Seçtiğin alanlarda listede ${C.length} hisse var; hisse payı bu kadar hisseye bölündü.`,`Only ${C.length} list stocks in the chosen sectors.`));
    const min=pz==='bist'?10000:500,N=Math.max(1,Math.min(10,C.length,Math.floor(tekP/min))),her=tekP/N;
    // önce eşit tutara göre aşağı yuvarla, artanla en düşük tutarlı hisseye birer adet ekle (eşitliği korur, nakitte az para kalır)
    const K=C.slice(0,N).map(s=>{const px=fy(s.t,s.px),n=Math.floor(her/px);return {g:'hisse',t:s.t,ad:s.ad,sek:s.sek,px,n,tut:n*px,kademe:s.kademe,stop:s.stop}});
    let art=tekP-K.reduce((a,k)=>a+k.tut,0);
    for(let i=0;i<500;i++){const k=K.filter(k=>k.px<=art).sort((a,b)=>a.tut-b.tut)[0];if(!k)break;k.n++;k.tut+=k.px;art-=k.px}
    K.filter(k=>k.n>0).forEach(k=>o.kalemler.push(k));kalan+=art;
    if(!C.length){kalan+=tekP;o.not.push(L('Uzun vade listesi şu an boş; hisse payı nakitte bekler.','The long-term list is empty; the stock share stays in cash.'))}}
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
function sonucHTML(x,pz){const o=hesap(x,pz),P=PJ,pb=PB[pz],sv=(SURE.find(s=>s[0]===x.sure)||[])[1],dv=(DUS.find(s=>s[0]===x.dus)||[])[1];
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
    K.forEach(k=>{h+=`<div class="lv" ${k.sek?`data-t="${es(k.t)}" style="cursor:pointer"`:''}><span>${k.t?`<b>${es(kod(k.t))}</b> `:''}<small class="mt">${es(k.ad||'')}${k.sek?' · '+sekAd(k.sek):''}${k.px?' · '+nf(k.px,2)+' '+pb:''}</small></span><span style="text-align:right">${k.n!=null?`<b>${k.n} ${L('adet','sh')}</b><br>`:''}<small class="mt">${para(k.tut,pz)}${k.gram?' · ~'+nf(k.gram,1)+' gr':''}</small></span></div>`});
    h+=`</div>`});
  const kd=o.kalemler.filter(k=>k.kademe&&k.kademe.length);
  if(kd.length)h+=`<div class="note">${L('Uzun vade listesi kademeli alım planı veriyor (A1 %40 · A2 %35 · A3 %25). Kademeli alacaksan adetleri bu oranlarla böl: ','The long-term list gives a tranche plan (A1 40% · A2 35% · A3 25%). If buying in tranches split the shares: ')}${kd.map(k=>`${es(kod(k.t))} A1 ${nf(k.kademe[0],2)}`).join(' · ')}.</div>`;
  o.not.forEach(n=>h+=`<div class="note" style="color:var(--o)">${es(n)}</div>`);
  const k2=(P.profil||{}).kaldirac_2x;
  h+=`<div class="note">${L(`Yılda bir (Ocak) payları yeniden ${pay.map(([,v])=>'%'+nf(v,0)).join(' / ')} oranına getir. Hisseler Uzun vade listesinden; biri listeden çıkarsa sat, yerine listedeki sıradakini al. Kaldıraçlı (2x/3x) ETF eklenmez${k2?`: 2x S&P geçmişte ${yz(k2.en_buyuk_dusus,0)} düştü`:''}.`,`Once a year (January) bring the shares back to ${pay.map(([,v])=>nf(v,0)+'%').join(' / ')}. Stocks come from the long-term list; if one leaves the list, sell it and buy the next one. No leveraged (2x/3x) ETFs${k2?`: 2x S&P fell ${nf(-k2.en_buyuk_dusus,0)}% in the past`:''}.`)}</div>`;
  if(new Date().getMonth()===0)h+=`<div class="card" style="border-color:var(--o)"><span style="color:var(--o)">${L('Ocak: yıllık dengeleme zamanı.','January: time for the yearly rebalance.')}</span></div>`;
  if(o.kalemler.some(k=>k.g==='hisse'&&k.n))h+=`<button class="btn" id="pa_ekle">${L('Hisseleri Portföyüme ekle','Add stocks to my portfolio')}</button>`;
  return h+`<p class="note" style="text-align:center">${L('Bu bir hesaptır, yatırım tavsiyesi değildir.','This is a calculation, not investment advice.')}</p>`}
window.paHTML=function(){
  const a=pzlar();let h=`<h2>${L('Portföy oluştur','Build a portfolio')} <small>${L('hesap telefonda yapılır','calculated on this phone')}</small></h2>`;
  if(!a.length)return h+`<div class="empty">${L('Araç ABD ve BIST için. Kripto için portföy dağılımı sınanmadı.','The tool covers US and BIST. No tested allocation for crypto.')}</div>`;
  yukle();const pz=pzSec(),x=ST();
  if(a.length>1)h+=`<div class="seg">${a.map(z=>`<button data-papz="${z}" class="${z===pz?'on':''}">${z==='abd'?'ABD':'BIST'}</button>`).join('')}</div>`;
  if(!PJ)return h+`<div class="empty">${L('Yükleniyor…','Loading…')}</div>`;
  if(PJ.yok||!PJ.profil)return h+`<div class="empty">${L('Araç verisi bir sonraki analizde gelecek.','Tool data arrives with the next analysis.')}</div>`;
  return h+(x.goster&&x.para[pz]?sonucHTML(x,pz):soruHTML(x,pz))};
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
  const ek=$('#pa_ekle');if(ek)ek.onclick=()=>{const pz=pzSec(),o=hesap(ST(),pz),L0=PF(),bugun=new Date().toISOString().slice(0,10);let n=0,var_=[];
    o.kalemler.filter(k=>k.g==='hisse'&&k.n&&k.t).forEach(k=>{if(L0.some(p=>p.t===k.t)){var_.push(kod(k.t));return}
      let sg=null;try{sg=suggest(k.t,'uzun')}catch(e){}
      const d={t:k.t,side:'LONG',kind:'uzun',entry:+k.px.toFixed(4),qty:k.n,date:bugun,stop:sg?sg.stop:(k.stop??null),t1:sg?sg.t1:null,t2:sg?sg.t2:null,zones:sg?sg.zones:(k.kademe||[]),src:L('Portföy aracı','Portfolio tool'),note:L('Portföy aracı','Portfolio tool'),hit:{}};
      d.srcStop=d.stop;d.stop0=d.stop;d.id=(Date.now()+n).toString(36);L0.push(d);n++});
    if(n){store.set('pf',L0);if(typeof syncPF==='function')syncPF(true)}
    toast(n?L(`${n} hisse Portföy'e eklendi`,`${n} stocks added`)+(var_.length?L(` · zaten vardı: ${var_.join(', ')}`,` · already there: ${var_.join(', ')}`):''):L('Hepsi Portföy’de zaten var','All already in your portfolio'))};};
})();
