// Opsiyon sayfası (kol/opsiyon). Veri: data/opsiyon.json (engine/opsiyon/oneri.py). Portföy: localStorage 'opf' (yalnız bu sayfa).
// Rakamlar geçmiş sınamanın kendisidir; kâr olasılığı piyasanın örtük oynaklığından hesaplanır. Yatırım tavsiyesi değildir.
(function(){
let OJ=null,OLOAD=null;
const BK=()=>(typeof TRG!=='undefined'&&TRG.includes('opsiyon'))?'':'<button class="back" id="opsbk">‹ Geri</button>';
window.opsSay=()=>{load();return OJ&&OJ.oneriler?OJ.oneriler.length+(OJ.ucuz||[]).length:''};
const st={get:(k,d)=>{try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
const es=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const f2=x=>x==null?'–':Number(x).toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2});
const pc=x=>x==null?'–':(x>0?'+':'')+Number(x).toLocaleString('tr-TR',{maximumFractionDigits:1})+'%';
const gunKal=v=>Math.round((new Date(v+'T21:00:00Z')-Date.now())/864e5);
const TUR={trend:'Trend call',dip:'Dip dönüşü call',ucuz:'Riskli ucuz (uzun vade)'};
const TURA={trend:'Hisse teknik olarak olumlu (fiyat 50 ve 200 günlük ortalamanın üstünde, 3 aylık getiri artıda). Yaklaşık 3 ay vadeli, bugünkü fiyata en yakın kullanım fiyatlı alım opsiyonu.',
            dip:'Piyasa dip dönüşü: S&P 500 son 20 günde zirveden en az %10 düştü ve VIX 30’u aştı, ardından endeks 20 günlük ortalamasının üstüne döndü. Sinyalden sonraki 10 işlem günü boyunca yaklaşık 3 ay vadeli alım opsiyonu.'};
function riskRenk(r){return r<=4?'var(--g,#2a9d5c)':r<=6?'var(--o,#e09a2b)':'var(--r,#d9534f)'}
function riskPuani(prem,iv,gun,bil,spread,r){let p=3+Math.min(4,prem/2.5)+(iv>0.6)+(gun<45)+(gun<21)+(bil?1:0)+(spread>0.08);if(r!=null&&r<=-0.3)p+=1;return Math.max(1,Math.min(10,Math.round(p)))}
function tavsiye(r,gun,ad,K,tur){if(gun<=0)return['vade','Vade doldu'];if(tur==='ucuz'){const s1=((OJ||{}).kural_ucuz||{sat1:2}).sat1;return !ad.sat1&&r>=s1?['sat1','Kademeli sat: yarısını sat (+%200 kâr), kalanı vadeye tut']:['tut','Tut']}if(!ad.sat1&&r>=K.sat1)return['sat1','Kademeli sat: yarısını sat (+%50 kâr)'];
  if(ad.sat1&&!ad.sat2&&r>=K.sat2)return['sat2','Kademeli sat: kalanın yarısını sat (+%100 kâr)'];if(!ad.al&&r<=K.al&&gun>=K.al_gun)return['al','İsteğe bağlı kademeli al: yarım pozisyon ekle (riski artırır)'];return['tut','Tut']}
function load(){if(OJ||OLOAD)return OLOAD;OLOAD=fetch('data/opsiyon.json?'+Math.floor(Date.now()/600000),{cache:'no-store'}).then(r=>r.ok?r.json():null).then(j=>{OJ=j||{};if(document.querySelector('#ops'))window.opsRender();else document.querySelectorAll('.subtabs [data-sub="opsiyon"] small').forEach(e=>e.textContent=window.opsSay())}).catch(()=>{OJ={}});return OLOAD}
function istKutu(I){if(!I)return'';const s=(o,b)=>o?`${b}: ortalama ${pc(o.ort)}, ortanca ${pc(o.medyan)}, kârda kapanan %${o.isabet}`:'';
  return Object.entries(I).map(([k,v])=>`<div class="card"><b>${TUR[k]||k}</b><div class="note" style="margin:4px 0">${es(TURA[k]||'')}</div>
   <div class="note">Geçmiş sınama (${k==='dip'?'2000–2026, '+v.sinyal+' sinyal':'2019–2026, '+v.sinyal+' ay'}, ${v.islem} işlem; getiri ödenen prime göre, maliyet dahil):<br>
   • ${s(v.kademeli,'Önerilen takip (kademeli satış)')}<br>• ${s(v.tut,'Vadeye kadar tutmak')}<br>• ${s(v.kademeli_al,'Düşüşte kademeli alımla')}<br>• ${s(v.hisse,'Aynı hisseyi almak (karşılaştırma)')}</div></div>`).join('')}
function oneriKart(o,K,var_){const bil=o.bilanco_vadede?`<div class="note" style="color:var(--o,#e09a2b)">Bilanço vadeden önce (${es(o.bilanco)}): açıklamadan sonra opsiyon primi düşebilir.</div>`:'';
  const g=o.gecmis||{};
  return `<div class="card"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><div><b>${es(o.t)}</b> <span class="mt">${TUR[o.tur]||o.tur}</span><br>
   <span class="mt">CALL ${f2(o.K)} · vade ${es(o.vade)} (${o.gun} gün)</span></div>
   <div style="text-align:right;white-space:nowrap"><div style="font-weight:700;color:${riskRenk(o.risk)}">Risk ${o.risk}/10</div><div class="mt">Kâr olasılığı %${o.kar_olasiligi}</div></div></div>
   <div class="grid2" style="margin-top:6px"><div class="note">Prim (orta): <b>${f2(o.orta)}$</b> (${o.bid}–${o.ask})<br>Hisse: ${f2(o.fiyat)}$ · prim hissenin %${o.prim_pct}’i</div>
   <div class="note">Başabaş (vadede): ${f2(o.basabas)}$<br>Geçmişte bu tipte: kârda %${g.isabet??'–'}, ortalama ${pc(g.ort)}, ortanca ${pc(g.medyan)}</div></div>${bil}
   <button class="btn sec" data-opsekle="${es(o.sym)}" ${var_?'disabled':''}>${var_?'Portföyde':'Portföye ekle'}</button></div>`}
function ucuzKart(o,var_){
  return `<div class="card"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><div><b>${es(o.t)}</b> <span class="mt">${o.teknik?'teknik olumlu':''}</span><br>
   <span class="mt">CALL ${f2(o.K)} · vade ${es(o.vade)} (${o.gun} gün)</span></div>
   <div style="text-align:right;white-space:nowrap"><div style="font-weight:700;color:${riskRenk(o.risk)}">Risk ${o.risk}/10</div><div class="mt">Kâr olasılığı %${o.kar_olasiligi}</div></div></div>
   <div class="grid2" style="margin-top:6px"><div class="note">Prim (orta): <b>${f2(o.orta)}$</b> (${o.bid}–${o.ask})<br>1 kontrat ≈ ${f2(o.orta*100)}$ · hissenin %${o.prim_pct}’i</div>
   <div class="note">Kâra geçmek için hisse vadede ${f2(o.basabas)}$ üstü (%${o.yukselis} yükseliş)<br>Opsiyon 3 katına çıkar (+%200): ${f2(o.kat3)}$</div></div>
   <div class="note">Son 4 bilanço beklentinin üstünde (ortalama sürpriz ${pc(o.surpriz)}).${o.bilanco?' Sonraki bilanço: '+es(o.bilanco)+'.':''} Vadeye kadar yaklaşık 4 bilanço açıklanır.</div>
   <button class="btn sec" data-opsekle="${es(o.sym)}" ${var_?'disabled':''}>${var_?'Portföyde':'Portföye ekle'}</button></div>`}
function ucuzBolum(J,var_){const U=J.ucuz||[],I=J.ucuz_ist;
  const t=I?`Geçmiş sınama (2019–2026, ${I.n} işlem, maliyet dahil): <b>vadeye tutunca</b> işlemlerin %${I.tut['2019-22'].karda}–${I.tut['2023-26'].karda}’ü kârda, <b>ortanca işlem primin tamamını kaybetti</b>; ortalama ${pc(I.tut['2019-22'].ort)} (2019–22) / ${pc(I.tut['2023-26'].ort)} (2023–26), çünkü işlemlerin %${I.tut['2019-22'].buyuk}–${I.tut['2023-26'].buyuk}’i primin 3 katından fazla kazandırdı. <b>+%200’de yarısını satınca</b> kârda kapanan %${I.yarim_3x['2019-22'].karda}–${I.yarim_3x['2023-26'].karda}.<br>Yıllara göre (yarısını satma kuralıyla): ${Object.entries(I.yil).map(([y,v])=>`${y}: ${pc(v.ort)}, kârda %${v.karda}`).join(' · ')}. Piyasa yükselmeyen yıllarda (2021–22) primin çoğu gitti.`:'';
  return `<div class="dsec">Riskli ucuz opsiyonlar (uzun vade)</div>
  <div class="card ol"><div class="olx"><b>Piyango gibi:</b> Kaybedilecek para küçük (yalnız ödediğin prim) ama <b>çoğu işlemde primin tamamı gider</b>. Kazanç, az sayıdaki çok büyük işlemden gelir ve büyük ölçüde piyasanın yükselmesine bağlıdır. Yaklaşık 1 yıl vadeli, hissenin %20 kadar yukarısında kullanım fiyatlı alım opsiyonları; son 4 bilançosunda beklentiyi aşan şirketler, teknik olumlu olanlar önde. Bilanço beklentisini aşma filtresi sınamada sonucu iyileştirmedi; isteğin üzerine seçim ölçütü olarak kullanılıyor. Klinik sonuç gibi şirket olayı takvimi için ücretsiz veri kaynağı yok, bu yüzden kullanılmıyor.</div>
  <div class="note" style="margin-top:6px">${t}</div><div class="note">Takip kuralı: +%200 kârda yarısını sat, kalanı vadeye tut. Toplam opsiyon bütçesinin küçük bir parçasıyla, birkaç farklı hisseye bölerek.</div></div>
  ${U.length?U.map(o=>ucuzKart(o,var_.has(o.sym))).join(''):'<div class="empty">Bugün koşula uyan riskli ucuz opsiyon yok.</div>'}`}
function pozKart(p,J,K){const q=(J.fiyatlar||{})[p.sym];const gun=gunKal(p.vade);
  if(!q)return `<div class="card"><b>${es(p.t)}</b> CALL ${f2(p.K)} · ${es(p.vade)}<div class="note">Güncel fiyat yok (bir sonraki analizde gelir).</div><button class="btn sec" data-opssil="${es(p.sym)}">Sil</button></div>`;
  const m=q.orta,r=m/p.giris-1,sp=m>0?(q.ask-q.bid)/m:1,risk=riskPuani(q.S?m/q.S*100:5,q.iv,gun,false,sp,r),[kod,metin]=tavsiye(r,gun,p.adim||{},K,p.tur);
  const deger=p.adet*m*100,maliyet=p.maliyet*100;
  return `<div class="card"><div style="display:flex;justify-content:space-between;gap:8px"><div><b>${es(p.t)}</b> <span class="mt">${TUR[p.tur]||''}</span><br><span class="mt">CALL ${f2(p.K)} · ${es(p.vade)} · ${gun} gün</span></div>
   <div style="text-align:right;white-space:nowrap"><div style="font-weight:700;color:${riskRenk(risk)}">Risk ${risk}/10</div><div class="${r>=0?'up':'dn'}">${pc(r*100)}</div></div></div>
   <div class="note">Giriş ${f2(p.giris)}$${p.adim&&p.adim.al?` (ortalama maliyet ${f2(p.maliyet/p.adet)}$)`:''} · şimdi ${f2(m)}$ (${q.bid}–${q.ask}) · ${p.adet.toLocaleString('tr-TR')} kontrat · değer ${f2(deger)}$ / maliyet ${f2(maliyet)}$</div>
   <div class="why" style="margin:6px 0"><b>${es(metin)}</b></div>
   ${kod==='sat1'||kod==='sat2'||kod==='al'?`<button class="btn" data-opsadim="${es(p.sym)}|${kod}">Yaptım</button> `:''}<button class="btn sec" data-opssil="${es(p.sym)}">Sil</button></div>`}
window.opsHTML=function(){load();const J=OJ;
  if(!J)return `<div id="ops">${BK()}<h2>Opsiyon</h2><div class="empty">Yükleniyor…</div></div>`;
  if(!J.oneriler&&!J.istatistik)return `<div id="ops">${BK()}<h2>Opsiyon</h2><div class="empty">Opsiyon verisi bir sonraki analizde gelecek.</div></div>`;
  const K=J.kural||{sat1:0.5,sat2:1,al:-0.3,al_gun:45},P=st.get('opf',[]),var_=new Set(P.map(p=>p.sym)),pz=J.piyasa||{},kay=J.kayit||{};
  const durum=pz.aktif?`Piyasa dip dönüşü sinyali etkin (son sinyal ${es(pz.son_sinyal)}). Öneriler dip dönüşü tipinde.`:`Dip dönüşü sinyali yok (S&P 500 zirveden ${pc(pz.dusus)}, VIX ${pz.vix??'–'}). Öneriler trend tipinde.`;
  return `<div id="ops">${BK()}<h2>Opsiyon</h2>
  <div class="card ol"><div class="olx"><b>Önemli:</b> Opsiyon alıcısı primin tamamını kaybedebilir. Geçmiş sınamada önerilen takip kuralıyla işlemlerin yaklaşık yarısı kârda kapandı, ortanca işlem küçük kâr; vadeye kadar tutulan işlemlerin yarısından fazlası primin yarısından çoğunu kaybetti. Bilanço öncesi opsiyon alımı sınamada zarar ettiği için önerilmiyor. Sınamada opsiyon fiyatı geçmiş örtük oynaklıktan hesaplandı; hisse listesi bugünkü büyük şirketlerden oluştuğu için geçmiş sonuç olduğundan iyi görünebilir. Yatırım tavsiyesi değildir.</div></div>
  <div class="note">${durum} Veri: ${es((J.tarih||'').replace('T',' ').slice(0,16))} UTC, Yahoo (yaklaşık 15 dk gecikmeli).</div>
  <div class="dsec">Opsiyon portföyüm</div>${P.length?P.map(p=>pozKart(p,J,K)).join(''):'<div class="empty">Henüz opsiyon eklemedin. Aşağıdaki önerilerden “Portföye ekle” ile ekleyebilirsin; giriş fiyatı o anki satış (ask) fiyatı alınır.</div>'}
  <div class="dsec">${J.eski?'Son öneriler ('+es(J.oneri_tarihi)+')':'Bugünün önerileri'}</div>${J.eski?'<div class="note">Veri kaynağı bugün opsiyon zincirlerini vermedi; son geçerli öneriler gösteriliyor, fiyatlar o günün.</div>':''}${(J.oneriler||[]).length?J.oneriler.map(o=>oneriKart(o,K,var_.has(o.sym))).join(''):'<div class="empty">Bugün kurallara uyan öneri yok.</div>'}
  ${ucuzBolum(J,var_)}
  <div class="dsec">Kurallar ve geçmiş sınama</div>${istKutu(J.istatistik)}
  <div class="card"><b>Takip kuralları</b><div class="note">• Kâr +%50’ye ulaşınca yarısını sat; +%100’e ulaşınca kalanın yarısını sat; kalanı vadeye kadar tut.<br>• Zarar −%30’a inip vadeye en az 45 gün varsa yarım pozisyon eklemek isteğe bağlıdır (geçmişte ortalamayı artırdı, ama riski ve maliyeti büyütür).<br>• Risk puanı (1–10): primin hisse fiyatına oranı, örtük oynaklık, vadeye kalan gün, vade içinde bilanço, alış-satış farkı ve mevcut zarar ile her gün yeniden hesaplanır.<br>• Kâr olasılığı: piyasanın bugünkü örtük oynaklığına göre hissenin vadede başabaş fiyatının üstünde olma ihtimali.</div></div>
  <div class="card"><b>Önerilerin canlı kaydı</b><div class="note">Uygulamanın verdiği her öneri kâğıt üzerinde takip edilir. Açık: ${kay.acik??0}, kapanan: ${kay.kapanan??0}${kay.kapanan?`, ortalama ${pc(kay.ort)}, kârda kapanan %${kay.isabet}`:''}.</div></div></div>`};
window.opsBind=function(){
  const ob=document.querySelector('#opsbk');if(ob)ob.onclick=()=>{if(typeof go==='function')go('home')};
  document.querySelectorAll('[data-opsekle]').forEach(b=>b.onclick=()=>{const s=b.dataset.opsekle,o=(OJ.oneriler||[]).concat(OJ.ucuz||[]).find(x=>x.sym===s);if(!o)return;const P=st.get('opf',[]);if(P.some(p=>p.sym===s))return;
    P.push({sym:s,t:o.t,tur:o.tur,K:o.K,vade:o.vade,giris:o.ask,maliyet:o.ask,adet:1,adim:{},tarih:new Date().toISOString().slice(0,10)});st.set('opf',P);window.opsRender()});
  document.querySelectorAll('[data-opssil]').forEach(b=>b.onclick=()=>{st.set('opf',st.get('opf',[]).filter(p=>p.sym!==b.dataset.opssil));window.opsRender()});
  document.querySelectorAll('[data-opsadim]').forEach(b=>b.onclick=()=>{const[s,k]=b.dataset.opsadim.split('|'),P=st.get('opf',[]),p=P.find(x=>x.sym===s),q=(OJ.fiyatlar||{})[s];if(!p||!q)return;p.adim=p.adim||{};
    if(k==='sat1'||k==='sat2'){p.adet=p.adet/2;p.adim[k]=1}else if(k==='al'){p.maliyet+=0.5*p.adet*q.ask;p.adet*=1.5;p.adim.al=1}
    st.set('opf',P);window.opsRender()})};
window.opsRender=function(){const o=document.querySelector('#ops');if(!o)return;o.outerHTML=window.opsHTML();window.opsBind();document.querySelectorAll('.subtabs [data-sub="opsiyon"] small').forEach(e=>e.textContent=window.opsSay())};
})();
