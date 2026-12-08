// Piyasa – Günlük / Haftalık / Aylık trade + Uzun vade alım. Canlı fiyat: Finnhub (REST anında + WebSocket akış)
const REPO='erdeemmyy/piyasa-app', WORKFLOW='piyasa.yml';
const WIN={gunluk:{t:'Günlük trade',s:'1 saatlik mumlar · yön filtresi 4 saatlik · gün içi – birkaç gün'},haftalik:{t:'Haftalık trade',s:'4 saatlik mumlar · yön filtresi günlük · birkaç gün – 2 hafta'},aylik:{t:'Aylık trade',s:'günlük mumlar + 4 saatlik zamanlama · yön filtresi haftalık · 2 – 6 hafta'}};
const FH_SYM={'BTC-USD':'BINANCE:BTCUSDT'};
const store={get:(k,d)=>{try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
let S=null, ALL={}, LIVE={}, view=store.get('view2','home'), side=store.get('side','long'), detail=null, chartObj=null, dirty=false;
const $=s=>document.querySelector(s), esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=v=>v==null||isNaN(v)?'—':Number(v).toLocaleString('tr-TR',{minimumFractionDigits:v>=1000?1:2,maximumFractionDigits:v>=1000?1:2});
const pct=(v,d=2)=>v==null||isNaN(v)?'':`<span class="${v>0?'up':v<0?'dn':'mt'}">${v>0?'+':''}${v.toLocaleString('tr-TR',{maximumFractionDigits:d,minimumFractionDigits:d})}%</span>`;
function toast(m){const t=$('#toast');t.textContent=m;t.classList.add('on');clearTimeout(toast.h);toast.h=setTimeout(()=>t.classList.remove('on'),3500)}
const price=(t,fb)=>LIVE[t]?.p ?? fb ?? ALL[t]?.close;
const arrows=m=>m?['d','w','m'].map(k=>`<span class="${m[k]>0?'up':m[k]<0?'dn':'mt'}">${m[k]>0?'↑':m[k]<0?'↓':'→'}</span>`).join(''):'';
const tags=r=>(r.src==='tarama'?'<span class="tag t">T</span>':r.src==='etf'?'<span class="tag e">ETF</span>':'')+(r.risk?'<span class="tag k">RİSK</span>':'');
const rowCls=r=>r.src==='tarama'?'tr':r.src==='etf'?'etf':r.src==='izleme'?'iz':'';
// ---------- işlem durumu (anlık fiyata göre) ----------
function tradeStatus(s,p){const L=s.side==='LONG',E=s.entry,band=Math.max(0.35*s.atr,E*0.004),pr=x=>`%${Math.abs((x/p-1)*100).toFixed(1).replace('.',',')}`;
  if(L?p<=s.stop:p>=s.stop)return['STOP',`Stop (${fmt(s.stop)}) ${L?'altında':'üstünde'}: pozisyonu kapat.`,R_];
  if(L?p>=s.t2:p<=s.t2)return['HEDEF 2',`H2 (${fmt(s.t2)}) görüldü: kalan pozisyonu kapat.`,G];
  if(L?p>=s.t1:p<=s.t1)return['H1 – yarı kâr al',`H1 (${fmt(s.t1)}) görüldü: yarısını kapat, stopu girişe (${fmt(E)}) çek.`,G];
  if(s.pending){if(L?p>=E:p<=E)return[L?'TETİKLENDİ – AL':'TETİKLENDİ – SHORT',`Tetik ${fmt(E)} geçildi; mum kapanışı ${L?'üstünde':'altında'} kalırsa geçerli. Stop ${fmt(s.stop)}.`,L?G:R_];
    return['BEKLE',`Tetik ${fmt(E)} (${pr(E)} uzakta): ${L?'üstünde':'altında'} mum kapanışı gelirse ${L?'al':'short aç'}.`,O]}
  if(Math.abs(p-E)<=band)return[L?'AL':'SHORT AÇ',`Giriş bölgesinde (${fmt(E)}). Stop ${fmt(s.stop)}, H1 ${fmt(s.t1)}.`,L?G:R_];
  if(L?p>E:p<E){const run=Math.abs(p-E)/Math.abs(s.t1-E);return run>0.5?['KAÇTI',`Fiyat girişten uzaklaştı (${pr(E)}): kovalama, ${fmt(E)} civarına dönüşte ${L?'al':'short aç'}.`,O]:[L?'AL (yakın)':'SHORT (yakın)',`Girişe yakın (${fmt(E)}); risk biraz arttı. Stop ${fmt(s.stop)}.`,L?G:R_]}
  return['BEKLE',`Fiyat girişin ${L?'altında':'üstünde'}, stopa yakın: ${fmt(E)} ${L?'üstü':'altı'} mum kapanışı ile teyit bekle.`,O]}
function ltStatus(m,p){const zs=m.zones.map(z=>z[0]),W=['%40','%35','%25'];
  if(p<=m.stop)return['STOP',`Stop (${fmt(m.stop)}) altında: günlük kapanış da altında kalırsa listeden çıkar.`,R_];
  if(m.targets.length&&p>=m.targets[0])return['HEDEF',`İlk hedef (${fmt(m.targets[0])}) görüldü: kısmi kâr al.`,G];
  for(let k=0;k<zs.length;k++)if(Math.abs(p/zs[k]-1)<=0.015)return[`AL (A${k+1})`,`A${k+1} bölgesinde (${fmt(zs[k])}): ${W[k]||''} kademe al.`,G];
  if(zs.length&&p>zs[0])return['BEKLE',`A1'e (${fmt(zs[0])}) %${((p/zs[0]-1)*100).toFixed(1).replace('.',',')} var: o seviyeye gelince al.`,O];
  let k=0;zs.forEach((a,i)=>{if(p<a)k=i});return[`AL (A1${k?'–A'+(k+1):''})`,`Fiyat A${k+1} altında: kademeler alınabilir${zs[k+1]?`, sıradaki A${k+2} ${fmt(zs[k+1])}`:''}.`,G]}
// ---------- veri ----------
async function load(){
  try{const r=await fetch('data/summary.json?'+Date.now(),{cache:'no-store'});S=await r.json();}catch(e){$('#view').innerHTML='<div class="empty">Veri yüklenemedi. Analiz henüz çalışmamış olabilir.</div>';return}
  ALL={};[...S.macro,...S.rows].forEach(r=>ALL[r.t]=r);
  Object.values(S.trades).forEach(w=>Object.values(w).flat().forEach(s=>{if(!ALL[s.t])ALL[s.t]={t:s.t,src:s.src,close:s.close,under:s.under,name:s.name}}));
  const b=new Date(S.built.replace('Z',':00Z'));
  $('#stamp').textContent=`analiz ${S.close_date.split('-').reverse().join('.')} · üretim ${b.toLocaleString('tr-TR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})}`;
  render(); live();
}
// ---------- canlı fiyat ----------
let ws=null, subs=new Set(), lastREST={};
const key=()=>store.get('fhkey','');
function wanted(){const w=new Set(S?S.macro.map(m=>m.t):[]);
  if(detail)w.add(detail.t);
  if(WIN[view]){const d=S.trades[view];[...d.long,...d.short,...d.etf].forEach(s=>w.add(s.t))}
  if(view==='uzun')S.longterm.members.forEach(m=>w.add(m.t));
  if(view==='home'){(S.risk||[]).slice(0,10).forEach(r=>w.add(r.t));['gunluk','haftalik','aylik'].forEach(k=>S.trades[k].long.slice(0,3).forEach(s=>w.add(s.t)))}
  return [...w].slice(0,50)}
async function restNow(list){ // anında: paralel 8'li istek, son 45 sn içinde alınanları atla
  if(!key())return; const now=Date.now(), L=list.filter(t=>!(lastREST[t]>now-45000)); let i=0;
  const worker=async()=>{while(i<L.length){const t=L[i++];lastREST[t]=Date.now();
    try{const r=await fetch(`https://finnhub.io/api/v1/quote?symbol=${encodeURIComponent(FH_SYM[t]||t)}&token=${encodeURIComponent(key())}`);if(r.status===429){await new Promise(z=>setTimeout(z,3000));continue}
      const q=await r.json(); if(q&&q.c)tick(t,q.c,(q.t||0)*1000,q.pc)}catch(e){}}};
  await Promise.all(Array.from({length:8},worker));}
function live(){
  if(!key()){$('#livebadge').textContent='● canlı kapalı';return}
  restNow(wanted());
  if(!ws||ws.readyState>1){ws=new WebSocket('wss://ws.finnhub.io?token='+encodeURIComponent(key()));
    ws.onopen=()=>{$('#livebadge').textContent='● canlı';$('#livebadge').classList.add('on');subs=new Set();resub()};
    ws.onclose=()=>{$('#livebadge').classList.remove('on');$('#livebadge').textContent='● bağlanıyor';setTimeout(()=>{if(!document.hidden)live()},5000)};
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.type!=='trade')return;const last={};m.data.forEach(d=>last[d.s]=d);Object.values(last).forEach(d=>{const t=Object.keys(FH_SYM).find(k=>FH_SYM[k]===d.s)||d.s;tick(t,d.p,d.t)})}}
  else resub();}
function resub(){const w=new Set(wanted().map(t=>FH_SYM[t]||t));
  if(ws&&ws.readyState===1){subs.forEach(s=>{if(!w.has(s)){ws.send(JSON.stringify({type:'unsubscribe',symbol:s}));subs.delete(s)}});w.forEach(s=>{if(!subs.has(s)){ws.send(JSON.stringify({type:'subscribe',symbol:s}));subs.add(s)}})}
  restNow(wanted());}
setInterval(()=>{if(!document.hidden&&S)restNow(wanted())},60000); // piyasa kapalıyken/işlemsiz hisselerde dakikada bir tazele
function tick(t,p,ts,pc){if(!p)return;const prev=LIVE[t]?.p;LIVE[t]={p,ts:ts||Date.now(),pc:pc??LIVE[t]?.pc};dirty=true;if(prev!=null)alerts(t,prev,p);if(detail&&detail.t===t&&chartObj)liveCandle(p)}
setInterval(()=>{if(!dirty)return;dirty=false;if(detail)head();else if(view!=='settings')render(true)},1200);
// ---------- alarm (seviye geçişi) ----------
function levelsFor(t){const L=[];['gunluk','haftalik','aylik'].forEach(w=>Object.values(S.trades[w]).flat().filter(s=>s.t===t).forEach(s=>{L.push([`${WIN[w].t} giriş`,s.entry],[`${WIN[w].t} stop`,s.stop],[`${WIN[w].t} H1`,s.t1])}));
  const m=S.longterm.members.find(x=>x.t===t);if(m){m.zones.forEach((z,i)=>L.push([`Uzun vade A${i+1}`,z[0]]));L.push(['Uzun vade stop',m.stop])}return L}
function alerts(t,a,b){if(!store.get('notif',true)||!S)return;const day=new Date().toDateString(),seen=store.get('seen',{});
  levelsFor(t).forEach(([lab,lv])=>{if((a-lv)*(b-lv)<0){const k=t+lab+day;if(seen[k])return;seen[k]=1;store.set('seen',seen);const msg=`${t}: ${lab} ${fmt(lv)} ${b>lv?'yukarı':'aşağı'} geçildi (şimdi ${fmt(b)})`;toast(msg);
    if('Notification'in window&&Notification.permission==='granted'){try{navigator.serviceWorker?.getRegistration().then(g=>g?g.showNotification('Piyasa alarmı',{body:msg,icon:'icon-192.png',tag:k}):new Notification('Piyasa alarmı',{body:msg}))}catch(e){}}}})}
// ---------- satırlar ----------
function tradeRow(s,w){const r=ALL[s.t]||s,p=price(s.t,s.close),[a,why,c]=tradeStatus(s,p),ch=LIVE[s.t]?.pc?(p/LIVE[s.t].pc-1)*100:(p/s.close-1)*100;
  return `<div class="row ${rowCls(s)}" data-tr="${w}|${esc(s.t)}|${s.side}"><div class="puan" style="color:${s.side==='LONG'?'var(--g)':'var(--r)'}">${Math.round(s.score)}</div>
  <div class="tk"><b>${esc(r.name?r.name.split(' (')[0]:s.t)}</b>${tags(s)}<span class="side ${s.side[0]}">${s.side}</span><small>${esc(s.under||s.type)}</small><small>${arrows(s.mtf)}</small></div>
  <div class="mid"><div class="act" style="color:${c}">${esc(a)}</div><div class="why">${esc(s.type)}: ${esc(why)}</div>
</div>
  <div class="px"><b>${fmt(p)}</b><small>${pct(ch)}</small></div>
  <div class="lvls full"><span>Giriş <b>${fmt(s.entry)}</b></span><span>Stop <b>${fmt(s.stop)}</b></span><span>H1 <b>${fmt(s.t1)}</b></span><span>H2 <b>${fmt(s.t2)}</b></span><span>R/R <b>${s.rr.toFixed(1).replace('.',',')}</b></span></div></div>`}
function stockRow(t,opt={}){const r=ALL[t];if(!r)return'';const p=price(t),[a,why,c]=general(r,p),ch=LIVE[t]?.pc?(p/LIVE[t].pc-1)*100:(p/r.close-1)*100;
  return `<div class="row ${rowCls(r)}" data-t="${esc(t)}"><div class="tk"><b>${esc(r.name?r.name.split(' (')[0]:t)}</b>${tags(r)}<small>${esc(opt.sub||r.cls||'')}</small><small>${arrows(r.mtf)}</small></div>
  <div class="mid"><div class="act" style="color:${c}">${esc(a)}</div><div class="why">${esc(why)}</div></div><div class="px"><b>${fmt(p)}</b><small>${pct(ch)}</small></div></div>`}
function ltRow(m){const p=price(m.t,m.close),[a,why,c]=ltStatus(m,p),up=m.targets.length?(m.targets.at(-1)/p-1)*100:null;
  return `<div class="row ${rowCls(m)}" data-lt="${esc(m.t)}"><div class="puan" style="color:var(--gold)">${m.fs==null?'—':Math.round(m.fs)}</div>
  <div class="tk"><b>${esc(m.t)}</b>${tags(m)}<small>eklendi ${m.added.split('-').reverse().slice(0,2).join('.')}</small><small>${arrows(m.mtf)}</small></div>
  <div class="mid"><div class="act" style="color:${c}">${esc(a)}</div><div class="why">${esc(why)}</div>
</div>
  <div class="px"><b>${fmt(p)}</b><small>${pct((p/m.close-1)*100)}</small></div>
  <div class="lvls full">${m.zones.map((z,i)=>`<span>A${i+1} <b>${fmt(z[0])}</b></span>`).join('')}<span>Stop <b>${fmt(m.stop)}</b></span></div>
  <div class="lvls full"><span>Hedef <b>${m.targets.map(fmt).join(' · ')||'—'}</b></span>${up!=null?`<span>potansiyel <b>${pct(up,0)}</b></span>`:''}</div>
  <div class="lvls full"><span>Gelir YoY <b>${m.yoy==null?'—':pct(m.yoy,0)}</b></span><span>Faal. marjı <b>${m.om==null?'—':'%'+Math.round(m.om)}</b></span><span>F/K <b>${m.pe?m.pe.toFixed(1).replace('.',','):'—'}</b></span><span>İleri F/K <b>${m.fpe?m.fpe.toFixed(1).replace('.',','):'—'}</b></span>${m.pt?`<span>Analist hedefi <b>${fmt(m.pt)}</b></span>`:''}</div></div>`}
// ---------- görünümler ----------
function render(soft){if(!S)return;const y=soft?window.scrollY:0,v=$('#view');
  v.innerHTML=view==='home'?homeHTML():WIN[view]?winHTML(view):view==='uzun'?ltHTML():view==='settings'?setHTML():'';
  bind();window.scrollTo(0,soft?y:0);document.querySelectorAll('#tabs button').forEach(b=>b.classList.toggle('on',b.dataset.v===view))}
function homeHTML(){const R=S.regime,q=price('QQQ',R.qqq),reg=q>R.s200?(q>R.s50?['LONG ağırlık','var(--g)','Ana trend yukarı, kısa vade güçlü.']:['TEMKİNLİ','var(--o)','Ana trend yukarı ama kısa vade zayıf; pozisyonları küçült.']):['SHORT ağırlık','var(--r)','QQQ 200 günlük ortalamanın altında; long’larda temkinli ol, SQQQ kısa vadeli koruma.'];
  const qv=store.get('q',''), found=qv?Object.keys(ALL).filter(t=>t.includes(qv.toUpperCase())).slice(0,20):[];
  const top=k=>S.trades[k].long.slice(0,3).map(s=>tradeRow(s,k)).join('');
  return `<input id="q" placeholder="Hisse ara (ör. NVDA)" value="${esc(qv)}" autocapitalize="characters">${found.map(t=>stockRow(t)).join('')}
  <div class="card regime"><b style="color:${reg[1]}">Endeks yönü: ${reg[0]}</b><div class="why" style="-webkit-line-clamp:3">QQQ ${fmt(q)} · SMA50 ${fmt(R.s50)} · SMA200 ${fmt(R.s200)} — ${reg[2]}</div></div>
  <div class="sec">Makro</div>${S.macro.map(m=>stockRow(m.t,{sub:m.t})).join('')}
  <div class="sec">En iyi long kurulumlar</div>${top('gunluk')}${top('haftalik')}${top('aylik')}
  <div class="sec" style="color:#F472B6">Yüksek risk / yüksek getiri</div>${(S.risk||[]).map(r=>stockRow(r.t,{sub:`gelir YoY ${r.yoy!=null?Math.round(r.yoy)+'%':'—'} · ${r.cls}`})).join('')||'<div class="empty">Bugün yok</div>'}
  <p class="note">Mor = Claude taraması · turkuaz = kaldıraçlı ETF · oklar: günlük/haftalık/aylık trend. Short yalnız açığa satış imkânı olan hesaplar için; ters ETF almak düşüş beklentisidir. Yatırım tavsiyesi değildir.</p>`}
function winHTML(w){const d=S.trades[w],L=side==='long'?d.long:side==='short'?d.short:d.etf;
  return `<h2>${WIN[w].t} <small>${WIN[w].s}</small></h2><div class="seg">${[['long',`Long ${d.long.length}`],['short',`Short ${d.short.length}`],['etf',`Kaldıraçlı ETF ${d.etf.length}`]].map(([k,l])=>`<button data-side="${k}" class="${k===side?'on':''}">${l}</button>`).join('')}</div>
  ${L.map(s=>tradeRow(s,w)).join('')||'<div class="empty">Bu pencerede kurulum yok</div>'}
  <p class="note">G giriş · S stop · H1/H2 hedefler. “Tetik bekliyor” kurulumlarında giriş, tetik seviyesinin mum kapanışıyla geçilmesidir. Üst zaman dilimine ters işlem listelenmez (Murphy). ETF’ler yalnız alım yönünde; ters ETF (SQQQ, SPXU, GLL…) almak dayanakta düşüş beklentisidir.</p>`}
function ltHTML(){const L=S.longterm;
  return `<h2>Uzun vade alım <small>haftada bir değerlendirilir · son: ${(L.last_eval||'').split('-').reverse().join('.')}</small></h2>
  ${L.members.map(ltRow).join('')||'<div class="empty">Liste boş</div>'}
  <div class="sec">Son değişiklikler</div><div class="card">${L.log.slice(0,20).map(x=>`<div class="log">${x.date.split('-').reverse().join('.')} · <b class="${x.action==='EKLENDİ'?'add':'rem'}">${x.action}</b> <b>${esc(x.t)}</b> (${fmt(x.price)}) – ${esc(x.reason)}</div>`).join('')||'<div class="note">Henüz değişiklik yok</div>'}</div>
  <p class="note">Ekleme: temel skor ≥ 60 (veya ≥ 50 ve gelir büyümesi ≥ %20), fiyat 200 günlük ortalamanın %85’i üstünde, alım kademesinde, teyitli ayı formasyonu yok. Çıkarma (her gün kontrol): stop altında kapanış, en üst hedefe ulaşma veya temel skorun 40 altına düşmesi. Kademe ağırlığı A1 %40 · A2 %35 · A3 %25.</p>`}
function setHTML(){const np='Notification'in window?Notification.permission:'yok';
  return `<button class="back" id="bk">‹ Geri</button><h2>Canlı fiyat</h2><div class="card"><label>Finnhub API anahtarı</label><input id="fh" value="${esc(key())}" placeholder="finnhub.io ücretsiz anahtar"><div class="note">Yalnız bu telefonda saklanır. Fiyatlar açılışta anında çekilir, seans içinde akar; piyasa kapalıyken dakikada bir tazelenir.</div></div>
  <h2>Bildirimler</h2><div class="card"><div class="lv"><span>Seviye alarmları</span><span><input type="checkbox" id="nt" ${store.get('notif',true)?'checked':''} style="width:auto;margin:0"></span></div><div class="note">İzin: ${np}. iPhone’da uygulamayı Ana Ekran’dan açmalısın.</div><button class="btn sec" id="np">Bildirim izni ver</button></div>
  <h2>Analizi şimdi çalıştır</h2><div class="card"><div class="note">GitHub’da analizi başlatır (~10 dk). Yalnız bu depoya “Actions: Read and write” yetkili GitHub anahtarı gerekir.</div><input id="gh" value="${esc(store.get('ghtok',''))}" placeholder="github_pat_…"><button class="btn" id="run">Analizi başlat</button></div>
  <button class="btn sec" id="reload">Veriyi yenile</button><p class="note">Yöntem: J. J. Murphy + çoklu zaman dilimi, çapalı VWAP, hacim profili, mum formasyonları. Temel veri SEC EDGAR. Grafik: TradingView Lightweight Charts. Yatırım tavsiyesi değildir.</p>`}
function bind(){
  document.querySelectorAll('[data-side]').forEach(b=>b.onclick=()=>{side=b.dataset.side;store.set('side',side);render()});
  document.querySelectorAll('[data-tr]').forEach(e=>e.onclick=()=>{const[w,t,sd]=e.dataset.tr.split('|');const s=Object.values(S.trades[w]).flat().find(x=>x.t===t&&x.side===sd);openTrade(w,s)});
  document.querySelectorAll('[data-t]').forEach(e=>e.onclick=()=>openStock(e.dataset.t));
  document.querySelectorAll('[data-lt]').forEach(e=>e.onclick=()=>openStock(e.dataset.lt,S.longterm.members.find(m=>m.t===e.dataset.lt)));
  const q=$('#q');if(q)q.oninput=()=>{store.set('q',q.value);const p=q.selectionStart;render(true);const n=$('#q');n.focus();n.setSelectionRange(p,p)};
  const fh=$('#fh');if(fh)fh.onchange=()=>{store.set('fhkey',fh.value.trim());lastREST={};if(ws)ws.close();live();toast('Kaydedildi')};
  const nt=$('#nt');if(nt)nt.onchange=()=>store.set('notif',nt.checked);
  const np=$('#np');if(np)np.onclick=async()=>{if(!('Notification'in window))return toast('Bildirim desteklenmiyor');toast('İzin: '+await Notification.requestPermission());render()};
  const gh=$('#gh');if(gh)gh.onchange=()=>store.set('ghtok',gh.value.trim());
  const run=$('#run');if(run)run.onclick=async()=>{const tok=store.get('ghtok','');if(!tok)return toast('Önce GitHub anahtarını gir');try{const r=await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW}/dispatches`,{method:'POST',headers:{Authorization:'Bearer '+tok,Accept:'application/vnd.github+json'},body:JSON.stringify({ref:'main'})});toast(r.status===204?'Analiz başladı, ~10 dk sonra yenile':'Başlatılamadı ('+r.status+')')}catch(e){toast('Bağlantı hatası')}};
  const rl=$('#reload');if(rl)rl.onclick=()=>load(); const bk=$('#bk');if(bk)bk.onclick=()=>go(store.get('view2','home'));
}
function go(v){view=v;if(v!=='settings')store.set('view2',v);detail=null;if(chartObj){chartObj.remove();chartObj=null}render();resub()}
document.querySelectorAll('#tabs button').forEach(b=>b.onclick=()=>go(b.dataset.v)); $('#gear').onclick=()=>go('settings');
// ---------- detay sayfaları ----------
let candle=null,lastBar=null,curD=null;
function shell(){$('#view').innerHTML=`<button class="back" id="bk2">‹ Geri</button><div id="dh"></div><div id="chart"></div><div id="dbody" class="empty">yükleniyor…</div>`;$('#bk2').onclick=()=>go(store.get('view2','home'));window.scrollTo(0,0)}
async function openTrade(w,s){detail={kind:'trade',t:s.t,w,s};shell();head();resub();
  try{curD=await (await fetch(`data/tf/${w}_${encodeURIComponent(s.t)}.json?`+S.built)).json()}catch(e){$('#dbody').textContent='Grafik verisi yok';return}
  draw(curD,{levels:[{price:s.entry,color:'#3B82F6',title:s.pending?'Tetik':'Giriş'},{price:s.stop,color:'#EF4444',title:'Stop'},{price:s.t1,color:'#22C55E',title:'H1'},{price:s.t2,color:'#22C55E',title:'H2',dashed:false}]});
  $('#dbody').className='';$('#dbody').innerHTML=`<div class="card"><b>${esc(WIN[w].t)} · ${s.side} · ${esc(s.type)}</b><p class="why" style="-webkit-line-clamp:5">${esc(s.why)}</p>${[['Giriş'+(s.pending?' (tetik)':''),s.entry],['Stop',s.stop],['H1 – yarı kâr',s.t1],['H2',s.t2]].map(([l,v])=>`<div class="lv"><span>${l}</span><span>${fmt(v)} <small class="mt">${pct((v/price(s.t,s.close)-1)*100,1)}</small></span></div>`).join('')}<div class="lv"><span>Risk/getiri</span><span>${s.rr.toFixed(1).replace('.',',')}</span></div><div class="lv"><span>Puan</span><span>${Math.round(s.score)}</span></div></div>
  <button class="btn sec" id="gostk">Günlük analiz ve temel veriler →</button>`;$('#gostk').onclick=()=>openStock(s.t)}
async function openStock(t,lt){detail={kind:'stock',t,lt};shell();head();resub();
  try{curD=await (await fetch(`data/t/${encodeURIComponent(t)}.json?`+S.built)).json()}catch(e){$('#dbody').textContent='Detay verisi yok';return}
  draw({bars:curD.bars,ind:{...curD.ind,EMA50:null},intraday:false},curD.spec);body('plan')}
function head(){if(!detail||!$('#dh'))return;const t=detail.t,r=ALL[t]||{},p=price(t,detail.s?.close);
  const [a,why,c]=detail.kind==='trade'?tradeStatus(detail.s,p):detail.lt?ltStatus(detail.lt,p):general(r,p);
  const lv=LIVE[t]?`canlı ${new Date(LIVE[t].ts).toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'})}`:'son kapanış';
  $('#dh').innerHTML=`<div class="detail-h"><div><h1>${esc(r.name||t)}</h1><div class="sub">${esc(r.cls||'')}${r.under?' · '+esc(r.under):''} · ZD ${arrows(r.mtf||detail.s?.mtf)}</div></div><div><div class="big">${fmt(p)}</div><div class="sub" style="text-align:right">${LIVE[t]?.pc?pct((p/LIVE[t].pc-1)*100):''} · ${lv}</div></div></div>
  <div class="now" style="border-color:${c};background:${c}18"><b style="color:${c}">ŞİMDİ: ${esc(a)}</b><p>${esc(why)}</p></div>`}
function body(tab){const r=ALL[detail.t]||{},D=curD,b=$('#dbody');if(!b)return;b.className='';const lt=detail.lt;
  const seg=`<div class="seg">${[['plan','Plan'],['tek','Teknik'],['tem','Temel']].map(([k,l])=>`<button data-tab="${k}" class="${k===tab?'on':''}">${l}</button>`).join('')}</div>`;let h='';const p=price(detail.t),d=x=>`<small class="mt"> ${pct((x/p-1)*100,1)}</small>`;
  if(tab==='plan'){if(lt)h+=`<div class="card"><b style="color:var(--gold)">Uzun vade planı</b><div class="note">${esc(lt.why)} · eklendi ${lt.added.split('-').reverse().join('.')} (${fmt(lt.price_add)})</div>${lt.zones.map((z,i)=>`<div class="lv"><span><b>A${i+1}</b> ${esc((z[1]||'').slice(0,34))}</span><span>${fmt(z[0])}${d(z[0])}</span></div>`).join('')}${lt.targets.map((x,i)=>`<div class="lv"><span><b>Hedef ${i+1}</b></span><span>${fmt(x)}${d(x)}</span></div>`).join('')}<div class="lv"><span><b style="color:var(--r)">Stop</b></span><span>${fmt(lt.stop)}${d(lt.stop)}</span></div></div>`;
    if(r.swing){const s=r.swing;h+=`<div class="card"><b>Günlük swing ${s.side}</b> <span class="mt">· ${esc(s.why)}</span>${[['Giriş',s.entry],['Stop',s.stop],['H1',s.t1],['H2',s.t2]].map(([l,v])=>`<div class="lv"><span>${l}</span><span>${fmt(v)}${d(v)}</span></div>`).join('')}</div>`}
    h+=`<div class="card"><b style="color:var(--b)">Kademeli alım</b>${(r.buys||[]).map((x,i)=>`<div class="lv"><span><b>A${i+1}</b> ${esc((x[1]||'').slice(0,34))}</span><span>${fmt(x[0])}${d(x[0])}</span></div>`).join('')}<b style="color:var(--g);display:block;margin-top:8px">Kademeli satış</b>${(r.sells||[]).map((x,i)=>`<div class="lv"><span><b>S${i+1}</b> ${esc((x[1]||'').slice(0,34))}</span><span>${fmt(x[0])}${d(x[0])}</span></div>`).join('')}<div class="lv"><span><b style="color:var(--r)">Stop</b></span><span>${fmt(r.stop)}${d(r.stop)}</span></div></div>`;
    if(r.pattern)h+=`<div class="card"><b>${r.pattern.bull?'▲':'▼'} ${esc(r.pattern.name)}</b><div class="lv"><span>Kırılım</span><span>${fmt(r.pattern.trigger)}</span></div><div class="lv"><span>Hedef</span><span>${fmt(r.pattern.target)}</span></div></div>`}
  if(tab==='tek'){const i=D.info||{};h+=`<div class="card"><ul class="tx"><li>SMA50 ${fmt(i.s50)} · SMA200 ${fmt(i.s200)} · 52H zirveden ${pct(i.dhi,1)}</li><li>RSI ${Math.round(r.rsi||0)} · MACD ${i.macd_up?'yukarı':'aşağı'} · ATR %${(i.atrp||0).toFixed(1)}</li>${(i.pats||[]).map(x=>`<li><b>${esc(x.name)}</b>${x.trigger?' · kırılım '+fmt(x.trigger):''}${x.target?' · hedef '+fmt(x.target):''}</li>`).join('')}${(D.texts||[]).map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`}
  if(tab==='tem'){const f=D.fund||{};if(!f.Q||!f.Q.length)h+='<div class="card note">ETF / temel veri yok.</div>';else{const Q=[...f.Q].reverse(),B=v=>v==null?'—':Math.abs(v)>=1e9?(v/1e9).toFixed(1).replace('.',',')+' Mr$':(v/1e6).toFixed(0)+' M$';
    h+=`<div class="card" style="overflow-x:auto"><table><tr><th>Çeyrek</th>${Q.map(q=>`<th>${q.q}</th>`).join('')}</tr><tr><td>Gelir</td>${Q.map(q=>`<td>${B(q.rev)}</td>`).join('')}</tr><tr><td>YoY</td>${Q.map(q=>`<td>${pct(q.yoy,0)}</td>`).join('')}</tr><tr><td>Faal. marjı</td>${Q.map(q=>`<td>${q.om==null?'—':'%'+Math.round(q.om)}</td>`).join('')}</tr><tr><td>Net kâr</td>${Q.map(q=>`<td>${B(q.ni)}</td>`).join('')}</tr><tr><td>EPS</td>${Q.map(q=>`<td>${q.eps==null?'—':q.eps.toFixed(2).replace('.',',')}</td>`).join('')}</tr><tr><td>Serbest NA</td>${Q.map(q=>`<td>${B(q.fcf)}</td>`).join('')}</tr></table><div class="note">Kaynak: ${esc(f.src||'—')}</div></div>`;
    const x=f.fd||{},e=f.ext||{},M=v=>v==null||v<=0?'—':v.toFixed(1).replace('.',',');h+=`<div class="card"><table><tr><th>Çarpan</th><th>Hesaplanan</th><th>stockanalysis</th></tr>${[['F/K','pe'],['F/S','ps'],['PD/DD','pb'],['F/SNA','pfcf'],['FD/FAVÖK','eve']].map(([l,k])=>`<tr><td>${l}</td><td>${M(x[k])}</td><td>${M(e[k])}</td></tr>`).join('')}<tr><td>İleri F/K</td><td>—</td><td>${M(e.fpe)}</td></tr></table>${e.pt?`<div class="note">Analist: ${esc(e.cons)} (${e.n}) · ortalama hedef ${fmt(e.pt)} (${pct((e.pt/p-1)*100,1)})</div>`:''}</div>`}}
  b.innerHTML=seg+h;b.querySelectorAll('[data-tab]').forEach(x=>x.onclick=()=>body(x.dataset.tab))}
function draw(D,spec){const el=$('#chart');if(chartObj){chartObj.remove();chartObj=null}const L=LightweightCharts;
  const ch=L.createChart(el,{autoSize:true,layout:{background:{color:'#0B1A2A'},textColor:'#A9B8CC',fontFamily:'Fira Sans',panes:{separatorColor:'#1E3A56'}},grid:{vertLines:{color:'#11283d'},horzLines:{color:'#11283d'}},rightPriceScale:{borderColor:'#1E3A56'},timeScale:{borderColor:'#1E3A56',rightOffset:4,timeVisible:!!D.intraday},localization:{locale:'tr-TR'},crosshair:{mode:0}});
  chartObj=ch;const bars=D.bars,times=bars.map(b=>b[0]);
  candle=ch.addSeries(L.CandlestickSeries,{upColor:'#26a69a',downColor:'#ef5350',borderVisible:false,wickUpColor:'#26a69a',wickDownColor:'#ef5350',priceLineVisible:false});
  candle.setData(bars.map(b=>({time:b[0],open:b[1],high:b[2],low:b[3],close:b[4]})));const lb=bars.at(-1);lastBar={time:lb[0],open:lb[1],high:lb[2],low:lb[3],close:lb[4]};
  const line=(pts,color,w,dashed,noscale,pane)=>{if(!pts||!pts.length)return;const o={color,lineWidth:w,lineStyle:dashed?2:0,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false};if(noscale)o.autoscaleInfoProvider=()=>null;const s=ch.addSeries(L.LineSeries,o,pane||0);const seen=new Set();s.setData(pts.filter(p=>{if(seen.has(p.time))return false;seen.add(p.time);return true}).sort((a,b)=>a.time<b.time?-1:1));return s};
  const ser=k=>(D.ind[k]||[]).map((v,i)=>v==null?null:{time:times[i],value:v}).filter(Boolean);
  line(ser('EMA20'),'#3B82F6',1.3,false,true);line(ser('EMA50')||[],'#F59E0B',1.3,false,true);line(ser('SMA50'),'#F59E0B',1.3,false,true);line(ser('SMA200'),'#94A3B8',1.8,false,true);
  const sp=spec||{},idx=d=>times.indexOf(d);
  (sp.lines||[]).forEach(l=>{let p1={time:l.p1[0],value:l.p1[1]},p2={time:l.p2[0],value:l.p2[1]};if(l.extend){const i1=idx(l.p1[0]),i2=idx(l.p2[0]);if(i1>=0&&i2>i1){const m=(l.p2[1]-l.p1[1])/(i2-i1),n=times.length-1;p2={time:times[n],value:l.p1[1]+m*(n-i1)}}}line([p1,p2],l.color||'#3B82F6',l.width||2,l.dashed,true)});
  (sp.polys||[]).forEach(pl=>line(pl.pts.map(p=>({time:p[0],value:p[1]})),pl.color||'#F97316',pl.width||2,pl.dashed,true));
  (sp.levels||[]).forEach(v=>candle.createPriceLine({price:v.price,color:v.color,lineWidth:1,lineStyle:v.dashed===false?0:2,axisLabelVisible:true,title:(v.title||'').replace(/\s[\d.,]+$/,'')}));
  if(sp.markers&&sp.markers.length)L.createSeriesMarkers(candle,sp.markers.filter(m=>times.includes(m.time)));
  const vs=ch.addSeries(L.HistogramSeries,{priceFormat:{type:'volume'},priceLineVisible:false,lastValueVisible:false},1);vs.setData(bars.map(b=>({time:b[0],value:b[5],color:b[4]>=b[1]?'rgba(38,166,154,.45)':'rgba(239,83,80,.45)'})));
  const rs=ch.addSeries(L.LineSeries,{color:'#A78BFA',lineWidth:1.4,priceLineVisible:false},2);rs.setData(ser('RSI'));[70,30].forEach(p=>rs.createPriceLine({price:p,color:'#475569',lineWidth:1,lineStyle:2,axisLabelVisible:false}));
  const hi=ch.addSeries(L.HistogramSeries,{priceLineVisible:false,lastValueVisible:false},3);hi.setData((D.ind.HIST||[]).map((v,i)=>v==null?null:{time:times[i],value:v,color:v>=0?'#26a69a':'#ef5350'}).filter(Boolean));line(ser('MACD'),'#3B82F6',1.1,false,false,3);line(ser('SIG'),'#F97316',1.1,false,false,3);
  const ps=ch.panes();[5,1,1.3,1.3].forEach((f,i)=>ps[i]&&ps[i].setStretchFactor&&ps[i].setStretchFactor(f));ch.timeScale().fitContent();if(LIVE[detail.t])liveCandle(LIVE[detail.t].p)}
function liveCandle(p){if(!candle||!lastBar)return;const b={...lastBar,close:p,high:Math.max(lastBar.high,p),low:Math.min(lastBar.low,p)};try{candle.update(b)}catch(e){}}
// ---------- başlat ----------
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
if(view==='settings'||view==='detail')view='home';
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&S){lastREST={};live();const age=Date.now()-new Date(S.built.replace('Z',':00Z'));if(age>2*3600e3)load()}});
load();
