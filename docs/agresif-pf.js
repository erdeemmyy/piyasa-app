// Agresif portföy ve "en az gereken para" satırı (erdem, 23 Ara 2026). Tema portföyü ekranında gösterilir, yeni sekme yok.
// Veri: summary.json agresif_pf (engine/agresif_pf.py). Tutar: uvPortfoyEnAz (portfoy-araci.js, tamsayı cent), "Bu portföyü kur" ile aynı hesap.
(function(){
'use strict';
const L=(tr,en)=>window.LANG==='en'?en:tr;
const EMIR=100,KOMISYON=150;   // örnek en az emir ve emir başına komisyon, cent
const para=c=>L('','$')+(c/100).toLocaleString(L('tr-TR','en-US'),{maximumFractionDigits:0})+L(' $','');
const yz=v=>L('%'+v,v+'%');
const BAYRAK={nakit:['nakit yakıyor','burning cash'],borc:['borcu ağır','heavy debt'],hisse:['hisse artırıyor','issuing shares']};
const kat=v=>Number(v).toLocaleString(L('tr-TR','en-US'),{minimumFractionDigits:2,maximumFractionDigits:2});

window.agEnAzHTML=function(M){
  if(typeof uvPortfoyEnAz!=='function')return'';
  const E=uvPortfoyEnAz(M);if(!E||E.yak==null)return'';
  const canli=(M||[]).some(m=>LIVE[m.t]&&LIVE[m.t].p),gun=String((S&&S.close_date)||'').split('-').reverse().join('.');
  const kom=KOMISYON*100*E.n;   // toplam komisyonun tutarın %1'i olduğu tutar
  return `<div class="card" style="padding:10px 14px"><div class="lv"><span><b>${L('En az gereken para','Minimum amount needed')}</b></span><b style="white-space:nowrap">${para(E.yak)}</b></div>
  <div class="note" style="margin:0">${L(`Tam adetle, her pay hedefin ±%20’si içinde. Tutarı en çok ${esc(E.zor)} yükseltiyor. Kesirli adetle ${para(E.kes(EMIR))} yeter (en az emir 1 $ ise); emir başına 1,5 $ komisyon varsa ${para(kom)} altında komisyon %1’i geçer.`,
    `Whole shares, each weight within ±20% of target. ${esc(E.zor)} raises the amount the most. With fractional shares ${para(E.kes(EMIR))} is enough (if the minimum order is $1); at $1.50 commission per order, below ${para(kom)} the commission exceeds 1%.`)} ${canli?L('Fiyat: canlı.','Price: live.'):L(`Fiyat: ${esc(gun)} kapanışı.`,`Price: ${esc(gun)} close.`)}${E.yok.length?' '+L(`Fiyatı olmadığı için hesaba girmedi: ${esc(E.yok.join(', '))}.`,`Left out, no price: ${esc(E.yok.join(', '))}.`):''}</div></div>`};

function satir(m){
  const p=price(m.t,m.close),bekle=m.alim==='bekle'&&m.esik!=null&&p>m.esik,e=k=>esc(L(m[k],m[k+'_en']));
  const al=bekle?L(`${fmt(m.esik)} $ altını bekle`,`Wait for below $${fmt(m.esik)}`):L('İlk 1/3 alınabilir','First 1/3 can be bought');
  return `<div class="row cpf" data-t="${esc(m.t)}"><div class="puan" style="color:var(--gold);font-size:11.5px">${yz(m.w)}</div>
    <div class="tk"><b>${esc(m.t)}</b></div>
    <div class="mid"><div class="act" style="color:var(${bekle?'--mute':'--g'})">${al}</div></div>
    <div class="px"><b>${fmt(p)}</b><small>${pct((p/m.ref-1)*100,1)}</small></div>
    ${m.bayrak.length?`<div class="lvls full" style="color:var(--r)">${m.bayrak.filter(b=>BAYRAK[b]).map(b=>`<span>⚠ ${L(...BAYRAK[b])}</span>`).join('')}</div>`:''}
    <div class="lvls full" style="color:var(--txt)"><b>${e('ad')}</b></div>
    <div class="lvls full" style="color:var(--txt)">${e('tez')}</div>
    <div class="lvls full"><span>Risk: ${e('risk')}</span></div>
    <div class="lvls full"><span>${L('Satma nedeni','Sell if')}: ${e('bozan')}</span></div></div>`}

window.agPfHTML=function(){
  const A=S&&S.agresif_pf,U=(A&&A.uye)||[];if(!U.length)return'';
  const gun=String(A.asof||'').split('-').reverse().join('.'),sn=A.senaryo||[];
  const ret=U.reduce((a,m)=>a+m.w/100*(price(m.t,m.close)/m.ref-1),0)*100;
  const ic=`${window.agEnAzHTML(U.map(m=>({t:m.t,close:m.close,weight:m.w})))}
  <div class="card" style="padding:10px 14px"><div class="lv"><span>${esc(gun)} ${L('fiyatından bugüne','price to today')}</span><b>${pct(ret,1)}</b></div>
  ${sn.length===3?`<div class="lv"><span>${L('3 yıl sonra: kötü / orta / iyi','In 3 years: bad / mid / good')}</span><b style="white-space:nowrap">${sn.map(kat).join(' / ')} ${L('kat','x')}</b></div><div class="note" style="margin:0">${L('Bu katlar varsayımdır, tahmin ya da söz değildir. Portföy sınanmadı; benzer fon ARKK 2021–2022’de %81 düştü.','These multiples are assumptions, not a forecast or promise. The portfolio is untested; a similar fund, ARKK, fell 81% in 2021–2022.')}</div>`:''}</div>
  ${(A.sektor||[]).map(s=>{const G=U.filter(m=>m.s===s.k);if(!G.length)return'';
    return katla('agp_'+esc(s.k),esc(L(s.ad,s.ad_en)),yz(G.reduce((a,m)=>a+m.w,0)),
      `<div class="note" style="margin-top:0">${G.map(m=>esc(m.t)).join(' · ')}. ${esc(L(s.ned,s.ned_en))}</div>${G.map(satir).join('')}
      <div class="note">${L('Kaynaklar','Sources')}: ${G.map(m=>`<a href="${esc(safeU(m.src))}" target="_blank" rel="noopener">${esc(m.t)}</a>`).join(' · ')}</div>`)}).join('')}
  <p class="note">${L(`Elle seçilmiş, yüksek riskli liste (${esc(gun)}). Alım üç parçada: 1/3 şimdi, 1/3 bilanço sonrası, 1/3 düşüşte.`,`Hand-picked, high-risk list (${esc(gun)}). Buy in three parts: 1/3 now, 1/3 after earnings, 1/3 on a dip.`)}</p>`;
  return katla('agpf',L('Agresif portföy','Aggressive portfolio'),`${U.length} ${L('hisse · yüksek risk','stocks · high risk')}`,ic)};
})();
