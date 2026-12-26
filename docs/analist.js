// Analist ve fon favorileri sayfası (kol/analist). Veri: data/analist.json (ABD), data/bist/analist.json (BIST) · engine/analist.py.
// Bilgi amaçlıdır: analist/fon favorisi bir al sinyali değildir. Her hissenin üstünde motorun kendi teknik görünümü yazar.
(function(){
const AJ={},AP={};
const es=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const EN=()=>window.LANG==='en',L=(a,b)=>EN()?b:a;
const st={get:(k,d)=>{try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
const nf=(x,d)=>x==null?'—':Number(x).toLocaleString(EN()?'en-US':'tr-TR',{minimumFractionDigits:d,maximumFractionDigits:d});
const px=x=>x==null?'—':nf(x,x>=100?1:2);
const yz=x=>x==null?'—':(x>0?'+':x<0?'−':'')+(EN()?nf(Math.abs(x),0)+'%':'%'+nf(Math.abs(x),0));
const tarih=(s,yil)=>{if(!s)return'';const [y,m,d]=s.split('-');return `${+d}.${m}`+(yil?'.'+y:'')};
const kod=t=>String(t).replace(/\.IS$/,'');
// hangi pazarlar: ABD görünümünde ABD, BIST'te BIST, Genel'de ikisi (sekme); kriptoda yok
const pzlar=()=>MK==='genel'?['abd','bist']:(MK==='abd'||MK==='bist')?[MK]:[];
function pzSec(){const a=pzlar();let p=st.get('anPz','abd');if(!a.includes(p))p=a[0];return p}
function yukle(pz){if(AJ[pz]||AP[pz])return;AP[pz]=fetch(pzDir(pz)+'analist.json?'+(S?S.built:'')).then(r=>r.ok?r.json():null).catch(()=>null).then(j=>{AJ[pz]=j||{yok:1};AP[pz]=null;if(view==='analist'&&!detail)render(true)})}
window.anYukle=()=>pzlar().forEach(yukle);
const DUR={olumlu:['var(--g)',L('Teknik olumlu','Technically positive')],notr:['var(--o)',L('Teknik kararsız','Technically mixed')],zayif:['var(--r)',L('Teknik zayıf','Technically weak')]};
const PEN={haftalik:L('Haftalık','Weekly'),aylik:L('Aylık','Monthly'),gunluk:L('Haftalık','Weekly')};
function tekHTML(k,t){
  if(!k)return `<div class="why full" style="color:var(--mute)">${L('Teknik analiz bu hisse için henüz yok.','No technical analysis for this stock yet.')}</div>`;
  const [c,a]=DUR[k.d]||DUR.notr,tk=k.takip?`<span class="tag" style="color:var(--gold);border-color:var(--gold)">${PEN[k.takip.w]||k.takip.w} ${L('takipte','tracking')}${k.takip.tav?': '+es(k.takip.tav):''}</span>`:'',rk=k.risk?`<span class="tag" style="color:var(--o);border-color:var(--o)">${L('Riskli','Risky')}</span>`:'';
  return `<div class="why full" style="-webkit-line-clamp:3"><b style="color:${c}">● ${a}</b>${tk}${rk}${k.oz?`<br><span class="mt">${es(k.oz)}</span>`:''}</div>`}
const fy=x=>typeof price==='function'?price(x.t,(typeof ALL!=='undefined'&&ALL[x.t]&&ALL[x.t].close)||x.px):x.px;   // uygulamadaki canlı fiyatla aynı (tutarlılık)
function anRow(x,pz){
  const p=fy(x),pot=x.hedef&&p?(x.hedef/p-1)*100:x.pot;
  const ok=x.onceki!=null&&x.onceki!==x.oran?(x.oran>x.onceki?' ↑':' ↓'):'';
  const hed=x.hedef?`${L('ort. hedef','avg. target')} <b>${px(x.hedef)}</b>${pot!=null?` (${yz(pot)})`:''}`:'';
  return `<div class="row" data-t="${es(x.t)}"><div class="tk"><b>${es(kod(x.t))}</b><small>${es((x.ad||'').slice(0,26))}</small></div>
  <div class="mid"><div class="act" style="color:var(--txt)">${x.al}/${x.n} ${L('analist al diyor','analysts say buy')}${ok}</div></div><div class="px"><b>${px(p)}</b></div>
  ${tekHTML(x.tek,x.t)}
  <div class="why full" style="color:var(--mute)">${L('Tut','Hold')} ${x.tut} · ${L('Sat','Sell')} ${x.sat}${hed?' · '+hed:''}</div></div>`}
function fonRow(x){
  const al=x.alan.map(a=>`${es(a.fon)} (${a.tur==='yeni'?L('yeni aldı','new'):L('artırdı','added')})`).join(', '),by=x.buyuk.map(a=>es(a.fon)).join(', ');
  return `<div class="row" data-t="${es(x.t)}"><div class="tk"><b>${es(x.t)}</b><small>${es((x.ad||'').slice(0,26))}</small></div>
  <div class="mid"><div class="act" style="color:var(--txt)">${x.alan.length?`${x.alan.length} ${L('fon bu çeyrek aldı','funds bought this quarter')}`:`${x.buyuk.length} ${L('fonun en büyük pozisyonlarında','funds hold it in their top 15')}`}</div></div><div class="px"><b>${x.tek?px(fy({t:x.t,px:x.tek.px})):''}</b></div>
  ${tekHTML(x.tek,x.t)}
  <div class="why full" style="color:var(--mute);-webkit-line-clamp:4">${al?`${L('Alan','Bought')}: ${al}`:''}${al&&by?'<br>':''}${by?`${L('En büyük 15 pozisyonda','In top-15 holdings')}: ${by}`:''}${x.an?`<br>${L('Analist','Analysts')}: ${x.an.oran}% ${L('al','buy')} (${x.an.n})${x.an.hedef?` · ${L('ort. hedef','avg. target')} ${px(x.an.hedef)} (${yz((x.an.hedef/fy({t:x.t,px:x.an.px})-1)*100)})`:''}`:''}</div></div>`}
window.anHTML=function(){
  const a=pzlar(),bk=(typeof LTG!=='undefined'&&LTG.includes('analist'))?'':`<button class="back" id="anbk">‹ ${L('Geri','Back')}</button>`;   // Uzun vade sekmesindeyken Geri yok (erdem 18 Ara "Düzelt")
  if(!a.length)return bk+`<h2>${L('Analist ve fon favorileri','Analyst & fund favorites')}</h2><div class="empty">${L('Bu sayfa ABD ve BIST için. Kripto için analist verisi yok.','This page covers US and BIST stocks. No analyst data for crypto.')}</div>`;
  const pz=pzSec();a.forEach(yukle);const J=AJ[pz];
  let bol=st.get('anBol','an');if(pz!=='abd')bol='an';const flt=st.get('anFlt','hepsi');
  let h=bk+`<h2>${L('Analist ve fon favorileri','Analyst & fund favorites')}</h2>`;
  if(a.length>1)h+=`<div class="seg">${a.map(z=>`<button data-anpz="${z}" class="${z===pz?'on':''}">${z==='abd'?'ABD':'BIST'}</button>`).join('')}</div>`;
  if(pz==='abd')h+=`<div class="chips">${[['an',L('Analistler','Analysts')],['fon',L('Fonlar (13F)','Funds (13F)')]].map(([k,l])=>`<button class="chip ${bol===k?'on':''}" data-anbol="${k}">${l}</button>`).join('')}${[['hepsi',L('Tümü','All')],['olumlu',L('Yalnız teknik olumlu','Technically positive only')]].map(([k,l])=>`<button class="chip ${flt===k?'on':''}" data-anflt="${k}">${l}</button>`).join('')}</div>`;
  else h+=`<div class="chips">${[['hepsi',L('Tümü','All')],['olumlu',L('Yalnız teknik olumlu','Technically positive only')]].map(([k,l])=>`<button class="chip ${flt===k?'on':''}" data-anflt="${k}">${l}</button>`).join('')}</div>`;
  if(!J)return h+`<div class="empty">${L('Yükleniyor…','Loading…')}</div>`;
  if(J.yok||!J.fav)return h+`<div class="empty">${L('Analist verisi bir sonraki analizde gelecek.','Analyst data arrives with the next analysis.')}</div>`;
  const f=x=>flt!=='olumlu'||(x.tek&&x.tek.d==='olumlu');
  if(bol==='fon'){
    const F=(J.fon||[]).filter(f);
    h+=`<p class="note" style="margin:0 0 8px">${L(`10 büyük fonun 13F bildirimleri (${tarih(J.fon_donem,1)} çeyrek sonu, ~45 gün gecikmeli). Birden çok fonun aldığı ya da en büyük pozisyonlarında ortak olan hisseler. Bilgi amaçlıdır, al sinyali değildir.`,`13F filings of 10 large funds (quarter end ${tarih(J.fon_donem,1)}, ~45 days delayed). Information only, not a buy signal.`)}</p>`;
    return h+(F.length?F.map(fonRow).join(''):`<div class="empty">${L('Bu filtrede hisse yok.','No stocks for this filter.')}</div>`)}
  const F=J.fav.filter(f);
  h+=`<p class="note" style="margin:0 0 8px">${L(`En çok “al” diyen analist oranına göre (en az ${J.min_n} analist). Kaynak: Yahoo, ${tarih(J.tarih)}. Hedef, analistlerin son açıkladığı rakamların ortalamasıdır; fiyat hızlı düştüyse geride kalabilir. Bilgi amaçlıdır, al sinyali değildir; teknik satır uygulamanın kendi analizidir.${pz==='bist'?' BIST fonlarının hisse pozisyonları için ücretsiz ve güvenilir kaynak yok; fon bölümü yalnız ABD’de.':''}`,`Ranked by share of analysts saying buy (at least ${J.min_n}). Source: Yahoo, ${tarih(J.tarih)}. Information only, not a buy signal; the technical line is the app's own analysis.`)}</p>`;
  return h+(F.length?F.map(x=>anRow(x,pz)).join(''):`<div class="empty">${L('Bu filtrede hisse yok.','No stocks for this filter.')}</div>`)};
window.anBind=function(){
  const b=document.getElementById('anbk');if(b)b.onclick=()=>go('more');
  document.querySelectorAll('[data-anpz]').forEach(e=>e.onclick=()=>{st.set('anPz',e.dataset.anpz);render()});
  document.querySelectorAll('[data-anbol]').forEach(e=>e.onclick=()=>{st.set('anBol',e.dataset.anbol);render()});
  document.querySelectorAll('[data-anflt]').forEach(e=>e.onclick=()=>{st.set('anFlt',e.dataset.anflt);render()})};
})();
