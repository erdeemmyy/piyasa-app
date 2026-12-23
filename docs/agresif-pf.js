// Portföy sekmesi içeriği (erdem, 23 Ara 2026): tutar önerisi (agParaHTML), Agresif portföy (agPfHTML), en az para satırı (agEnAzHTML), ortak alım etiketi (agEtiket).
// ABD verisidir: BIST ve kripto görünümünde boş döner.
// Veri: summary.json agresif_pf (engine/agresif_pf.py). Tutar: uvPortfoyEnAz (portfoy-araci.js, tamsayı cent), "Bu portföyü kur" ile aynı hesap.
(function(){
'use strict';
const L=(tr,en)=>window.LANG==='en'?en:tr;
const EMIR=100,KOMISYON=150;   // örnek en az emir ve emir başına komisyon, cent
const para=c=>L('','$')+(c/100).toLocaleString(L('tr-TR','en-US'),{maximumFractionDigits:0})+L(' $','');
const yz=v=>L('%'+v,v+'%');
const BAYRAK={nakit:['nakit yakıyor','burning cash'],borc:['borcu ağır','heavy debt'],hisse:['hisse artırıyor','issuing shares']};
const ABD=()=>MK==='abd'||MK==='genel';
const kat=v=>Number(v).toLocaleString(L('tr-TR','en-US'),{minimumFractionDigits:2,maximumFractionDigits:2});

window.agEnAzHTML=function(M){
  if(typeof uvPortfoyEnAz!=='function'||!ABD())return'';
  const E=uvPortfoyEnAz(M);if(!E||E.yak==null)return'';
  const canli=(M||[]).some(m=>LIVE[m.t]&&LIVE[m.t].p),gun=String((S&&S.close_date)||'').split('-').reverse().join('.');
  const kom=KOMISYON*100*E.n;   // toplam komisyonun tutarın %1'i olduğu tutar
  return `<div class="card" style="padding:10px 14px"><div class="lv"><span><b>${L('En az gereken para','Minimum amount needed')}</b></span><b style="white-space:nowrap">${para(E.yak)}</b></div>
  <div class="note" style="margin:0">${L(`Tam adetle, her pay hedefin ±%20’si içinde. Tutarı en çok ${esc(E.zor)} yükseltiyor. Kesirli adetle ${para(E.kes(EMIR))} yeter (en az emir 1 $ ise); emir başına 1,5 $ komisyon varsa ${para(kom)} altında komisyon %1’i geçer.`,
    `Whole shares, each weight within ±20% of target. ${esc(E.zor)} raises the amount the most. With fractional shares ${para(E.kes(EMIR))} is enough (if the minimum order is $1); at $1.50 commission per order, below ${para(kom)} the commission exceeds 1%.`)} ${canli?L('Fiyat: canlı.','Price: live.'):L(`Fiyat: ${esc(gun)} kapanışı.`,`Price: ${esc(gun)} close.`)}${E.yok.length?' '+L(`Fiyatı olmadığı için hesaba girmedi: ${esc(E.yok.join(', '))}.`,`Left out, no price: ${esc(E.yok.join(', '))}.`):''}</div></div>`};

// Alım etiketi: kural engine/uzun_akis.oneri, 3 kapanış teyitli (agresif_pf.etiket). Elinde varsa TUT; tezi bozan olay girilmişse TEZ BOZULDU.
// Trade olarak açılan pozisyon portföy hissesi sayılmaz
const uzunMu=x=>x.side!=='SHORT'&&!/^(gunluk|haftalik|aylik)$/.test(x.kind||'');
const ELDE=t=>{try{return PF().some(x=>x.t===t&&uzunMu(x))}catch(e){return false}};
const AD={AL:['AL','BUY'],KADEMELI:['KADEMELİ AL','BUY IN STAGES'],BEKLE:['BEKLE','WAIT']};
const RENK={AL:'--g',KADEMELI:'--g',BEKLE:'--mute'};
function kosul(E){
  const s50=fmt(E.s50),s200=fmt(E.s200);
  if(E.ham==='BEKLE'&&E.e!=='BEKLE')return L(`Fiyat 50 ve 200 günlük ortalamanın altına indi (${s50} · ${s200}). Şimdi alma; 3 kapanış sürerse BEKLE olur.`,`Price fell below its 50- and 200-day averages (${s50} · ${s200}). Do not buy now; becomes WAIT if it holds for 3 closes.`);
  if(E.ham!==E.e)return L(`Koşul değişiyor: 3 kapanış sürerse ${AD[E.ham][0]} olur (50 gün ${s50}, 200 gün ${s200}).`,`Changing: becomes ${AD[E.ham][1]} if it holds for 3 closes (50-day ${s50}, 200-day ${s200}).`);
  if(E.e==='BEKLE')return L(`${fmt(Math.min(E.s50,E.s200))} üstünde 3 kapanış yaparsa alım uyarısı gelir.`,`You get a buy alert after 3 closes above ${fmt(Math.min(E.s50,E.s200))}.`);
  if(E.e==='AL')return L(`200 günlük ortalamanın (${s200}) üstünde, RSI ${E.rsi}. Payın tamamı alınabilir.`,`Above the 200-day average (${s200}), RSI ${E.rsi}. The full weight can be bought.`);
  const parca=L('1/3 şimdi, kalan iki parça birer ay arayla.','1/3 now, the other two parts a month apart.');
  return (E.px>=E.s200?L(`RSI ${E.rsi}, hızlı yükseldi. `,`RSI ${E.rsi}, rose fast. `):L(`50 günlüğün (${s50}) üstünde ama 200 günlüğün (${s200}) altında. `,`Above the 50-day (${s50}) but below the 200-day (${s200}). `))+parca}
function durum(m){
  const E=m.et&&AD[m.et.e]&&AD[m.et.ham]?m.et:null,el=ELDE(m.t);
  if(m.boz)return{k:'BOZUK',ad:L('TEZ BOZULDU','THESIS BROKEN'),r:'--r',c:`${L(m.boz.tr,m.boz.en)} ${el?L('Elinde var: satmayı değerlendir.','You hold it: consider selling.'):L('Alma.','Do not buy.')}`};
  if(el)return{k:'TUT',ad:L('TUT','HOLD'),r:'--b',c:L('Elinde var, satma nedeni işaretlenmedi. ','You hold it, no sell reason flagged. ')+(E?`${L('Ek alım','Adding')}: ${L(...AD[E.e])}. ${kosul(E)}`:'')};
  if(!E)return{k:'BEKLE',ad:L(...AD.BEKLE),r:'--mute',c:L('200 günlük fiyat geçmişi dolmadı; alım etiketi henüz hesaplanamıyor.','Less than 200 days of prices; no buy label yet.')};
  return{k:E.e,ad:L(...AD[E.e]),r:RENK[E.e],c:kosul(E)}}
// Tema portföyü için aynı etiket (app.js keyAct): [rozet, neden, renk] ya da veri yoksa null
const temaEt=t=>{const T=S&&S.agresif_pf&&S.agresif_pf.tema;if(!T||!(t in T))return null;const a=(S.agresif_pf.uye||[]).find(m=>m.t===t);return{t,et:T[t],boz:a&&a.boz}};
window.agEtiket=function(t){const m=temaEt(t);if(!m)return null;const d=durum(m);return[d.k==='BOZUK'?'TEZ BOZULDU':d.k==='KADEMELI'?'KADEMELİ AL':d.k,d.c,`var(${d.r})`]};

// BEKLE'den alıma geçiş ve tez bozulması bildirimi: hisse başına bir kez (30 gün), Bildirimler sayfasına da yazılır. Uygulama kapalıyken: engine/alerts.py agresif().
const TEKRAR=30*864e5;
window.agBildir=function(){try{
  if(!store.get('kirilim',true)||!S||!S.agresif_pf||kapiAcik())return 0;
  const seen=store.get('agSeen',{}),now=Date.now(),Y=[];Object.keys(seen).forEach(k=>{if(now-seen[k]>TEKRAR)delete seen[k]});
  const U=S.agresif_pf.uye||[],T=S.agresif_pf.tema||{};
  U.concat(Object.keys(T).filter(t=>!U.some(m=>m.t===t)).map(t=>({t,et:T[t]}))).forEach(m=>{const E=m.et;
    if(m.boz){const k='b|'+m.t+'|'+m.boz.gun;if(!seen[k]){seen[k]=now;Y.push({t:m.t,b:L('Tez bozuldu','Thesis broken'),m:L(m.boz.tr,m.boz.en)})}return}
    if(!E||!E.yeni||!AD[E.e]||E.e==='BEKLE'||ELDE(m.t)||seen['a|'+m.t])return;seen['a|'+m.t]=now;
    Y.push({t:m.t,b:L('Alım zamanı: ','Time to buy: ')+L(...AD[E.e]),m:`${fmt(E.px)} · ${kosul(E)}`})});
  store.set('agSeen',seen);if(!Y.length)return 0;
  Y.forEach(x=>bldEkle(x));
  if(Y.length===1)notify(`${Y[0].t} · ${Y[0].b}`,Y[0].m,'ag'+Y[0].t,`./#t=${encodeURIComponent(Y[0].t)}&w=uzun`);
  else notify(`${L('Agresif portföy','Aggressive portfolio')}: ${Y.length} ${L('uyarı','alerts')}`,Y.slice(0,6).map(x=>`${x.t} · ${x.b}`).join('\n')+(Y.length>6?`\n+${Y.length-6}`:''),'ag','./#bildirim');
  return Y.length}catch(e){return 0}};
if(typeof document!=='undefined'){setInterval(()=>{if(!document.hidden)agBildir()},15*60e3);setTimeout(()=>agBildir(),9000);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)agBildir()})}

function satir(m){
  const p=price(m.t,m.close),d=durum(m),e=k=>esc(L(m[k],m[k+'_en']));
  return `<div class="row cpf" data-t="${esc(m.t)}"><div class="puan" style="color:var(--gold);font-size:11.5px">${yz(m.w)}</div>
    <div class="tk"><b>${esc(m.t)}</b></div>
    <div class="mid"><div class="act" style="color:var(${d.r})">${d.ad}</div></div>
    <div class="px"><b>${fmt(p)}</b><small>${pct((p/m.ref-1)*100,1)}</small></div>
    <div class="lvls full" style="color:var(--txt)"><span>${esc(d.c)}</span></div>
    ${m.bayrak.length?`<div class="lvls full" style="color:var(--r)">${m.bayrak.filter(b=>BAYRAK[b]).map(b=>`<span>⚠ ${L(...BAYRAK[b])}</span>`).join('')}</div>`:''}
    <div class="lvls full" style="color:var(--txt)"><b>${e('ad')}</b></div>
    <div class="lvls full" style="color:var(--txt)">${e('tez')}</div>
    ${m.gerek?`<div class="lvls full" style="color:var(--gold)"><span><b>${L('Ne olmalı, ne zaman belli olur','What must happen, and when we will know')}:</b> ${e('gerek')}</span></div>`:''}
    <div class="lvls full"><span>Risk: ${e('risk')}</span></div>
    <div class="lvls full"><span>${L('Satma nedeni','Sell if')}: ${e('bozan')}</span></div></div>`}

// ---------- toplam paraya göre öneri ----------
// Para tamsayı cent. Paylar uvDagit ile (half-even; artan cent en büyük paya), adet ve parça AŞAĞI yuvarlanır; şimdi + ayrılan + artan = girilen tutar.
// Nakit uydurulmaz: BEKLE hisselerinin payı + KADEMELİ AL'ın kalan iki parçası + adetten artan. Para planı'ndaki ABD piyasa kuralı "Çık" ise şimdi alım yok, hepsi nakitte.
const ORNEK=1000000,KAR=[['iki',L=>L('Yarı yarıya','Half and half')],['ag',L=>L('Yalnız Agresif','Aggressive only')],['tema',L=>L('Yalnız Tema','Theme only')]];
const PST=()=>Object.assign({a:0,pb:'USD',kar:'iki',kes:null,ekle:false},store.get('agPara',{}));
const p2=c=>L('','$')+(c/100).toLocaleString(L('tr-TR','en-US'),{minimumFractionDigits:c%100?2:0,maximumFractionDigits:2})+L(' $','');
function agListe(kar){
  const A=S.agresif_pf,U=A.uye||[],TM=(S.claude_pf||{}).members||[],W={},yok=[];
  const ekle=(t,c,w)=>{const x=Math.round(Number(w)*10);if(!(x>0))return;if(W[t]){W[t].w+=x;return}const pxA=uvPara.fiyat(t,c);if(!pxA){yok.push(t);return}W[t]={t,pxA,w:x}};
  if(kar!=='tema')U.forEach(m=>ekle(m.t,m.close,m.w));
  if(kar!=='ag')TM.forEach(m=>ekle(m.t,m.close,m.weight));
  return{C:Object.values(W),yok}}
// Alım izni: AL, KADEMELI ya da neden alınmadığı (BEKLE, DUSTU = bugün iki ortalamanın altına indi, BOZUK)
const agEt=t=>{const m=((S.agresif_pf||{}).uye||[]).find(x=>x.t===t)||temaEt(t)||{t};if(m.boz)return'BOZUK';if(!m.et||!AD[m.et.e])return'BEKLE';return m.et.ham==='BEKLE'&&m.et.e!=='BEKLE'?'DUSTU':m.et.e};
const agCik=()=>{const k=uvPara.kural();return!!(k&&k.cik)};
// Eldeki uzun vadeli hisseye ekleme (erdem 23 Ara: trade kazancı uzun vadeye). Hiçbir şey satılmaz.
// Hedef = (listedeki hisselerin değeri + yeni para) × pay. Yeni para, hedefinin altında kalan ve bugün alım etiketi olan hisselere açığı kadar gider (KADEMELİ: açığın 1/3'ü); kalanı nakit.
function agEkle(N,kar,kes){
  const {C,yok}=agListe(kar);if(!C.length||!(N>0))return null;
  const cik=agCik(),EL={};PF().filter(uzunMu).forEach(x=>{const q=Math.round(Number(x.qty)*1000);if(q>0)EL[x.t]=(EL[x.t]||0)+q});
  let V=0;const D={},W={};C.forEach(x=>{W[x.t]=x.w;D[x.t]=EL[x.t]?uvPara.bolAs(BigInt(EL[x.t])*BigInt(x.pxA),1000):0;V+=D[x.t]});
  const H=uvPara.bolustur(V+N,W),G={};let top=0;
  C.forEach(x=>{const e=agEt(x.t),g=Math.max(0,H[x.t]-D[x.t]),a=cik?0:e==='AL'?g:e==='KADEMELI'?uvPara.bolAs(g,3):0;if(a>0){G[x.t]=a;top+=a}});
  const P=top<=N?G:uvPara.bolustur(N,G),o={T:N,kes:kes!==false,cik,yok,V,K:[],simdi:0};
  C.forEach(x=>{if(!P[x.t])return;let n=uvPara.bolAs(BigInt(P[x.t])*1000n,x.pxA);if(!o.kes)n-=n%1000;const s=uvPara.bolAs(BigInt(n)*BigInt(x.pxA),1000);if(s>0){o.simdi+=s;o.K.push({t:x.t,pxA:x.pxA,e:agEt(x.t),n,s,ay:0})}});
  o.nakit=N-o.simdi;return o}
window.agEkle=agEkle;
function agHesap(T,kar,kes){
  const {C,yok}=agListe(kar);if(!C.length||!(T>0))return null;
  const enAz=uvPara.enAz(C).yak,k=kes==null?(enAz==null||T<enAz):kes,R=uvPara.dagit(T,C,k),cik=agCik();
  const o={T,kes:k,enAz,cik,yok,K:[],simdi:0,kad:0,bek:0,art:R.art};
  R.K.forEach(x=>{const e=agEt(x.t);let n=0;
    if(!cik&&e==='AL')n=x.nBin;
    else if(!cik&&e==='KADEMELI'&&x.nBin>0)n=k?uvPara.bolAs(x.nBin,3):Math.max(1,uvPara.bolAs(x.nBin/1000,3))*1000;
    const s=n===x.nBin?x.tut:uvPara.bolAs(BigInt(n)*BigInt(x.pxA),1000),ay=x.tut-s;
    o.simdi+=s;if(e==='KADEMELI')o.kad+=ay;else o.bek+=ay;o.K.push({t:x.t,pxA:x.pxA,e,n,s,ay,tut:x.tut})});
  o.nakit=T-o.simdi;return o}
window.agHesap=agHesap;
function paraIc(){
  const x=PST(),kur=uvPara.kur(),pb=x.pb==='TL'&&kur?'TL':'USD',v=x.a>0?x.a:0,T=v?(pb==='TL'?uvPara.tl2usd(v):v):x.ekle?ORNEK/10:ORNEK;
  let h=`<div class="seg" style="margin:8px 0">${[[0,'Sıfırdan kur','Start from zero'],[1,'Üstüne ekle','Add new money']].map(([k,a,b])=>`<button data-agek="${k}" class="${!!x.ekle===!!k?'on':''}">${L(a,b)}</button>`).join('')}</div><div class="note" style="margin:0 0 6px">${v?L('Tutar yalnız bu telefonda kalır.','The amount stays on this phone.'):x.ekle?L('Örnek: 1.000 $. Eklemek istediğin tutarı yaz.','Example: $1,000. Enter the amount you want to add.'):L('Örnek: 10.000 $. Hisseye ayırdığın parayı yaz, hesap değişsin.','Example: $10,000. Enter the money you set aside for stocks.')}</div>
  <div style="display:flex;gap:6px;align-items:center"><input id="agp_t" inputmode="decimal" placeholder="${L('Tutar','Amount')}" value="${v?uvPara.kutu(v):''}" style="margin:0;flex:1;min-width:0"><div class="seg" style="margin:0;flex:0 0 84px">${['USD','TL'].map(c=>`<button data-agpb="${c}" class="${pb===c?'on':''}">${c==='TL'?'₺':'$'}</button>`).join('')}</div><button class="btn" id="agp_h" style="margin:0;flex:0 0 92px">${L('Hesapla','Calculate')}</button></div>
  <div class="seg" style="margin:8px 0">${KAR.map(([k,f])=>`<button data-agkar="${k}" class="${x.kar===k?'on':''}">${f(L)}</button>`).join('')}</div>`;
  const o=T>0?(x.ekle?agEkle:agHesap)(T,x.kar,x.kes):null;if(!o)return h+`<div class="note">${L('Hesap için fiyat ya da tutar yok.','No price or amount to calculate with.')}</div>`;
  const oran=c=>yz((c/T*100).toLocaleString(L('tr-TR','en-US'),{maximumFractionDigits:0})),sat=(a,c,k)=>`<div class="lv"><span>${k?`<b>${a}</b>`:a}</span><b style="white-space:nowrap">${p2(c)} <small class="mt">${oran(c)}</small></b></div>`;
  const alT=al=>`<div class="lv" style="margin-top:4px"><span><b>${L('Şimdi alınacaklar','Buy now')}</b></span><span class="mt">${L('adet · tutar','shares · amount')}</span></div>`+(al.length?al.map(k=>`<div class="lv"><span><b>${esc(k.t)}</b> <small class="mt">${p2(k.pxA)} · ${k.e==='KADEMELI'?L('1. parça','part 1'):L(...AD.AL)}</small></span><span style="white-space:nowrap">${ad(k.n)} · <b>${p2(k.s)}</b></span></div>`).join(''):`<div class="note">${L('Şu an alım etiketi olan ve payı eksik hisse yok.','No stock is both below target and has a buy label right now.')}</div>`),ad=n=>(n/1000).toLocaleString(L('tr-TR','en-US'),{maximumFractionDigits:3});
  const B=x.kar==='iki'&&!x.ekle?uvPara.bolustur(T,{ag:1,tema:1}):null;
  h+=`<div style="display:flex;gap:6px;margin-bottom:4px"><button class="chip ${o.kes?'':'on'}" data-agkes="0" style="margin:0">${L('Tam adet','Whole shares')}</button><button class="chip ${o.kes?'on':''}" data-agkes="1" style="margin:0">${L('Kesirli adet','Fractional')}</button></div>`;
  if(x.ekle)h+=`<div class="note" style="margin:4px 0">${L('Yalnız kapanmış işlemlerin net kârını aktar; toplamda zarar ettiğin dönemde aktarma. Vergi ve komisyon payını önce ayır.','Move only net profit from closed trades; skip periods where you lost money overall. Set aside tax and commission first.')}</div>`;
  if(o.cik)h+=`<div class="note" style="color:var(--r)">${L('ABD piyasa kuralı “Çık” diyor (Para planı ile aynı): şimdi alım yok, para nakitte bekler.','The US market rule says “Exit” (same as Money plan): no buying now, the money waits in cash.')}</div>`;
  if(x.ekle)return h+sat(L('Şimdi hisse al','Buy stocks now'),o.simdi,1)+sat(L('Nakitte beklet','Keep in cash'),o.nakit,1)+`<div class="lv"><span>${L('Elindeki uzun vadeli hisseler','Long-term stocks you hold')}</span><b>${p2(o.V)}</b></div>`+alT(o.K.sort((a,b)=>b.s-a.s))+(o.K.length*KOMISYON*100>o.simdi&&o.K.length?`<div class="note">${L(`Emir başına 1,5 $ komisyon varsa ${o.K.length} emir ${p2(o.K.length*KOMISYON)} tutar, alımın %1’inden fazla. O durumda parayı biriktir ya da listenin başındaki birkaç hisseyi al.`,`At $1.50 commission per order, ${o.K.length} orders cost ${p2(o.K.length*KOMISYON)}, over 1% of the purchase. In that case save up, or buy only the first few on the list.`)}</div>`:'')+`<div class="note" style="margin-bottom:0">${L('Para, payı hedefin altında kalan ve bugün alım etiketi olan hisselere gider; hiçbir şey satılmaz. Kalanı alım uyarısını bekler. Elindekiler Varlıklarım’dan okunur, 2 haftalık ve 2 aylık işlemler sayılmaz. Bu düzen sınanmadı.','Money goes to stocks below their target weight with a buy label today; nothing is sold. The rest waits for a buy alert. Holdings come from My holdings; 2-week and 2-month trades are not counted. This method is untested.')}${o.yok.length?` ${L('Fiyatı yok','No price')}: ${esc(o.yok.join(', '))}.`:''}</div>`;
  h+=sat(L('Şimdi hisse al','Buy stocks now'),o.simdi,1)+sat(L('Nakitte tut','Keep in cash'),o.nakit,1)
    +sat(L('· BEKLE hisseleri için','· for WAIT stocks'),o.bek)+(o.kad?sat(L('· KADEMELİ AL’ın kalan iki parçası','· remaining two parts of BUY IN STAGES'),o.kad):'')+(o.art?sat(L('· adetten artan','· left over from rounding'),o.art):'');
  if(B)h+=`<div class="lv"><span>${L('Hedef: Agresif / Tema','Target: Aggressive / Theme')}</span><b style="white-space:nowrap">${p2(B.ag)} / ${p2(B.tema)}</b></div>`;
  h+=`<div class="note" style="margin:4px 0 8px">${L('Nakit, alım etiketi gelmemiş hisselerin payıdır; uyarı geldikçe azalır. Bu oran','Cash is the share of stocks without a buy label; it shrinks as alerts arrive. This ratio')}${x.kar==='iki'?L(' ve yarı yarıya bölüşüm',' and the half-half split'):''}${L(' sınanmadı. 3 yıldan önce lazım olacak parayı buraya koyma; toplam birikimin dağılımı Para planı’nda.',x.kar==='iki'?' are untested. Do not put money here that you need within 3 years; Money plan covers your total savings.':' is untested. Do not put money here that you need within 3 years; Money plan covers your total savings.')}</div>`;
  const al=o.K.filter(k=>k.s>0).sort((a,b)=>b.s-a.s),bk=o.K.filter(k=>k.ay>0).sort((a,b)=>b.ay-a.ay);
  h+=alT(al);
  if(bk.length)h+=katla('agbek',L('Nakitte bekleyen paylar','Shares waiting in cash'),String(bk.length),bk.map(k=>`<div class="lv"><span><b>${esc(k.t)}</b> <small class="mt">${k.e==='KADEMELI'?L('kalan parçalar','remaining parts'):k.e==='DUSTU'?L('koşulu bozuldu, şimdi alma','condition lost, do not buy now'):L(...(AD[k.e]||['TEZ BOZULDU','THESIS BROKEN']))}</small></span><b>${p2(k.ay)}</b></div>`).join(''));
  const az=o.K.filter(k=>!k.tut);
  if(!o.kes&&o.enAz!=null&&T<o.enAz)h+=`<div class="note">${L(`Tam adetle paylar bozulur${az.length?`; ${az.length} hisseye para yetmiyor`:''}. Hedef paylar için en az ${para(o.enAz)} gerekir.`,`Weights are distorted with whole shares${az.length?`; ${az.length} stocks cannot be bought`:''}. Target weights need at least ${para(o.enAz)}.`)}</div>`;
  if(o.kes)h+=`<div class="note">${L('Kesirli adet, bunu sunan aracı kurumda olur.','Fractional shares need a broker that offers them.')}${o.enAz!=null&&T<o.enAz?' '+L(`Tam adet için en az ${para(o.enAz)} gerekir.`,`Whole shares need at least ${para(o.enAz)}.`):''}</div>`;
  if(o.yok.length)h+=`<div class="note">${L('Fiyatı olmadığı için girmedi','Left out, no price')}: ${esc(o.yok.join(', '))}</div>`;
  return h+`<div class="note" style="margin-bottom:0">${L('Sıfırdan kurulacakmış gibi hesaplanır; elindeki hisseler düşülmez. Komisyon hariç.','Calculated as if starting from zero; your holdings are not deducted. Before commission.')}</div>`}
window.agParaHTML=function(){if(!S||!S.agresif_pf||!ABD()||typeof uvPara==='undefined')return'';return `<div class="card" style="padding:12px 14px"><b>${L('Paranı nasıl dağıtırsın','How to split your money')}</b><div id="agp">${paraIc()}</div></div>`};
window.agParaYenile=()=>{const b=document.getElementById('agp');if(b)b.innerHTML=paraIc()};
const paraOku=()=>{const e=document.getElementById('agp_t');if(!e)return;const v=uvPara.giris(e.value);if(v<0)toast(L('Tutar çok büyük','Amount too large'));store.set('agPara',{...PST(),a:v>0?v:0});agParaYenile()};
if(typeof document!=='undefined'){document.addEventListener('click',e=>{const t=e.target;if(!t.closest||!t.closest('#agp'))return;let b;
  if(t.closest('#agp_h'))return paraOku();
  if(b=t.closest('[data-agpb]')){if(b.dataset.agpb==='TL'&&!uvPara.kur())return toast(L('Dolar kuru yok; tutarı $ gir','No USD rate; enter $'));store.set('agPara',{...PST(),pb:b.dataset.agpb});return agParaYenile()}
  if(b=t.closest('[data-agek]')){store.set('agPara',{...PST(),ekle:b.dataset.agek==='1',a:0,kes:null});return agParaYenile()}
  if(b=t.closest('[data-agkar]')){store.set('agPara',{...PST(),kar:b.dataset.agkar});return agParaYenile()}
  if(b=t.closest('[data-agkes]')){store.set('agPara',{...PST(),kes:b.dataset.agkes==='1'});return agParaYenile()}});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target&&e.target.id==='agp_t')paraOku()});
document.addEventListener('change',e=>{if(e.target&&e.target.id==='agp_t')paraOku()})}

window.agPfHTML=function(){
  const A=S&&S.agresif_pf,U=(A&&A.uye)||[];if(!U.length||!ABD())return'';
  const gun=String(A.asof||'').split('-').reverse().join('.'),sn=A.senaryo||[],DU=U.map(durum),say=k=>DU.filter(d=>d.k===k).length;
  const ret=U.reduce((a,m)=>a+m.w/100*(price(m.t,m.close)/m.ref-1),0)*100;
  const ic=`${window.agEnAzHTML(U.map(m=>({t:m.t,close:m.close,weight:m.w})))}
  <div class="card" style="padding:10px 14px"><div class="lv"><span>${esc(gun)} ${L('fiyatından bugüne','price to today')}</span><b>${pct(ret,1)}</b></div>
  <div class="lv"><span>${L('Bugünkü etiketler','Labels today')}</span><b style="text-align:right">${[['AL',...AD.AL],['KADEMELI',...AD.KADEMELI],['TUT','TUT','HOLD'],['BEKLE',...AD.BEKLE],['BOZUK','TEZ BOZULDU','THESIS BROKEN']].filter(x=>say(x[0])).map(x=>`${L(x[1],x[2])} ${say(x[0])}`).join(' · ')}</b></div>
  <div class="note" style="margin:0">${L('BEKLE’den alıma geçince bir kez bildirim gelir. Etiketler sınamada üstünlük göstermedi: AL etiketliler 12 ayda ortalamanın 2,2 puan gerisinde kaldı.','You get one alert when WAIT turns into a buy. The labels showed no edge in testing: BUY stocks trailed the average by 2.2 points over 12 months.')}</div>
  ${sn.length===3?`<div class="lv"><span>${L('3 yıl sonra: kötü / orta / iyi','In 3 years: bad / mid / good')}</span><b style="white-space:nowrap">${sn.map(kat).join(' / ')} ${L('kat','x')}</b></div><div class="note" style="margin:0">${L('Bu katlar varsayımdır, tahmin ya da söz değildir. Portföy sınanmadı; benzer fon ARKK 2021–2022’de %81 düştü.','These multiples are assumptions, not a forecast or promise. The portfolio is untested; a similar fund, ARKK, fell 81% in 2021–2022.')}</div>`:''}</div>
  ${(A.sektor||[]).map(s=>{const G=U.filter(m=>m.s===s.k);if(!G.length)return'';
    return katla('agp_'+esc(s.k),esc(L(s.ad,s.ad_en)),yz(G.reduce((a,m)=>a+m.w,0)),
      `<div class="note" style="margin-top:0">${G.map(m=>esc(m.t)).join(' · ')}. ${esc(L(s.ned,s.ned_en))}</div>${G.map(satir).join('')}
      <div class="note">${L('Kaynaklar','Sources')}: ${G.map(m=>`<a style="color:var(--b)" href="${esc(safeU(m.src))}" target="_blank" rel="noopener">${esc(m.t)}</a>`).join(' · ')}</div>`)}).join('')}
  <p class="note">${L(`Elle seçilmiş, yüksek riskli liste (${esc(gun)}). Satma nedenleri otomatik izlenmez; haberle gerçekleşince elle işaretlenir.`,`Hand-picked, high-risk list (${esc(gun)}). Sell reasons are not tracked automatically; they are flagged by hand when news confirms them.`)}</p>`;
  return katla('agpf',L('Agresif portföy','Aggressive portfolio'),`${U.length} ${L('hisse · yüksek risk','stocks · high risk')}`,ic)};
})();
