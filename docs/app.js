const kp=(s,v)=>s.entry&&v!=null?(s.side==='SHORT'?(1-v/s.entry):(v/s.entry-1))*100:null,kpS=(s,v)=>{const x=kp(s,v);return x==null?'':` <small class="${x>=0?'up':'dn'}">${pct(x,1)}</small>`};
const safeU=u=>/^https?:\/\//i.test(String(u||'').trim())?String(u).trim():'#';
// Phantom Finance – Günlük / Haftalık / Aylık trade + Uzun vade alım. Canlı fiyat: Finnhub (REST anında + WebSocket akış)
const APPV='107',APPN='English+';
async function hardReload(){try{if('serviceWorker'in navigator){const rs=await navigator.serviceWorker.getRegistrations();await Promise.all(rs.map(r=>r.unregister()))}if(window.caches){const ks=await caches.keys();await Promise.all(ks.map(k=>caches.delete(k)))}}catch(e){}location.replace(location.pathname+'?v='+Date.now())}
const REPO='erdeemmyy/piyasa-app', WORKFLOW='piyasa.yml';
const WIN={gunluk:{t:'Günlük trade',s:'1 saatlik mumlar · yön filtresi 4 saatlik · gün içi – birkaç gün'},haftalik:{t:'Haftalık trade',s:'4 saatlik mumlar · yön filtresi günlük · birkaç gün – 2 hafta'},aylik:{t:'Aylık trade',s:'günlük mumlar + 4 saatlik zamanlama · yön filtresi haftalık · 2 – 6 hafta'}};
// Pencerelerin anlamı (motor: app_build.py pencere tanımı, sinama_abd/kisa_sinama.py PEN elde tutma süresi, takip.py SURE, piyasa.yml çalışma saatleri)
const SURE_IG={gunluk:3,haftalik:10,aylik:40};
const WACK={gunluk:'Gün içi al-sat değildir. Kurulum 1 saatlik grafikte bulunur ve en çok 3 işlem günü tutulmak üzere planlanır (sınama böyle yapıldı). Giriş, stop ve hedefler; stop ya da 2. hedef gelene ya da süre dolana kadar geçerlidir.',
  haftalik:'Kurulum 4 saatlik grafikte bulunur ve en çok 10 işlem günü (yaklaşık 2 hafta) tutulmak üzere planlanır. Giriş, stop ve hedefler; stop ya da 2. hedef gelene ya da süre dolana kadar geçerlidir. Takip sekmesi kaydı da 10 işlem günü izler.',
  aylik:'Kurulum günlük grafikte bulunur ve en çok 40 işlem günü (yaklaşık 2 ay) tutulmak üzere planlanır. Giriş, stop ve hedefler; stop ya da 2. hedef gelene ya da süre dolana kadar geçerlidir. Takip sekmesi kaydı da 40 işlem günü izler.'};
const WACK_ORTAK='Liste her iş günü iki kez (07:41 ve 00:35) yeniden hesaplanır; bir kurulum sonraki analizde listeden düşebilir. Aldığın pozisyonu Portföy\'e eklersen seviyeleri orada sabit kalır ve bildirim alırsın.';
const FH_SYM={'BTC-USD':'BINANCE:BTCUSDT'};
const store={get:(k,d)=>{try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
let S=null, ALL={}, LIVE={}, view=store.get('view2','home'), side=store.get('side','long'), detail=null, chartObj=null, dirty=false;
const $=s=>document.querySelector(s), esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=v=>v==null||isNaN(v)?'—':(v!==0&&Math.abs(v)<1)?Number(v).toLocaleString(LOC,{maximumSignificantDigits:4}):Number(v).toLocaleString(LOC,{minimumFractionDigits:v>=1000?1:2,maximumFractionDigits:v>=1000?1:2});
const pct=(v,d=2)=>v==null||isNaN(v)?'':(v=Math.round(v*10**d)/10**d||0,`<span class="${v>0?'up':v<0?'dn':'mt'}">${v>0?'+':''}${v.toLocaleString(LOC,{maximumFractionDigits:d,minimumFractionDigits:d})}%</span>`);
function toast(m){const t=$('#toast');t.textContent=m;t.classList.add('on');clearTimeout(toast.h);toast.h=setTimeout(()=>t.classList.remove('on'),3500)}
const price=(t,fb)=>LIVE[t]?.p ?? fb ?? ALL[t]?.close;
// ---------- piyasa seçimi: ABD · Kripto · BIST · Genel (üçü birlikte) ----------
const MKS=[['abd','ABD'],['kripto','Kripto'],['bist','BIST'],['genel','Genel']];
const MK=(k=>MKS.some(x=>x[0]===k)?k:'abd')(store.get('mkt','abd'));
const pzT=t=>/\.IS$/.test(t||'')?'bist':/-USD$/.test(t||'')?'kripto':'abd';
const pzDir=z=>z==='abd'?'data/':'data/'+z+'/';
const DB=pzDir(MK==='genel'?'abd':MK);
const DBT=t=>MK==='genel'?pzDir(pzT(t)):DB;
const BN=()=>(S&&S.mkt&&S.mkt.endeks)||'QQQ',BNA=()=>(S&&S.mkt&&S.mkt.endeks_ad)||'QQQ';
const PZL={abd:'ABD',bist:'BIST',kripto:'KRİPTO'};const DWK='dwT'+(MK==='abd'?'':'_'+MK);const pzTag=t=>MK==='genel'?`<span class="tag pz">${pzT(t)==='kripto'?LN('KRİPTO','CRYPTO'):PZL[pzT(t)]}</span>`:'';
function mkBar(){const h=document.getElementById('top');if(!h||document.getElementById('mkbar'))return;const d=document.createElement('div');d.id='mkbar';
  d.innerHTML=MKS.map(([k,l])=>`<button data-mk="${k}" class="${k===MK?'on':''}">${l}</button>`).join('');h.insertAdjacentElement('afterend',d);
  d.querySelectorAll('button').forEach(b=>b.onclick=()=>{if(b.dataset.mk===MK)return;store.set('mkt',b.dataset.mk);store.set('det',null);store.set('ly',null);store.set('q','');d.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));const v=$('#view');if(v){v.classList.add('fo');setTimeout(()=>{v.innerHTML=`<div class="empty yuk">${b.textContent} yükleniyor…</div>`;v.classList.remove('fo')},140)}setTimeout(()=>location.reload(),190)})}
if(document.readyState!=='loading')mkBar();else document.addEventListener('DOMContentLoaded',mkBar);
async function genelEk(N){   // Genel: ABD özeti temel alınır; BIST ve kripto satırları, kurulumları ve takibi eklenir
  N.pz=[{id:'abd',ad:'ABD',endeks_ad:'Nasdaq-100 (QQQ)',regime:N.regime,oz:{yon:N.yon,yon2:N.yon2,mkt:{id:'abd'}}}];
  for(const z of ['bist','kripto']){try{const r=await fetch(pzDir(z)+'summary.json?'+Date.now(),{cache:'no-store'});if(!r.ok)continue;const J=await r.json();
      N.pz.push({id:z,ad:J.mkt.ad,endeks_ad:J.mkt.endeks_ad,regime:J.regime,oz:{yon:J.yon,yon2:J.yon2,ktrend:J.ktrend,mkt:J.mkt}});N.rows=N.rows.concat(J.rows||[]);N.macro=N.macro.concat(J.macro||[]);
      ['gunluk','haftalik','aylik'].forEach(w=>{const a=N.trades[w],b=(J.trades||{})[w];if(!b)return;a.long=a.long.concat(b.long||[]).sort((x,y)=>y.score-x.score);
        const ta=(N.takip=N.takip||{})[w],tb=(J.takip||{})[w];if(tb){if(!ta)N.takip[w]=tb;else{ta.acik=ta.acik.concat(tb.acik||[]);ta.gecmis=ta.gecmis.concat(tb.gecmis||[]);
          const oa=ta.ozet||{},ob=tb.ozet||{},n=(oa.n||0)+(ob.n||0);ta.ozet={n,kazan:n?((oa.kazan||0)*(oa.n||0)+(ob.kazan||0)*(ob.n||0))/n:null,R:n?((oa.R||0)*(oa.n||0)+(ob.R||0)*(ob.n||0))/n:null,iptal:(oa.iptal||0)+(ob.iptal||0),ilk:[oa.ilk,ob.ilk].filter(Boolean).sort()[0]||null}}}})}catch(e){}}
  return N}
const arrows=m=>m?['d','w','m'].map(k=>`<span class="${m[k]>0?'up':m[k]<0?'dn':'mt'}">${m[k]>0?'↑':m[k]<0?'↓':'→'}</span>`).join(''):'';
const tags=r=>(r.src==='tarama'?'<span class="tag t">T</span>':r.src==='etf'?'<span class="tag e">ETF</span>':'')+(r.risk?'<span class="tag k">RİSK</span>':'')+t50(r);
// kripto: kapanış 50 günlük ortalamanın üstünde mi (motor: kripto_kural.trend)
const t50=r=>{const v=r.trend50??ALL[r.t]?.trend50;return v==null?'':`<span class="tag ${v>0?'t50u':'t50d'}">50G ${v>0?'↑':'↓'}</span>`};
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
// Açılış: son analiz önbellekten hemen gösterilir; güncel veri arka planda indirilir ve değiştiyse ekran yenilenir
async function load(){let shown=false;
  if(!S&&window.caches){try{const h=MK==='genel'?null:await caches.match(DB+'summary.json',{ignoreSearch:true});if(h){S=await h.json();if(S&&S.rows){applyS();shown=true}else S=null}}catch(e){S=null}}
  let N;try{const r=await fetch(DB+'summary.json?'+Date.now(),{cache:'no-store'});N=await r.json();if(MK==='genel')N=await genelEk(N);else if(window.caches){try{const c=await caches.open('pf-data');c.put(DB+'summary.json',new Response(JSON.stringify(N),{headers:{'Content-Type':'application/json'}}))}catch(e){}}}
  catch(e){if(!S&&!shown)$('#view').innerHTML='<div class="empty">Veri yüklenemedi. Analiz henüz çalışmamış olabilir.</div>';return}
  if(N.appver&&(+N.appver||0)>(+APPV||0)&&sessionStorage.getItem('upd')!==N.appver){sessionStorage.setItem('upd',N.appver);toast('Yeni sürüm yükleniyor…');return hardReload()}
  const old=S&&S.built;S=N;
  if(shown&&old===N.built){ALL={};fillALL();return}                         // aynı analiz: ekrana dokunma
  if(shown&&old!==N.built&&window.caches){try{const c=await caches.open('pf-data'),ks=await c.keys();ks.forEach(k=>{if(!k.url.includes(encodeURIComponent(N.built))&&!k.url.endsWith('summary.json')&&!k.url.includes(N.built))c.delete(k)})}catch(e){}}
  if(shown&&(detail||view==='draw'||view==='rapor'||view==='pfedit')){ALL={};fillALL();stampUp();return}   // kullanıcı bir sayfanın içindeyse yalnız veriyi değiştir
  applyS(shown)}
function fillALL(){[...S.macro,...S.rows].forEach(r=>ALL[r.t]=r);
  Object.values(S.trades).forEach(w=>Object.values(w).flat().forEach(s=>{if(!ALL[s.t])ALL[s.t]={t:s.t,src:s.src,close:s.close,under:s.under,name:s.name}}))}
function applyS(again){
  ALL={};fillALL();
  const b=new Date(S.built.replace('Z',':00Z'));
  stampUp();
  if(again){render(true);stampUp();return}
  render(true); resume(); live(); PF().forEach(x=>pfCheck(x.t,price(x.t)));PFAL().forEach(a=>pfCheck(a.t,price(a.t)));syncPF(true);
  if(S.news)trTitles(S.news.market).then(ok=>{if(ok&&!detail&&(view==='home'||view==='news'))render(true)});
}
// ---------- canlı fiyat ----------
let ws=null, subs=new Set(), lastREST={};
const key=()=>store.get('fhkey','');
function wanted(){const w=new Set([...PF().map(x=>x.t),...PFAL().map(a=>a.t)]);(S?S.macro:[]).forEach(m=>w.add(m.t));
  if(detail)w.add(detail.t);
  if(WIN[view]){const d=S.trades[view];[...d.long,...d.short,...d.etf].forEach(s=>w.add(s.t))}
  if(view==='uzun')S.longterm.members.forEach(m=>w.add(m.t));
  if(view==='cpf')((S.claude_pf||{}).members||[]).forEach(m=>w.add(m.t));
  if(view==='risk')['gunluk','haftalik','aylik'].forEach(k=>(S.trades[k].risk||[]).forEach(s=>w.add(s.t)));
  if(view==='home'){const qv=store.get('q','');if(qv)searchHits(qv).forEach(t=>w.add(t))}
  if(view==='home'){(S.risk||[]).slice(0,10).forEach(r=>w.add(r.t));['gunluk','haftalik','aylik'].forEach(k=>S.trades[k].long.slice(0,3).forEach(s=>w.add(s.t)))}
  return [...w].slice(0,50)}
async function restNow(list){ // anında: paralel 8'li istek, son 45 sn içinde alınanları atla
  if(!key())return; const now=Date.now(), L=list.filter(t=>!(lastREST[t]>now-45000)); let i=0;
  const worker=async()=>{while(i<L.length){const t=L[i++];if(!fhOK())return;lastREST[t]=Date.now();
    try{const r=await fetch(`https://finnhub.io/api/v1/quote?symbol=${encodeURIComponent(FH_SYM[t]||t)}&token=${encodeURIComponent(key())}`);if(r.status===429){await new Promise(z=>setTimeout(z,3000));continue}
      const q=await r.json(); if(q&&q.c)tick(t,q.c,(q.t||0)*1000,q.pc)}catch(e){}}};
  await Promise.all(Array.from({length:8},worker));}
function live(){
  if(MK==='kripto'||MK==='genel')binLive();
  if(MK==='kripto'||MK==='bist'){qBadge();return}
  if(!key()){qBadge();return}
  restNow(wanted());
  if(!ws||ws.readyState>1){ws=new WebSocket('wss://ws.finnhub.io?token='+encodeURIComponent(key()));
    ws.onopen=()=>{$('#livebadge').textContent='● canlı';$('#livebadge').classList.add('on');subs=new Set();resub()};
    ws.onclose=()=>{$('#livebadge').classList.remove('on');$('#livebadge').textContent='● bağlanıyor';setTimeout(()=>{if(!document.hidden)live()},1500)};
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.type!=='trade')return;const last={};m.data.forEach(d=>last[d.s]=d);Object.values(last).forEach(d=>{const t=Object.keys(FH_SYM).find(k=>FH_SYM[k]===d.s)||d.s;tick(t,d.p,d.t)})}}
  else resub();}
function resub(){const w=new Set(wanted().map(t=>FH_SYM[t]||t));
  if(ws&&ws.readyState===1){subs.forEach(s=>{if(!w.has(s)){ws.send(JSON.stringify({type:'unsubscribe',symbol:s}));subs.delete(s)}});w.forEach(s=>{if(!subs.has(s)){ws.send(JSON.stringify({type:'subscribe',symbol:s}));subs.add(s)}})}
  restNow(wanted());}
// Finnhub ücretsiz sınırı dakikada 60 istek: fiyat + haber isteklerinin tümü bu sayaçtan geçer (55'te durur)
const fhT=[];function fhOK(){const n=Date.now();while(fhT.length&&fhT[0]<n-60000)fhT.shift();if(fhT.length>=55)return false;fhT.push(n);return true}
function mktPhase(t){const z=t?pzT(t):(MK==='genel'?'abd':MK);if(z==='kripto')return 'acik';
  if(z==='bist'){try{const p=new Intl.DateTimeFormat('en-US',{timeZone:'Europe/Istanbul',weekday:'short',hour:'2-digit',minute:'2-digit',hour12:false}).formatToParts(new Date()),g=k=>p.find(x=>x.type===k).value,d=g('weekday'),m=(+g('hour')%24)*60+ +g('minute');return (d==='Sat'||d==='Sun')?'kapali':(m>=600&&m<1090)?'acik':'kapali'}catch(e){return 'acik'}}
  try{const p=new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',weekday:'short',hour:'2-digit',minute:'2-digit',hour12:false}).formatToParts(new Date()),g=k=>p.find(x=>x.type===k).value,d=g('weekday'),m=(+g('hour')%24)*60+ +g('minute');
  if(d==='Sat'||d==='Sun')return 'kapali';return m<240?'kapali':m<570?'once':m<960?'acik':m<1200?'sonra':'kapali'}catch(e){return 'acik'}}
const PHL={acik:['ABD açık','US open'],once:['açılış öncesi','pre-market'],sonra:['kapanış sonrası','after hours'],kapali:['ABD kapalı','US closed']};
function stampUp(){if(!S||!$('#stamp'))return;const b=new Date(S.built.replace('Z',':00Z')),EN=(typeof LANG!=='undefined'&&LANG==='en');
  $('#stamp').textContent=`${EN?'analysis':'analiz'} ${b.toLocaleString(LOC,{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})} · ${MK==='kripto'?(EN?'24/7':'7/24 açık'):MK==='bist'?(mktPhase()==='acik'?(EN?'BIST open':'BIST açık'):(EN?'BIST closed':'BIST kapalı')):PHL[mktPhase()][EN?1:0]}`}
setInterval(stampUp,30000);
// Akış gelmeyen hisseler için sıralı tazeleme: ekrandaki sembollerden en eski fiyatlı olan her ~1 sn'de bir sorulur
setInterval(async()=>{if(document.hidden||!S||!key())return;const ph=mktPhase(),lim=ph==='acik'?12000:ph==='kapali'?300000:40000,now=Date.now();let best=null;
  wanted().forEach(t=>{if(pzT(t)!=='abd'&&!FH_SYM[t])return;const a=now-(LIVE[t]?.rx||0);if(a>lim&&(!best||a>best[1]))best=[t,a]});if(!best||!fhOK())return;const t=best[0];LIVE[t]={...(LIVE[t]||{}),rx:now};
  try{const r=await fetch(`https://finnhub.io/api/v1/quote?symbol=${encodeURIComponent(FH_SYM[t]||t)}&token=${encodeURIComponent(key())}`);if(!r.ok)return;const q=await r.json();if(q&&q.c)tick(t,q.c,(q.t||0)*1000,q.pc)}catch(e){}},1100);
function tick(t,p,ts,pc,src){if(!p)return;const L0=LIVE[t];
  // piyasa kapalıyken gelen daha yeni fiyat ana fiyatın (kapanış) yerine geçmez; ayrı 'seans dışı' fiyat olarak tutulur
  if(src!=='q'&&L0&&L0.qf&&mktPhase(t)!=='acik'&&(ts||Date.now())>L0.ts+60000){L0.rx=Date.now();if(L0.xp!==p){L0.xp=p;L0.xts=ts||Date.now();xpDirty=true;if(detail&&detail.t===t)head()}return}
  const prev=L0?.p;LIVE[t]={p,ts:ts||Date.now(),pc:pc??L0?.pc,rx:Date.now(),xp:L0?.xp,xts:L0?.xts,qf:L0?.qf};dirty=true;if(prev!=null)alerts(t,prev,p);pfCheck(t,p);if(detail&&detail.t===t&&chartObj&&view!=='draw')liveCandle(p);
  if(prev!==p){paintQ.set(t,[paintQ.has(t)?paintQ.get(t)[0]:prev,p]);if(!paintR)paintR=requestAnimationFrame(paint)}}
// fiyat hücrelerini yerinde günceller (tüm sayfayı yeniden çizmeden) ve yeşil/kırmızı yanıp söndürür
const paintQ=new Map();let paintR=0;
function flash(el,up){if(!el)return;el.classList.remove('fl-up','fl-dn');void el.offsetWidth;el.classList.add(up?'fl-up':'fl-dn')}
function paint(){paintR=0;paintQ.forEach(([prev,p],t)=>{const up=prev==null||p>=prev,q=(window.CSS&&CSS.escape)?CSS.escape(t):t;
    document.querySelectorAll(`.row[data-t="${q}"],.row[data-lt="${q}"],.row[data-tr*="|${q}|"]`).forEach(row=>{const b=row.querySelector('.px b');if(!b)return;b.textContent=fmt(p);if(prev!=null)flash(b,up);
      if(!row.dataset.lt){const sm=row.querySelector('.px small'),base=LIVE[t]?.pc||ALL[t]?.close;if(sm&&base)sm.innerHTML=pct((p/base-1)*100)}});
    if(detail&&detail.t===t&&$('#dh')){head();if(prev!=null)flash($('#dh .big'),up)}});paintQ.clear()}
setInterval(()=>{if(!dirty)return;const ae=document.activeElement;if(ae&&/INPUT|SELECT|TEXTAREA/.test(ae.tagName)&&ae.id!=='q')return;dirty=false;if(detail)head();else if(view!=='settings'&&view!=='pfedit'&&view!=='news'&&view!=='draw')render(true)},5000);
// ---------- 5 dakikalık fiyat dosyası (Finnhub anahtarı olmadan, tüm hisseler) ----------
// Ayrı bir iş akışı (fiyat.yml) fiyatları deponun "fiyat" dalına yazar; buradan dakikada bir okunur. Finnhub'dan daha yeni fiyat varsa o korunur.
const QURL='https://raw.githubusercontent.com/'+REPO+'/fiyat/';let QTS=0,Q2=null,Q2T=0;
function qBadge(){const b=$('#livebadge');if(!b)return;if(MK==='kripto'){const ok=Date.now()-BINT<15000;b.textContent=ok?'● canlı':'● bağlanıyor';b.classList.toggle('on',ok);return}if(key()&&MK!=='bist')return;const ok=QTS&&Date.now()/1000-QTS<1800,EN=(typeof LANG!=='undefined'&&LANG==='en');b.textContent=ok?(MK==='bist'?(EN?'● ~15 min':'● ~15 dk'):(EN?'● ~5 min':'● ~5 dk')):(EN?'● live off':'● canlı kapalı');b.classList.toggle('on',!!ok)}
function qApply(t,v){if(!v||!v[0])return;const ts=(v[2]||0)*1000,cur=LIVE[t];if(!(cur&&cur.ts&&cur.ts>=ts))tick(t,v[0],ts,v[1]??undefined,'q');const L=LIVE[t];if(!L)return;L.qf=1;const xts=(v[4]||0)*1000;
  if(v[3]&&xts&&xts>L.ts&&Date.now()-xts<4*86400e3){if(xts>=(L.xts||0)&&L.xp!==v[3]){L.xp=v[3];L.xts=xts;xpDirty=true;if(detail&&detail.t===t)head()}}else if(L.xp&&mktPhase(t)==='acik'){L.xp=L.xts=null;xpDirty=true;if(detail&&detail.t===t)head()}}
// seans dışı fiyat: piyasa kapalıyken kapanışın yanında, hangi döngüdeyse o adla gösterilir; piyasa açıkken hiç gösterilmez
let xpDirty=false;
function xLab(xts){try{const p=new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',hour:'2-digit',minute:'2-digit',hour12:false}).formatToParts(new Date(xts)),g=k=>+p.find(x=>x.type===k).value,m=(g('hour')%24)*60+g('minute');return m>=240&&m<570?'piyasa öncesi':m>=960&&m<=1200?'piyasa sonrası':'gece piyasası'}catch(e){return 'seans dışı'}}
function xOf(t){const L=LIVE[t];return L&&L.xp&&L.xts>L.ts&&mktPhase(t)!=='acik'?L:null}
function xpAll(){document.querySelectorAll('.row[data-t],.row[data-tr]').forEach(row=>{const t=row.dataset.t||(row.dataset.tr||'').split('|')[1],px=row.querySelector('.px');if(!t||!px)return;const X=xOf(t);let e=px.querySelector('.xp');
    if(!X){if(e)e.remove();return}const h=`${xLab(X.xts).replace('piyasa ','').replace(' piyasası','')} ${fmt(X.xp)} ${pct((X.xp/X.p-1)*100)}`;if(!e){e=document.createElement('i');e.className='xp';px.appendChild(e)}if(e.dataset.h!==h){e.dataset.h=h;e.innerHTML=h}})}
setInterval(()=>{if(!document.hidden)xpAll()},1500);
const QF={abd:['q1.json'],bist:['qb.json'],kripto:['qk.json'],genel:['q1.json','qb.json','qk.json']}[MK];
async function quotePoll(){if(document.hidden||!S)return;for(const f of QF){try{const r=await fetch(QURL+f+'?'+Math.floor(Date.now()/60000),{cache:'no-store'});if(!r.ok)continue;const j=await r.json();if(!j||!j.q)continue;if(f===QF[0])QTS=j.ts||0;
    const now=Date.now()/1000;if(now-(j.ts||0)>6*3600)continue;Object.keys(j.q).forEach(t=>qApply(t,j.q[t]));if(f==='q1.json'){const t=detail?detail.t:(view==='draw'?DW.t:null);if(t&&pzT(t)==='abd'&&!j.q[t])quoteOne(t)}}catch(e){}}qBadge()}
// Kripto: Binance'in herkese açık akışından anlık fiyat (anahtar gerekmez). Yüzde, son 24 saatin açılışına göredir.
let BINW=null,BINM=null,BINT=0;
function binLive(){if(BINW||typeof WebSocket==='undefined')return;try{BINW=new WebSocket('wss://stream.binance.com:9443/ws/!miniTicker@arr');
    BINW.onmessage=e=>{let a;try{a=JSON.parse(e.data)}catch(_){return}if(!Array.isArray(a))return;if(!BINM||BINM.n!==Object.keys(ALL).length){BINM={n:Object.keys(ALL).length,m:{}};Object.keys(ALL).forEach(t=>{if(/-USD$/.test(t))BINM.m[t.slice(0,-4).replace(/\d+$/,'')+'USDT']=t})}
      a.forEach(x=>{const t=BINM.m[x.s];if(t)tick(t,+x.c,x.E||Date.now(),+x.o||undefined,'b')});BINT=Date.now();qBadge()};
    BINW.onclose=()=>{BINW=null;setTimeout(()=>{if(!document.hidden)binLive()},5000)};BINW.onerror=()=>{try{BINW.close()}catch(e){}}}catch(e){BINW=null}}
async function quoteOne(t){try{if(!Q2||Date.now()-Q2T>180000){const r=await fetch(QURL+'q2.json?'+Math.floor(Date.now()/180000),{cache:'no-store'});if(!r.ok)return;Q2=(await r.json()).q||{};Q2T=Date.now()}if(Q2[t])qApply(t,Q2[t])}catch(e){}}
setInterval(quotePoll,60000);setTimeout(quotePoll,2500);
// ---------- alarm (seviye geçişi) ----------
function levelsFor(t){const L=[];['gunluk','haftalik','aylik'].forEach(w=>Object.values(S.trades[w]).flat().filter(s=>s.t===t).forEach(s=>{L.push([`${WIN[w].t} giriş`,s.entry],[`${WIN[w].t} stop`,s.stop],[`${WIN[w].t} H1`,s.t1])}));
  const m=S.longterm.members.find(x=>x.t===t);if(m){m.zones.forEach((z,i)=>L.push([`Uzun vade A${i+1}`,z[0]]));L.push(['Uzun vade stop',m.stop])}return L}
function alerts(t,a,b){if(!store.get('notifAll',false)||!S)return;const day=new Date().toDateString(),seen=store.get('seen',{});
  levelsFor(t).forEach(([lab,lv])=>{if((a-lv)*(b-lv)<0){const k=t+lab+day;if(seen[k])return;seen[k]=1;store.set('seen',seen);notify('Phantom Finance alarmı',`${t}: ${lab} ${fmt(lv)} ${b>lv?'yukarı':'aşağı'} geçildi (şimdi ${fmt(b)})`,k)}})}
function notify(title,msg,tag){title=tr(title);msg=tr(msg);toast(msg);if('Notification'in window&&Notification.permission==='granted'){try{navigator.serviceWorker?.getRegistration().then(g=>g?g.showNotification(title,{body:msg,icon:'icon-192.png',tag}):new Notification(title,{body:msg}))}catch(e){}}}
// ---------- satırlar ----------
// Özet için kısa satır (erdem 13.12: Özet kısalsın): hisse, pencere, karar, fiyat ve hedeflerin girişe göre yüzdesi; dokununca kurulum açılır
function tradeRowK(s,w){const r=ALL[s.t]||s,p=price(s.t,s.close),[a]=tradeStatus(s,p),h=(k,v)=>{const x=kp(s,v);return x==null?'':`<span>${k} <b class="${x>=0?'up':'dn'}">${pct(x,1).replace(/<[^>]+>/g,'')}</b></span>`};
  return `<div class="row kisa ${rowCls(s)}" data-tr="${w}|${esc(s.t)}|${s.side}"><div class="tk"><b>${esc(r.name?r.name.split(' (')[0]:s.t)}</b>${pzTag(s.t)}<span class="wtag ${w}">${WIN[w].t.split(' ')[0].toUpperCase()}</span></div>
  <div class="mid"><div class="act">${rz(a)}</div></div><div class="px"><b>${fmt(p)}</b></div><div class="khd full">${h('H1',s.t1)}${h('H2',s.t2)}${h('Stop',s.stop)}</div></div>`}
function tradeRow(s,w,rk,wt){const r=ALL[s.t]||s,p=price(s.t,s.close),[a,why,c]=tradeStatus(s,p),ch=LIVE[s.t]?.pc?(p/LIVE[s.t].pc-1)*100:(p/s.close-1)*100;
  return `<div class="row ${rk?'rk-'+w:rowCls(s)}" data-tr="${w}|${esc(s.t)}|${s.side}"><div class="puan" style="color:${s.side==='LONG'?'var(--g)':'var(--r)'}">${Math.min(100,Math.round(s.score))}</div>
  <div class="tk"><b>${esc(r.name?r.name.split(' (')[0]:s.t)}</b>${tags(s)}${pzTag(s.t)}<span class="side ${s.side[0]}">${s.side}</span>${rk||wt?`<span class="wtag ${w}">${WIN[w].t.split(' ')[0].toUpperCase()}</span>`:''}<small>${esc(s.under||s.sector||s.type)}</small><small>${arrows(s.mtf)}</small></div>
  <div class="mid"><div class="act">${rz(a)}</div>
</div>
  <div class="px"><b>${fmt(p)}</b><small>${pct(ch)}</small></div>
  <div class="why full"><span class="kt">${esc(s.type)}</span> ${esc(why)}</div>
  <div class="lvls full"><span>Giriş <b>${fmt(s.entry)}</b></span><span>Stop <b>${fmt(s.stop)}</b>${kpS(s,s.stop)}</span><span>H1 <b>${fmt(s.t1)}</b>${kpS(s,s.t1)}</span><span>H2 <b>${fmt(s.t2)}</b>${kpS(s,s.t2)}</span><span>R/R <b>${s.rr.toFixed(1).replace('.',',')}</b></span><span>Süre <b>≤${SURE_IG[w]} iş g.</b></span>${s.kural?`<span>Kural <b>${s.kural.uyan}/${s.kural.toplam}</b></span>`:''}</div>${rk&&s.rk?`<div class="rkwhy">Yüksek risk: ${esc(s.rk)}</div>`:''}</div>`}
function stockRow(t,opt={}){const r=ALL[t];if(!r)return'';const p=price(t),B=S?birincil(t,p):null,[a,why,c]=B?[B[0],B[3]+': '+B[1],B[2]]:general(r,p),ch=LIVE[t]?.pc?(p/LIVE[t].pc-1)*100:(p/r.close-1)*100;
  return `<div class="row ${rowCls(r)}" data-t="${esc(t)}"><div class="tk"><b>${esc(r.name?r.name.split(' (')[0]:t)}</b>${tags(r)}<small>${esc(opt.sub||clsT(r.cls))}</small><small>${arrows(r.mtf)}</small></div>
  <div class="mid"><div class="act">${rz(a)}</div></div><div class="px"><b>${fmt(p)}</b><small>${pct(ch)}</small></div><div class="why full nopad">${esc(why)}</div></div>`}
function ltRow(m){const p=price(m.t,m.close),[a,why,c]=ltStatus(m,p),up=m.targets.length?(m.targets.at(-1)/p-1)*100:null;
  return `<div class="row ${rowCls(m)}" data-lt="${esc(m.t)}"><div class="puan" style="color:var(--gold)" title="Temel skor (makul fiyatlı büyüme, 0–100)">${(m.fs2??m.fs)==null?'—':Math.round(m.fs2??m.fs)}</div>
  <div class="tk"><b>${esc(m.t)}</b>${tags(m)}<small>eklendi ${m.added.split('-').reverse().slice(0,2).join('.')}</small><small>${arrows(m.mtf)}</small></div>
  <div class="mid"><div class="act">${rz(a)}</div>
</div>
  <div class="px"><b>${fmt(p)}</b><small>${pct((p/m.close-1)*100)}</small></div>
  <div class="why full">${esc(why)}</div>
  <div class="lvls full">${m.zones.map((z,i)=>`<span>A${i+1} <b>${fmt(z[0])}</b></span>`).join('')}<span>Stop <b>${fmt(m.stop)}</b></span></div>
  <div class="lvls full"><span>Hedef <b>${m.targets.map(fmt).join(' · ')||'—'}</b></span>${up!=null?`<span>potansiyel <b>${pct(up,0)}</b></span>`:''}</div>
  <div class="lvls full"><span>Gelir YoY <b>${m.yoy==null?'—':pct(m.yoy,0)}</b></span><span>Faal. marjı <b>${m.om==null?'—':'%'+Math.round(m.om)}</b></span><span>F/K <b>${m.pe?m.pe.toFixed(1).replace('.',','):'—'}</b></span><span>İleri F/K <b>${m.fpe?m.fpe.toFixed(1).replace('.',','):'—'}</b></span>${m.pt?`<span>Analist hedefi <b>${fmt(m.pt)}</b></span>`:''}</div></div>`}
// ---------- görünümler ----------
function render(soft){if(!S)return;const y=soft?window.scrollY:0,v=$('#view');
  if(soft&&view==='draw'&&$('#dwchart'))return;if(soft&&view==='rapor')return;
  if(soft&&view==='home'&&$('#q')){$('#sres').innerHTML=sresHTML();$('#hbody').innerHTML=hbodyHTML();bind();return}
  if(soft&&view==='port'&&$('#pfl')){$('#pfl').innerHTML=pfListHTML();bind();return}
  v.innerHTML=view==='rapor'?rpHTML():view==='draw'?dwHTML():view==='gurus'?gurusHTML():view==='kirilim'?kirHTML():view==='cpf'?cpfHTML():view==='news'?newsViewHTML():view==='risk'?riskHTML():view==='port'?pfHTML():view==='pfedit'?pfFormHTML():view==='home'?homeHTML():WIN[view]?winHTML(view):view==='uzun'?ltHTML():view==='settings'?setHTML():view==='more'?moreHTML():view==='opsiyon'&&window.opsHTML?(TRG.includes('opsiyon')&&S?subtabs():'')+window.opsHTML():'';
  bind();if(view==='opsiyon'&&window.opsBind)window.opsBind();if(view==='draw')dwInit();if(view==='rapor')rpLoad();window.scrollTo(0,soft?y:0);document.querySelectorAll('#tabs button').forEach(b=>b.classList.toggle('on',b.dataset.v===view||(b.dataset.v==='trade'&&TRG.includes(view))||(b.dataset.v==='uzun'&&LTG.includes(view))))}
function homeHTML(){const R=S.regime,q=price(BN(),R.qqq),reg=q>R.s200?(q>R.s50?['Olumlu','var(--g)','Ana trend yukarı, kısa vade güçlü.']:['Temkinli','var(--o)','Ana trend yukarı ama kısa vade zayıf; pozisyonları küçült.']):['Olumsuz','var(--r)',(S.mkt?BNA()+' 200 günlük ortalamanın altında; long’larda temkinli ol.':'QQQ 200 günlük ortalamanın altında; long’larda temkinli ol, SQQQ kısa vadeli koruma.')];
  return `<input id="q" type="search" placeholder="Hisse ara (ör. NVDA)" value="${esc(store.get('q',''))}" autocapitalize="characters" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="search"><div id="sres">${sresHTML()}</div><div id="hbody">${hbodyHTML()}</div>`}
function searchHits(qv){const Q=qv.trim().toUpperCase();if(!Q)return[];const k=Object.keys(ALL);return [...k.filter(t=>t.startsWith(Q)),...k.filter(t=>!t.startsWith(Q)&&(t.includes(Q)||(ALL[t].name||'').toUpperCase().includes(Q)))].slice(0,15)}
function sresHTML(){const qv=store.get('q','').trim();if(!qv)return'';const f=searchHits(qv),Q=qv.toUpperCase().replace(/[^A-Z0-9.\-]/g,''),EN=(typeof LANG!=='undefined'&&LANG==='en');
  if(!ALLX)allxLoad().then(()=>{if(view==='home'&&!detail&&store.get('q','').trim())render(true)});
  const ex=(ALLX||[]).filter(x=>!ALL[x[0]]&&(x[0].startsWith(Q)||(x[1]||'').toUpperCase().includes(Q))).sort((a,b)=>(b[0]===Q)-(a[0]===Q)||(b[0].startsWith(Q)-a[0].startsWith(Q))||(a[0]<b[0]?-1:1)).slice(0,12);
  const light=x=>`<div class="row" data-t="${esc(x[0])}"><div class="tk"><b>${esc(x[0])}</b><small>${esc(x[5]||'')}</small></div><div class="mid"><div class="act" style="color:var(--mute)">${esc(x[1]||x[0])}</div><div class="why">${x[6]?esc(tr(x[4]||'')):(EN?'No analysis yet':'Henüz analiz yok')} · ${EN?'whole-market list':'tüm piyasa listesi'}</div></div><div class="px"><b>${fmt(x[2])}</b><small>${x[3]==null?'':pct(x[3])}</small></div></div>`;
  return f.map(t=>stockRow(t)).join('')+ex.map(light).join('')+(Q&&!ALL[Q]&&!ex.some(x=>x[0]===Q)?`<div class="row" data-pfadd="${esc(Q)}"><div class="mid"><div class="act">${esc(Q)}</div><div class="why">Analiz listesinde yok · portföye eklenebilir (canlı fiyat + bildirim)</div></div><div class="px"><b style="color:var(--gold)">＋</b></div></div>`:'')}
// ---------- piyasa yönü kartı (BIST / kripto): merkez bankası faizi + trend + kur / küresel parametreler, dinamik ağırlıklı ----------
function yon2HTML(){const Y=S.yon2;if(!Y||!Y.param)return '';const RC={'AL':'var(--g)','ZAYIF AL':'var(--o)','TUT':'var(--mute)','SAT':'var(--r)'},c=RC[Y.rozet]||'var(--mute)',ac=store.get('y2Open',false),T=Y.sinama||{},e=Y.ek||{};
  const G=Y.gecmis||[],W=300,H=70,mn=Math.min(...G.map(x=>x[0])),mx=Math.max(...G.map(x=>x[0])),px=i=>(i/(G.length-1||1)*W).toFixed(1),py=v=>(H-4-(v-mn)/((mx-mn)||1)*(H-8)).toFixed(1),rz=v=>v>=0.4?'var(--g)':v>=0.1?'var(--o)':v>=-0.2?'var(--mute)':'var(--r)';
  const sp=G.length>2?`<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" style="width:100%;height:70px;display:block;margin:8px 0 2px">${G.slice(1).map((x,i)=>`<line x1="${px(i)}" y1="${py(G[i][0])}" x2="${px(i+1)}" y2="${py(x[0])}" stroke="${rz(x[1])}" stroke-width="1.8" stroke-linecap="round"/>`).join('')}</svg>`:'';
  const ok=v=>v>0?['▲','olumlu','var(--g)']:v<0?['▼','olumsuz','var(--r)']:['▬','nötr','var(--mute)'];
  const fz=Y.pz==='bist'&&e.faiz!=null?`TCMB politika faizi %${fmt(e.faiz)}${e.faiz6!=null?` (6 ay önce %${fmt(e.faiz6)})`:''} · dolar/TL ${fmt(e.kur)} (3 ayda ${pct(e.kur3,1)})${e.oynaklik!=null?` · oynaklık %${Math.round(e.oynaklik)}`:''}${e.genislik!=null?` · 200 gün üstü hisse %${Math.round(e.genislik)}`:''}`:Y.pz==='kripto'&&e.faiz!=null?`ABD 3 aylık faiz %${fmt(e.faiz)} (6 ay önce %${fmt(e.faiz6)}) · dolar endeksi ${fmt(e.dxy)}${e.genislik!=null?` · 200 gün üstü coin %${Math.round(e.genislik)}`:''}`:'';
  const satir=p=>{const [ik,ad,cl]=ok(p.v),et=p.etki||0;return `<div class="lv"><span>${esc(p.ad)} <small style="color:${cl}">${ik} ${ad}</small></span><span style="color:${et>0.01?'var(--g)':et<-0.01?'var(--r)':'var(--mute)'};font-size:12px">${!p.w?'puana katılmıyor':(p.w<0?'ters çalışmış · ':'')+(et>0.01?'destekliyor':et<-0.01?'baskılıyor':'etkisiz')}</span></div>`};
  const tb=['AL','ZAYIF AL','TUT','SAT'].map(k=>T[k]&&T[k].n?`<div class="lv"><span style="color:${RC[k]}">${k} <small class="mt">${T[k].n} gün</small></span><span>${T[k].ort>0?'+':''}${String(T[k].ort).replace('.',',')}% <small class="mt">%${T[k].yuk} yükseldi</small></span></div>`:'').join('');
  return `<div class="sec">Piyasa yönü · ${esc(BNA())}</div><div class="card"><div class="ynt"><div><b style="font-size:16px">${esc(BNA())}</b><div class="why">puan ${String(Y.puan).replace('.',',')} (−1…+1) · ${esc(Y.tarih.split('-').reverse().join('.'))}</div></div><span class="ynb" style="background:${c}">${({"AL":"Olumlu","ZAYIF AL":"Olumlu (zayıf)","TUT":"Temkinli","SAT":"Olumsuz"})[Y.rozet]||esc(Y.rozet)}</span></div>${sp}
  <div class="why" style="-webkit-line-clamp:4;margin-bottom:6px">${fz}</div>
  <div class="ynm" data-y2 style="cursor:pointer">${ac?'Gizle ▴':'Neden? ▾'}</div>
  ${ac?`<div class="ynx">${Y.param.map(satir).join('')}<div class="ynw"><b>Geçmiş sınama</b> <small class="mt">${esc((T.bas||'').slice(0,4))}’den bugüne · sonraki 3 ay</small>${tb}<div class="lv"><span class="mt">Tüm günler</span><span>${T.tum?(T.tum.ort>0?'+':'')+String(T.tum.ort).replace('.',',')+'%':''}</span></div>
  <p class="note" style="margin:8px 0 0">Her parametrenin ağırlığı, son 5 yılda sonraki 3 aylık getiriyle ilişkisine göre ayda bir güncellenir; geçmişte ters çalışan parametre ters işaretle katılır. Sınama tek endeks üzerinde ve örtüşen dönemlerle yapıldı; bağımsız gözlem sayısı gün sayısından çok azdır. Yatırım tavsiyesi değildir.</p></div></div>`:''}</div>`}
// ---------- öğrenen dip / tepe modeli (piyasa yönü algoritmasının dip_tepe modülü): skorlar olduğu gibi gösterilir ----------
const DTN=x=>x==null?'—':Number(x).toFixed(2).replace('.',',');
function dtSat(ad,skor,esik,sinyal,tepe){return `<div class="lv"><span>${ad}</span><span style="font-size:12.5px"><b style="color:${sinyal?(tepe?'var(--o)':'var(--g)'):'var(--mute)'}">${sinyal?(tepe?'UYARI':'SİNYAL'):'yok'}</b> <small class="mt">skor ${DTN(skor)} · eşik ${DTN(esik)}</small></span></div>`}
function dtPoz(pz,par,hisse){if(!pz||!par)return '';const w=Math.round(pz[0]*100),k=pz[1],A=Math.round(par.a*100),B=Math.round(par.b*100),Cc=Math.round(par.c*100);
  const m={tam:['var(--mute)','Tam pozisyon','Etkin tepe ya da dip uyarısı yok.'],
    tepe_azalt:['var(--o)',`%${w} yatırımda kal`,`Tepe uyarısı etkin: pozisyonun %${A}’${hisse?'s':''}ini azalt, kalanla yükselişte kal.${B?` Fiyat 50 günlük ortalamanın altına inerse %${B} daha azalt.`:''} Uyarı bitip fiyat 50 günlük ortalamanın üstünde kalırsa tam pozisyona dön.`],
    tepe_dusus:['var(--r)',`%${w} yatırımda kal`,`Tepe uyarısı etkinken fiyat 50 günlük ortalamanın altına indi (düşüş teyidi): pozisyon %${w}’e indirilir.`],
    dip_al:['var(--g)',w<100?`%${w} → alım`:'Kademeli alım',`Dip sinyali: ${w<100?'eldeki nakdin':'yeni alım için ayırdığın tutarın'} %${Cc}’${Cc===50?'s':''}ini şimdi, kalanını dönüş teyidinde al (kapanış 20 günlük ortalamanın üstünde ve dipten en az %3 yukarıda).`],
    dip_bekle:['var(--g)','Dönüş teyidi bekleniyor','Dip sinyali son günlerde geldi; kalan alım için dönüş teyidi bekleniyor.'],
    donus:['var(--g)','Dönüş teyidi','Dip sinyalinden sonra dönüş teyidi geldi: kalan alım tamamlanır, tam pozisyon.'],
    bekle:['var(--o)',`%${w} yatırımda`,'Uyarı sona erdi; fiyat 50 günlük ortalamanın üstüne çıkınca tam pozisyona dönülür.']}[k]||['var(--mute)',`%${w}`,''];
  return `<div class="ynw" style="margin:8px 0"><div class="ynt" style="margin-bottom:4px"><b>Pozisyon kuralı</b><b style="color:${m[0]}">${m[1]}</b></div><div class="why" style="-webkit-line-clamp:6">${m[2]}</div></div>`}
function dtSinama(D){const T=D&&D.sinama;if(!T)return '';const p=T.piyasa,h=T.hisse,f=v=>(v>0?'+':'')+String(v).replace('.',',');
  return `<div class="ynw"><b>Pozisyon kuralının sınaması</b><div class="lv"><span>S&amp;P 500 · kural</span><span style="font-size:12.5px">yıllık %${f(p.kural.getiri)} · en büyük düşüş %${p.kural.dusus} · Sharpe ${f(p.kural.sharpe)}</span></div><div class="lv"><span>S&amp;P 500 · al-tut</span><span style="font-size:12.5px">yıllık %${f(p.altut.getiri)} · en büyük düşüş %${p.altut.dusus} · Sharpe ${f(p.altut.sharpe)}</span></div><div class="lv"><span>${p.yari1.donem} / ${p.yari2.donem}</span><span style="font-size:12.5px">kural %${f(p.yari1.kural)} / %${f(p.yari2.kural)} · al-tut %${f(p.yari1.altut)} / %${f(p.yari2.altut)}</span></div><p class="note" style="margin:6px 0 0">${esc(p.donem)}. ${esc(p.notu)}</p><p class="note" style="margin:6px 0 0"><b>Hisseler:</b> ${esc(h.notu)}</p></div>`}
function dtHTML(){const Y=S.yon;if(!Y||S.mkt)return '';const v=(Y.varliklar||[])[0],m=v&&v.dip_tepe,D=Y.dt;if((!m||m.hata||!m.dip)&&!D)return '';const ac=store.get('dtOpen',false),o=m&&m.onceden&&!m.onceden.hata?m.onceden:null;
  const pz=m&&m.dip?`${dtSat('Dip bölgesi (şu an)',m.dip.olasilik_skoru,m.dip.esik,m.dip.sinyal)}${dtSat('Tepe bölgesi (şu an)',m.tepe.olasilik_skoru,m.tepe.esik,m.tepe.sinyal,1)}${o?['dip20','dip60','tepe20','tepe60'].map(h=>o[h]?dtSat(`${h.startsWith('dip')?'Dip':'Tepe'} oluşur mu · ${h.slice(-2)} gün içinde`,o[h].skor,o[h].esik,o[h].sinyal,h.startsWith('tepe')):'').join(''):''}`:'<div class="empty">Model verisi bu çalıştırmada hesaplanamadı</div>';
  const oz=D&&D.ozet?D.ozet:null,lst=k=>D?Object.keys(D.hisse).filter(t=>k(D.hisse[t])&&ALL[t]).sort((a,b)=>D.hisse[b].dip[0]-D.hisse[a].dip[0]):[];
  const ch=(L,c)=>L.slice(0,24).map(t=>`<button class="yns" data-t="${esc(t)}" style="color:${c};background:none">${esc(t)}</button>`).join('')||'<small class="mt">listemizde yok</small>';
  return `<div class="sec">Dip / tepe modeli · S&amp;P 500</div><div class="card"><div class="why" style="-webkit-line-clamp:3;margin-bottom:4px">Veriden öğrenen model${m&&m.veri_tarihi?' · '+esc(m.veri_tarihi.split('-').reverse().join('.')):''}. Sinyal = skor, geçmişteki skorların en yüksek %5’inde.</div>${pz}
  ${D?dtPoz(D.piyasa_poz,D.par&&D.par.piyasa):''}${oz?`<div class="lv"><span>Hisseler (${D.n} hisse)</span><span style="font-size:12.5px">dip sinyali <b>${oz.dip}</b> · tepe <b>${oz.tepe}</b>${oz.kural_a!=null?` · fırsat kuralı <b>${oz.kural_a}</b>`:''}</span></div>`:''}
  <div class="ynm" data-dt style="cursor:pointer">${ac?'Gizle ▴':'Ayrıntı ve sınama sonuçları ▾'}</div>
  ${ac?`<div class="ynx">${D?`<div class="ynw"><b>Dip sinyali veren hisseler</b> <small class="mt">listemizde olanlar</small><div class="yng">${ch(lst(x=>x.dip[1]),'var(--g)')}</div><b>20 gün içinde dip uyarısı</b><div class="yng">${ch(lst(x=>x.on&&x.on.dip20&&x.on.dip20[1]),'var(--g)')}</div><b>Tepe / büyük hareket uyarısı</b><div class="yng">${ch(lst(x=>x.tepe[1]||(x.on&&x.on.tepe20&&x.on.tepe20[1])),'var(--o)')}</div></div>`:''}
  ${dtSinama(D)}<p class="note" style="margin:8px 0 0">Görülmemiş veride (1999–2026): piyasa dip sinyali günlerinin %34’ü gerçek dip bölgesindeydi (rastgele gün %2), 22 dipten 16’sı yakalandı; sinyal genellikle dipten 4–10 işlem günü önce gelir. Önceden uyarıda “20 günde dip” sinyalinin %38’i, “tepe” sinyalinin %19’u doğru çıktı (rastgele %7). Hisselerde dip sinyalinin %30’u gerçek dip bölgesiydi; ortalama getiri yükseliyor ama artıda kalma oranı değişmiyor ve yoldaki düşüş daha derin. <b>Tepe sinyali satış sinyali değildir;</b> yön değil, büyük hareket riski gösterir. Skor olasılık değildir. Ayrıntı: Rapor sayfası. Yatırım tavsiyesi değildir.</p></div>`:''}</div>`}
function dtStock(t){const D=S&&S.yon&&S.yon.dt;if(!D||!D.hisse||!D.hisse[t])return '';const x=D.hisse[t],e=D.esik||{},o=x.on||{};
  return `<div class="card"><b>Dip / tepe modeli</b> <small class="mt">${esc((D.tarih||'').split('-').reverse().join('.'))}</small>${dtSat('Dip bölgesi (şu an)',x.dip[0],e.dip,x.dip[1])}${dtSat('Tepe bölgesi (şu an)',x.tepe[0],e.tepe,x.tepe[1],1)}${['dip20','dip60','tepe20','tepe60'].map(h=>o[h]?dtSat(`${h.startsWith('dip')?'Dip':'Tepe'} oluşur mu · ${h.slice(-2)} gün içinde`,o[h][0],e[h],o[h][1],h.startsWith('tepe')):'').join('')}
  ${dtPoz(x.poz,D.par&&D.par.hisse,1)}${x.fa?`<div class="lv"><span>Hisse fırsat kuralı (korku sonrası piyasa + zirveden %20 aşağıda)</span><span style="font-size:12.5px;text-align:right"><b style="color:${x.fa[0]?'var(--g)':'var(--mute)'}">${x.fa[0]?'AKTİF':'aktif değil'}</b> <small class="mt">zirveden ${pct((x.fa[1]||0)*100,0)}${x.fa[0]&&x.fa[2]?' · enflasyon uyarısı':''}</small></span></div>`:''}
  <p class="note" style="margin:8px 0 0">${x.ek?'Bu hisse modelin eğitim/sınama evreninde değil; skorlar aynı modelle hesaplandı. ':''}Hisselerde tepe uyarısında %20 azaltmak geçmişte getiriyi artırmadı (yıllık 0,1–0,6 puan düşürdü), düşüşü yaklaşık 1 puan azalttı. Hisse dip sinyalinin geçmişte %30’u gerçek dip bölgesiydi; tepe uyarısı satış sinyali değil, büyük hareket riskidir. Fırsat kuralı 6 ay sonra artıda olma oranını geçmişte %77–81 verdi, 1994–2000’de ise baz oranı geçemedi; enflasyon %3 üstündeyken 2022’de isabet %23–37’ye düştü. Yatırım tavsiyesi değildir.</p></div>`}
function yonHTML(){const Y=S.yon;if(!Y||!Y.varliklar||!Y.varliklar.length)return '';const sel=store.get('ynSel',''),ind=store.get('olOpen',false),EN=(typeof LANG!=='undefined'&&LANG==='en'),L=(tr,en)=>EN?en:tr,
  n1=(v,d=1)=>v==null?'—':Number(v).toLocaleString(LOC,{minimumFractionDigits:d,maximumFractionDigits:d}),
  sg=(v,d=2)=>v==null?'—':(v>0?'+':'')+n1(v,d),pp=(v,d=1)=>v==null?'—':(v>0?'+':'')+n1(v*100,d)+'%',
  col=v=>v>0?'var(--g)':v<0?'var(--r)':'var(--mute)',
  dstr=d=>d?new Date(d+'T12:00:00').toLocaleDateString(LOC,{day:'numeric',month:'long',year:'numeric'}):'—',
  SIG={firsat_guclu:[L('Olumlu','Positive'),'var(--g)',0],erken_firsat_guclu:[L('Olumlu','Positive'),'var(--g)',0],firsat_zayif:[L('Olumlu (zayıf)','Positive (weak)'),'var(--g)',1],erken_firsat_zayif:[L('Olumlu (zayıf)','Positive (weak)'),'var(--g)',1],normal:[L('Temkinli','Cautious'),'var(--o)',2],ayi:[L('Olumsuz','Negative'),'var(--r)',3]},
  NM=EN?{SPY:'S&P 500',XLK:'Technology',XLF:'Financials',XLE:'Energy',XLV:'Health care',XLI:'Industrials',XLY:'Consumer discretionary',XLP:'Consumer staples',XLU:'Utilities',XLB:'Materials',XLRE:'Real estate',XLC:'Communication'}:{SPY:'S&P 500',XLK:'Teknoloji',XLF:'Finans',XLE:'Enerji',XLV:'Sağlık',XLI:'Sanayi',XLY:'Tüketici (döngüsel)',XLP:'Tüketici (temel)',XLU:'Kamu hizmetleri',XLB:'Hammadde',XLRE:'Gayrimenkul',XLC:'İletişim'},
  DN=EN?{NORMAL:'normal',AYI:'bear',FIRSAT:'opportunity'}:{NORMAL:'normal',AYI:'ayı',FIRSAT:'fırsat'},
  WHY=EN?{'teslimiyet+donus':'There was panic selling (at least a 10% drop from the high and VIX above 30), then the panic faded and price moved back above its 20-day average.','yavas+makro':'Price has been below its 200-day average on at least 8 of the last 10 days, and credit spreads are widening or the yield curve inverted in the last 18 months. The macro gate is also open (inflation above 3% or the Fed is cutting).','hizli':'VIX rose quickly, price is below its 50-day average and at least 7% below the high.','kaliteli firsat':'A high-quality bottom signal arrived during the bear phase.','erken firsat':'Panic in the options market is fading (early bottom sign).','200g ustu':'Price has been above its 200-day average on at least 8 of the last 10 days, and above its 50-day average.','basarisiz dip':'The bottom signal failed: price fell below the lowest close of the 60 days before the signal.'}
    :{'teslimiyet+donus':'Panik satışı yaşandı (zirveden en az %10 düşüş ve VIX 30’un üstü), ardından panik söndü ve fiyat 20 günlük ortalamasının üstüne döndü.','yavas+makro':'Fiyat son 10 günün en az 8’inde 200 günlük ortalamasının altında; kredi farkı açılıyor ya da getiri eğrisi son 18 ayda tersine döndü. Makro kapı da açık (enflasyon %3’ün üstünde veya Fed faiz indiriyor).','hizli':'VIX hızla yükseldi, fiyat 50 günlük ortalamasının altında ve zirveden en az %7 aşağıda.','kaliteli firsat':'Ayı döneminde kalite puanı yüksek bir dip sinyali geldi.','erken firsat':'Opsiyon piyasasındaki panik sönüyor (erken dip işareti).','200g ustu':'Fiyat son 10 günün en az 8’inde 200 günlük ortalamasının, ayrıca 50 günlük ortalamasının üstünde.','basarisiz dip':'Dip sinyali tutmadı: fiyat, sinyal anındaki son 60 günün en düşük kapanışının altına indi.'},
  TKN=EN?{yapi:'Trend structure',cizgi_yuk:'Rising trend line',cizgi_alc:'Falling trend line',adx:'ADX direction',ma50:'Price vs 50-day average',ma200:'Price vs 200-day average',kesisim:'50/200-day cross',rsi50:'RSI 50 line',rsi_asiri:'RSI overbought/oversold',macd:'MACD',destek_direnc:'Support/resistance',formasyon:'Confirmed pattern',formasyon_olusan:'Forming pattern'}:null,
  SC={N:'var(--mute)',A:'var(--r)',F:'var(--g)'},sig=v=>SIG[v.sinyal.kod]||['—','var(--mute)',2],
  TL=EN?{YUKARI:'positive',YATAY:'neutral','AŞAĞI':'negative'}:{YUKARI:'olumlu',YATAY:'nötr','AŞAĞI':'olumsuz'},
  tkc=k=>!k||!k.etiket?'var(--mute)':k.etiket==='YUKARI'?'var(--g)':k.etiket==='AŞAĞI'?'var(--r)':'var(--mute)',tka=k=>!k||!k.etiket?'':k.etiket==='YUKARI'?'▲':k.etiket==='AŞAĞI'?'▼':'▬',
  tks=k=>k&&k.etiket?`<span style="color:${tkc(k)}">${L('teknik','tech')} ${tka(k)} ${TL[k.etiket]}</span>`:'',
  chart=(G,W,H,big)=>{if(!G||G.length<10)return '';const ps=G.map(g=>g[0]),mn=Math.min(...ps),mx=Math.max(...ps),X=i=>(i/(G.length-1)*W).toFixed(1),Yv=p=>(H-3-(p-mn)/(mx-mn||1)*(H-6)).toFixed(1);
    let segs='',st=0;for(let i=1;i<=G.length;i++){if(i===G.length||G[i][1]!==G[st][1]){const e=Math.min(i,G.length-1);segs+=`<polyline fill="none" stroke="${SC[G[st][1]]}" stroke-width="${big?1.8:1.5}" stroke-linejoin="round" points="${G.slice(st,e+1).map((g,k)=>X(st+k)+','+Yv(g[0])).join(' ')}"/>`;st=i}}
    const dots=big?G.map((g,i)=>g[2]===3?`<circle cx="${X(i)}" cy="${Yv(g[0])}" r="3.2" fill="var(--r)"/>`:g[2]===2?`<circle cx="${X(i)}" cy="${Yv(g[0])}" r="3.2" fill="var(--g)"/>`:g[2]===1?`<circle cx="${X(i)}" cy="${Yv(g[0])}" r="3" fill="var(--card)" stroke="var(--g)" stroke-width="1.5"/>`:'').join(''):'';
    return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" style="width:${big?'100%':W+'px'};height:${big?'auto':H+'px'};display:block">${segs}${dots}</svg>`},
  legend=`<div class="olx" style="margin-top:4px"><span style="color:var(--mute)">━</span> ${L('normal','normal')} · <span style="color:var(--r)">━</span> ${L('ayı','bear')} · <span style="color:var(--g)">━</span> ${L('fırsat','opportunity')} · <span style="color:var(--r)">●</span> ${L('şok','shock')} · <span style="color:var(--g)">●</span> ${L('teyitli fırsat','confirmed opportunity')} · <span style="color:var(--g)">○</span> ${L('erken fırsat','early opportunity')}</div>`,
  why=v=>{const s=sig(v),K=v.teknik||{},Bf=v.bayraklar||{},Q=v.firsat_kalite_puani||{},k=v.tk,BN=EN?{erken_firsat:'early opportunity',teyitli_firsat:'confirmed opportunity',sok:'shock'}:{erken_firsat:'erken fırsat',teyitli_firsat:'teyitli fırsat',sok:'şok'},
      fresh=Object.keys(BN).filter(x=>Bf[x]&&Bf[x].taze).map(x=>`${BN[x]} (${dstr(Bf[x].son_tarih)})`);
    const R=[L(`<b>${dstr(v.durum_baslangici)}</b> tarihinden beri <b>${DN[v.durum]||v.durum}</b> durumunda. `,`In the <b>${DN[v.durum]||v.durum}</b> state since <b>${dstr(v.durum_baslangici)}</b>. `)+(WHY[v.durum_nedeni]||'')];
    if(fresh.length)R.push(L('Son bayraklar: ','Recent flags: ')+fresh.join(', ')+'.');
    R.push(L(`Fiyat 200 günlük ortalamasının <b style="color:${col(K.ma200_farki)}">${pp(K.ma200_farki)}</b> ${K.ma200_farki>0?'üstünde':'altında'}, bir yıllık zirvesinin ${pp(K.zirveden_1yil)} uzağında.`,`Price is <b style="color:${col(K.ma200_farki)}">${pp(K.ma200_farki)}</b> ${K.ma200_farki>0?'above':'below'} its 200-day average and ${pp(K.zirveden_1yil)} from its one-year high.`));
    if(s[2]<=1&&Q.puan!=null)R.push(L(`Fırsat kalite puanı <b>${Q.puan}/${Q.en_fazla||3}</b>.${Q.puan<2?' Puan düşük olduğu için sinyal zayıf.':''}`,`Opportunity quality score <b>${Q.puan}/${Q.en_fazla||3}</b>.${Q.puan<2?' The score is low, so the signal is weak.':''}`));
    if(k&&k.etiket){const top=k.maddeler.filter(m=>Math.abs(m.katki)>=1).sort((a,b)=>Math.abs(b.katki)-Math.abs(a.katki)).slice(0,4);
      R.push(`${L('Teknik puan','Technical score')}: <b style="color:${tkc(k)}">${tka(k)} ${TL[k.etiket]} (${k.puan>0?'+':''}${k.puan})</b><div class="ynk">${top.map(m=>`<div><span>${EN?TKN[m.k]:m.ad+': '+m.t.replace(/(\d)\.(\d)/g,'$1,$2')}${m.w<0?` <i>${L('ters çalışıyor','works in reverse')}</i>`:''}</span><b style="color:${col(m.katki)}">${m.katki>0?'+':''}${n1(m.katki,0)}</b></div>`).join('')}</div><span style="color:var(--mute)">${L('Ağırlıklar son 5 yılda her göstergenin ne kadar tuttuğuna göre her gün yenilenir.','Weights are refreshed daily from how well each indicator worked over the last 5 years.')}</span>`)}
    return `<div class="ynw"><div class="ynh">${L('Neden','Why')} ${s[0]}?</div><ul>${R.map(x=>`<li>${x}</li>`).join('')}</ul></div>`},
  badge=v=>{const s=sig(v);return `<span class="ynb" style="background:${s[1]}">${s[0]}</span>`};
  const A=Y.varliklar[0],sa=sig(A),ao=sel===A.sembol;
  const idx=`<div class="card ol" style="border-left:3px solid ${sa[1]}"><div data-yn="${A.sembol}" style="cursor:pointer"><div class="ynt"><div><b>S&P 500</b><i>${L('Endeks','Index')}${A.tk&&A.tk.etiket?' · '+tks(A.tk):''}</i></div>${badge(A)}</div>${chart(A.g,330,84,true)}${legend}<div class="ynm">${ao?L('Nedenleri gizle ▴','Hide reasons ▴'):L('Neden? ▾','Why? ▾')}</div></div>${ao?why(A):''}</div>`;
  const SV=Y.varliklar.slice(1).slice().sort((a,b)=>sig(a)[2]-sig(b)[2]);
  const rows=SV.map(v=>{const o=sel===v.sembol;return `<div class="ynr${o?' on':''}"><div class="ynrow" data-yn="${v.sembol}"><div class="ynn"><b>${NM[v.sembol]||v.ad}</b><i>${v.sembol}${v.tk&&v.tk.etiket?' · '+tks(v.tk):''}</i></div>${chart(v.g,72,28,false)}${badge(v)}<span class="ync">${o?'▴':'▾'}</span></div>${o?`<div class="ynx">${chart(v.g,330,84,true)}${legend}${why(v)}</div>`:''}</div>`}).join('');
  const sek=`<div class="card ol" style="padding:2px 14px">${rows}</div>`;
  const DP=Y.dip,dpo=store.get('dipOpen',false);let dipc='';
  if(DP&&(DP.genislik||DP.putcall)){const G=DP.genislik,PCx=DP.putcall,TS=DP.test||{},pr0=v=>'%'+Math.round(v*100),
    chip=(t,c)=>`<span class="ynb" style="background:${c};font-size:10.5px;padding:4px 8px">${t}</span>`,
    gs=G?(G.donus?[L('DÖNÜŞ TEYİDİ','TURN CONFIRMED'),'var(--g)']:G.dip?[L('DİP BÖLGESİ','BOTTOM ZONE'),'var(--o)']:[L('DİP İŞARETİ YOK','NO BOTTOM SIGN'),'var(--mute)']):null,
    ps=PCx?(PCx.yuzdelik==null?[L('GEÇMİŞ BİRİKİYOR','BUILDING HISTORY'),'var(--mute)']:PCx.asiri?[L('AŞIRI KORUNMA','EXTREME HEDGING'),'var(--g)']:[L('NORMAL','NORMAL'),'var(--mute)']):[L('VERİ YOK','NO DATA'),'var(--mute)'];
    let gsp='';if(G&&G.gecmis&&G.gecmis.length>10){const W=330,H=46,g=G.gecmis,X=i=>(i/(g.length-1)*W).toFixed(1),Yv=v=>(H-2-v/100*(H-4)).toFixed(1);
      gsp=`<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" style="width:100%;height:auto;display:block;margin-top:6px"><line x1="0" x2="${W}" y1="${Yv(30)}" y2="${Yv(30)}" stroke="var(--o)" stroke-width="1" stroke-dasharray="3 3"/><line x1="0" x2="${W}" y1="${Yv(45)}" y2="${Yv(45)}" stroke="var(--g)" stroke-width="1" stroke-dasharray="3 3"/><polyline fill="none" stroke="var(--txt)" stroke-width="1.6" points="${g.map((v,i)=>X(i)+','+Yv(v)).join(' ')}"/></svg><div class="olx">${L('Son bir yıl. Turuncu çizgi %30 (dip bölgesi), yeşil çizgi %45 (dönüş teyidi).','Last year. Orange line 30% (bottom zone), green line 45% (turn confirmed).')}</div>`}
    const gex=G&&TS.donus?L(`Dönüş teyidi: oran son 60 günde %30’un altını görüp %45’in üstüne çıkınca verilir. Geçmişte (${TS.donus.donem}, ${TS.donus.n} gün) S&P 500 sonraki 3 ayda ortalama ${pp(TS.donus.a3)} getirdi (herhangi bir günde ${pp(TS.donus.b3)}), ${pr0(TS.donus.p3)} artıda kapandı. Yalnızca düşük oran (dip bölgesi) tek başına erken çalar.`,`Turn confirmed: given when the share fell below 30% in the last 60 days and is now above 45%. Historically (${TS.donus.donem}, ${TS.donus.n} days) the S&P 500 returned ${pp(TS.donus.a3)} on average over the next 3 months (any day: ${pp(TS.donus.b3)}) and was up ${pr0(TS.donus.p3)} of the time. A low share alone (bottom zone) signals too early.`):'';
    const pex=TS.putcall?L(`Aşırı korunma: 10 günlük ortalama, son bir yılın en yüksek %5’indeyse verilir (yatırımcılar yoğun biçimde düşüşe karşı korunuyor). Geçmişte (${TS.putcall.donem}, ${TS.putcall.n} gün) S&P 500 sonraki 3 ayda ortalama ${pp(TS.putcall.a3)} getirdi (herhangi bir günde ${pp(TS.putcall.b3)}), ${pr0(TS.putcall.p3)} artıda kapandı.`,`Extreme hedging: given when the 10-day average is in the top 5% of the last year (investors are hedging heavily). Historically (${TS.putcall.donem}, ${TS.putcall.n} days) the S&P 500 returned ${pp(TS.putcall.a3)} on average over the next 3 months (any day: ${pp(TS.putcall.b3)}) and was up ${pr0(TS.putcall.p3)} of the time.`):'';
    dipc=`<div class="sec">${L('Dip göstergeleri','Bottom indicators')}</div><div class="card ol" style="padding:6px 14px"><div data-dip class="dipb" style="cursor:pointer">
    ${G?`<div class="ynrow"><div class="ynn"><b>${L('Piyasa genişliği','Market breadth')} · %${n1(G.b200,0)}</b><i>${L(`200 günlük ortalamasının üstündeki hisseler · 60 günün en düşüğü %${n1(G.min60,0)}`,`stocks above their 200-day average · 60-day low ${n1(G.min60,0)}%`)}</i></div>${chip(gs[0],gs[1])}</div>`:''}
    <div class="ynrow" style="border-top:1px solid var(--line)"><div class="ynn"><b>${L('Put/call oranı','Put/call ratio')}${PCx?' · '+n1(PCx.v,2):''}</b><i>${PCx?L(`10 günlük ort. ${n1(PCx.ort10,2)}`,`10-day avg ${n1(PCx.ort10,2)}`)+(PCx.yuzdelik!=null?L(` · son bir yılın ${pr0(PCx.yuzdelik)}’inden yüksek`,` · higher than ${pr0(PCx.yuzdelik)} of the last year`):L(` · ${PCx.gun} gün birikti`,` · ${PCx.gun} days collected`)):L('CBOE verisi henüz alınamadı','CBOE data not available yet')}</i></div>${chip(ps[0],ps[1])}</div>
    <div class="ynm" style="margin:2px 0 8px">${dpo?L('Açıklamayı gizle ▴','Hide explanation ▴'):L('Ne anlama geliyor? ▾','What does it mean? ▾')}</div></div>
    ${dpo?`<div class="ynw" style="margin:0 0 10px">${gsp}<ul><li>${gex}</li><li>${pex}</li></ul><span class="olx">${L('Bu iki gösterge AL / TUT / SAT etiketini değiştirmez; dip arayışında ek teyit olarak verilir.','These two indicators do not change the BUY / HOLD / SELL label; they are extra confirmation when looking for a bottom.')}</span></div>`:''}</div>`}
  const F=Y.fg,M=A.makro||{},O=A.opsiyon||{},cal=Y.fomc||[],nx=cal[0],
    cell=(k,v,sub,c)=>`<div class="olc"><span>${k}</span><b${c?` style="color:${c}"`:''}>${v}</b><i>${sub||''}</i></div>`,
    fgz=v=>v<25?L('Aşırı korku','Extreme fear'):v<45?L('Korku','Fear'):v<=55?L('Nötr','Neutral'):v<75?L('Açgözlülük','Greed'):L('Aşırı açgözlülük','Extreme greed'),fgc=v=>v<25?'var(--r)':v<45?'var(--o)':v<=55?'var(--mute)':'var(--g)',
    dy=c=>c.days<=0?L('bugün','today'):c.days+L(' gün',' days');
  const gos=`<div class="card ol"><div data-ol style="cursor:pointer;display:flex;justify-content:space-between;align-items:baseline"><b>${L('Göstergeler ve Fed takvimi','Indicators and Fed calendar')}</b><span style="color:var(--mute);font-size:11px">${ind?L('Kapat ▴','Close ▴'):L('Aç ▾','Open ▾')}</span></div>
  <div class="olsum">${F?`Fear & Greed <b style="color:${fgc(F.v)}">${Math.round(F.v)}</b> · `:''}VIX <b>${n1(O.vix)}</b>${nx?` · ${L('Fed kararı','Fed decision')} <b>${nx.days<=0?L('bugün','today'):L(nx.days+' gün sonra','in '+nx.days+' days')}</b>`:''}</div>
  ${ind?`${F?`<div class="olfg"><div class="olfgt"><span>Fear & Greed (CNN)</span><b style="color:${fgc(F.v)}">${Math.round(F.v)} · ${fgz(F.v)}</b></div><div class="olbar"><i style="left:${Math.max(1,Math.min(99,F.v))}%"></i></div><div class="olfgs"><span>${L('Aşırı korku','Extreme fear')}</span><span>${L('1 hafta önce','1 week ago')} ${Math.round(F.w)} · ${L('1 ay önce','1 month ago')} ${Math.round(F.m)}</span><span>${L('Açgözlülük','Greed')}</span></div></div>`:''}
  <div class="olg">${cell('VIX',n1(O.vix),'VVIX '+n1(O.vvix,0),O.vix>=30?'var(--r)':O.vix>=22?'var(--o)':'var(--g)')}${cell(L('Enflasyon','Inflation'),'%'+n1(M.enflasyon_yillik_yuzde),L('yıllık','yearly'),M.enflasyon_yillik_yuzde>3?'var(--r)':'')}${cell(L('Kredi farkı','Credit spread'),n1(M.kredi_farki_baa_10y,2),L('Baa − 10 yıl','Baa − 10y'))}${cell(L('Getiri eğrisi','Yield curve'),sg(M.getiri_egrisi_10y_3ay),L('10 yıl − 3 ay','10y − 3m'),col(M.getiri_egrisi_10y_3ay))}${cell(L('3 aylık faiz','3-month rate'),sg(M.tbill_3ay_1yillik_degisim),L('1 yıllık değişim','1-year change'))}${cell(L('Makro kapı','Macro gate'),M.makro_kapi_acik?L('Açık','Open'):L('Kapalı','Closed'),L('ayı girişi için','for bear entry'),M.makro_kapi_acik?'var(--o)':'')}</div>
  ${cal.length?`<div class="olh">${L('Fed takvimi','Fed calendar')}</div>${cal.map(c=>`<div class="olcal"><span>${dstr(c.d)}${c.sep?L(' · projeksiyonlu',' · with projections'):''}</span><b>${dy(c)}</b></div>`).join('')}`:''}`:''}</div>`;
  return `<div class="sec">${L('Piyasa yönü · endeks','Market direction · index')}</div>${idx}<div class="sec">${L('Piyasa yönü · sektörler','Market direction · sectors')}</div>${sek}${dipc}${gos}<button class="btn sec" data-rapor style="margin:0 0 10px">${L('Algoritmanın backtest raporunu oku →','Read the algorithm’s backtest report →')}</button><div class="olx" style="margin:-2px 4px 12px">${L(`Veri ${dstr(A.veri_tarihi)} kapanışı. Geçmiş veriye dayalı istatistiktir, yatırım tavsiyesi değildir.`,`Data as of the ${dstr(A.veri_tarihi)} close. Statistics based on past data, not investment advice.`)}${(Y.eski_kaynaklar&&Y.eski_kaynaklar.length)?` <span style="color:var(--o)">${L('İndirilemeyen kaynaklar (eski veri kullanıldı)','Sources not downloaded (old data used)')}: ${Y.eski_kaynaklar.join(', ')}.</span>`:''}</div>`}
function hbodyHTML(){const R=S.regime,q=price(BN(),R.qqq),reg=q>R.s200?(q>R.s50?['Olumlu','var(--g)','Ana trend yukarı, kısa vade güçlü.']:['Temkinli','var(--o)','Ana trend yukarı ama kısa vade zayıf; pozisyonları küçült.']):['Olumsuz','var(--r)',(S.mkt?BNA()+' 200 günlük ortalamanın altında; long’larda temkinli ol.':'QQQ 200 günlük ortalamanın altında; long’larda temkinli ol, SQQQ kısa vadeli koruma.')];
  const pzK=MK==='genel'&&S.pz?`<div class="sec">Piyasalar</div><div class="card">${S.pz.map(z=>{const r=z.regime;if(!r)return'';const mk=modelKarar(z.oz||{}),st=mk||(r.qqq>r.s200?(r.qqq>r.s50?['Trend yukarı','var(--g)']:['Trend zayıflıyor','var(--o)']):['Trend aşağı','var(--r)']);return `<div class="lv"><span><b>${esc(z.ad)}</b> <small class="mt">${esc(z.endeks_ad)} ${fmt(r.qqq)}</small></span><span style="color:${st[1]};font-weight:700">${st[0]}</span></div>`}).join('')}</div>`:'';
  const models=yonHTML()+dtHTML()+(MK==='genel'?'':yon2HTML()+bmomHTML()),rk=S.risk||[];
  // Tek başlık: varsa çok göstergeli piyasa yönü modeli (endeks trendini de içerir), yoksa endeks trendi. Trend ayrıca olgu olarak yazılır.
  const M=MK==='genel'?null:modelKarar(),KB=M&&M[4]!==undefined&&S.ktrend&&S.ktrend.coin.BTC,tw=q>R.s200?(q>R.s50?'yukarı':'zayıflıyor'):'aşağı',bas=M||[reg[0],reg[1]],farkli=M&&((M[0].startsWith('Olumlu')&&tw==='aşağı')||(M[0]==='Olumsuz'&&tw==='yukarı'));
  return pzK+`${MK==='genel'?'':`<div class="card regime"><b style="color:${bas[1]}">Piyasa: ${bas[0]}</b>${M?`<small class="mt" style="display:block;margin-top:2px">${esc(M[2])}</small>`:''}${KB?`<div class="why" style="-webkit-line-clamp:4;margin-top:6px">Bitcoin 50 günlük ortalamanın %${Math.abs(KB.uzaklik).toLocaleString(LOC,{maximumFractionDigits:1})} ${KB.uzaklik>=0?'üstünde':'altında'}.${M[4]?' '+esc(M[4])+'; ayrıntı aşağıda “Piyasa yönü ve modeller”de.':''}</div>`:`<div class="why" style="-webkit-line-clamp:4;margin-top:6px">Endeks trendi ${tw}: ${BNA()} ${fmt(q)} · 50 gün ort. ${fmt(R.s50)} · 200 gün ort. ${fmt(R.s200)}.${M?(farkli?` Model trendle aynı yönde değil çünkü ${M[3]} gibi başka göstergelere de bakıyor; ayrıntı aşağıda “Piyasa yönü ve modeller”de.`:''):' '+reg[2]}</div>`}</div>`}
  ${ktrendHTML()}${pfAksiyonHTML()}
  <div class="sec">En iyi kurulumlar <span data-gotrade class="seclink">Tümü →</span></div>${enIyiHTML(5)}
  ${MK==='abd'||MK==='genel'?(window.LANG==='en'?`<div class="sec">Options <span data-goops class="seclink">Suggestions →</span></div><div class="card note" style="margin:0 0 10px" data-goops>US option suggestions, risk score and tracking of your option portfolio.</div>`:`<div class="sec">Opsiyon <span data-goops class="seclink">Öneriler →</span></div><div class="card note" style="margin:0 0 10px" data-goops>ABD opsiyon önerileri, risk puanı ve opsiyon portföyünün takibi.</div>`):''}
  ${(S.news&&S.news.market&&S.news.market.length)?`<div class="sec">Gündem <span data-gonews class="seclink">Tüm haberler →</span></div><div class="card" style="padding:4px 14px">${(LIVEMKT||S.news.market).slice(0,3).map(nrow).join('')}</div>`:''}
  ${models?katla('hmod','Piyasa yönü ve modeller','',models):''}
  ${katla('hmak','Makro',S.macro.length,S.macro.map(m=>stockRow(m.t,{sub:m.t})).join(''))}
  ${rk.length?katla('hrk','Yüksek risk / yüksek getiri',rk.length,rk.map(r=>stockRow(r.t,{sub:`gelir YoY ${r.yoy!=null?Math.round(r.yoy)+'%':'—'} · ${clsT(r.cls)}`})).join('')):''}
  ${aciklama('Mor = Claude taraması · turkuaz = kaldıraçlı ETF · oklar: günlük/haftalık/aylık trend. Short yalnız açığa satış imkânı olan hesaplar için; ters ETF almak düşüş beklentisidir.')}`}
// Katlanır bölüm: açık/kapalı durumu telefonda hatırlanır
function katla(k,baslik,n,ic){return `<details class="katla" data-katla="${k}" ${store.get('k_'+k,false)?'open':''}><summary><span>${baslik}</span>${n!==''&&n!=null?`<small>${n}</small>`:''}</summary><div class="katla-ic">${ic}</div></details>`}
// Sayfa sonu açıklaması: tek satır, dokununca açılır
function aciklama(t){return `<details class="acik"><summary>ⓘ Açıklama</summary><p class="note">${t} Yatırım tavsiyesi değildir.</p></details>`}
// En iyi kurulumlar: üç pencerenin long listesi tek listede, hisse başına bir satır, puana göre
function enIyiHTML(n){const B=new Map();['gunluk','haftalik','aylik'].forEach(w=>(S.trades[w].long||[]).forEach(s=>{const o=B.get(s.t);if(!o||s.score>o.s.score)B.set(s.t,{s,w})}));
  const L=[...B.values()].sort((a,b)=>b.s.score-a.s.score||b.s.rr-a.s.rr).slice(0,n);const det=store.get('ozDet',false);return (L.length?`<div class="ozdet"><button data-ozdet="1">${det?'Kısa göster':'Ayrıntılı göster'}</button></div>`:'')+L.map(x=>det?tradeRow(x.s,x.w,false,true):tradeRowK(x.s,x.w)).join('')||kapiNot()||'<div class="empty">Bugün kurulum yok</div>'}
// Kripto: BTC 50 gün kuralı kartı (summary.ktrend, kol/kripto-algoritma)
function ktrendHTML(){const K=S.ktrend;if(!K||!K.coin||!Object.keys(K.coin).length)return '';const n1=v=>(v>0?'+':'')+Number(v).toLocaleString(LOC,{maximumFractionDigits:1});
  const sat=Object.entries(K.coin).map(([ad,c])=>`<div class="lv kt50"><span><b>${esc(ad)}</b> <small class="mt">${K.gun} gün ort. %${n1(Math.abs(c.uzaklik)).replace('+','')} ${c.uzaklik>=0?'üstünde':'altında'}</small></span><span>${c.durum==='TUT'?'<span class="rz rz-tut">TUT</span>':'<span class="rz rz-alma">NAKİT</span>'}</span></div>`).join('');
  const T=K.sinama||{},a=T.btc_eth_trend,b=T.btc_al_tut,f=v=>Number(v).toLocaleString(LOC,{maximumFractionDigits:1});
  return `<div class="sec">Kripto trend kuralı</div><div class="card">${sat}<div class="note" style="margin-top:8px">${esc(K.kural)}.${a&&b?` Sınama ${esc(T.donem||'')}: kural yıllık %${f(a.yillik)}, en büyük düşüş %${f(a.dusus)}; BTC al-tut yıllık %${f(b.yillik)}, düşüş %${f(b.dusus)}.`:''}</div>${K.rejim_kapali?`<div class="kapi">BTC rejimi olumsuz: yeni kripto kurulumları <b data-sub="risk">Riskli sekmesinde →</b></div>`:''}</div>`}
function kapiNot(){const K=S.ktrend;if(!K||!K.rejim_kapali)return '';return `<div class="empty kapi-bos">BTC 50 günlük ortalamasının altında. Bu rejimde kripto kurulumları geçmişte zarar ettirdi, bu yüzden listeden çıkarıldı.<br><button class="btn sec" data-sub="risk" style="margin-top:10px">Riskli sekmesinde gör</button></div>`}
// Portföyde aksiyon gerektiren pozisyonlar (stop, hedef, alım noktası)
function pfAksiyonHTML(){const A=PF().filter(x=>MK==='genel'||pzT(x.t)===MK);if(!A.length)return '';
  const L=A.map(x=>{const p=price(x.t,ALL[x.t]?.close??x.entry),[a,why,c]=pfStatus(x,p);return {x,p,a,why,c}}).filter(o=>o.a!=='TUT');
  if(!L.length)return `<div class="sec">Portföyüm <span data-goport class="seclink">Aç →</span></div><div class="card note" style="margin:0 0 10px">${A.length} pozisyonun var, şu an aksiyon gerektiren yok.</div>`;
  return `<div class="sec">Portföyünde aksiyon <span data-goport class="seclink">Portföy →</span></div>`+L.map(o=>`<div class="row pf" data-pf="${esc(o.x.id)}"><div class="tk"><b>${esc(pfAd(o.x.t))}</b>${pzTag(o.x.t)}</div><div class="mid"><div class="act">${rz(o.a)}</div></div><div class="px"><b>${fmt(o.p)}</b></div><div class="why full">${esc(o.why)}</div></div>`).join('')}
// Daha fazla: alt menüde yer almayan sayfalar
const MOREV=['more','news','draw','settings','rapor','opsiyon'];
function moreHTML(){const it=[['news','≡','Haberler','Piyasa, hisse ve portföy haberleri'],['draw','✎','Analiz','Grafik üzerine çizim: trend, kanal, Fibonacci'],['opsiyon','◇','Opsiyon','ABD opsiyon önerileri, risk puanı ve takip'],['settings','⚙','Ayarlar','Tema, dil, canlı fiyat, bildirimler']];
  return `<h2>Daha fazla</h2>`+it.map(([v,i,t,a])=>`<button class="mrow${v==='news'&&nwNew>0?' dot':''}" data-more="${v}"><i>${i}</i><span><b>${t}</b><small>${a}</small></span><em>›</em></button>`).join('')}
// ---------- rozetler: bütün al/sat uyarıları 6 sabit rozete indirilir; ayrıntı rozetin altındaki cümlede kalır ----------
function rzK(a){const A=String(a||'').toLocaleUpperCase('tr-TR');
  if(/^STOPU (YUKARI|AŞAĞI) ÇEK/.test(A))return['tut','STOP ÇEK'];   // portföy takibi (kol/portfoy)
  if(/^SÜRE DOLDU/.test(A))return['bekle','SÜRE DOLDU'];
  if(/^DİKKAT$/.test(A))return['bekle','DİKKAT'];
  if(/^STOP|TEKNİK BOZULDU/.test(A))return['sat','STOP'];
  if(/^SAT\b/.test(A))return['sat','SAT'];
  if(/KÂR AL|^HEDEF|^H[12]\b|KADEMELİ SAT/.test(A))return['kar','KÂR AL'];
  if(/^ALMA|UZAK DUR/.test(A))return['alma','ALMA'];
  if(/^TUT$/.test(A))return['tut','TUT'];
  if(/^BEKLE|KAÇTI|İZLE|GÖZDEN|DİKKAT|İPTAL/.test(A))return['bekle','BEKLE'];
  if(/SHORT/.test(A))return['short','SHORT'];
  if(/(^|[^A-ZÇĞİÖŞÜ])AL([^A-ZÇĞİÖŞÜ]|$)|ALIM|TETİKLENDİ/.test(A))return['al','AL'];
  return['bekle','BEKLE']}
const RZC={al:'var(--g)',short:'var(--r)',bekle:'var(--o)',alma:'var(--mute)',tut:'var(--b)',kar:'var(--g)',sat:'var(--r)'};
// sınıf etiketi karar gibi görünmesin: yalnız trend durumu yazılır
const clsT=c=>({'TEKNİK OLUMLU':'trend olumlu','ALIM BÖLGESİNDE':'alım bölgesi yakın','ZAYIF / BEKLE':'trend zayıf','İZLE':'yön belirsiz'})[c]||c||'';
const rz=a=>{const[k,l]=rzK(a);return `<span class="rz rz-${k}">${l}</span>`};
// Piyasa yönü modelinin kararı: BIST/kripto yon2 rozeti, ABD yön modeli (ilk varlık) sinyali. [etiket, renk, açıklama, trendden ayrışma nedeni]
function modelKarar(X,salt){X=X||S;const Y2=X.yon2,pz=(X.mkt&&X.mkt.id)||(Y2&&Y2.pz)||'abd',B=X.ktrend&&X.ktrend.coin&&X.ktrend.coin.BTC;
  if(!salt&&pz==='kripto'&&B){const m=B.durum==='TUT'?['Olumlu (BTC kuralı: TUT)','var(--g)']:['Olumsuz (BTC kuralı: NAKİT)','var(--r)'];const y=modelKarar(X,true);
    return [...m,'BTC kuralı: kapanış 50 günlük ortalamanın üstündeyse tut, altındaysa nakitte bekle. Kurulum listeleri de bu kurala uyar.','',y?'Piyasa yönü modeli (6 gösterge): '+y[0]:'']}
  if(Y2&&Y2.rozet){const m={'AL':['Olumlu','var(--g)'],'ZAYIF AL':['Olumlu (zayıf)','var(--g)'],'TUT':['Temkinli','var(--o)'],'SAT':['Olumsuz','var(--r)']}[Y2.rozet];
    if(m)return pz==='kripto'?[...m,'Piyasa yönü modeli: Bitcoin trendi, ABD faizi, dolar endeksi, Nasdaq, ETH/BTC ve genişlik','ABD faizi, dolar endeksi, Nasdaq ve piyasa genişliği']:[...m,'Piyasa yönü modeli: endeks trendi, TCMB faizi, kur, dolar bazında endeks, bankalar, gelişen piyasalar ve genişlik','TCMB faizi, kur ve piyasa genişliği']}
  const v=X.yon&&X.yon.varliklar&&X.yon.varliklar[0],k=v&&v.sinyal&&v.sinyal.kod,m={firsat_guclu:['Olumlu','var(--g)'],erken_firsat_guclu:['Olumlu','var(--g)'],firsat_zayif:['Olumlu (zayıf)','var(--g)'],erken_firsat_zayif:['Olumlu (zayıf)','var(--g)'],normal:['Temkinli','var(--o)'],ayi:['Olumsuz','var(--r)']}[k];
  return m?[...m,'Piyasa yönü modeli: trend, oynaklık (VIX), kredi farkı ve diğer göstergeler','oynaklık ve kredi farkı']:null}
// Bir hissenin uygulamadaki bütün kararları (kaynak adı, aksiyon): kurulumlar, uzun vade, KEY, genel görünüm
// Hisse sayfası tek karar: hisse bir listedeyse o listenin kararı esas (aramadan açınca da aynı). Öncelik: açık olan sekme,
// sonra Günlük/Haftalık/Aylık kurulum (normal liste, sonra Riskli), Uzun vade, KEY portföyü; hiçbiri yoksa genel teknik görünüm.
function birincil(t,p){const C=[];const tw=w=>{const d=S.trades[w]||{};const x=[...(d.long||[]),...(d.short||[]),...(d.etf||[])].find(x=>x.t===t)||(d.risk||[]).find(x=>x.t===t);if(x){const q=tradeStatus(x,p);C.push({k:w,v:[q[0],q[1],q[2],WIN[w].t+' kurulumu']})}};
  ['gunluk','haftalik','aylik'].forEach(tw);
  const m=(S.longterm&&S.longterm.members||[]).find(x=>x.t===t);if(m){const q=ltStatus(m,p);C.push({k:'uzun',v:[q[0],q[1],q[2],'Uzun vade listesi']})}
  const k=((S.claude_pf||{}).members||[]).find(x=>x.t===t);if(k)try{const q=keyAct(k);C.push({k:'cpf',v:[q[0],q[1],q[2],'KEY portföyü']})}catch(e){}
  if(!C.length)return null;const pref=view==='risk'?null:C.find(c=>c.k===view);return (pref||C[0]).v}
function gorunumler(t,p){const o=[];['gunluk','haftalik','aylik'].forEach(w=>{const d=S.trades[w]||{};[...(d.long||[]),...(d.short||[]),...(d.etf||[]),...(d.risk||[])].filter(x=>x.t===t).forEach(x=>o.push([WIN[w].t+' kurulumu',tradeStatus(x,p)[0]]))});
  const m=(S.longterm&&S.longterm.members||[]).find(x=>x.t===t);if(m)o.push(['Uzun vade listesi',ltStatus(m,p)[0]]);
  const k=((S.claude_pf||{}).members||[]).find(x=>x.t===t);if(k)try{o.push(['KEY portföyü',keyAct(k)[0]])}catch(e){}
  if(ALL[t]&&ALL[t].cls)o.push(['Genel teknik görünüm (günlük)',general(ALL[t],p)[0]]);
  const seen=new Set();return o.filter(g=>{if(seen.has(g[0]))return false;seen.add(g[0]);return true})}
const TRG=['gunluk','haftalik','aylik','risk'],TRL={gunluk:'Günlük',haftalik:'Haftalık',aylik:'Aylık',risk:'Riskli',opsiyon:window.LANG==='en'?'Options':'Opsiyon'};if(MK==='abd'||MK==='genel')TRG.push('opsiyon');   // opsiyon alt sekmesi yalnız ABD/Genel (kol/opsiyon)
function subtabs(){const n=k=>k==='opsiyon'?(window.opsSay?window.opsSay():''):k==='risk'?['gunluk','haftalik','aylik'].reduce((a,w)=>a+(S.trades[w].risk||[]).length,0):S.trades[k].long.length+S.trades[k].short.length;
  return `<div class="subtabs">${TRG.map(k=>`<button data-sub="${k}" class="${k===view?'on':''} ${k==='risk'?'rk':''}">${TRL[k]}<small>${n(k)}</small></button>`).join('')}</div>
  ${store.get('swHint',0)<3?'<div class="swhint">← Pencereler arasında sağa-sola kaydırarak geçebilirsin →</div>':''}`}
function testHTML(w){const T=S.trade_test&&S.trade_test.pencere&&S.trade_test.pencere[w];if(!T)return '';const EN=(typeof LANG!=='undefined'&&LANG==='en'),L=(tr,en)=>EN?en:tr,pr=v=>'%'+Math.round(v*100),
  r=v=>{v=Math.round(v*100)/100;return (v>0?'+':v<0?'−':'')+Math.abs(v).toLocaleString(LOC,{minimumFractionDigits:2,maximumFractionDigits:2})+'R'},ok=T.R>=0.05,
  cell=(k,v,c)=>`<div class="olc"><span>${k}</span><b${c?` style="color:${c}"`:''}>${v}</b></div>`,
  sure={gunluk:L('3 işlem günü','3 trading days'),haftalik:L('10 işlem günü','10 trading days'),aylik:L('40 işlem günü','40 trading days')}[w];
  return `<div class="card ol" style="border-left:3px solid ${ok?'var(--g)':'var(--o)'}"><b>${L('Geçmiş sınamada başarı','Success in the historical test')}</b>
  <div class="olg">${cell(L('Kazanan işlem','Winning trades'),pr(T.kazan),ok?'var(--g)':'')}${cell(L('Ortalama sonuç','Average result'),r(T.R),T.R>0.02?'var(--g)':T.R<-0.02?'var(--r)':'var(--o)')}${cell(L('Stop olan','Stopped out'),pr(T.stop))}${cell(L('1. hedefi gören','Reached target 1'),pr(T.h1))}${cell(L('Son hedefe ulaşan','Reached final target'),pr(T.h2))}${cell(L('Kurulum sayısı','Setups'),T.n.toLocaleString(LOC))}</div>
  <div class="olx">${ok?'':`<b style="color:var(--o)">${L('Bu pencerede sınama başa baş çıktı: maliyet düşüldükten sonra kazanç kalmadı.','In this window the test broke even: no gain was left after costs.')}</b> `}${L(`${T.hisse} ${T.varlik||'ABD hissesi'}, ${T.donem}; her kurulum girişten sonra ${T.sure||sure} izlendi, işlem başına %0,2 maliyet sayıldı. Yıllara göre ortalama: `,`${T.hisse} ${({'ABD hissesi':'US stocks','BIST hissesi':'BIST stocks','kripto para':'cryptocurrencies'})[T.varlik||'ABD hissesi']||'assets'}, ${T.donem}; each setup was followed for ${T.sure?String(T.sure).replace(/işlem günü/,'trading days').replace(/(\d)\s*gün\b/,'$1 days'):sure} after entry with 0.2% cost per trade. Average by year: `)}${Object.keys(T.yil).map(y=>`${y} ${r(T.yil[y])}`).join(' · ')}. ${L('R = stop mesafesi kadar risk. Geçmiş sonuç geleceği garanti etmez.','R = risk equal to the stop distance. Past results do not guarantee the future.')}${T.ek?' '+esc(T.ek):''}</div></div>`}
// ---------- işlem takibi: haftalık / aylık kurulumlar ilk çıktıkları günkü seviyeleriyle süreleri dolana kadar listede kalır ----------
const TKD={bekliyor:['GİRİŞ BEKLİYOR','var(--o)'],acik:['AÇIK','var(--b)'],h1:['HEDEF 1 ✓','var(--g)'],h2:['HEDEF 2 ✓','var(--g)'],stop:['STOP','var(--r)'],h1stop:['H1 SONRASI STOP','var(--o)'],iptal:['İPTAL','var(--mute)'],sure:['SÜRE DOLDU','var(--mute)'],tetiklenmedi:['TETİKLENMEDİ','var(--mute)'],bozuldu:['TEKNİK BOZULDU','var(--r)']};
const isG=(a,b)=>{let n=0;const d=new Date(a+'T00:00:00'),e=new Date(b);while(d<=e){const g=d.getDay();if(g&&g<6)n++;d.setDate(d.getDate()+1)}return n},tkSure=w=>((S.takip||{})[w]||{}).sure||SURE_IG[w];
const tkG=d=>d?d.slice(8,10)+'.'+d.slice(5,7):'',tkR=v=>v==null?'':(v=Math.round(v*100)/100||0,`<span class="${v>0?'up':v<0?'dn':'mt'}">${v>0?'+':''}${v.toFixed(2).replace('.',',')}R</span>`);
function takipRow(k,arsiv){const bit=['h2','stop','h1stop','iptal','sure','tetiklenmedi','bozuldu'].includes(k.durum),p=bit?(k.cikis??k.son):price(k.t,k.son),[a,c]=k.basabas&&k.durum==='stop'?['BAŞA BAŞ','var(--mute)']:k.basabas&&k.durum==='h1stop'?['H1 + BAŞA BAŞ','var(--g)']:k.uzatildi&&!bit?['SÜRE UZADI','var(--b)']:TKD[k.durum]||[k.durum,'var(--mute)'],L=k.side==='LONG',bs=k.uzatildi&&k.bitis2?k.bitis2:k.bitis;
  const top=k.uzatildi&&k.bitis2?isG(k.acildi,new Date(k.bitis2+'T12:00:00')):tkSure(k.w),gun=Math.min(top,Math.max(1,isG(k.acildi,Date.now()))),bt=new Date(bs+'T00:00:00'),kalan=bt>Date.now()?isG(new Date(Date.now()+864e5).toISOString().slice(0,10),bt):0;
  const yz=k.giris?((L?p/k.giris-1:k.giris/p-1)*100):null,risk=Math.abs(k.entry-k.stop)||1,ar=k.giris&&!bit?((k.h1?0.5*Math.abs(k.t1-k.giris)/risk:0)+(k.h1?0.5:1)*(L?p-k.giris:k.giris-p)/risk):null;
  const why={bekliyor:`Fiyat henüz giriş seviyesine (${fmt(k.entry)}) gelmedi.`,acik:`Giriş ${tkG(k.giris_t)} günü ${fmt(k.giris)} seviyesinden tetiklendi. Şu an girişe göre ${yz==null?'':pct(yz)} ${tkR(ar)}`,
    h1:`1. hedef (${fmt(k.t1)}) görüldü; 2. hedef (${fmt(k.t2)}) bekleniyor. Girişe göre ${yz==null?'':pct(yz)} ${tkR(ar)}`,h2:`Son hedef (${fmt(k.t2)}) ${tkG(k.cikis_t)} günü görüldü. Sonuç ${tkR(k.R)}`,
    stop:k.basabas?`Süre dolduğunda kârdaydı, stop girişe çekildi; ${tkG(k.cikis_t)} günü giriş fiyatından (${fmt(k.cikis)}) çıktı. Sonuç ${tkR(k.R)}`:`Stop (${fmt(k.stop)}) ${tkG(k.cikis_t)} günü çalıştı. Sonuç ${tkR(k.R)}`,h1stop:k.basabas?`1. hedef görüldü; süre dolunca stop girişe çekildi, kalan yarı ${tkG(k.cikis_t)} günü giriş fiyatından çıktı. Sonuç ${tkR(k.R)}`:`1. hedef görüldü, kalan yarı ${tkG(k.cikis_t)} günü stop oldu. Sonuç ${tkR(k.R)}`,
    iptal:`Giriş tetiklenmeden stop seviyesi görüldü (${tkG(k.cikis_t)}); kurulum geçersiz, sonuca sayılmadı.`,sure:`Süre doldu; ${fmt(k.cikis)} seviyesinden kapatılmış sayıldı. Sonuç ${tkR(k.R)}`,tetiklenmedi:'Süre içinde giriş seviyesi görülmedi; sonuca sayılmadı.',bozuldu:k.giris?`Teknik bozuldu: ${esc(k.neden||'')}. ${fmt(k.cikis)} seviyesinden kapatılmış sayıldı. Sonuç ${tkR(k.R)}`:`Giriş gelmeden teknik bozuldu: ${esc(k.neden||'')}. Kurulum iptal edildi, sonuca sayılmadı.`}[k.durum]||'';
  const uz=k.uzatildi&&!bit?`Süre doldu, kârda: stop girişe çekildi (${fmt(k.stop2??k.giris)}), ${tkG(k.bitis2)} tarihine kadar izleniyor. `:'';
  return `<div class="row tkr${bit?' bit':''}" data-t="${esc(k.t)}"><div class="puan tkg" style="color:${c}">${arsiv?tkG(k.acildi):gun+'<i>/'+top+'</i>'}</div>
  <div class="tk"><b>${esc(k.name?k.name.split(' (')[0]:k.t)}</b>${pzTag(k.t)}<span class="side ${k.side[0]}">${k.side}</span>${k.grp==='risk'?'<span class="tag r">RİSKLİ</span>':k.grp==='etf'?'<span class="tag e">ETF</span>':''}<small>${esc(k.sector||k.tip||'')}</small><small>açıldı ${tkG(k.acildi)}${arsiv?' · çıktı '+tkG(k.cikis_t||k.bitis):bit?' · yarın çıkar':' · kalan '+kalan+' iş günü'}</small></div>
  <div class="mid"><div class="act" style="color:${c}">${a}</div></div>
  <div class="px"><b>${fmt(p)}</b><small>${bit?tkR(k.R):(LIVE[k.t]?.pc?pct((p/LIVE[k.t].pc-1)*100):'')}</small></div>
  <div class="lvls full"><span>Giriş <b>${fmt(k.entry)}</b></span><span>Stop <b>${fmt(k.uzatildi&&k.stop2!=null?k.stop2:k.stop)}</b></span><span>H1 <b>${fmt(k.t1)}</b></span><span>H2 <b>${fmt(k.t2)}</b></span><span>Puan <b>${k.puan}</b></span></div><div class="tkw full">${uz}${why}</div></div>`}
function takipHTML(w){const T=(S.takip||{})[w];if(!T)return '<div class="empty">Takip kaydı bir sonraki analizde başlayacak.</div>';const o=T.ozet||{},gun=tkSure(w);
  const oz=o.n?`Sonuçlanan ${o.n} işlem: %${Math.round(o.kazan*100)} kazanan, ortalama ${tkR(o.R)}${o.iptal?` · ${o.iptal} kurulum tetiklenmedi, iptal oldu ya da giriş gelmeden bozuldu`:''}.`:'Henüz sonuçlanan işlem yok; kayıt '+(o.ilk?tkG(o.ilk)+' günü':'ilk analizle')+' başladı.';
  return `<div class="ol tkbox"><div class="olx"><b>Takip nasıl çalışır?</b> Bu pencerede çıkan her kurulum ilk çıktığı günkü giriş, stop ve hedefleriyle kaydedilir ve ${gun} işlem günü boyunca burada kalır; her analizde durumu güncellenir. Hedefe ulaşan, stop olan ya da teknik olarak bozulan kurulum bir gün daha görünür, ertesi gün aşağıdaki “Listeden çıkanlar”a taşınır. Sonuç R cinsindendir (1R = giriş ile stop arası); 1. hedef görülünce pozisyonun yarısı kapatılmış sayılır. ${oz}${S.sure_sonu?.metin?' <b>Süre dolunca:</b> '+esc(S.sure_sonu.metin):''} Gerçek alım satım değil, kâğıt üzerinde takiptir; yatırım tavsiyesi değildir.</div></div>
  ${T.acik.map(k=>takipRow(k)).join('')||'<div class="empty">Şu an takipte kurulum yok</div>'}
  ${T.gecmis.length?`<h3 class="tkh">Listeden çıkanlar</h3>${T.gecmis.map(k=>takipRow(k,true)).join('')}`:''}`}
// ---------- swing kuralları (kullanıcının raporu): kural uyumu, piyango elemesi, pozisyon boyutu ----------
function kuralHTML(s){const K=s.kural;if(!K||!K.k)return '';const b=K.boyut;
  return `<div class="card"><b>Swing kuralları · ${K.uyan}/${K.toplam} uygun</b>${K.k.map(x=>`<div class="lv"><span>${x[1]===1?'<span class="up">✓</span>':x[1]===0?'<span class="dn">✗</span>':'<span class="mt">?</span>'} ${esc(x[0])}</span><span class="mt" style="font-size:12px;text-align:right;max-width:62%">${esc(x[2])}</span></div>`).join('')}
  ${b?`<div class="lv"><span>Pozisyon boyutu</span><span style="font-size:12px;text-align:right;max-width:62%">stop %${String(b.stop).replace('.',',')} uzakta → sermayenin %1’ini riske atmak için pozisyon en çok sermayenin %${b.p1}’i (%0,5 risk için %${b.p05})</span></div>`:''}
  <p class="note" style="margin:8px 0 0">Kurallar “Swing trade: hisse taraması, long/short kuralları ve beta” raporundan. Kurulumun puanını değiştirmez; piyango profilindeki hisseler Riskli listesine taşınır. Yatırım tavsiyesi değildir.</p></div>`}
// ---------- BIST: aylık momentum (USD) + piyasa uyarıları (kullanıcının BIST raporu) ----------
function bmomHTML(){const B=S.bmom;if(!B)return '';const f=(v,d=1)=>v==null?'—':(v>0?'+':'')+v.toFixed(d).replace('.',','),T=B.test,U=B.uyari||{},ac=store.get('bmOpen',false);
  const tr=(ad,a)=>`<div class="lv"><span>${ad}</span><span style="font-size:12.5px">${a.map(x=>typeof x==='number'?'%'+f(x,1):`%${f(x.g,1)} · Sharpe ${String(x.s).replace('.',',')} · düşüş %${x.d}`).join(' / ')}</span></div>`;
  const uy=[['USD bazında 52 hafta zirvesinden',`%${f(U.dusus,0)}`,U.dusus40,'−%40 ve altı: geçmişte 10 olayda sonraki 250 günde ortalama +%32, %70’i artıda'],['VIX',U.vix==null?'—':String(U.vix).replace('.',','),U.vix40,'40 ve üstü: 8 olayın 8’inde sonraki 250 gün artıda'],['Dolar/TL, 20 günde',`%${f(U.kur20,1)}`,U.kur_sok,'+%7 üstü kur şoku: sonrası ortalama +%11, %60 artıda']];
  return `<div class="sec">Aylık momentum · BIST (USD bazında)</div><div class="card"><div class="ynt"><div><b style="font-size:15px">Filtre ${B.acik?'açık':'kapalı'}</b><div class="why" style="-webkit-line-clamp:3">BIST 100 dolar bazında 200 günlük ortalamasının %${Math.abs(B.xu200||0).toFixed(0)} ${B.xu200>0?'üstünde':'altında'}${B.acik?': yeni giriş yapılabilir.':': strateji yeni giriş yapmaz; aşağıdaki liste yalnızca izleme içindir.'}</div></div><b style="color:${B.acik?'var(--g)':'var(--r)'};font-size:15px">${B.acik?'GİRİŞ VAR':'GİRİŞ YOK'}</b></div>
  <div class="note" style="margin:8px 0 4px">Kural: 12-1 ay dolar getirisi pozitif, 52 hafta zirvesine en çok %10 uzak, günlük hacim en az 1 milyon dolar; en güçlü 10 hisse. ${B.aday} / ${B.evren} hisse koşulu sağlıyor.</div>
  ${(B.liste||[]).map(x=>stockRow(x.t,{sub:`12-1 ay ${f(x.mom,0)}% · zirveye ${f(x.d52,0)}% · stop ${fmt(x.stop)} (3 ATR)`})).join('')||'<div class="empty" style="padding:10px">Şu an koşulu sağlayan hisse yok.</div>'}
  <div class="ynw" style="margin-top:8px"><b>Piyasa uyarıları</b>${uy.map(x=>`<div class="lv"><span>${x[0]}</span><span><b style="color:${x[2]?'var(--o)':'var(--mute)'}">${x[1]}${x[2]?' · OLAY':''}</b></span></div><div class="why" style="margin:-2px 0 4px;-webkit-line-clamp:2">${x[3]}</div>`).join('')}${B.dt?['odip20','tepe'].map(k=>{const x=B.dt[k],I=B.dt.istat[k],pc=v=>'%'+Math.round(v*100);return `<div class="lv"><span>${I.ad} olasılığı</span><span><b style="color:${x.sinyal?(k==='tepe'?'var(--r)':'var(--g)'):'var(--mute)'}">${pc(x.p)}${x.sinyal?' · SİNYAL':''}</b></span></div><div class="why" style="margin:-2px 0 4px;-webkit-line-clamp:3">sinyal eşiği ${pc(x.esik)} · geçmiş skorların ${pc(x.yuzdelik)}’lik diliminde. Sinyal sonrası 60 günde ortalama %${f(I.s60,1)} (%${I.arti} artıda); tüm günler %${f(B.dt.istat.tum60,1)}.</div>`}).join('')+`<p class="note" style="margin:2px 0 0">Model: BIST 100 dolar bazında, ${B.dt.tarih.split('-').reverse().join('.')} kapanışı · sınama ${B.dt.istat.donem}.</p>`:''}<p class="note" style="margin:6px 0 0">Bunlar pozisyon büyüklüğü için bilgidir, otomatik al-sat değildir. Örneklem küçük.</p></div>
  <div data-bm style="cursor:pointer;color:var(--gold);font-size:13px;margin-top:8px">Sınama sonuçları ve kullanılmaması önerilenler ${ac?'▴':'▾'}</div>
  ${ac?`<div class="ynw" style="margin-top:6px"><b>Sınama (${T.donem.join(' / ')})</b>${tr('Aylık momentum',T.mom)}${tr('Aylık momentum + filtre',T.momf)}${tr('BIST 100 al-tut (USD)',T.xu)}${tr('Aynı filtre, rastgele seçim',T.rastgele)}<p class="note" style="margin:6px 0 0">${esc(T.notu)} Eşit ağırlık, 21 işlem günü tutma, 3 ATR stop.</p>
  <p class="note" style="margin:8px 0 0"><b>BIST’te sınamada işe yaramayanlar:</b> kısa vadeli dönüş (RSI2: yıllık −%10 / −%19), klasik teknik kurallar (−%8 ile −%37), formasyonlar (ikili dip hariç; o da küçük fark), tek başına trend / kur şoku / ABD rejimi kuralları (2016–2026’da hiçbiri dolar nakdini geçemedi). Bu yüzden BIST’teki Günlük ve Haftalık kurulumlar ile yön kartı yalnızca bilgi olarak okunmalı.</p></div>`:''}
  <p class="note" style="margin:8px 0 0">Yatırım tavsiyesi değildir.</p></div>`}
function swingNot(){const R=S.swing,EN=(typeof LANG!=='undefined'&&LANG==='en'),L=(a,b)=>EN?b:a;if(!R||!R.mod||(S.mkt&&!R.ad))return '';const m={normal:['var(--g)',L((R.ad||'SPY')+' 200 günlük ortalamanın üstünde: long için uygun rejim, önerilen beta 0,5–1,2.'+(R.ad?' Beta '+R.ad+'’e göre hesaplanır; bu kurallar ABD verisiyle sınandı, BIST’te sınanmadı.':''),(R.ad||'SPY')+' is above its 200-day average: a good regime for longs, suggested beta 0.5–1.2.'+(R.ad?' Beta is measured against '+R.ad+'; these rules were tested on US data, not on BIST.':''))],ayi:['var(--r)',L('Ayı rejimi: rapora göre yeni long açma ya da pozisyonu yarıya indir; savunmacı (beta 0,5 altı) hisseler.','Bear regime: per the report, do not open new longs or halve position size; prefer defensive stocks (beta below 0.5).')],firsat:['var(--o)',L('Fırsat rejimi (dip sonrası toparlanma): long için beta 1,2–1,8, küçük pozisyon; short yok.','Opportunity regime (recovery after a bottom): longs with beta 1.2–1.8, small positions; no shorts.')]}[R.mod];
  // BIST: trend aşağı (mod 'ayi') ama piyasa yönü modeli olumlu → liste kalır, temkin uyarısı (erdem kararı 13.12, Algoritma kolu sınaması)
  const tk=R.mod==='ayi'&&S.mkt&&['AL','ZAYIF AL'].includes(R.durum);const m2=tk?['var(--o)',L('Temkinli: '+esc(R.ad||'Endeks')+' 200 günlük ortalamanın altında (trend aşağı) ama piyasa yönü modeli olumlu. Alım listesi görünür; pozisyonları küçük tut. Sınamada bu durumdaki long kurulumlar ortalama +0,44R getirdi ama sonuçlar oynaktı.','Cautious: '+esc(R.ad||'Index')+' is below its 200-day average (downtrend) but the market direction model is positive. The buy list stays visible; keep positions small. In the test, long setups in this state returned +0.44R on average, but results were volatile.')]:m;
  return `<p class="note" style="margin:0 2px 10px;border-left:3px solid ${m2[0]};padding-left:8px"><b>${L('Swing rejimi:','Swing regime:')}</b> ${m2[1]}${R.durum?L(' Piyasa yönü modeli: ',' Market direction model: ')+esc((EN?{'AL':'Positive','ZAYIF AL':'Positive (weak)','TUT':'Cautious','SAT':'Negative'}:{'AL':'Olumlu','ZAYIF AL':'Olumlu (zayıf)','TUT':'Temkinli','SAT':'Olumsuz'})[R.durum]||R.durum)+'.':''}${R.olcek?(EN?` <b>Volatility scaling (monthly momentum):</b> multiply a new position by ${String(R.olcek.k)} (value of ${R.olcek.tarih.split('-').reverse().join('.')}; rule: at most 1, ${R.olcek.hedef}% ÷ the strategy's last ${R.olcek.gun}-day volatility). Keep the remaining ${Math.round((1-R.olcek.k)*100)}% in an S&amp;P 500 fund (SPY) instead of cash: in a test with a similar strategy, average return held while the maximum drawdown fell in all four periods (return dropped 1.7 points in two periods and rose in two).`:` <b>Oynaklık ölçekleme (aylık momentum):</b> yeni pozisyonu ${String(R.olcek.k).replace('.',',')} ile çarp (${R.olcek.tarih.split('-').reverse().join('.')} değeri; kural: en çok 1, %${R.olcek.hedef} ÷ stratejinin son ${R.olcek.gun} günlük oynaklığı). Ayrılan %${Math.round((1-R.olcek.k)*100)}’yi nakitte bekletmek yerine S&amp;P 500 fonunda (SPY) tut: benzer stratejiyle yapılan sınamada ortalama getiri korunurken en büyük düşüş dört dilimin dördünde azaldı (iki dilimde getiri 1,7 puan düştü, ikisinde arttı).`):''}</p>`}
function LN(a,b){return (typeof LANG!=='undefined'&&LANG==='en')?b:a}
function pencereNot(w,ek){return `<details class="acik pnot"><summary><b>ⓘ Bu liste nasıl çalışır?</b> ${LN('En çok '+SURE_IG[w]+' işlem günü · gün içi al-sat değil','At most '+SURE_IG[w]+' trading days · not day trading')} ›</summary><p class="note"><b>Ne kadar tutulur?</b> ${WACK[w]} ${S.sure_sonu?.metin?esc(S.sure_sonu.metin)+' ':''}${WACK_ORTAK}</p>${ek||''}</details>`}
function winHTML(w){const tkOK=w!=='gunluk';if(side==='takip'&&!tkOK)side='long';const d=S.trades[w],L=side==='long'?d.long:side==='short'?d.short:d.etf,tkN=((S.takip||{})[w]?.acik||[]).length;
  if(side==='takip')return `${subtabs()}<h2>${WIN[w].t} <small>${WIN[w].s}</small></h2><div class="seg seg4">${[['long',`Long ${d.long.length}`],['short',`Short ${d.short.length}`],['etf',`ETF ${d.etf.length}`],['takip',`Takip ${tkN}`]].map(([k,l])=>`<button data-side="${k}" class="${k===side?'on':''}">${l}</button>`).join('')}</div>${takipHTML(w)}`;
  const SW=side==='long'?swingNot():'',SWU=SW&&!SW.includes('3px solid var(--g)'),TS=side==='long'?(testHTML(w)||(S.mkt&&S.mkt.id==='bist'&&w!=='aylik'?`<p class="note" style="margin:0 2px 10px;border-left:3px solid var(--o);padding-left:8px">BIST sınamasında kısa vadeli dönüş ve klasik teknik kurallar rastgele seçimden iyi çıkmadı; bu penceredeki kurulumları yalnızca bilgi olarak oku. Sınamadan geçen tek strateji ana ekrandaki aylık momentumdur.</p>`:'')+(S.mkt?`<p class="note" style="margin:0 2px 10px">${esc(S.mkt.ad)} için bu pencerede geçmiş sınama yapılmadı (yalnızca Aylık pencere sınandı). Takip sekmesi gerçek karneyi zamanla gösterecek.</p>`:'')):'',BB=TS.includes('başa baş çıktı');
  return `${subtabs()}<h2>${WIN[w].t} <small>${WIN[w].s}</small></h2>${pencereNot(w,(SWU?'':SW)+TS+'<p class="note">G giriş · S stop · H1/H2 hedefler. “Tetik bekliyor” kurulumlarında giriş, tetik seviyesinin mum kapanışıyla geçilmesidir. Üst zaman dilimine ters işlem listelenmez (Murphy). ETF’ler yalnız alım yönünde; ters ETF (SQQQ, SPXU, GLL…) almak dayanakta düşüş beklentisidir.</p>')}<div class="seg${tkOK?' seg4':''}">${[['long',`Long ${d.long.length}`],['short',`Short ${d.short.length}`],['etf',tkOK?`ETF ${d.etf.length}`:`Kaldıraçlı ETF ${d.etf.length}`]].concat(tkOK?[['takip',`Takip ${tkN}`]]:[]).map(([k,l])=>`<button data-side="${k}" class="${k===side?'on':''}">${l}</button>`).join('')}</div>
  ${SWU?SW:''}${BB?'<p class="note" style="margin:0 2px 10px;border-left:3px solid var(--o);padding-left:8px"><b style="color:var(--o)">Bu pencerede sınama başa baş çıktı</b>: maliyet düşüldükten sonra kazanç kalmadı. Ayrıntı: ⓘ Bu liste nasıl çalışır?</p>':''}
  ${L.map(s=>tradeRow(s,w)).join('')||(side==='long'&&kapiNot())||(side==='short'&&S.swing&&S.swing.mod==='firsat'?'<div class="empty">Fırsat rejimi (dip sonrası toparlanma): bu rejimde short açılmaz, liste bilerek boş.</div>':'')||(side==='short'&&S.trade_test?'<div class="empty">Hisselerde açığa satış kurulumları listeden çıkarıldı: geçmiş sınamada her yıl zarar ettirdi (ortalama −0,14R). Düşüş beklentisi için “Kaldıraçlı ETF” sekmesindeki ters ETF’lere bakabilirsin.</div>':'<div class="empty">Bu pencerede kurulum yok</div>')}
`}
function riskHTML(){const f=store.get('rkf','hepsi'),W3=['gunluk','haftalik','aylik'],sel=f==='hepsi'?W3:[f];
  const n=k=>(S.trades[k].risk||[]).length;
  return `${subtabs()}<h2>Yüksek risk · yüksek getiri <small>oynak, küçük ya da zarar eden şirketler</small></h2>
  <div class="chips"><button class="chip ${f==='hepsi'?'on':''}" data-rkf="hepsi">Hepsi</button>${W3.map(k=>`<button class="chip ${k} ${f===k?'on':''}" data-rkf="${k}">${WIN[k].t}<b>${n(k)}</b></button>`).join('')}</div>
  ${sel.map(k=>`<div class="sec" style="color:var(--rk${W3.indexOf(k)+1})">${WIN[k].t} <span style="text-transform:none;letter-spacing:0;font-weight:400">· ${WIN[k].s.split(' · ')[0]}</span></div>${(S.trades[k].risk||[]).map(s=>tradeRow(s,k,true)).join('')||'<div class="empty">Bu pencerede riskli kurulum yok</div>'}`).join('')}
  <p class="note">Renkler: <b style="color:var(--rk1)">turuncu = günlük</b> (1 saatlik mumlar) · <b style="color:var(--rk2)">pembe = haftalık</b> (4 saatlik) · <b style="color:var(--rk3)">mor = aylık</b> (günlük + 4 saatlik). Bu hisseler normal listelerde yer almaz. Yüksek risk ölçütü: günlük ATR ≥ %4,5 ya da ATR ≥ %3 ile birlikte piyasa değeri < 5 Mr$ veya zarar. Pozisyonu küçük tut, stopa mutlaka uy. Yatırım tavsiyesi değildir.</p>`}
const LTG=['uzun','kirilim','cpf','gurus'];
// büyük kırılım taraması (kol/uzun-vade): tüm ABD piyasasında 5–40 yıllık zirve / çanak / fincan–kulp kırılımları (docs/data/uzun/_liste.json)
let KIR=null,KIRP=null;
function kirLoad(){if(KIR||KIRP)return;KIRP=fetch(DB+'uzun/_liste.json?'+S.built).then(r=>r.ok?r.json():null).then(j=>{KIR=j||{liste:[]};if(view==='kirilim'||LTG.includes(view))render(true)}).catch(()=>{KIR={liste:[]}})}
function kirHTML(){const EN=(typeof LANG!=='undefined'&&LANG==='en');if(!KIR){kirLoad();return ltsub()+'<div class="empty">yükleniyor…</div>'}
  const L=KIR.liste||[],G=[['yeni',EN?'New breakouts (last 12 months)':'Yeni kırılım (son 12 ay)'],['yakin',EN?'Close to breakout (within 10–15%)':'Kırılıma yakın (%10–15 içinde)'],['son3',EN?'Broke out in last 3 years, holding':'Son 3 yılda kırıldı, tutuyor']];
  const row=x=>`<div class="row" data-kr="${esc(x.t)}"><div class="tk"><b>${esc(x.t)}</b><small>${Math.round(x.yil)} ${EN?'yr base':'yıllık taban'}</small></div><div class="mid"><div class="why">${esc(x.ozet)}</div></div><div class="px"><b>${fmt(x.fiyat)}</b></div></div>`;
  const k=KIR.kapsam||{};
  return `${ltsub()}<h2>${EN?'Big long-term breakouts':'Büyük uzun vadeli kırılımlar'} <small>${EN?'monthly chart, whole US market':'aylık grafik, tüm ABD piyasası'}${KIR.guncellendi?' · '+KIR.guncellendi.split('-').reverse().join('.'):''}</small></h2>
  ${G.map(([g,h])=>{const a=L.filter(x=>x.grup===g);return a.length?`<div class="sec">${h} <small>${a.length}</small></div>`+a.map(row).join(''):''}).join('')||'<div class="empty">'+(EN?'Scan results will arrive with the next analysis.':'Tarama sonucu bir sonraki analizde gelecek.')+'</div>'}
  <p class="note">${EN?'Scans every US stock with at least ~$1M daily volume, plus metals, oil and indices, over its full history (back to 1980). Listed: an all-time high at least 5 years old being broken or approached, and 5–40 year cups / cup-and-handles. Tap a row for the long-term chart. Information only, not a buy signal: in 1985–2026 tests these breakouts did not beat the same stocks\' average return.':'Günlük işlemi ~1 milyon $ üstündeki tüm ABD hisseleri, metaller, petrol ve endeksler tüm geçmişiyle (1980\'e kadar) taranır. Listede: en az 5 yıl önceki zirvenin aşılması ya da yaklaşılması, 5–40 yıllık çanak / fincan–kulp. Satıra dokununca uzun vade grafiği açılır. Bilgi amaçlıdır, AL sinyali değildir: 1985–2026 sınamasında bu kırılımlar aynı hisselerin ortalama getirisini geçmedi.'}${k.piyasa?` (${k.piyasa+(k.izleme||0)} ${EN?'symbols scanned':'sembol tarandı'})`:''}</p>`}
const ltVar=k=>k==='uzun'||(k==='kirilim'?(MK==='abd'||MK==='genel'):k==='cpf'?!!S.claude_pf:k==='gurus'?!!S.gurus:false);
function ltsub(){const a=['kirilim','cpf','gurus'].filter(ltVar);if(a.includes('kirilim'))kirLoad();if(!a.length)return'';const n=(S.claude_pf||{}).members?.length||0;return `<div class="subtabs">${[['uzun','Uzun vade',S.longterm.members.length],['kirilim','Büyük kırılım',KIR?KIR.liste.length:'·'],['cpf','KEY portföyü',n],['gurus','Büyük yatırımcılar',((S.gurus||{}).funds||[]).length]].filter(([k])=>ltVar(k)).map(([k,l,c])=>`<button data-lsub="${k}" class="${k===view?'on':''}">${l}<small>${c}</small></button>`).join('')}</div>`}
function keyAct(m){const p=price(m.t,m.close),a=(m.buys||[]).map(x=>x[0]);
  if(p<=m.stop_review)return['GÖZDEN GEÇİR',`Alımdan %25 düştü (${fmt(m.stop_review)}): tezi yeniden kontrol et.`,R_];
  if(a.length&&p<=a[0]*1.015)return['KADEMELİ AL',`A1 ${fmt(a[0])} bölgesinde: ikinci 1/3 alınabilir.`,G];
  if(!m.above200)return['BEKLE / 1/3 AL',`200 günlük ortalamanın altında; ilk 1/3 ile başla, A1 ${a[0]?fmt(a[0]):'—'} için bekle.`,O];
  return['1/3 AL',`İlk 1/3 şimdi; kalanı katalizörden sonra ve A1 ${a[0]?fmt(a[0]):'—'} civarında.`,G]}
function cpfHTML(){const C=S.claude_pf;if(!C||!C.members||!C.members.length)return ltsub()+'<div class="empty">KEY portföyü bir sonraki analizde oluşturulacak.</div>';
  const L=C.members,f=(x,d=1)=>x==null||isNaN(x)?'—':Number(x).toLocaleString(LOC,{maximumFractionDigits:d,minimumFractionDigits:d});
  const ret=L.reduce((a,m)=>a+m.weight/100*(price(m.t,m.close)/m.price_add-1),0)*100,tw={};L.forEach(m=>tw[m.theme]=(tw[m.theme]||0)+m.weight);
  const dstr=d=>d.split('-').reverse().join('.');
  return `${ltsub()}<h2>KEY portföyü <small>${L.length} hisse · geleceğin temaları · araştırma destekli</small></h2>
  <div class="grid2" style="margin-bottom:10px"><div class="kpi"><small>Portföy (${dstr(C.created||'')} → bugün)</small><b>${pct(ret,1)}</b></div><div class="kpi"><small>S&P 500 / Nasdaq-100 aynı dönem</small><b style="font-size:16px">${pct(C.bench?.SPY,1)} / ${pct(C.bench?.QQQ,1)}</b></div></div>
  <div class="chips">${C.themes.filter(t=>tw[t.key]).map(t=>`<span class="chip">${esc(t.name.split(':')[0])}<b>%${f(tw[t.key],0)}</b></span>`).join('')}</div>
  <div class="card" style="padding:8px 14px">${C.themes.filter(t=>tw[t.key]).map(t=>`<div class="lv"><span>${esc(t.name.split(':')[0])} <small class="mt">${L.filter(m=>m.theme===t.key).map(m=>m.t).join(' · ')}</small></span><span><b>%${f(tw[t.key],0)}</b></span></div>`).join('')}</div>
  ${C.calendar&&C.calendar.length?`<div class="sec">Karar ve onay takvimi</div><div class="card">${C.calendar.slice(0,10).map(c=>`<div class="log"><b>${dstr(c.date)}</b> · <b style="color:${c.inpf?'var(--gold)':'var(--mute)'}">${esc(c.t)}</b> – ${esc(c.what)}${c.inpf?'':' <span class="mt">(izleme)</span>'}</div>`).join('')}</div>`:''}
  ${C.themes.filter(t=>tw[t.key]).map(t=>`<div class="sec">${esc(t.name)} <span style="text-transform:none;letter-spacing:0;font-weight:400">· %${f(tw[t.key],0)}</span></div><div class="note" style="margin-top:0">${esc(t.why)}</div>
  ${L.filter(m=>m.theme===t.key).map(m=>{const p=price(m.t,m.close),[a,why,c]=keyAct(m),x=m.metrics||{},nc=(m.catalysts||[])[0];return `<div class="row cpf" data-t="${esc(m.t)}"><div class="puan" style="color:var(--gold);font-size:11.5px">%${f(m.weight,0)}</div>
    <div class="tk"><b>${esc(m.t)}</b><small>${esc(m.sector||'')}</small><small>${arrows(m.mtf)}</small></div>
    <div class="mid"><div class="act">${rz(a)}</div><div class="why">${esc(why)}</div></div>
    <div class="px"><b>${fmt(p)}</b><small>${pct((p/m.price_add-1)*100,1)}</small>${m.pt?`<small class="mt">hedef ${fmt(m.pt)}</small>`:''}</div>
    <div class="lvls full" style="color:var(--txt)">${esc(m.what)}</div>
    ${nc?`<div class="lvls full" style="color:var(--gold)">Sıradaki katalizör: ${esc(nc.when)} – ${esc(nc.what)}</div>`:''}
    <div class="lvls full">Alıcılar: ${esc(m.buyers||'—')}</div>
    <div class="lvls full">${x.pe>0?`<span>F/K <b>${f(x.pe)}</b></span>`:''}${x.ps!=null?`<span>F/S <b>${f(x.ps)}</b></span>`:''}${x.yoy!=null?`<span>Gelir YoY <b>%${f(x.yoy,0)}</b></span>`:''}${x.gm!=null?`<span>Brüt marj <b>%${f(x.gm,0)}</b></span>`:''}<span>A1 <b>${m.buys&&m.buys[0]?fmt(m.buys[0][0]):'—'}</b></span><span>Gözden geçir <b>${fmt(m.stop_review)}</b></span></div>
    <div class="lvls full" style="color:var(--b)">Tez, riskler ve makaleler için dokun →</div></div>`}).join('')}`).join('')}
  <div class="sec">Son değişiklikler</div><div class="card">${(C.log||[]).slice(0,12).map(x=>`<div class="log">${dstr(x.date)} · <b class="${x.action==='EKLENDİ'?'add':'rem'}">${x.action}</b> <b>${esc(x.t)}</b> (${fmt(x.price)}) – ${esc(x.reason)}</div>`).join('')}</div>
  <p class="note">KEY portföyü tema bazlı ve yüksek inançlı bir uzun vade portföyüdür: hisseler makale, şirket sonuçları ve büyük fonların bildirimleri (13F, 30.09.2026) üzerinden elle seçilir; fiyat, çarpanlar, teknik seviyeler ve analist hedefleri her analizde güncellenir. Araştırma tarihi ${dstr(C.asof||'')}; katalizör tarihleri şirket ve basın açıklamalarına dayanır, kayabilir. Ağırlıklar inanç düzeyine göre %2–7: gelir üretmeyen, onaya bağlı hisseler küçük tutulur. Alım kademeli (1/3 şimdi, 1/3 katalizör sonrası, 1/3 düşüşte); alımdan %25 düşüş otomatik stop değil, tezi gözden geçirme noktasıdır. 13F verileri 45 gün gecikmelidir. Yatırım tavsiyesi değildir.</p>`}
function gurusHTML(){const Gd=S.gurus;if(!Gd||!Gd.funds)return ltsub()+'<div class="empty">Büyük yatırımcı verisi bir sonraki analizde gelecek.</div>';
  const sel=store.get('guruSel',''),usd=v=>v==null?'—':v>=1e9?(v/1e9).toLocaleString(LOC,{maximumFractionDigits:1})+' Mr$':Math.round(v/1e6).toLocaleString(LOC)+' M$';
  const tk=x=>x.t?`<button class="ntk" data-gt="${esc(x.t)}">${esc(x.t)}</button>`:'',nm=x=>`${tk(x)} ${esc(x.name)}${x.pc?` <span class="mt">(${x.pc==='Call'?'alım opsiyonu':'satım opsiyonu'})</span>`:''}`;
  const keyT=new Set(((S.claude_pf||{}).members||[]).map(m=>m.t)),pfT=new Set(PF().map(x=>x.t)),star=t=>keyT.has(t)?' <span class="tag sm">KEY</span>':pfT.has(t)?' <span class="tag sm">PORTFÖYÜMDE</span>':'';
  const C=Gd.common||{};
  return `${ltsub()}<h2>Büyük yatırımcılar <small>10 fon · güncel portföy, alım ve satımlar</small></h2>
  ${(C.buys&&C.buys.length)||(C.sells&&C.sells.length)?`<div class="card"><b>Ortak hareketler</b><div class="note" style="margin:4px 0">Birden çok fonun aynı çeyrekte aldığı ya da sattığı hisseler.</div>
    ${(C.buys||[]).length?`<div class="lv"><span class="up">Alınan</span><span style="text-align:right">${C.buys.map(x=>`<button class="ntk" data-gt="${esc(x.t)}" title="${esc(x.who.join(', '))}">${esc(x.t)} ×${x.n}</button>`).join(' ')}</span></div>`:''}
    ${(C.sells||[]).length?`<div class="lv"><span class="dn">Satılan</span><span style="text-align:right">${C.sells.map(x=>`<button class="ntk" data-gt="${esc(x.t)}" title="${esc(x.who.join(', '))}">${esc(x.t)} ×${x.n}</button>`).join(' ')}</span></div>`:''}</div>`:''}
  ${Gd.funds.map(f=>{const open=sel===f.key,live=f.top&&f.top.length;return `<div class="row guru ${open?'open':''}" data-guru="${esc(f.key)}">
    <div class="mid"><div class="act" style="font-size:15px">${esc(f.name)}</div><div class="why">${esc(f.mgr)} · ${esc(f.style)}</div></div>
    <div class="px">${f.total?`<b>${usd(f.total)}</b><small class="mt">${f.n} pozisyon</small>`:''}<small style="color:var(--gold)">${open?'kapat ▲':'aç ▼'}</small></div>
    ${live?`<div class="lvls full" style="padding-left:0">${f.top.slice(0,5).map(x=>`<span>${esc(x.t||x.name.split(' ')[0])} <b>%${x.w.toLocaleString(LOC,{maximumFractionDigits:1})}</b></span>`).join('')}</div>`:''}
    <div class="lvls full" style="padding-left:0"><span class="up">▲ ${esc((f.buys&&f.buys.length?f.buys.slice(0,3).map(x=>(x.t||x.name.split(' ')[0])+(x.kind==='yeni'?' (yeni)':x.chg!=null?' +%'+x.chg:'')).join(' · '):(f.note_buys||[]).slice(0,2).join(' · '))||'—')}</span></div>
    <div class="lvls full" style="padding-left:0"><span class="dn">▼ ${esc((f.sells&&f.sells.length?f.sells.slice(0,3).map(x=>(x.t||x.name.split(' ')[0])+(x.chg===-100?' (çıktı)':' −%'+Math.abs(x.chg))).join(' · '):(f.note_sells||[]).slice(0,2).join(' · '))||'—')}</span></div>
    ${open?`<div class="gbody" style="flex-basis:100%">
      <p style="font-size:13.5px;line-height:1.5;margin:8px 0">${esc(f.note)}</p>
      ${live?`<div class="dsec" style="margin-top:10px">Portföy · ${f.period?f.period.split('-').reverse().join('.'):''} itibarıyla</div>${f.top.map(x=>`<div class="lv"><span>${nm(x)}${x.t?star(x.t):''}</span><span><b>%${x.w.toLocaleString(LOC,{maximumFractionDigits:1})}</b> <small class="mt">${usd(x.value)}</small></span></div><div class="bar" style="height:4px;margin:0 0 2px"><span style="flex:${x.w};background:var(--gold)"></span><span style="flex:${Math.max(0,(f.top[0].w||1)-x.w)}"></span></div>`).join('')}`:''}
      <div class="dsec" style="margin-top:14px;color:var(--g)">Alımlar</div>${live&&f.buys.length?f.buys.map(x=>`<div class="lv"><span>${nm(x)}${x.t?star(x.t):''}</span><span class="up">${x.kind==='yeni'?'yeni':'+%'+x.chg} <small class="mt">${usd(x.usd)}</small></span></div>`).join(''):`<ul class="tx">${(f.note_buys||[]).map(x=>`<li>${esc(x)}</li>`).join('')||'<li>—</li>'}</ul>`}
      <div class="dsec" style="margin-top:14px;color:var(--r)">Satışlar</div>${live&&f.sells.length?f.sells.map(x=>`<div class="lv"><span>${nm(x)}${x.t?star(x.t):''}</span><span class="dn">${x.chg===-100?'tamamen sattı':'−%'+Math.abs(x.chg)} <small class="mt">${usd(x.usd)}</small></span></div>`).join(''):`<ul class="tx">${(f.note_sells||[]).map(x=>`<li>${esc(x)}</li>`).join('')||'<li>—</li>'}</ul>`}
      ${live?`<div class="dsec" style="margin-top:14px">Öne çıkanlar</div><ul class="tx">${[...(f.note_buys||[]),...(f.note_sells||[])].map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:''}
      ${f.news&&f.news.length?`<div class="dsec" style="margin-top:14px">Haberler</div>${newsHTML(f.news)}`:''}
      <div class="dsec" style="margin-top:14px">Kaynaklar</div>${(f.sources||[]).map(x=>`<a class="news" href="${esc(safeU(x.url))}" target="_blank" rel="noopener"><b>${esc(x.title)}</b></a>`).join('')}<a class="news" href="${esc(safeU(f.edgar))}" target="_blank" rel="noopener"><b>SEC’teki resmi 13F bildirimleri</b><small>sec.gov</small></a>
    </div>`:''}</div>`}).join('')}
  <p class="note">Veri: fonların SEC’e verdiği 13F bildirimleri (${esc(Gd.asof||'')}). Bildirimler çeyrek bittikten yaklaşık 45 gün sonra açıklanır; fon o tarihten sonra pozisyonu değiştirmiş olabilir. Yalnız ABD’de işlem gören hisse ve opsiyonları kapsar; açığa satışları, tahvilleri ve yurt dışı pozisyonları göstermez. “KEY” etiketi hissenin KEY portföyünde olduğunu gösterir. Yeni çeyrek bildirimleri (Şubat, Mayıs, Ağustos, Kasım ortası) otomatik çekilir. Yatırım tavsiyesi değildir.</p>`}
function ltHTML(){const L=S.longterm;
  return `${ltsub()}<h2>Uzun vade alım <small>haftada bir değerlendirilir · son: ${(L.last_eval||'').split('-').reverse().join('.')}</small></h2>
  ${L.members.map(ltRow).join('')||'<div class="empty">Liste boş</div>'}
  <div class="sec">Son değişiklikler</div><div class="card">${L.log.slice(0,20).map(x=>`<div class="log">${x.date.split('-').reverse().join('.')} · <b class="${x.action==='EKLENDİ'?'add':'rem'}">${x.action}</b> <b>${esc(x.t)}</b> (${fmt(x.price)}) – ${esc(x.reason)}</div>`).join('')||'<div class="note">Henüz değişiklik yok</div>'}</div>
  <p class="note">${(L.members||[]).some(m=>m.fs2!=null)?LN('Ekleme: temel skor (makul fiyatlı büyüme: ucuzluk + büyüme) ≥ 70, fiyat 200 günlük ortalamanın %85’i üstünde, alım kademesinde, teyitli ayı formasyonu yok. Çıkarma (her gün kontrol): stop altında kapanış, en üst hedefe ulaşma veya temel skorun 40 altına düşmesi. Liste doluysa puanı en zayıf üyeden 10 puan yüksek aday onun yerine geçer (haftada en çok 3). Kademe ağırlığı A1 %40 · A2 %35 · A3 %25.','Added when: fundamental score (growth at a reasonable price: value + growth) ≥ 70, price above 85% of the 200-day average, in a buy zone, no confirmed bearish pattern. Removed (checked daily): close below stop, top target reached, or fundamental score below 40. When the list is full, a candidate scoring 10 points above the weakest member replaces it (at most 3 per week). Tranche weights A1 40% · A2 35% · A3 25%.'):'Ekleme: temel skor ≥ 60 (veya ≥ 50 ve gelir büyümesi ≥ %20), fiyat 200 günlük ortalamanın %85’i üstünde, alım kademesinde, teyitli ayı formasyonu yok. Çıkarma (her gün kontrol): stop altında kapanış, en üst hedefe ulaşma veya temel skorun 40 altına düşmesi. Kademe ağırlığı A1 %40 · A2 %35 · A3 %25.'}</p>`}
function setHTML(){const np={granted:'verildi',denied:'reddedildi',default:'sorulmadı'}['Notification'in window?Notification.permission:'']||'desteklenmiyor';
  const th=store.get('theme','dark'),lg=store.get('lang','tr');
  return `<button class="back" id="bk">‹ Geri</button><h2>${window.LANG==='en'?'Pages':'Sayfalar'}</h2><div class="card"><button class="btn sec" data-goops>◇ ${window.LANG==='en'?'US option suggestions':'Opsiyon önerileri (ABD)'}</button></div><h2>Görünüm</h2><div class="card"><div class="themes"><button class="dk ${th==='dark'?'on':''}" data-theme-set="dark">Siyah</button><button class="lt ${th==='light'?'on':''}" data-theme-set="light">Beyaz</button><button class="${th==='auto'?'on':''}" data-theme-set="auto" style="background:var(--card2);color:var(--txt)">Sistem</button></div></div>
  <h2>Dil / Language</h2><div class="card"><div class="themes"><button class="${lg==='tr'?'on':''}" data-lang="tr" style="background:var(--card2);color:var(--txt)">Türkçe</button><button class="${lg==='en'?'on':''}" data-lang="en" style="background:var(--card2);color:var(--txt)">English</button></div></div>
  <h2>Canlı fiyat</h2><div class="card"><label>Finnhub API anahtarı</label><input id="fh" value="${esc(key())}" placeholder="finnhub.io ücretsiz anahtar"><div class="note">Yalnız bu telefonda saklanır. Fiyatlar açılışta anında çekilir, seans içinde akar; piyasa kapalıyken dakikada bir tazelenir.</div></div>
  <h2>Bildirimler</h2><div class="card"><div class="lv"><span>Portföy alarmları (hedef · stop · alım noktası)</span><span><input type="checkbox" id="nt" ${store.get('notif',true)?'checked':''} style="width:auto;margin:0"></span></div><div class="lv"><span>Tüm analiz seviyeleri (çok bildirim)</span><span><input type="checkbox" id="nta" ${store.get('notifAll',false)?'checked':''} style="width:auto;margin:0"></span></div><div class="note">İzin: ${np}. Uygulama açıkken anında bildirir. iPhone’da uygulamayı Ana Ekran’dan açmalısın.</div><button class="btn sec" id="np">Bildirim izni ver</button></div>
  <details class="katla gel" data-katla="gelismis" ${store.get('k_gelismis',false)?'open':''}><summary><span>Gelişmiş</span><small>ntfy · GitHub</small></summary><div class="katla-ic">
  <h2>Uygulama kapalıyken bildirim</h2><div class="card"><div class="note">Portföyün GitHub’a şifreli gizli değişken (secret) olarak kaydedilir; GitHub yaklaşık 15-30 dakikada bir fiyatları kontrol eder (aradaki hareketleri de tarar) ve <b>ntfy</b> uygulamasına bildirim yollar; fiyat alarmları da dahildir.</div>
  <label>ntfy konusu</label><input id="ntfy" value="${esc(store.get('ntfy',''))}" placeholder="piyasa-…"><div class="grid2"><button class="btn sec" id="ntgen">Konu oluştur</button><button class="btn sec" id="nttest">Test bildirimi</button></div>
  <div class="note">GitHub anahtarına ek olarak <b>Secrets: Read and write</b> yetkisi gerekir (aşağıdaki alan).</div><div class="lv"><span>Gün sonu portföy özeti (hafta içi, TR 00:00 sonrası)</span><span><input type="checkbox" id="ozet" ${store.get('ozet',true)?'checked':''} style="width:auto;margin:0"></span></div><div class="note">Portföy, alarmlar ve bu ayarlar <b>değiştikçe kendiliğinden</b> gönderilir. Son gönderim: ${esc(store.get('synced','—'))}${store.get('syncErr','')?` · <b style="color:var(--r)">son deneme başarısız (${esc(store.get('syncErr',''))}), tekrar denenecek</b>`:''}</div><button class="btn sec" id="sync">Şimdi gönder</button></div>
  <h2>Analizi şimdi çalıştır</h2><div class="card"><div class="note">GitHub’da analizi başlatır (~15 dk). Bu depoya yetkili GitHub anahtarı: <b>Actions</b>, <b>Secrets</b> ve <b>Contents</b> için “Read and write”.</div><input id="gh" value="${esc(store.get('ghtok',''))}" placeholder="github_pat_…"><button class="btn" id="run">Analizi başlat</button></div></div></details>
  ${(isOwner()||store.get('ghtok',''))?`<h2>Üyeler</h2><div class="card">${membersHTML()}</div>`:store.get('member',null)?`<h2>Üyelik</h2><div class="card"><div class="note">${esc(store.get('member',{}).name||'')} · ${esc(store.get('member',{}).email||'')}</div><button class="btn sec" id="logout">Çıkış yap</button></div>`:''}
  <button class="btn sec" id="reload">Veriyi yenile</button><button class="btn sec" id="upd">Uygulamayı güncelle (sürüm ${APPV} · ${APPN})</button><p class="note" style="text-align:center"><a href="https://github.com/erdeemmyy/piyasa-app/blob/main/SURUMLER.md" target="_blank" rel="noopener">Sürüm notları</a></p><p class="note">${LN('Yöntem: J. J. Murphy + çoklu zaman dilimi, çapalı VWAP, hacim profili, mum formasyonları. Temel veri SEC EDGAR. Grafik: TradingView Lightweight Charts™, Copyright (c) 2025 TradingView, Inc., <a href="https://www.tradingview.com/" target="_blank" rel="noopener">tradingview.com</a> (Apache 2.0; lisansı bu atfı ve bağlantıyı istiyor) ve KLineChart (Apache 2.0). Grafik üstünde dış bağlantı yoktur. Yatırım tavsiyesi değildir.','Method: J. J. Murphy + multi-timeframe, anchored VWAP, volume profile, candlestick patterns. Fundamentals: SEC EDGAR. Charts: TradingView Lightweight Charts™, Copyright (c) 2025 TradingView, Inc., <a href="https://www.tradingview.com/" target="_blank" rel="noopener">tradingview.com</a> (Apache 2.0; its license requires this attribution and link) and KLineChart (Apache 2.0). There are no external links on the charts. Not investment advice.')}</p>`}
function bind(){document.querySelectorAll('[data-ozdet]').forEach(b=>b.onclick=()=>{store.set('ozDet',!store.get('ozDet',false));render(true);gecis('fi')});
  document.querySelectorAll('[data-dt]').forEach(b=>b.onclick=()=>{store.set('dtOpen',!store.get('dtOpen',false));render(true)});
  document.querySelectorAll('[data-y2]').forEach(b=>b.onclick=()=>{store.set('y2Open',!store.get('y2Open',false));render(true)});
  document.querySelectorAll('[data-side]').forEach(b=>b.onclick=()=>{side=b.dataset.side;store.set('side',side);render(true);gecis('fi')});
  bindRows(document);
  document.querySelectorAll('[data-kr]').forEach(b=>b.onclick=()=>openStock(b.dataset.kr,undefined,{tf:'uv'}));
  document.querySelectorAll('[data-lsub]').forEach(b=>b.onclick=()=>go(b.dataset.lsub,LTG.indexOf(b.dataset.lsub)>LTG.indexOf(view)?1:-1));
  document.querySelectorAll('[data-guru]').forEach(b=>b.onclick=()=>{store.set('guruSel',store.get('guruSel','')===b.dataset.guru?'':b.dataset.guru);render(true)});
  document.querySelectorAll('[data-gt]').forEach(b=>b.onclick=e=>{e.stopPropagation();if(ALL[b.dataset.gt])openStock(b.dataset.gt);else toast(b.dataset.gt+' analiz listesinde yok')});
  document.querySelectorAll('.gbody a,.gbody').forEach(b=>b.addEventListener('click',e=>e.stopPropagation()));
  document.querySelectorAll('[data-sub]').forEach(b=>b.onclick=()=>{const a=TRG.indexOf(view),z=TRG.indexOf(b.dataset.sub);go(b.dataset.sub,z>a?1:-1)});
  document.querySelectorAll('[data-bm]').forEach(b=>b.onclick=()=>{store.set('bmOpen',!store.get('bmOpen',false));render(true)});
  document.querySelectorAll('[data-dip]').forEach(b=>b.onclick=()=>{store.set('dipOpen',!store.get('dipOpen',false));render(true)});
  document.querySelectorAll('[data-rapor]').forEach(b=>b.onclick=()=>go('rapor'));
  document.querySelectorAll('[data-yn]').forEach(b=>b.onclick=()=>{store.set('ynSel',store.get('ynSel','')===b.dataset.yn?'':b.dataset.yn);render(true)});
  document.querySelectorAll('[data-ol]').forEach(b=>b.onclick=()=>{store.set('olOpen',!store.get('olOpen',false));render(true)});
  document.querySelectorAll('[data-gotrade]').forEach(b=>b.onclick=()=>go('trade'));document.querySelectorAll('[data-goport]').forEach(b=>b.onclick=()=>go('port'));
  document.querySelectorAll('details[data-katla]').forEach(d=>d.ontoggle=()=>store.set('k_'+d.dataset.katla,d.open));
  document.querySelectorAll('[data-more]').forEach(b=>b.onclick=()=>{const v=b.dataset.more;if(v==='news')store.set('nwf','piyasa');go(v)});
  document.querySelectorAll('[data-goops]').forEach(b=>b.onclick=()=>go('opsiyon'));
  document.querySelectorAll('[data-gonews]').forEach(b=>b.onclick=()=>{store.set('nwf','piyasa');go('news')});
  document.querySelectorAll('[data-nwf]').forEach(b=>b.onclick=()=>{store.set('nwf',b.dataset.nwf);render(true);gecis('fi')});
  document.querySelectorAll('[data-rkf]').forEach(b=>b.onclick=()=>{store.set('rkf',b.dataset.rkf);render(true);gecis('fi')});
  const q=$('#q');if(q&&!q._b){q._b=1;q.oninput=()=>{store.set('q',q.value);$('#sres').innerHTML=sresHTML();bindRows($('#sres'));clearTimeout(q._t);q._t=setTimeout(resub,600)}}
  bindPF();bindOwner();if(view==='settings'&&hasSK()&&!MEMBERS)loadMembers();const lo=$('#logout');if(lo)lo.onclick=()=>{store.set('member',null);gate()};
  const fh=$('#fh');if(fh)fh.onchange=()=>{store.set('fhkey',fh.value.trim());lastREST={};if(ws)ws.close();live();toast('Kaydedildi')};
  const nt=$('#nt');if(nt)nt.onchange=()=>store.set('notif',nt.checked);const nta=$('#nta');if(nta)nta.onchange=()=>store.set('notifAll',nta.checked);const oz=$('#ozet');if(oz)oz.onchange=()=>{store.set('ozet',oz.checked);syncPF(true)};
  const np=$('#np');if(np)np.onclick=async()=>{if(!('Notification'in window))return toast('Bildirim desteklenmiyor');const r=await Notification.requestPermission();toast('İzin: '+({granted:'verildi',denied:'reddedildi',default:'sorulmadı'}[r]||r));render(true)};
  const gh=$('#gh');if(gh)gh.onchange=()=>{store.set('ghtok',gh.value.trim());syncPF(true)};
  const run=$('#run');if(run)run.onclick=async()=>{const tok=store.get('ghtok','');if(!tok)return toast('Önce GitHub anahtarını gir');try{const r=await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW}/dispatches`,{method:'POST',headers:{Authorization:'Bearer '+tok,Accept:'application/vnd.github+json'},body:JSON.stringify({ref:'main'})});toast(r.status===204?'Analiz başladı, ~10 dk sonra yenile':'Başlatılamadı ('+r.status+')')}catch(e){toast('Bağlantı hatası')}};
  const rl=$('#reload');if(rl)rl.onclick=()=>load();const up=$('#upd');if(up)up.onclick=()=>hardReload(); const bk=$('#bk');if(bk)bk.onclick=()=>go(store.get('view2','home'));
}
function bindRows(root){
  root.querySelectorAll('[data-tr]').forEach(e=>e.onclick=()=>{const[w,t,sd]=e.dataset.tr.split('|');const s=Object.values(S.trades[w]).flat().find(x=>x.t===t&&x.side===sd);openTrade(w,s)});
  root.querySelectorAll('[data-t]').forEach(e=>e.onclick=()=>openStock(e.dataset.t));
  root.querySelectorAll('[data-lt]').forEach(e=>e.onclick=()=>openStock(e.dataset.lt,S.longterm.members.find(m=>m.t===e.dataset.lt)));
  root.querySelectorAll('[data-pfadd]').forEach(e=>e.onclick=()=>pfNew(e.dataset.pfadd));}
function gecis(c){const el=$('#view');if(!el)return;el.classList.remove('sl','sr','fi');void el.offsetWidth;el.classList.add(c)}
function go(v,dir){{const vv=$('#view');if(vv)vv.classList.remove('grafiksiz')}if(v==='trade'){v=store.get('tradeWin','gunluk');if(!TRG.includes(v))v='gunluk'}if(v==='uzun'&&!dir&&!LTG.includes(view))v=store.get('ltWin','uzun');if(LTG.includes(v)&&S&&!ltVar(v))v='uzun';if(LTG.includes(v))store.set('ltWin',v);if(TRG.includes(v))store.set('tradeWin',v);view=v;if(v!=='settings'&&v!=='pfedit')store.set('view2',v);detail=null;store.set('det',null);if(chartObj){chartObj.remove();chartObj=null}render();gecis(dir?(dir>0?'sl':'sr'):'fi');resub()}
document.querySelectorAll('#tabs button').forEach(b=>b.onclick=()=>go(b.dataset.v)); $('#gear').onclick=()=>go('settings');if($('#pen'))$('#pen').onclick=()=>go('draw');
// ---------- detay sayfaları ----------
let candle=null,lastBar=null,curD=null;
function shell(){$('#view').innerHTML=`<button class="back" id="bk2">‹ Geri</button><div id="dh"></div><div id="dtbslot"></div><div id="tfb" class="tfb"></div><div id="tfv"></div><div id="chart"></div><div class="dbtn"><button class="btn" id="pfa">＋ Portföye ekle</button><span id="tvslot"></span><button class="ikb" id="godw" title="${(typeof LANG!=='undefined'&&LANG==='en')?'Draw on the chart (saved)':'Üstüne çiz (kaydedilir)'}">✎<small>${(typeof LANG!=='undefined'&&LANG==='en')?'Draw':'Çiz'}</small></button><button class="ikb" id="chdet"></button></div><div id="dbody" class="empty">yükleniyor…</div>`;gecis('fi');$('#bk2').onclick=()=>{const ly=store.get('ly',null);go(store.get('view2','home'));if(ly&&ly.v===view)requestAnimationFrame(()=>window.scrollTo(0,ly.y))};$('#godw').onclick=()=>{store.set(DWK,detail.t);if(detail.tf)store.set('dwTF',detail.tf);go('draw')};window.scrollTo(0,0)}
async function openTrade(w,s,rs){if(!detail)store.set('ly',{v:view,y:window.scrollY});detail={kind:'trade',t:s.t,w,s,def:{gunluk:'h1',haftalik:'h4',aylik:'d'}[w]};store.set('det',{kind:'trade',t:s.t,w,side:s.side});shell();pfButton();head();resub();
  try{curD=await (await fetch(`${DBT(s.t)}tf/${w}_${encodeURIComponent(s.t)}.json?`+S.built)).json()}catch(e){$('#dbody').textContent='Grafik verisi yok';return}
  detail.base={D:curD,spec:{lines:curD.spec?.lines||[],markers:curD.spec?.markers||[],levels:[...(curD.spec?.levels||[]),{price:s.entry,color:'#3B82F6',title:s.pending?'Tetik':'Giriş'},{price:s.stop,color:'#EF4444',title:'Stop'},{price:s.t1,color:'#22C55E',title:'H1'},{price:s.t2,color:'#22C55E',title:'H2',dashed:false}]}};draw(detail.base.D,detail.base.spec);tfBar();if(rs&&rs.tf&&rs.tf!==detail.def)setTF(rs.tf);
  const planH=`<div class="dsec">Plan</div><div class="card"><b>${esc(WIN[w].t)} · ${s.side} · ${esc(s.type)}</b><p class="why" style="-webkit-line-clamp:5">${esc(s.why)}</p>${[['Giriş'+(s.pending?' (tetik)':''),s.entry,0],['Stop',s.stop,1],['H1 – yarı kâr',s.t1,1],['H2',s.t2,1]].map(([l,v,g])=>`<div class="lv"><span>${l}</span><span>${fmt(v)} ${g?`<small class="${kp(s,v)>=0?'up':'dn'}">girişe göre ${pct(kp(s,v),1)}</small>`:`<small class="mt">fiyata ${pct((v/price(s.t,s.close)-1)*100,1)}</small>`}</span></div>`).join('')}${s.t1!=null&&s.t2!=null?`<div class="lv"><span>İkisi de gelirse</span><span class="up">ortalama ${pct((kp(s,s.t1)+kp(s,s.t2))/2,1)} <small class="mt">(yarısı H1, yarısı H2)</small></span></div>`:''}<div class="lv"><span>Planlanan süre</span><span>en çok ${SURE_IG[w]} işlem günü</span></div><div class="lv"><span>Risk/getiri</span><span>${s.rr.toFixed(1).replace('.',',')}</span></div><div class="lv"><span>Puan</span><span>${Math.min(100,Math.round(s.score))}</span></div></div>${curD.hb&&curD.hb.length?`<div class="dsec">Grafik analizi · ${w==='gunluk'?'1 saatlik':w==='haftalik'?'4 saatlik':'günlük'} mumlar</div><div class="card"><ul class="tx">${curD.hb.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`:''}
  ${kuralHTML(s)}<button class="btn sec" id="gostk">Günlük grafik ve tam plan →</button>`;
  const ciz=(D,yuk)=>{const b=$('#dbody');if(!b||!detail||detail.t!==s.t)return;b.className='';try{document.documentElement.style.setProperty('--hh',(document.querySelector('header').offsetHeight-1)+'px')}catch(e){}dtabs.yuk=yuk;b.innerHTML=dtabs(profHTML(D||{})+planH+(D?sections(D,ALL[s.t]||{},null,false):''));dtbYerlestir();dtabs.yuk=false;const g=$('#gostk');if(g)g.onclick=()=>openStock(s.t,S.longterm.members.find(m=>m.t===s.t))};
  ciz(null,true);
  try{const r=await fetch(`${DBT(s.t)}t/${encodeURIComponent(s.t)}.json?`+S.built);if(r.ok){const D=await r.json();if(detail&&detail.t===s.t){const keep=curD;ciz(D,false);curD=keep;curD.news=D.news;curD.prof=D.prof;liveNews(s.t);profTR(D).then(ok=>{if(ok&&detail&&detail.t===s.t&&$('#profoz'))$('#profoz').textContent=PRC[D.prof.oz]})}}else ciz(null,false)}catch(e){ciz(null,false)}}
async function openStock(t,lt,rs){if(!detail)store.set('ly',{v:view,y:window.scrollY});detail={kind:'stock',t,lt,def:'d'};store.set('det',{kind:'stock',t,lt:!!lt});shell();pfButton();head();resub();
  try{const r=await fetch(`${DBT(t)}t/${encodeURIComponent(t)}.json?`+S.built);if(!r.ok)throw 0;curD=await r.json()}catch(e){$('#chart').style.display='none';const b=$('#dbody');b.className='';b.innerHTML=dtabs('<div class="dsec">Plan</div><div class="empty">Bu hisse analiz listesinde değil; canlı fiyat ve portföy bildirimleri yine çalışır.</div>');dtbYerlestir();return}
  if(curD.row&&!ALL[t]){ALL[t]=curD.row;head()}
  detail.base={D:{bars:curD.bars,ind:{...curD.ind,EMA50:null},intraday:false},spec:curD.spec||{}};draw(detail.base.D,detail.base.spec);tfBar();body();if(rs&&rs.tf&&rs.tf!=='d')setTF(rs.tf)}
function head(){if(!detail||!$('#dh'))return;const t=detail.t,r=ALL[t]||{},p=price(t,detail.s?.close);
  const px=PF().find(x=>x.t===t),B=detail.kind==='stock'&&!detail.lt&&S?birincil(t,p):null;const [a,why,c]=detail.kind==='trade'?tradeStatus(detail.s,p):detail.lt?ltStatus(detail.lt,p):B?B:ALL[t]?general(r,p):px?pfStatus(px,p):['—','Analiz verisi yok',Gr];
  const kaynak=detail.kind==='trade'?WIN[detail.w].t+' kurulumu':detail.lt?'Uzun vade listesi':B?B[3]:ALL[t]?'Genel teknik görünüm (günlük)':px?'Portföyündeki pozisyon':'',diger=gorunumler(t,p).filter(g=>g[0]!==kaynak&&rzK(g[1])[0]!==rzK(a)[0]);
  const hm=x=>new Date(x).toLocaleTimeString(LOC,{hour:'2-digit',minute:'2-digit'}),X=xOf(t),acik=mktPhase(t)==='acik',lv=LIVE[t]?(acik?`canlı ${hm(LIVE[t].ts)}`:'kapanış'):'son kapanış';const xh=X?`<div class="sub xph" style="text-align:right">${xLab(X.xts)} <b>${fmt(X.xp)}</b> ${pct((X.xp/p-1)*100)} · ${hm(X.xts)}</div>`:'';
  $('#dh').innerHTML=`<div class="detail-h"><div><h1>${esc(r.name||t)}</h1><div class="sub">${esc(r.sector||detail.s?.sector||'')}${r.sector||detail.s?.sector?' · ':''}${esc(clsT(r.cls))}${r.under?' · '+esc(r.under):''} · ZD ${arrows(r.mtf||detail.s?.mtf)}</div></div><div><div class="big">${fmt(p)}</div><div class="sub" style="text-align:right">${LIVE[t]?.pc?pct((p/LIVE[t].pc-1)*100):''} · ${lv}</div>${xh}</div></div>
  ${a==='—'?`<div class="now karar" style="border-color:var(--line)"><p>${esc(why)}</p></div>`:(()=>{const k=rzK(a)[0],cc=RZC[k];return `<div class="now karar" style="border-color:${cc};background:color-mix(in srgb,${cc} 9%,transparent)"><div class="kkay">${rz(a)}<small>${esc(kaynak)}</small></div><p>${esc(why)}</p>${diger.length?`<div class="kdiger"><small>Başka zaman ufkunda farklı görünüm:</small>${diger.map(g=>`<span>${rz(g[1])} <small>${esc(g[0])}</small></span>`).join('')}</div>`:''}</div>`})()}`}
// ---------- şirket tanıtımı (Yahoo Finance şirket profili) ----------
const PRC={};
function profHTML(D){const p=D&&D.prof;if(!p||!(p.oz||p.sek))return '';const EN=LANG==='en',oz=p.oz?((!EN&&PRC[p.oz])||p.oz):'';
  const m=[[EN?'Sector':'Sektör',[p.sek,p.alt].filter(Boolean).join(' · ')],[EN?'Employees':'Çalışan',p.cal?p.cal.toLocaleString(LOC):''],[EN?'Headquarters':'Merkez',p.yer||'']].filter(x=>x[1]);
  const w=p.web&&/^https?:\/\//.test(p.web)?`<div class="lv"><span>Web</span><span><a href="${esc(safeU(p.web))}" target="_blank" rel="noopener" style="color:var(--gold)">${esc(p.web.replace(/^https?:\/\/(www\.)?/,'').replace(/\/$/,''))}</a></span></div>`:'';
  return `<div class="dsec">${EN?'Company':'Şirket'}</div><div class="card">${p.ad?`<b>${esc(p.ad)}</b>`:''}${oz?`<p id="profoz" style="margin:8px 0 6px;font-size:13.5px;line-height:1.55">${esc(oz)}</p>`:''}${m.map(x=>`<div class="lv"><span>${x[0]}</span><span style="text-align:right;max-width:66%">${esc(x[1])}</span></div>`).join('')}${w}<p class="note" style="margin:8px 0 0">${EN?'Source: Yahoo Finance company profile.':'Kaynak: Yahoo Finance şirket profili'+(oz&&PRC[p.oz]?' · otomatik çeviri':'')+'.'}</p></div>`}
async function profTR(D){const p=D&&D.prof;if(!p||!p.oz||LANG!=='tr'||PRC[p.oz])return false;
  try{const P=p.oz.match(/[^.!?]+[.!?]*\s*/g)||[p.oz],G=[];let c='';P.forEach(s=>{if((c+s).length>900&&c){G.push(c);c=''}c+=s});if(c)G.push(c);const out=[];
    for(const g of G){const r=await fetch('https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=tr&dt=t&q='+encodeURIComponent(g.trim()));if(!r.ok)return false;const j=await r.json();out.push(j[0].map(s=>s[0]).join(''))}
    PRC[p.oz]=out.join(' ').trim();return !!PRC[p.oz]}catch(e){return false}}
// ---------- hisse sayfası: başlıklar alt alta değil, kaydırmalı sekmeler ----------
const DTAB=[['sirket','Şirket','Company',/^(şirket|company)/i],['plan','Plan','Plan',/^(plan|key portföyü|dip \/ tepe)/i],['temel','Temel','Fundamentals',/^(temel analiz|geçmiş bilanço|past financials)/i],['teknik','Teknik','Technical',/^teknik analiz/i],['analist','Analist','Analysts',/^analist/i],['haber','Haberler','News',/^haber/i]];
function dtabs(h){const T=document.createElement('div');T.innerHTML=h;const G={};let k='plan';[...T.childNodes].forEach(n=>{if(n.nodeType===1&&n.classList.contains('dsec')){const x=DTAB.find(d=>d[3].test(n.textContent.trim()));k=x?x[0]:k}(G[k]=G[k]||[]).push(n)});
  const L=DTAB,EN=LANG==='en',BOS={sirket:['Şirket tanıtımı henüz yok.','No company profile yet.'],plan:['Bu hisse için plan yok.','No plan for this stock.'],temel:['Temel veri yok.','No fundamental data.'],teknik:['Teknik analiz verisi yok.','No technical analysis data.'],analist:['Analist verisi yok.','No analyst data.'],haber:['Son haber yok.','No recent news.']},yuk=dtabs.yuk;
  L.forEach(d=>{if(!(G[d[0]]&&G[d[0]].some(n=>n.nodeType===1&&!n.classList.contains('dsec')))){const e=document.createElement('div');e.className='empty';e.textContent=yuk&&d[0]!=='plan'?(EN?'loading…':'yükleniyor…'):BOS[d[0]][EN?1:0];G[d[0]]=[...(G[d[0]]||[]).filter(n=>n.nodeType===1&&n.classList.contains('dsec')),e]}});
  let cur=store.get('dtab','plan');if(!L.find(d=>d[0]===cur))cur='plan';
  const tmp=document.createElement('div');return `<div class="chips dtb" id="dtb">${L.map(d=>`<button class="chip${d[0]===cur?' on':''}" data-dtab="${d[0]}">${LANG==='en'?d[2]:d[1]}</button>`).join('')}</div>`+L.map(d=>{tmp.innerHTML='';G[d[0]].forEach(n=>tmp.appendChild(n));return `<div class="dpane" data-dp="${d[0]}"${d[0]===cur?'':' hidden'}>${tmp.innerHTML}</div>`}).join('')}
// sekme çubuğu hisse başlığının hemen altında durur; grafik yalnız Plan ve Teknik sekmelerinde görünür
function dtbYerlestir(){const b=$('#dbody'),sl=$('#dtbslot');if(!b||!sl)return;const d=b.querySelector('#dtb');sl.innerHTML='';if(d)sl.appendChild(d);const on=sl.querySelector('.chip.on');grafikGor(on?on.dataset.dtab:'plan')}
function grafikGor(k){const v=$('#view');if(v)v.classList.toggle('grafiksiz',!['plan','teknik'].includes(k))}
function dtabGo(k,dir){const b=$('#dbody');if(!b)return;grafikGor(k);const P=[...b.querySelectorAll('.dpane')];if(!P.find(p=>p.dataset.dp===k))return;store.set('dtab',k);P.forEach(p=>{p.hidden=p.dataset.dp!==k;if(!p.hidden){p.classList.remove('sl','sr','fi');void p.offsetWidth;p.classList.add(dir?(dir>0?'sl':'sr'):'fi')}});
  document.querySelectorAll('#dtb .chip').forEach(c=>{c.classList.toggle('on',c.dataset.dtab===k);if(c.dataset.dtab===k&&c.scrollIntoView)c.scrollIntoView({block:'nearest',inline:'center'})})}
(function(){let x0=null,y0=0,t0=0;document.addEventListener('click',e=>{const c=e.target.closest&&e.target.closest('[data-dtab]');if(c)dtabGo(c.dataset.dtab,0)});
  document.addEventListener('touchstart',e=>{const b=e.target.closest&&e.target.closest('#dbody');if(!b||!b.querySelector('.dpane')||e.touches.length>1||e.target.closest('table,.rpt,.chips,input,select,a.news,[style*="overflow-x"]')){x0=null;return}x0=e.touches[0].clientX;y0=e.touches[0].clientY;t0=Date.now()},{passive:true});
  document.addEventListener('touchend',e=>{if(x0==null)return;const dx=e.changedTouches[0].clientX-x0,dy=e.changedTouches[0].clientY-y0;x0=null;if(Math.abs(dx)<70||Math.abs(dy)>Math.abs(dx)*0.6||Date.now()-t0>700)return;
    const K=[...document.querySelectorAll('#dtb .chip')].map(c=>c.dataset.dtab),i=K.indexOf(store.get('dtab','plan'))+(dx<0?1:-1);if(i>=0&&i<K.length)dtabGo(K[i],dx<0?1:-1)},{passive:true})})();
function body(){const b=$('#dbody');if(!b)return;b.className='';try{document.documentElement.style.setProperty('--hh',(document.querySelector('header').offsetHeight-1)+'px')}catch(e){}b.innerHTML=dtabs(profHTML(curD)+sections(curD,ALL[detail.t]||{},detail.lt,true).replace('<div class="dsec">Plan</div>','<div class="dsec">Plan</div>'+dtStock(detail.t)));dtbYerlestir();const t0=detail.t;profTR(curD).then(ok=>{if(ok&&detail&&detail.t===t0&&$('#profoz'))$('#profoz').textContent=PRC[curD.prof.oz]});trTitles(curD.news).then(ok=>{if(ok&&detail&&detail.t===t0&&$('#newsbox'))$('#newsbox').innerHTML=newsHTML(curD.news)});liveNews(detail.t)}
const ago=ts=>{if(!ts)return'';const m=(Date.now()/1000-ts)/60;return m<60?Math.max(1,Math.round(m))+' dk önce':m<1440?Math.round(m/60)+' saat önce':Math.round(m/1440)+' gün önce'};
const NT=n=>(LANG==='tr'&&(n.tt||TRC[n.title]))||n.title,TRC={};
async function trTitles(L){if(LANG!=='tr')return false;const todo=[...new Set((L||[]).filter(n=>n.title&&!n.tt&&!TRC[n.title]).map(n=>n.title))].slice(0,40);if(!todo.length)return false;
  try{const r=await fetch('https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=tr&dt=t&q='+encodeURIComponent(todo.map(t=>t.replace(/\n/g,' ')).join('\n')));if(!r.ok)return false;const j=await r.json(),out=j[0].map(s=>s[0]).join('').split('\n');if(out.length!==todo.length)return false;todo.forEach((t,i)=>TRC[t]=out[i].trim());return true}catch(e){return false}}
function newsHTML(L){return (L||[]).slice(0,8).map(n=>`<a class="news" href="${esc(safeU(n.url))}" target="_blank" rel="noopener"><b>${esc(NT(n))}</b><small>${esc(n.src||'')}${n.src&&n.ts?' · ':''}${ago(n.ts)}</small></a>`).join('')}
async function liveNews(t){const k=key();if(!k||!$('#newsbox'))return;try{const to=new Date().toISOString().slice(0,10),fr=new Date(Date.now()-7*864e5).toISOString().slice(0,10);
  const r=await fetch(`https://finnhub.io/api/v1/company-news?symbol=${encodeURIComponent(t)}&from=${fr}&to=${to}&token=${encodeURIComponent(k)}`);if(!r.ok)return;const J=await r.json();if(!Array.isArray(J)||!J.length)return;
  const seen=new Set(),L=[...J.map(x=>({title:x.headline,url:x.url,src:x.source,ts:x.datetime})),...(curD?.news||[])].filter(n=>{const k2=(n.title||'').slice(0,60).toLowerCase();if(seen.has(k2))return false;seen.add(k2);return true}).sort((a,b)=>(b.ts||0)-(a.ts||0));
  const put=()=>{if(detail&&detail.t===t&&$('#newsbox')){$('#newsbox').innerHTML=newsHTML(L);$('#newssrc').textContent='Finnhub (canlı) + Yahoo Finance'}};put();if(await trTitles(L.slice(0,8)))put()}catch(e){}}
function analystHTML(D,p){const a=D.an||{},e=(D.fund||{}).ext||{},mean=a.mean??e.pt;let h='';
  if(mean){h+=`<div class="lv"><span>Ortalama hedef</span><span><b>${fmt(mean)}</b> ${pct((mean/p-1)*100,1)}</span></div>`;
    if(a.high)h+=`<div class="lv"><span>En yüksek / en düşük</span><span>${fmt(a.high)} / ${fmt(a.low)}</span></div>`;
    if(a.median)h+=`<div class="lv"><span>Medyan</span><span>${fmt(a.median)}</span></div>`}
  const rc=a.rec;if(rc&&a.n){const C=[['strongBuy','Güçlü al','#15803D'],['buy','Al','#22C55E'],['hold','Tut','#9CA3AF'],['sell','Sat','#F87171'],['strongSell','Güçlü sat','#B91C1C']];
    h+=`<div class="bar">${C.map(([k,,c])=>rc[k]?`<span style="flex:${rc[k]};background:${c}"></span>`:'').join('')}</div><div class="lvls">${C.map(([k,l,c])=>rc[k]?`<span><b style="color:${c}">${rc[k]}</b> ${l}</span>`:'').join('')}<span>· ${a.n} analist</span></div>`}
  else if(e.cons)h+=`<div class="lv"><span>Görüş</span><span>${esc(e.cons)} (${e.n||'—'} analist)</span></div>`;
  if(a.firms&&a.firms.length)h+=`<table style="margin-top:8px"><tr><th>Tarih</th><th style="text-align:left">Kurum</th><th>Not</th><th>Hedef</th></tr>${a.firms.map(f=>`<tr><td>${f.date.split('-').reverse().slice(0,2).join('.')}</td><td style="text-align:left">${esc(f.firm)}</td><td>${esc(f.to||'')}</td><td>${f.pt?fmt(f.pt):'—'}${f.ptact==='Raises'?' <span class="up">↑</span>':f.ptact==='Lowers'?' <span class="dn">↓</span>':''}</td></tr>`).join('')}</table>`;
  return h||'<div class="note" style="margin:4px 0">Analist verisi yok (ETF ya da kapsam dışı).</div>'}
function sections(D,r,lt,plan,ff){let h='';const ST=detail?detail.t:DW.t,p=price(ST),d=x=>`<small class="mt"> ${pct((x/p-1)*100,1)}</small>`;
  const cm=((S.claude_pf||{}).members||[]).find(m=>m.t===ST);
  if(plan&&cm)h+=`<div class="dsec">KEY portföyü · yatırım tezi</div><div class="card"><b style="color:var(--gold)">Ağırlık %${cm.weight}${cm.pt?` · analist hedefi ${fmt(cm.pt)} (${pct((cm.pt/p-1)*100,0)})`:''}</b>
    <p style="margin:8px 0 4px;font-size:13.5px;line-height:1.5"><b>Ne yapıyor:</b> ${esc(cm.what)}</p><p style="margin:4px 0 8px;font-size:13.5px;line-height:1.5"><b>Neden:</b> ${esc(cm.thesis)}</p>
    <b style="font-size:13px;color:var(--g)">Katalizörler</b><ul class="tx">${(cm.catalysts||[]).map(x=>`<li><b>${esc(x.when)}:</b> ${esc(x.what)}</li>`).join('')}</ul>
    <b style="font-size:13px;color:var(--r)">Riskler · tezi bozacaklar</b><ul class="tx">${(cm.risks||[]).map(x=>`<li>${esc(x)}</li>`).join('')}<li>Fiyat alımdan %25 düşerse (${fmt(cm.stop_review)}) tez yeniden incelenir.</li></ul>
    <b style="font-size:13px">Kim alıyor</b><p style="margin:4px 0 8px;font-size:13.5px;line-height:1.5">${esc(cm.buyers||'—')}</p>
    <b style="font-size:13px">Makaleler ve kaynaklar</b>${(cm.sources||[]).map(x=>`<a class="news" href="${esc(safeU(x.url))}" target="_blank" rel="noopener"><b>${esc(x.title)}</b><small>${esc((x.url.split('/')[2]||'').replace('www.',''))}</small></a>`).join('')}</div>`;
  if(plan){h+='<div class="dsec">Plan</div>';
    if(lt)h+=`<div class="card"><b style="color:var(--gold)">Uzun vade planı</b><div class="note">${esc(lt.why)} · eklendi ${lt.added.split('-').reverse().join('.')} (${fmt(lt.price_add)})</div>${lt.zones.map((z,i)=>`<div class="lv"><span><b>A${i+1}</b> ${esc((z[1]||'').slice(0,34))}</span><span>${fmt(z[0])}${d(z[0])}</span></div>`).join('')}${lt.targets.map((x,i)=>`<div class="lv"><span><b>Hedef ${i+1}</b></span><span>${fmt(x)}${d(x)}</span></div>`).join('')}<div class="lv"><span><b style="color:var(--r)">Stop</b></span><span>${fmt(lt.stop)}${d(lt.stop)}</span></div></div>`;
    if(r.swing){const s=r.swing;h+=`<div class="card"><b>Günlük swing ${s.side}</b> <span class="mt">· ${esc(s.why)}</span>${[['Giriş',s.entry],['Stop',s.stop],['H1',s.t1],['H2',s.t2]].map(([l,v])=>`<div class="lv"><span>${l}</span><span>${fmt(v)}${d(v)}</span></div>`).join('')}</div>`}
    if(r.buys)h+=`<div class="card"><b style="color:var(--b)">Kademeli alım</b>${(r.buys||[]).map((x,i)=>`<div class="lv"><span><b>A${i+1}</b> ${esc((x[1]||'').slice(0,34))}</span><span>${fmt(x[0])}${d(x[0])}</span></div>`).join('')}<b style="color:var(--g);display:block;margin-top:8px">Kademeli satış</b>${(r.sells||[]).map((x,i)=>`<div class="lv"><span><b>S${i+1}</b> ${esc((x[1]||'').slice(0,34))}</span><span>${fmt(x[0])}${d(x[0])}</span></div>`).join('')}<div class="lv"><span><b style="color:var(--r)">Stop</b></span><span>${fmt(r.stop)}${d(r.stop)}</span></div></div>`;
    if(r.pattern)h+=`<div class="card"><b>${r.pattern.bull?'▲':'▼'} ${esc(r.pattern.name)}</b><div class="lv"><span>Kırılım</span><span>${fmt(r.pattern.trigger)}</span></div><div class="lv"><span>Hedef</span><span>${fmt(r.pattern.target)}</span></div></div>`}
  const f=D.fund||{};
  if(f.Q&&f.Q.length){const PB=(f.src==='Yahoo'?' ₺':'$'),Q=[...f.Q].reverse(),B=v=>v==null?'—':Math.abs(v)>=1e9?(v/1e9).toFixed(1).replace('.',',')+' Mr'+PB:(v/1e6).toFixed(0)+' M'+PB;
    h+=`<div class="dsec">Temel analiz</div><div class="card" style="overflow-x:auto"><table><tr><th>Çeyrek</th>${Q.map(q=>`<th>${q.q}</th>`).join('')}</tr><tr><td>Gelir</td>${Q.map(q=>`<td>${B(q.rev)}</td>`).join('')}</tr><tr><td>YoY</td>${Q.map(q=>`<td>${pct(q.yoy,0)}</td>`).join('')}</tr><tr><td>Faal. marjı</td>${Q.map(q=>`<td>${q.om==null?'—':'%'+Math.round(q.om)}</td>`).join('')}</tr><tr><td>Net kâr</td>${Q.map(q=>`<td>${B(q.ni)}</td>`).join('')}</tr><tr><td>EPS</td>${Q.map(q=>`<td>${q.eps==null?'—':q.eps.toFixed(2).replace('.',',')}</td>`).join('')}</tr><tr><td>Serbest NA</td>${Q.map(q=>`<td>${B(q.fcf)}</td>`).join('')}</tr></table><div class="note">Kaynak: ${esc(f.src||'—')}</div></div>`;
    const x=f.fd||{},e=f.ext||{},M=v=>v==null||v<=0?'—':v.toFixed(1).replace('.',',');h+=`<div class="card"><table><tr><th>Çarpan</th><th>Hesaplanan</th><th>stockanalysis</th></tr>${[['F/K','pe'],['F/S','ps'],['PD/DD','pb'],['F/SNA','pfcf'],['FD/FAVÖK','eve']].map(([l,k])=>`<tr><td>${l}</td><td>${M(x[k])}</td><td>${M(e[k])}</td></tr>`).join('')}<tr><td>İleri F/K</td><td>—</td><td>${M(e.fpe)}</td></tr></table></div>`}
  else h+='<div class="dsec">Temel analiz</div><div class="card note" style="margin:0 0 10px">ETF / temel veri yok.</div>';
  if(f.Y&&f.Y.length){const PB=(f.src==='Yahoo'?' ₺':'$'),Y=[...f.Y].reverse(),B=v=>v==null?'—':Math.abs(v)>=1e9?(v/1e9).toLocaleString(LOC,{maximumFractionDigits:1,minimumFractionDigits:1})+' Mr'+PB:Math.round(v/1e6).toLocaleString(LOC)+' M'+PB,P=v=>v==null?'—':'%'+Math.round(v),EN=(typeof LANG!=='undefined'&&LANG==='en'),L=(a,b)=>EN?b:a,
      row=(t,fn)=>`<tr><td>${t}</td>${Y.map(y=>`<td>${fn(y)}</td>`).join('')}</tr>`;
    h+=`<div class="dsec">${L('Geçmiş bilançolar · son '+Y.length+' mali yıl','Past financials · last '+Y.length+' fiscal years')}</div><div class="rpt"><table><tr><th>${L('Mali yıl sonu','Fiscal year end')}</th>${Y.map(y=>`<th>${y.y}</th>`).join('')}</tr>
    ${row(L('Gelir','Revenue'),y=>B(y.rev))}${row(L('Gelir büyümesi','Revenue growth'),y=>y.yoy==null?'—':pct(y.yoy,0))}${row(L('Brüt marj','Gross margin'),y=>P(y.gm))}${row(L('Faaliyet marjı','Operating margin'),y=>P(y.om))}${row(L('Net kâr','Net income'),y=>B(y.ni))}${row(L('Hisse başı kâr','EPS'),y=>y.eps==null?'—':y.eps.toLocaleString(LOC,{minimumFractionDigits:2,maximumFractionDigits:2}))}
    ${row(L('İşletme nakit akışı','Operating cash flow'),y=>B(y.ocf))}${row(L('Serbest nakit akışı','Free cash flow'),y=>B(y.fcf))}${row(L('Nakit ve benzeri','Cash'),y=>B(y.cash))}${row(L('Finansal borç','Debt'),y=>B(y.debt))}${row(L('Özkaynak','Equity'),y=>B(y.equity))}${row(L('Toplam varlık','Total assets'),y=>B(y.assets))}${row(L('Toplam yükümlülük','Total liabilities'),y=>B(y.liab))}</table></div><div class="note" style="margin-top:-8px">${f.src==='Yahoo'?L('Kaynak: Yahoo mali tablo özetleri (tutarlar TL). Enflasyon muhasebesi nedeniyle büyüme oranları ABD şirketleriyle karşılaştırılamaz. Tabloyu yana kaydırabilirsin.','Source: Yahoo financial statement summaries (amounts in TRY). Growth rates are affected by inflation accounting. Scroll the table sideways.'):L('Kaynak: SEC yıllık raporları (10-K). Tabloyu yana kaydırabilirsin.','Source: SEC annual reports (10-K). Scroll the table sideways.')}</div>`}
  if(ff)return h;
  const i=D.info||{};if(D.hb&&D.hb.length)h+=`<div class="dsec">Teknik analiz · trend, kanal, hacim, ADX, mumlar</div><div class="card"><ul class="tx">${D.hb.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`;h+=`<div class="dsec">Teknik analiz · göstergeler ve formasyonlar</div><div class="card"><ul class="tx"><li>SMA50 ${fmt(i.s50)} · SMA200 ${fmt(i.s200)} · 52H zirveden ${pct(i.dhi,1)}</li><li>RSI ${Math.round(r.rsi||0)} · MACD ${i.macd_up?'yukarı':'aşağı'} · ATR %${(i.atrp||0).toFixed(1).replace('.',',')}</li>${(i.pats||[]).map(x=>`<li><b>${esc(x.name)}</b>${x.trigger?' · kırılım '+fmt(x.trigger):''}${x.target?' · hedef '+fmt(x.target):''}</li>`).join('')}${(D.texts||[]).map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`;
  h+=`<div class="dsec">Analist hedefleri</div><div class="card">${analystHTML(D,p)}</div>`;
  h+=`<div class="dsec">Haberler</div><div class="card" style="padding:4px 14px"><div id="newsbox">${newsHTML(D.news)||'<div class="note">Haber bulunamadı.</div>'}</div></div><div class="note" id="newssrc">Kaynak: Yahoo Finance / Google News · analiz anında</div>`;
  return h+'<p class="note">Yatırım tavsiyesi değildir.</p>'}
function draw(D,spec){draw.last=[D,spec];const det=store.get('chartDet',false);chBtn();const el=$('#chart');if(chartObj){chartObj.remove();chartObj=null}const L=LightweightCharts;
  const cv=k=>getComputedStyle(document.documentElement).getPropertyValue(k).trim();const ch=L.createChart(el,{autoSize:true,layout:{attributionLogo:false,background:{color:cv('--chartbg')},textColor:cv('--axis'),fontFamily:"-apple-system,BlinkMacSystemFont,'SF Pro Text','Segoe UI',Roboto,'Trebuchet MS',sans-serif",fontSize:11,panes:{separatorColor:cv('--line')}},grid:{vertLines:{color:cv('--grid')},horzLines:{color:cv('--grid')}},rightPriceScale:{borderColor:cv('--line')},timeScale:{borderColor:cv('--line'),rightOffset:4,timeVisible:!!D.intraday},localization:{locale:LOC},crosshair:{mode:0}});
  chartObj=ch;const bars=D.bars,times=bars.map(b=>b[0]);
  candle=ch.addSeries(L.CandlestickSeries,{upColor:'#22AB94',downColor:'#F23645',borderVisible:false,wickUpColor:'#22AB94',wickDownColor:'#F23645',priceLineVisible:false});
  candle.setData(bars.map(b=>({time:b[0],open:b[1],high:b[2],low:b[3],close:b[4]})));const lb=bars.at(-1);lastBar={time:lb[0],open:lb[1],high:lb[2],low:lb[3],close:lb[4]};
  const dark=document.documentElement.dataset.theme!=='light',fix=c=>{if(!c||c[0]!=='#'||c.length<7)return c;const v=parseInt(c.slice(1,7),16),l=(0.299*(v>>16)+0.587*((v>>8)&255)+0.114*(v&255));return dark&&l<70?'#E5E7EB':!dark&&l>215?'#374151':c};
  const line=(pts,color,w,dashed,noscale,pane)=>{if(!pts||!pts.length)return;color=fix(color);const o={color,lineWidth:w,lineStyle:dashed?2:0,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false};if(noscale)o.autoscaleInfoProvider=()=>null;const s=ch.addSeries(L.LineSeries,o,pane||0);const seen=new Set();s.setData(pts.filter(p=>{if(seen.has(p.time))return false;seen.add(p.time);return true}).sort((a,b)=>a.time<b.time?-1:1));return s};
  const ser=k=>(D.ind[k]||[]).map((v,i)=>v==null?null:{time:times[i],value:v}).filter(Boolean);
  if(det){line(ser('EMA20'),'#3B82F6',1,false,true);line(ser('EMA50')||[],'#F59E0B',1.3,false,true);line(ser('SMA50'),'#F59E0B',1.3,false,true)}line(ser('SMA200'),'#94A3B8',1.8,false,true);
  const sp=spec||{},idx=d=>times.indexOf(d);
  const tset=new Set(times);(sp.lines||[]).forEach(l=>{if(!tset.has(l.p1[0])&&!(typeof l.p1[0]==='number'))return;let p1={time:l.p1[0],value:l.p1[1]},p2={time:l.p2[0],value:l.p2[1]};if(l.extend){const i1=idx(l.p1[0]),i2=idx(l.p2[0]);if(i1>=0&&i2>i1){const m=(l.p2[1]-l.p1[1])/(i2-i1),n=times.length-1;p2={time:times[n],value:l.p1[1]+m*(n-i1)}}}line([p1,p2],l.color||'#3B82F6',Math.max(2,l.width||2),l.dashed,true)});
  (sp.polys||[]).forEach(pl=>line(pl.pts.map(p=>({time:p[0],value:p[1]})).filter(p=>tset.has(p.time)),pl.color||'#F97316',Math.max(2,pl.width||2),pl.dashed,true));
  (sp.levels||[]).filter(v=>!/^(POC|A[23]\b|S[23]\b|Stop \(çizgi|Hedef \(tam)/.test(v.title||'')&&(det||/^(Giriş|Tetik|Stop|H1|H2|A1|Formasyon hedefi|Bayrak hedefi)/.test(v.title||''))).forEach(v=>candle.createPriceLine({price:v.price,color:fix(v.color),lineWidth:1,lineStyle:v.dashed===false?0:2,axisLabelVisible:true,title:tr(v.title||'').replace(/\s[\d.,]+$/,'')}));
  if(sp.markers&&sp.markers.length)L.createSeriesMarkers(candle,sp.markers.filter(m=>tset.has(m.time)&&mkOK(m)).filter((m,i,a)=>det||i===a.length-1).map(m=>{const o={time:m.time,position:m.position,shape:m.shape,color:fix(m.color),text:tr(m.text||'')};if(m.size)o.size=m.size;if(m.price!=null)o.price=m.price;return o}));
  const vs=ch.addSeries(L.HistogramSeries,{priceFormat:{type:'volume'},priceLineVisible:false,lastValueVisible:false},1);vs.setData(bars.map(b=>({time:b[0],value:b[5],color:b[4]>=b[1]?'rgba(47,214,163,.4)':'rgba(255,93,124,.4)'})));
  if(det){const rs=ch.addSeries(L.LineSeries,{color:'#A78BFA',lineWidth:1.4,priceLineVisible:false},2);rs.setData(ser('RSI'));[70,30].forEach(p=>rs.createPriceLine({price:p,color:'#475569',lineWidth:1,lineStyle:2,axisLabelVisible:false}));
  const hi=ch.addSeries(L.HistogramSeries,{priceLineVisible:false,lastValueVisible:false},3);hi.setData((D.ind.HIST||[]).map((v,i)=>v==null?null:{time:times[i],value:v,color:v>=0?'#22AB94':'#F23645'}).filter(Boolean));line(ser('MACD'),'#3B82F6',1.1,false,false,3);line(ser('SIG'),'#F97316',1.1,false,false,3)}
  const ps=ch.panes();(det?[5,1,1.3,1.3]:[6,1]).forEach((f,i)=>ps[i]&&ps[i].setStretchFactor&&ps[i].setStretchFactor(f));ch.timeScale().fitContent();if(detail&&LIVE[detail.t])liveCandle(LIVE[detail.t].p)}
function chBtn(){const ts=$('#tvslot');if(ts&&detail&&!ts.firstChild){ts.innerHTML=`<button class="ikb" id="tvgo" title="${(typeof LANG!=='undefined'&&LANG==='en')?'Advanced chart: indicators, drawing, full screen':'Gelişmiş grafik: göstergeler, çizim, tam ekran'}">⛶<small>${(typeof LANG!=='undefined'&&LANG==='en')?'Advanced':'Gelişmiş'}</small></button>`;$('#tvgo').onclick=()=>tvAc(detail.t,detail.tf||detail.def)}const b=$('#chdet');if(!b)return;b.style.display='';const det=store.get('chartDet',false),EN=(typeof LANG!=='undefined'&&LANG==='en');b.innerHTML=det?(EN?'▭<small>Simple</small>':'▭<small>Sade</small>'):(EN?'≋<small>Detailed</small>':'≋<small>Detaylı</small>');b.title=det?(EN?'Simple chart':'Sade grafik'):(EN?'Detailed: RSI, MACD, all levels':'Detaylı: RSI, MACD, tüm seviyeler');b.classList.toggle('on',det);b.onclick=()=>{store.set('chartDet',!store.get('chartDet',false));if(draw.last)draw(...draw.last)}}
function liveCandle(p){if(!candle||!lastBar)return;const b={...lastBar,close:p,high:Math.max(lastBar.high,p),low:Math.min(lastBar.low,p)};try{candle.update(b)}catch(e){}}
// ---------- kaldığı yerden devam ----------
let resumed=false;
function resume(){if(resumed)return;resumed=true;const d=store.get('det',null),sy=store.get('sy',null),back=y=>{if(y>0)[150,700,1600].forEach(ms=>setTimeout(()=>{if(Math.abs(window.scrollY-y)>40)window.scrollTo(0,y)},ms))};
  try{if(d&&d.t){const rs={tf:d.tf};
    if(d.kind==='trade'&&S.trades[d.w]){const s=Object.values(S.trades[d.w]).flat().find(x=>x.t===d.t&&x.side===d.side);if(s){openTrade(d.w,s,rs).then(()=>{if(sy&&sy.d===d.t)back(sy.y)});return}}
    if(ALL[d.t]){openStock(d.t,d.lt?S.longterm.members.find(m=>m.t===d.t):undefined,rs).then(()=>{if(sy&&sy.d===d.t)back(sy.y)});return}}}catch(e){}
  if(sy&&!sy.d&&sy.v===view)back(sy.y)}
let syT=0;window.addEventListener('scroll',()=>{clearTimeout(syT);syT=setTimeout(()=>{if(resumed)store.set('sy',{v:view,d:detail?detail.t:null,y:Math.round(window.scrollY)})},250)},{passive:true});
// ---------- çoklu zaman dilimi ----------
const TFS=[['m15','15dk','15m'],['h1','1s','1h'],['h4','4s','4h'],['d','G','D'],['w','H','W'],['mo','A','M'],['uv','Uzun','Long']],MTF={};
const tfLab=x=>(typeof LANG!=='undefined'&&LANG==='en')?x[2]:x[1];
// günlük mumlardan haftalık / aylık türetir (yalnızca günlük verisi olan hisseler için)
function aggBars(B,mo){const o=[];let k0=null;B.forEach(b=>{const d=new Date(b[0]*1000),k=mo?d.getUTCFullYear()*12+d.getUTCMonth():Math.floor((b[0]/86400+3)/7);if(k!==k0){o.push([b[0],b[1],b[2],b[3],b[4],b[5]||0]);k0=k}else{const x=o[o.length-1];x[2]=Math.max(x[2],b[2]);x[3]=Math.min(x[3],b[3]);x[4]=b[4];x[5]+=b[5]||0}});return o}
async function mtfLoad(t){if(MTF[t])return MTF[t];const r=await fetch(`${DBT(t)}mtf/${encodeURIComponent(t)}.json?`+S.built);if(!r.ok)throw 0;const M=await r.json();if(M.d&&!M.w)M.w=aggBars(M.d,false);if(M.d&&!M.mo)M.mo=aggBars(M.d,true);return MTF[t]=M}
// tüm piyasa dizini: [kod, ad, kapanış, günlük %, sınıf, sektör, durum(2 ana liste, 1 analizli, 0 analiz yok)] — ilk gerektiğinde yüklenir
let ALLX=null,ALLXP=null;
function allxLoad(){if(ALLX)return Promise.resolve(ALLX);if(!ALLXP)ALLXP=Promise.all((MK==='genel'?['abd','bist','kripto'].map(pzDir):[DB]).map(d=>fetch(d+'all.json?'+S.built).then(r=>r.ok?r.json():null).catch(()=>null))).then(a=>{ALLX=[].concat(...a.map(j=>(j&&j.list)||[]));return ALLX}).catch(()=>{ALLXP=null;return []});return ALLXP}
function indJS(B){const c=B.map(b=>b[4]),n=c.length,ema=(x,p)=>{const k=2/(p+1),o=[];let e=x[0];for(let i=0;i<x.length;i++){e=i?x[i]*k+e*(1-k):x[0];o.push(e)}return o},
  sma=p=>{const o=[];let sum=0;for(let i=0;i<n;i++){sum+=c[i];if(i>=p)sum-=c[i-p];o.push(i<p-1?null:sum/p)}return o};
  const rsi=[null];let u=0,d=0;for(let i=1;i<n;i++){const ch=c[i]-c[i-1],g=Math.max(ch,0),l=Math.max(-ch,0);if(i<=14){u+=g/14;d+=l/14}else{u=(u*13+g)/14;d=(d*13+l)/14}rsi.push(i<14?null:100-100/(1+u/(d||1e-9)))}
  const e12=ema(c,12),e26=ema(c,26),m=e12.map((v,i)=>v-e26[i]),sg=ema(m,9),cut=(a,k)=>a.map((v,i)=>i<k?null:v);
  return {EMA20:cut(ema(c,20),19),SMA50:sma(50),SMA200:sma(200),RSI:rsi,MACD:cut(m,26),SIG:cut(sg,34),HIST:cut(m.map((v,i)=>v-sg[i]),34)}}
const KC={AL:'var(--g)',ALMA:'var(--r)',BEKLE:'var(--o)'},TFA={m15:['15 dakikalık','15-minute'],h1:['1 saatlik','1-hour'],h4:['4 saatlik','4-hour'],d:['Günlük','Daily'],w:['Haftalık','Weekly'],mo:['Aylık','Monthly']};
function karHTML(an,k){if(!an||!an.karar)return '';const EN=(typeof LANG!=='undefined'&&LANG==='en'),c=KC[an.karar.k]||'var(--mute)',g={AL:['olumlu','positive'],ALMA:['olumsuz','negative'],BEKLE:['belirsiz','unclear']}[an.karar.k]||['belirsiz','unclear'];
  return `<div class="tfg"><i style="background:${c}"></i><span><b>${EN?TFA[k][1]+' chart: '+g[1]:TFA[k][0]+' grafik: görünüm '+g[0]}</b><small>${esc(tr(an.karar.neden))}</small></span></div>`}
function tfVerdict(an,k){const el=$('#tfv');if(el)el.innerHTML=karHTML(an,k)}
function tfBar(){const el=$('#tfb');if(!el||!detail)return;const cur=detail.tf||detail.def;el.innerHTML=TFS.map(x=>`<button data-tf="${x[0]}" class="${x[0]===cur?'on':''}">${tfLab(x)}</button>`).join('');el.querySelectorAll('button').forEach(b=>b.onclick=()=>setTF(b.dataset.tf))}
async function setTF(k){if(!detail||!detail.base)return;const t=detail.t,EN=(typeof LANG!=='undefined'&&LANG==='en');detail.tf=k;const dd=store.get('det',null);if(dd&&dd.t===t)store.set('det',{...dd,tf:k});tfBar();
  if(k===detail.def){draw(detail.base.D,detail.base.spec);tfVerdict(null,k);return}
  if(k==='uv'){uvDraw(t);return}
  try{const M=await mtfLoad(t);if(!detail||detail.t!==t||detail.tf!==k)return;const B=M[k];if(!B||B.length<5){toast(EN?'No data for this timeframe':'Bu zaman dilimi için veri yok');return}
    const an=M.an&&M.an[k],kl=(detail.base.spec.levels||[]).filter(v=>/^(Giriş|Tetik|Stop$|H1|H2)/.test(v.title||''));
    draw({bars:B,ind:indJS(B),intraday:['m15','h1','h4'].includes(k)},an?mapSpec({lines:an.lines,markers:an.markers,levels:[...(an.levels||[]),...kl]},B):mapSpec(detail.base.spec,B));tfVerdict(an,k)}
  catch(e){toast(EN?'Timeframe data will arrive with the next analysis':'Zaman dilimi verisi bir sonraki analizde gelecek');detail.tf=null;tfBar()}}
// uzun vade (kol/uzun-vade): tüm geçmişin aylık kapanışı, log ölçek; 5–40 yıllık çanak / fincan–kulp aralığı mavi çizilir (engine/uzun_vade.py)
const UV={};
async function uvDraw(t){const EN=(typeof LANG!=='undefined'&&LANG==='en');let U=UV[t];
  if(!U){try{const r=await fetch(`${DBT(t)}uzun/${encodeURIComponent(t)}.json?`+S.built);if(!r.ok)throw 0;U=UV[t]=await r.json()}catch(e){toast(EN?'Long-term data will arrive with the next analysis':'Uzun vade verisi bir sonraki analizde gelecek');detail.tf=null;tfBar();return}}
  if(!detail||detail.t!==t||detail.tf!=='uv')return;
  const el=$('#chart');if(chartObj){chartObj.remove();chartObj=null}candle=null;lastBar=null;const b=$('#chdet');if(b)b.style.display='none';
  const L=LightweightCharts,cv=k=>getComputedStyle(document.documentElement).getPropertyValue(k).trim(),tm=m=>m+'-01';
  const ch=L.createChart(el,{autoSize:true,layout:{attributionLogo:false,background:{color:cv('--chartbg')},textColor:cv('--axis'),fontSize:11},grid:{vertLines:{color:cv('--grid')},horzLines:{color:cv('--grid')}},rightPriceScale:{borderColor:cv('--line'),mode:1},timeScale:{borderColor:cv('--line'),rightOffset:2},localization:{locale:LOC},crosshair:{mode:0}});
  chartObj=ch;const S0=U.seri.map(x=>({time:tm(x[0]),value:x[1]}));
  const ln=(pts,o)=>{const s=ch.addSeries(L.LineSeries,{priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false,...o});s.setData(pts);return s};
  const base=ln(S0,{color:cv('--mute')||'#94A3B8',lineWidth:1.5,lastValueVisible:true,crosshairMarkerVisible:true});
  const F=U.formasyon||[],mk=[],son=U.seri.at(-1)[0];
  F.forEach(p=>{const on=p.guncel,col=on?'#2962FF':(p.durum==='başarısız'?'#9CA3AF':'#60A5FA'),a=p.bas,e=p.kirilim||son;
    ln(S0.filter(x=>x.time>=tm(a)&&x.time<=tm(e)),{color:col,lineWidth:on?2.6:2});
    ln([{time:tm(a),value:p.kenar},{time:tm(e),value:p.kenar}],{color:col,lineWidth:1,lineStyle:2});
    if(p.kirilim)ln([{time:tm(p.kirilim),value:p.hedef},{time:tm(son),value:p.hedef}],{color:'#22AB94',lineWidth:1,lineStyle:2});
    const nm=EN?(p.tip==='Çanak'?'Cup':'Cup & handle'):p.tip;
    mk.push({time:tm(a),position:'aboveBar',shape:'arrowDown',color:col,text:`${nm} ${Math.round(p.yil)}${EN?'y':' yıl'}`});
    mk.push({time:tm(p.dip),position:'belowBar',shape:'circle',color:col,text:EN?'bottom':'dip'});
    if(p.kirilim)mk.push({time:tm(p.kirilim),position:'aboveBar',shape:'arrowUp',color:'#22AB94',text:EN?'breakout':'kırılım'})});
  if(mk.length)L.createSeriesMarkers(base,mk.sort((x,y)=>x.time<y.time?-1:1));
  ch.timeScale().fitContent();
  const g=F.filter(p=>p.guncel),st={'oluşuyor':['oluşuyor','forming'],'teyitli':['kırıldı','broke out'],'hedefe ulaştı':['hedefe ulaştı','target reached'],'başarısız':['başarısız','failed']};
  const vv=$('#tfv');if(vv)vv.innerHTML=`<div class="tfg"><i style="background:${g.length?'#2962FF':'var(--mute)'}"></i><span><b>${EN?'Long-term chart ('+U.ilk.slice(0,4)+'–today, monthly, log scale)':'Uzun vade grafiği ('+U.ilk.slice(0,4)+'–bugün, aylık, log ölçek)'}</b><small>${F.length?F.map(p=>esc(EN?`${p.tip==='Çanak'?'Cup':'Cup & handle'} ${p.bas}–${p.kirilim||p.sag}: ${st[p.durum][1]}, rim ${p.kenar}, target ${p.hedef}`:p.msg)).join('<br>'):(EN?'No 5–40 year cup or cup-and-handle found.':'5–40 yıllık çanak / fincan–kulp bulunmadı.')}<br>${EN?'Information only, not a buy signal: in history these breakouts did not beat the same stocks\' average.':'Bilgi amaçlıdır, AL sinyali değildir: geçmişte bu kırılımlar aynı hisselerin ortalamasını geçmedi.'}</small></span></div>`}
// analiz çizimlerini (çizgi, formasyon, işaret) başka bir zaman dilimine taşır: zamanlar o dilimin mumlarına oturtulur, çizgiler veri aralığına kırpılır
const toU=t=>typeof t==='number'?t:Date.parse(t+'T00:00:00Z')/1000;
const MKX=/^(AT|AD|YT|YD|T\d|D\d)$|Yutan|Çekiç|Kayan yıldız|Asılı adam|Sabah yıldızı|Akşam yıldızı|Doji|Harami|Delen|Kara bulut|Topaç|Marubozu|Üç beyaz|Üç kara|Cımbız|Engulf|Hammer|Shooting|Hanging/i,mkOK=m=>!MKX.test(m.text||'');
function mapSpec(sp,B){if(!sp||!B||B.length<3)return {levels:(sp&&sp.levels)||[]};const T=B.map(b=>b[0]),n=T.length,T0=T[0],Tn=T[n-1],
  snap=u=>{if(u<=T0)return T0;if(u>=Tn)return Tn;let lo=0,hi=n-1;while(hi-lo>1){const m=(lo+hi)>>1;if(T[m]<=u)lo=m;else hi=m}return T[lo]};
  const lines=[];(sp.lines||[]).forEach(l=>{const u1=toU(l.p1[0]),u2=toU(l.p2[0]);if(!(u2>u1))return;const end=l.extend?Tn:Math.min(u2,Tn),st=Math.max(u1,T0);if(end<=T0||st>=Tn)return;
    const i1=T.indexOf(u1),i2=T.indexOf(u2);if(i1>=0&&i2>i1){const m=(l.p2[1]-l.p1[1])/(i2-i1),ie=l.extend?n-1:i2;lines.push({p1:[u1,l.p1[1]],p2:[T[ie],l.p1[1]+m*(ie-i1)],color:l.color,width:l.width,dashed:l.dashed});return}
    const val=u=>l.p1[1]+(l.p2[1]-l.p1[1])*(u-u1)/(u2-u1),a=snap(st),b=snap(end);if(b<=a)return;lines.push({p1:[a,val(Math.max(a,u1))],p2:[b,val(l.extend?b:Math.min(b,u2))],color:l.color,width:l.width,dashed:l.dashed})});
  const polys=[];(sp.polys||[]).forEach(pl=>{const seen=new Set(),pts=[];pl.pts.forEach(q=>{const u=toU(q[0]);if(u<T0||u>Tn+86400)return;const t=snap(u);if(seen.has(t))return;seen.add(t);pts.push([t,q[1]])});if(pts.length>=2)polys.push({...pl,pts})});
  const mk=new Map();(sp.markers||[]).forEach(m=>{const u=toU(m.time);if(u<T0||u>Tn+86400)return;const t=snap(u);mk.set(t+'|'+m.position,{...m,time:t})});
  return {lines,polys,markers:[...mk.values()].sort((a,b)=>a.time-b.time),levels:sp.levels||[]}}
// ---------- analiz sayfası: algoritmanın analizi + kendi çizimin ----------
const DW={cs:null,B:null,T:null,sp:86400,tool:null,pts:[],hover:null,down:null,shapes:[],t:null,sig:'',sel:-1,drag:null,D:null};
const DWC=['#C9A44C','#22C55E','#EF4444','#3B82F6','#E5E7EB'];
const DWT=[['trend','Trend çizgisi','Trend line',2],['hline','Yatay çizgi','Horizontal',1],['chan','Kanal','Channel',3],['cup','Çanak–kulp','Cup & handle',4],['fib','Fibonacci','Fibonacci',2],['rect','Bölge','Zone',2]];
const DWH={trend:[['Çizginin başlangıcına dokun','Tap the start of the line'],['Çizginin bitişine dokun','Tap the end of the line']],hline:[['Seviyeye dokun','Tap the level']],
  chan:[['Trend çizgisinin başlangıcına dokun','Tap the start of the trend line'],['Trend çizgisinin bitişine dokun','Tap the end of the trend line'],['Kanalın karşı kenarına dokun','Tap the opposite edge of the channel']],
  cup:[['Çanağın sol kenarına (sol tepe) dokun','Tap the left rim of the cup'],['Çanağın dibine dokun','Tap the bottom of the cup'],['Çanağın sağ kenarına (sağ tepe) dokun','Tap the right rim of the cup'],['Kulpun dibine dokun','Tap the low of the handle']],
  fib:[['Hareketin başladığı noktaya dokun','Tap where the move starts'],['Hareketin bittiği noktaya dokun','Tap where the move ends']],rect:[['Bölgenin bir köşesine dokun','Tap one corner of the zone'],['Karşı köşeye dokun','Tap the opposite corner']]};
const dwEN=()=>(typeof LANG!=='undefined'&&LANG==='en');
function dwHTML(){const t=store.get(DWK,MK==='bist'?'THYAO.IS':MK==='kripto'?'BTC-USD':'QQQ'),tf=store.get('dwTF','d'),algo=store.get('dwAlgo',false),EN=dwEN(),L=(a,b)=>EN?b:a,r=ALL[t]||{};
  return `<div class="dw"><h2>${L('Analiz','Analysis')} <small>${L('algoritma + kendi çizimin','algorithm + your own drawing')}</small></h2>
  <button id="dwpick" class="dwpick"><span><b>${esc(t)}</b><i>${esc((r.name&&r.name!==t?r.name.split(' (')[0]+' · ':'')+(r.sector||''))}</i></span><em>${L('Hisse seç ▾','Pick a stock ▾')}</em></button>
  <div id="dwpanel" class="dwpanel" hidden></div>
  <button id="dwrun" class="btn${algo?' sec':''}" style="margin:0 0 10px">${algo?L('Algoritma analizini gizle','Hide the algorithm analysis'):L('⚡ Teknik analiz yap','⚡ Run technical analysis')}</button>
  <div id="dwnow"></div>
  ${tvBtnHTML('dwtv')}<div class="tfb" id="dwtf">${TFS.map(x=>`<button data-tf="${x[0]}" class="${x[0]===tf?'on':''}">${tfLab(x)}</button>`).join('')}</div>
  <div class="dwtools" id="dwtools">${DWT.map(x=>`<button data-tool="${x[0]}">${L(x[1],x[2])}</button>`).join('')}</div>
  <div id="dwhint" class="dwhint"></div>
  <div id="dwwrap"><div id="dwchart"></div><svg id="dwsvg"></svg></div>
  <div class="dwact" id="dwact"></div>
  <div id="dwbody"></div>
  <p class="note">${L('Çizimler bu telefonda, hisse bazında saklanır ve zaman dilimini değiştirince yerinde kalır. Bir çizime dokunarak seçebilir, noktalarından düzeltebilir, sürükleyerek taşıyabilir ya da silebilirsin. Algoritma analizi bilgi amaçlıdır; yatırım tavsiyesi değildir.','Drawings are kept on this phone per stock and stay in place when you change timeframe. Tap a drawing to select it, fix it by its points, drag to move it, or delete it. The algorithm analysis is for information only; not investment advice.')}</p></div>`}
function dwSave(){store.set('dw_'+DW.t,DW.shapes)}
function dwBar(){const el=$('#dwact');if(!el)return;const EN=dwEN(),L=(a,b)=>EN?b:a,s=DW.shapes[DW.sel];
  if(s){el.innerHTML=`<button id="dwsdel" style="color:var(--r)">${L('Sil','Delete')}</button><button id="dwscol"><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:${s.c||DWC[0]};margin-right:6px;vertical-align:-1px"></span>${L('Renk','Colour')}</button><button id="dwsok" class="on">${L('Bitti','Done')}</button>`;
    $('#dwsdel').onclick=()=>{DW.shapes.splice(DW.sel,1);DW.sel=-1;dwSave();dwBar();dwHint();dwDraw(true)};
    $('#dwscol').onclick=()=>{const k=DWC.indexOf(s.c||DWC[0]);s.c=DWC[(k+1)%DWC.length];dwSave();dwBar();dwDraw(true)};
    $('#dwsok').onclick=()=>{DW.sel=-1;dwBar();dwHint();dwDraw(true)}}
  else{el.innerHTML=`<button id="dwundo">${L('Geri al','Undo')}</button><button id="dwclr">${L('Hepsini temizle','Clear all')}</button>`;
    $('#dwundo').onclick=()=>{if(DW.pts.length)DW.pts.pop();else{DW.shapes.pop();dwSave()}dwHint();dwDraw(true)};
    $('#dwclr').onclick=()=>{if(!DW.shapes.length)return;DW.shapes=[];DW.pts=[];DW.sel=-1;dwSave();dwHint();dwDraw(true)}}}
function dwHint(){const el=$('#dwhint');if(!el)return;const EN=dwEN();document.querySelectorAll('#dwtools button').forEach(b=>b.classList.toggle('on',b.dataset.tool===DW.tool));
  const w=$('#dwwrap');if(w)w.classList.toggle('tooling',!!DW.tool);const s=DW.shapes[DW.sel],nm=s&&DWT.find(x=>x[0]===s.type);
  el.textContent=DW.tool?`${DW.pts.length+1}/${DWH[DW.tool].length} · ${DWH[DW.tool][DW.pts.length][EN?1:0]}`
    :s?(EN?`Selected: ${nm[2]}. Drag a point to adjust it, drag the drawing to move it.`:`Seçili: ${nm[1]}. Noktayı sürükleyerek düzelt, çizimi sürükleyerek taşı.`)
    :(EN?'Pick a tool and tap points on the chart, or tap a drawing to edit it. With no tool selected you can pan and zoom.':'Bir araç seçip grafikte noktalara dokun ya da düzenlemek için bir çizime dokun. Araç seçili değilken grafiği kaydırıp yakınlaştırabilirsin.')}
// zaman <-> (kesirli) mum sırası
function dwLg(t){const T=DW.T,n=T.length;if(t<=T[0])return (t-T[0])/(T[1]-T[0]);if(t>=T[n-1])return n-1+(t-T[n-1])/DW.sp;let lo=0,hi=n-1;while(hi-lo>1){const m=(lo+hi)>>1;if(T[m]<=t)lo=m;else hi=m}return lo+(t-T[lo])/(T[hi]-T[lo])}
function dwTm(lg){const T=DW.T,n=T.length;if(lg<=0)return T[0]+lg*(T[1]-T[0]);if(lg>=n-1)return T[n-1]+(lg-(n-1))*DW.sp;const i=Math.floor(lg);return T[i]+(lg-i)*(T[i+1]-T[i])}
function dwX(t){const ts=chartObj.timeScale(),lg=dwLg(t),i=Math.floor(lg),a=ts.logicalToCoordinate(i),b=ts.logicalToCoordinate(i+1);if(a==null||b==null)return a;return a+(lg-i)*(b-a)}
function dwPt(x,y){const ts=chartObj.timeScale(),lg=ts.coordinateToLogical(x);if(lg==null)return null;const n=DW.T.length;let p=DW.cs.coordinateToPrice(y);if(p==null)return null;const t=dwTm(lg);
  if(lg>=0&&lg<=n-1){const b=DW.B[Math.round(lg)];let best=null;[b[2],b[3]].forEach(v=>{const yy=DW.cs.priceToCoordinate(v);if(yy!=null&&Math.abs(yy-y)<16&&(best==null||Math.abs(yy-y)<best[0]))best=[Math.abs(yy-y),v]});if(best)p=best[1]}
  return {t,p}}
function dwDraw(force){const svg=$('#dwsvg'),w=$('#dwwrap');if(!svg||!w||!chartObj||!DW.cs)return;const W=w.clientWidth-(chartObj.priceScale('right').width()||0),H=w.clientHeight-(chartObj.timeScale().height()||0);
  const r=chartObj.timeScale().getVisibleLogicalRange(),lb=DW.B[DW.B.length-1][4],p0=DW.cs.priceToCoordinate(lb),p1=DW.cs.priceToCoordinate(lb*1.1);
  const sig=[W,H,r&&r.from.toFixed(3),r&&r.to.toFixed(3),p0&&p0.toFixed(1),p1&&p1.toFixed(1),DW.shapes.length,DW.pts.length,DW.hover&&DW.hover.t,DW.hover&&DW.hover.p,DW.tool,DW.sel].join('|');if(!force&&sig===DW.sig)return;DW.sig=sig;
  const X=q=>dwX(q.t),Y=q=>DW.cs.priceToCoordinate(q.p),f=v=>v==null||isNaN(v)?0:+v.toFixed(1),nf=v=>fmt(v),EN=dwEN();
  const one=(s,ghost,idx)=>{const P=s.pts,C=s.c||DWC[0],sel=idx===DW.sel&&!ghost,o=ghost?' opacity=".6"':'',sw=k=>k+(sel?1:0),hi=idx==null?'':` data-i="${idx}"`;let h='';
    const lbl=(x,y,txt,anchor,col)=>`<text x="${f(x)}" y="${f(y)}" text-anchor="${anchor||'start'}" class="dwl" style="fill:${col||C}">${txt}</text>`;
    const dot=q=>`<circle cx="${f(X(q))}" cy="${f(Y(q))}" r="3.5" fill="${C}"${o}/>`,hitL=(x1,y1,x2,y2)=>idx==null?'':`<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" class="dwhit"${hi}/>`,hitP=d=>idx==null?'':`<path d="${d}" class="dwhit" fill="none"${hi}/>`;
    if(s.type==='hline'){const y=Y(P[0]);h+=`<line x1="0" x2="${W}" y1="${f(y)}" y2="${f(y)}" stroke="${C}" stroke-width="${sw(1.6)}"${o}/>`+lbl(W-4,y-5,nf(P[0].p),'end')+hitL(0,y,W,y)}
    else if(s.type==='trend'&&P.length>=2){const x1=X(P[0]),y1=Y(P[0]),x2=X(P[1]),y2=Y(P[1]);h+=`<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${C}" stroke-width="${sw(2)}"${o}/>`;
      if(x2!==x1){const m=(y2-y1)/(x2-x1),xe=x2>x1?W:0;h+=`<line x1="${f(x2)}" y1="${f(y2)}" x2="${f(xe)}" y2="${f(y2+m*(xe-x2))}" stroke="${C}" stroke-width="1.2" stroke-dasharray="5 4"${o}/>`}
      h+=dot(P[0])+dot(P[1])+lbl(x2+6,y2-6,(P[1].p>=P[0].p?'+':'−')+Math.abs((P[1].p/P[0].p-1)*100).toLocaleString(LOC,{maximumFractionDigits:1})+'%')+hitL(x1,y1,x2,y2)}
    else if(s.type==='chan'&&P.length>=2){const x1=X(P[0]),y1=Y(P[0]),x2=X(P[1]),y2=Y(P[1]);h+=`<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${C}" stroke-width="${sw(2)}"${o}/>`+dot(P[0])+dot(P[1])+hitL(x1,y1,x2,y2);
      if(P.length>=3&&x2!==x1){const x3=X(P[2]),y3=Y(P[2]),dy=y3-(y1+(y2-y1)*(x3-x1)/(x2-x1));h+=`<polygon points="${f(x1)},${f(y1)} ${f(x2)},${f(y2)} ${f(x2)},${f(y2+dy)} ${f(x1)},${f(y1+dy)}" fill="${C}" opacity=".10"/><line x1="${f(x1)}" y1="${f(y1+dy)}" x2="${f(x2)}" y2="${f(y2+dy)}" stroke="${C}" stroke-width="${sw(2)}"${o}/><line x1="${f(x1)}" y1="${f(y1+dy/2)}" x2="${f(x2)}" y2="${f(y2+dy/2)}" stroke="${C}" stroke-width="1" stroke-dasharray="4 4"${o}/>`+hitL(x1,y1+dy,x2,y2+dy)}}
    else if(s.type==='rect'&&P.length>=2){const x1=X(P[0]),y1=Y(P[0]),x2=X(P[1]),y2=Y(P[1]),rx=f(Math.min(x1,x2)),ry=f(Math.min(y1,y2)),rw=f(Math.abs(x2-x1)),rh=f(Math.abs(y2-y1));h+=`<rect x="${rx}" y="${ry}" width="${rw}" height="${rh}" fill="${C}" fill-opacity=".14" stroke="${C}" stroke-width="${sw(1.4)}"${o}/>`+lbl(Math.min(x1,x2)+4,Math.min(y1,y2)-5,nf(Math.max(P[0].p,P[1].p))+' – '+nf(Math.min(P[0].p,P[1].p)))+(idx==null?'':`<rect x="${rx}" y="${ry}" width="${rw}" height="${rh}" class="dwhit dwhitf"${hi}/>`)}
    else if(s.type==='fib'&&P.length>=2){const x1=Math.min(X(P[0]),X(P[1]));[0,0.236,0.382,0.5,0.618,0.786,1].forEach(k=>{const pr=P[1].p-(P[1].p-P[0].p)*k,y=DW.cs.priceToCoordinate(pr);h+=`<line x1="${f(x1)}" x2="${W}" y1="${f(y)}" y2="${f(y)}" stroke="${C}" stroke-width="${sw(k===0||k===1||k===0.5?1.5:1)}" ${k===0.618||k===0.382?'':'stroke-dasharray="4 3"'}${o}/>`+lbl(x1+4,y-4,(k*100).toLocaleString(LOC,{maximumFractionDigits:1})+'% · '+nf(pr))+hitL(x1,y,W,y)})}
    else if(s.type==='cup'&&P.length>=2){const q=P.map(a=>[X(a),Y(a)]),A=q[0],Bt=q[1];
      if(P.length===2)h+=`<line x1="${f(A[0])}" y1="${f(A[1])}" x2="${f(Bt[0])}" y2="${f(Bt[1])}" stroke="${C}" stroke-width="1.5" stroke-dasharray="4 4"${o}/>`;
      if(P.length>=3){const Cr=q[2],cx=2*Bt[0]-(A[0]+Cr[0])/2,cy=2*Bt[1]-(A[1]+Cr[1])/2,d1=`M${f(A[0])} ${f(A[1])} Q${f(cx)} ${f(cy)} ${f(Cr[0])} ${f(Cr[1])}`;h+=`<path d="${d1}" fill="none" stroke="${C}" stroke-width="${sw(2.2)}"${o}/>`+hitP(d1);
        const rim=P[2].p,dip=P[1].p,tg=rim+(rim-dip),yr=Cr[1],yt=DW.cs.priceToCoordinate(tg);let xe=Cr[0]+(Cr[0]-A[0])*0.35;
        if(P.length>=4){const Dh=q[3];xe=Dh[0]+(Dh[0]-Cr[0]);const hx=2*Dh[0]-(Cr[0]+xe)/2,hy=2*Dh[1]-(Cr[1]+yr)/2,d2=`M${f(Cr[0])} ${f(Cr[1])} Q${f(hx)} ${f(hy)} ${f(xe)} ${f(yr)}`;h+=`<path d="${d2}" fill="none" stroke="${C}" stroke-width="${sw(2.2)}"${o}/>`+hitP(d2)}
        h+=`<line x1="${f(A[0])}" x2="${f(Math.max(xe,Cr[0])+60)}" y1="${f(yr)}" y2="${f(yr)}" stroke="${C}" stroke-width="1.2" stroke-dasharray="5 4"/>`+lbl(A[0]+4,yr-5,(EN?'Breakout ':'Kırılım ')+nf(rim));
        if(yt!=null)h+=`<line x1="${f(Cr[0])}" x2="${W}" y1="${f(yt)}" y2="${f(yt)}" stroke="var(--g)" stroke-width="1.4" stroke-dasharray="6 4"/>`+lbl(W-4,yt-5,(EN?'Target ':'Hedef ')+nf(tg)+' (+'+((tg/rim-1)*100).toLocaleString(LOC,{maximumFractionDigits:1})+'%)','end','var(--g)')}
      h+=P.map(dot).join('')}
    else if(P.length===1)h+=dot(P[0]);
    if(sel)h+=P.map((q,j)=>`<circle cx="${f(X(q))}" cy="${f(Y(q))}" r="11" class="dwh" stroke="${C}" data-h="${idx}:${j}"/>`).join('');
    return h};
  let h=`<defs><clipPath id="dwclip"><rect x="0" y="0" width="${W}" height="${H}"/></clipPath></defs><g clip-path="url(#dwclip)">`+DW.shapes.map((s,i)=>i===DW.sel?'':one(s,false,i)).join('')+(DW.shapes[DW.sel]?one(DW.shapes[DW.sel],false,DW.sel):'');
  if(DW.tool){const g=[...DW.pts];if(DW.hover)g.push(DW.hover);if(g.length)h+=one({type:DW.tool,pts:g},true);
    if(DW.hover){const hx=X(DW.hover),hy=Y(DW.hover);h+=`<line x1="${f(hx)}" x2="${f(hx)}" y1="0" y2="${H}" stroke="var(--mute)" stroke-width=".7" stroke-dasharray="2 3"/><line x1="0" x2="${W}" y1="${f(hy)}" y2="${f(hy)}" stroke="var(--mute)" stroke-width=".7" stroke-dasharray="2 3"/><circle cx="${f(hx)}" cy="${f(hy)}" r="5" fill="none" stroke="${DWC[0]}" stroke-width="1.5"/><text x="${f(Math.min(hx+8,W-70))}" y="${f(Math.max(hy-10,12))}" class="dwl" style="fill:${DWC[0]}">${nf(DW.hover.p)}</text>`}}
  svg.innerHTML=h+'</g>'}
function dwLoop(){if(view!=='draw'||!$('#dwsvg')||!chartObj)return;try{dwDraw()}catch(e){}requestAnimationFrame(dwLoop)}
// algoritmanın çizgileri, seviyeleri ve işaretleri
function dwSpec(ch,cs,sp){const Lw=LightweightCharts,dark=document.documentElement.dataset.theme!=='light',fix=c=>{if(!c||c[0]!=='#'||c.length<7)return c;const v=parseInt(c.slice(1,7),16),l=(0.299*(v>>16)+0.587*((v>>8)&255)+0.114*(v&255));return dark&&l<70?'#E5E7EB':!dark&&l>215?'#374151':c};
  const line=(pts,color,w,dashed)=>{if(!pts||pts.length<2)return;const s=ch.addSeries(Lw.LineSeries,{color:fix(color),lineWidth:w,lineStyle:dashed?2:0,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false,autoscaleInfoProvider:()=>null});const seen=new Set();s.setData(pts.filter(p=>{if(seen.has(p.time))return false;seen.add(p.time);return true}).sort((a,b)=>a.time-b.time))};
  (sp.lines||[]).forEach(l=>line([{time:l.p1[0],value:l.p1[1]},{time:l.p2[0],value:l.p2[1]}],l.color||'#3B82F6',Math.max(2,l.width||2),l.dashed));
  (sp.polys||[]).forEach(pl=>line(pl.pts.map(p=>({time:p[0],value:p[1]})),pl.color||'#F97316',Math.max(2,pl.width||2),pl.dashed));
  (sp.levels||[]).filter(v=>!/^(POC|A[23]\b|S[23]\b|Stop \(çizgi|Hedef \(tam)/.test(v.title||'')).forEach(v=>cs.createPriceLine({price:v.price,color:fix(v.color),lineWidth:1,lineStyle:v.dashed===false?0:2,axisLabelVisible:true,title:tr(v.title||'').replace(/\s[\d.,]+$/,'')}));
  if(sp.markers&&sp.markers.length)Lw.createSeriesMarkers(cs,sp.markers.filter(mkOK).map(m=>{const o={time:m.time,position:m.position,shape:m.shape,color:fix(m.color),text:tr(m.text||'')};if(m.size)o.size=m.size;if(m.price!=null)o.price=m.price;return o}))}
function dwInfo(){const t=DW.t,D=DW.D,EN=dwEN(),L=(a,b)=>EN?b:a,algo=store.get('dwAlgo',false),r=ALL[t],nw=$('#dwnow'),bd=$('#dwbody');if(!nw||!bd)return;
  const an=DW.an,tf=DW.tf||'d';
  if(algo&&tf!=='d'&&an){nw.innerHTML=karHTML(an,tf)+(an.texts&&an.texts.length?`<div class="card" style="margin:0 0 10px"><ul class="tx">${an.texts.map(x=>`<li>${esc(tr(x))}</li>`).join('')}</ul></div>`:'')}
  else if(algo&&r&&r.cls!==undefined){const p=price(t),[a,why,c]=general(r,p);nw.innerHTML=`<div class="now" style="border-color:${c};background:${c}18;margin-bottom:10px"><b style="color:${c}">${L('ALGORİTMA','ALGORITHM')}: ${esc(tr(a))}</b><p>${esc(tr(why))}</p></div>`}
  else nw.innerHTML=algo?`<div class="card note" style="margin:0 0 10px">${L('Bu hisse analiz listesinde değil; algoritma analizi yok. Kendi çizimini yapabilirsin.','This stock is not in the analysis list; no algorithm analysis. You can still draw your own.')}</div>`:'';
  if(!D){bd.innerHTML='';return}
  try{bd.innerHTML=(algo&&tf!=='d'?`<p class="note" style="margin:10px 2px 0">${L('Aşağıdaki plan ve yorumlar günlük mumlara göredir.','The plan and notes below are based on daily candles.')}</p>`:'')+sections(D,r||{},algo?S.longterm.members.find(m=>m.t===t):null,algo,!algo);bindRows(bd)}catch(e){bd.innerHTML=''}}
async function dwOpen(){const EN=dwEN(),t=(store.get(DWK,MK==='bist'?'THYAO.IS':MK==='kripto'?'BTC-USD':'QQQ')||'QQQ').toUpperCase(),tf=store.get('dwTF','d'),algo=store.get('dwAlgo',false),el=$('#dwchart');if(!el)return;
  if(chartObj){chartObj.remove();chartObj=null}DW.cs=null;DW.pts=[];DW.hover=null;DW.sel=-1;DW.drag=null;DW.t=t;DW.shapes=store.get('dw_'+t,[]);DW.D=null;dwBar();let M;
  const dj=fetch(`${DBT(t)}t/${encodeURIComponent(t)}.json?`+S.built).then(r=>r.ok?r.json():null).catch(()=>null);
  try{M=await mtfLoad(t)}catch(e){el.innerHTML=`<div class="empty">${EN?'No chart data for this symbol yet. Symbols in the analysis list get data with the next run.':'Bu sembol için grafik verisi yok. Analiz listesindeki semboller bir sonraki çalıştırmada veri alır.'}</div>`;DW.D=await dj;if(DW.D&&DW.D.row&&!ALL[t])ALL[t]=DW.D.row;if(DW.t===t)dwInfo();return}
  const D=await dj;if(view!=='draw'||!$('#dwchart')||DW.t!==t)return;DW.D=D;if(D&&D.row&&!ALL[t])ALL[t]=D.row;const B=M[tf]&&M[tf].length>5?M[tf]:M.d;if(!B){el.innerHTML='<div class="empty">—</div>';dwInfo();return}el.innerHTML='';
  const Lw=LightweightCharts,cv=k=>getComputedStyle(document.documentElement).getPropertyValue(k).trim(),intra=['m15','h1','h4'].includes(tf);
  const ch=Lw.createChart(el,{autoSize:true,layout:{attributionLogo:false,background:{color:cv('--chartbg')},textColor:cv('--axis'),fontFamily:"-apple-system,BlinkMacSystemFont,'SF Pro Text','Segoe UI',Roboto,'Trebuchet MS',sans-serif",fontSize:11},grid:{vertLines:{color:cv('--grid')},horzLines:{color:cv('--grid')}},rightPriceScale:{borderColor:cv('--line')},timeScale:{borderColor:cv('--line'),rightOffset:12,timeVisible:intra},localization:{locale:LOC},crosshair:{mode:0}});
  chartObj=ch;candle=null;lastBar=null;DW.B=B;DW.T=B.map(b=>b[0]);const df=[];for(let i=1;i<B.length;i++)df.push(B[i][0]-B[i-1][0]);df.sort((a,b)=>a-b);DW.sp=df[df.length>>1]||86400;
  DW.cs=ch.addSeries(Lw.CandlestickSeries,{upColor:'#22AB94',downColor:'#F23645',borderVisible:false,wickUpColor:'#22AB94',wickDownColor:'#F23645',priceLineVisible:false});
  DW.cs.setData(B.map(b=>({time:b[0],open:b[1],high:b[2],low:b[3],close:b[4]})));
  const I=indJS(B),ln=(k,c,w)=>{const s=ch.addSeries(Lw.LineSeries,{color:c,lineWidth:w,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false,autoscaleInfoProvider:()=>null});s.setData(I[k].map((v,i)=>v==null?null:{time:B[i][0],value:v}).filter(Boolean))};ln('SMA50','#F59E0B',1);ln('SMA200','#94A3B8',1.4);
  DW.an=(M.an&&M.an[tf])||null;DW.tf=tf;
  if(algo){try{if(tf==='d'&&D&&D.spec)dwSpec(ch,DW.cs,mapSpec(D.spec,B));else if(DW.an)dwSpec(ch,DW.cs,mapSpec(DW.an,B));else if(D&&D.spec)dwSpec(ch,DW.cs,mapSpec(D.spec,B))}catch(e){}}
  const n=B.length;ch.timeScale().setVisibleLogicalRange({from:Math.max(0,n-140),to:n+12});DW.sig='';dwHint();dwInfo();requestAnimationFrame(dwLoop)}
function dwPanel(){const pn=$('#dwpanel');if(!pn)return;const EN=dwEN(),L=(a,b)=>EN?b:a;let fs=store.get('dwSec',''),all=[];
  const base=()=>Object.values(ALL).filter(r=>r&&r.t).map(r=>[r.t,r.name&&r.name!==r.t?r.name.split(' (')[0]:'',r.close,r.chg1,r.cls,r.sector||'',2]);
  const build=()=>{const m=new Map();base().forEach(x=>m.set(x[0],x));(ALLX||[]).forEach(x=>{const o=m.get(x[0]);if(!o)m.set(x[0],x);else if(!o[1]&&x[1])o[1]=x[1]});all=[...m.values()].sort((a,b)=>a[0]<b[0]?-1:1)};build();
  const secs=()=>[...new Set(all.filter(x=>x[6]===2).map(x=>x[5]).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'tr'));
  pn.innerHTML=`<input id="dwq" placeholder="${L('Hisse ara: kod ya da ad','Search: symbol or name')}" autocapitalize="characters" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="search"><div class="chips" id="dwsec"></div><div id="dwlist" class="dwlist"></div>`;
  const q=$('#dwq'),lst=$('#dwlist'),sc=$('#dwsec');
  const chips=()=>{sc.innerHTML=[['',L('Tüm piyasa','Whole market')],['__u',L('Ana liste','Main list')],['ETF','ETF'],...secs().filter(x=>x!=='ETF').map(x=>[x,x])].map(([k,l])=>`<button class="chip${k===fs?' on':''}" data-sec="${esc(k)}">${esc(l)}</button>`).join('');
    sc.querySelectorAll('[data-sec]').forEach(b=>b.onclick=()=>{fs=b.dataset.sec;store.set('dwSec',fs);chips();fill()})};
  const fill=()=>{const v=(q.value||'').trim().toUpperCase(),R=all.filter(x=>(!fs||(fs==='__u'?x[6]===2:x[5]===fs))&&(!v||x[0].startsWith(v)||(x[1]||'').toUpperCase().includes(v)));
    if(v)R.sort((a,b)=>(b[0]===v)-(a[0]===v)||(b[0].startsWith(v)-a[0].startsWith(v))||(a[0]<b[0]?-1:1));const N=R.length,show=R.slice(0,150);
    lst.innerHTML=`<div class="note" style="margin:0 0 4px">${N.toLocaleString(LOC)} ${L('sembol','symbols')}${ALLX?'':L(' · tüm piyasa yükleniyor…',' · loading whole market…')}${N>150?L(' · ilk 150 gösteriliyor, aramayı daralt',' · showing first 150, narrow the search'):''}</div>`+(show.map(x=>`<button class="pkr" data-pk="${esc(x[0])}"><b>${esc(x[0])}</b><span>${esc(x[1]||'')}</span><i>${x[6]===0?L('analiz yok','no analysis'):esc(x[5]||'')}</i></button>`).join('')||(v?`<button class="pkr" data-pk="${esc(v.replace(/[^A-Z0-9.\-]/g,''))}"><b>${esc(v)}</b><span>${L('listede yok, yine de aç','not in the list, open anyway')}</span><i></i></button>`:''));
    lst.querySelectorAll('[data-pk]').forEach(b=>b.onclick=()=>{store.set(DWK,b.dataset.pk);store.set('dwAlgo',false);DW.tool=null;render(true)})};
  q.oninput=fill;chips();fill();if(!ALLX)allxLoad().then(()=>{if($('#dwlist')===lst){build();chips();fill()}})}
function dwInit(){{const b=$('#dwtv');if(b)b.onclick=()=>tvAc(store.get(DWK,MK==='bist'?'THYAO.IS':MK==='kripto'?'BTC-USD':'QQQ'),store.get('dwTF','d'))}
  $('#dwpick').onclick=()=>{const pn=$('#dwpanel');pn.hidden=!pn.hidden;if(!pn.hidden){dwPanel();pn.scrollIntoView({block:'nearest'})}};
  $('#dwrun').onclick=()=>{const on=!store.get('dwAlgo',false),EN=dwEN(),b=$('#dwrun');store.set('dwAlgo',on);b.classList.toggle('sec',on);b.textContent=on?(EN?'Hide the algorithm analysis':'Algoritma analizini gizle'):(EN?'⚡ Run technical analysis':'⚡ Teknik analiz yap');dwOpen().then(()=>{if(on&&$('#dwnow'))$('#dwnow').scrollIntoView({block:'nearest',behavior:'smooth'})})};
  document.querySelectorAll('#dwtf button').forEach(b=>b.onclick=()=>{store.set('dwTF',b.dataset.tf);document.querySelectorAll('#dwtf button').forEach(x=>x.classList.toggle('on',x===b));DW.pts=[];dwOpen()});
  document.querySelectorAll('#dwtools button').forEach(b=>b.onclick=()=>{DW.tool=DW.tool===b.dataset.tool?null:b.dataset.tool;DW.pts=[];DW.hover=null;DW.sel=-1;dwBar();dwHint();dwDraw(true)});
  const svg=$('#dwsvg'),wrap=$('#dwwrap'),pos=e=>{const r=svg.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
  svg.addEventListener('pointerdown',e=>{if(!DW.cs)return;const [x,y]=pos(e);
    if(DW.tool){e.preventDefault();try{svg.setPointerCapture(e.pointerId)}catch(_){ }DW.down=[x,y];DW.hover=dwPt(x,y);return}
    const tg=e.target,hd=tg.getAttribute&&tg.getAttribute('data-h'),si=tg.getAttribute&&tg.getAttribute('data-i');
    if(hd){const a=hd.split(':').map(Number);DW.sel=a[0];DW.drag={k:'pt',i:a[0],j:a[1]}}
    else if(si!=null){const i=+si;DW.sel=i;DW.drag={k:'mv',i,x0:x,y0:y,lg0:chartObj.timeScale().coordinateToLogical(x),p0:DW.cs.coordinateToPrice(y),orig:JSON.parse(JSON.stringify(DW.shapes[i].pts)),moved:false}}
    else return;
    e.preventDefault();e.stopPropagation();wrap.classList.add('dragging');try{svg.setPointerCapture(e.pointerId)}catch(_){ }dwBar();dwHint();dwDraw(true)});
  svg.addEventListener('pointermove',e=>{if(!DW.cs)return;const [x,y]=pos(e);
    if(DW.drag){const d=DW.drag,s=DW.shapes[d.i];if(!s)return;
      if(d.k==='pt'){const p=dwPt(x,y);if(p){s.pts[d.j]=p;dwDraw(true)}}
      else{if(!d.moved&&Math.hypot(x-d.x0,y-d.y0)<6)return;d.moved=true;const lg=chartObj.timeScale().coordinateToLogical(x),p=DW.cs.coordinateToPrice(y);if(lg==null||p==null||d.lg0==null||d.p0==null)return;const dl=lg-d.lg0,dp=p-d.p0;s.pts=d.orig.map(q=>({t:dwTm(dwLg(q.t)+dl),p:q.p+dp}));dwDraw(true)}
      return}
    if(!DW.tool)return;if(e.pointerType!=='mouse'&&!DW.down)return;DW.hover=dwPt(x,y)});
  const up=e=>{if(!DW.cs)return;
    if(DW.drag){DW.drag=null;wrap.classList.remove('dragging');dwSave();dwDraw(true);return}
    if(!DW.tool||!DW.down)return;const [x,y]=pos(e),d0=DW.down;DW.down=null;const need=DWH[DW.tool].length,p=dwPt(x,y);if(!p)return;
    if(!DW.pts.length&&need>=2&&Math.hypot(x-d0[0],y-d0[1])>28){const a=dwPt(d0[0],d0[1]);if(a)DW.pts.push(a)}
    DW.pts.push(p);DW.hover=null;if(DW.pts.length>=need){DW.shapes.push({type:DW.tool,pts:DW.pts});DW.pts=[];dwSave()}dwHint();dwDraw(true)};
  svg.addEventListener('pointerup',up);svg.addEventListener('pointercancel',()=>{DW.down=null;DW.hover=null;if(DW.drag){DW.drag=null;wrap.classList.remove('dragging');dwSave()}});
  dwBar();dwHint();dwOpen()}
// ---------- backtest raporu ----------
let RPH=null;
function rpHTML(){const EN=(typeof LANG!=='undefined'&&LANG==='en');return `<button class="back" id="rpb">‹ ${EN?'Back':'Geri'}</button>${EN?'<p class="note" style="margin-top:0">This report is available in Turkish only.</p>':''}<div class="rp" id="rp">${RPH||'<div class="empty">…</div>'}</div>`}
async function rpLoad(){const b=$('#rpb');if(b)b.onclick=()=>go('home');if(RPH)return;try{const r=await fetch('rapor.html?'+APPV);if(!r.ok)throw 0;RPH=await r.text();if(view==='rapor'&&$('#rp')){$('#rp').innerHTML=RPH;const sy=store.get('sy',null);if(sy&&sy.v==='rapor'&&sy.y>0)setTimeout(()=>window.scrollTo(0,sy.y),150)}}catch(e){if($('#rp'))$('#rp').innerHTML='<div class="empty">Rapor yüklenemedi.</div>'}}
// ---------- portföy ----------
const KIND={gunluk:'Günlük trade',haftalik:'Haftalık trade',aylik:'Aylık trade',uzun:'Uzun vade',serbest:'Serbest'};
const PF=()=>store.get('pf',[]),PFK=()=>store.get('pfk',[]),PFAL=()=>store.get('pfal',[]);  // açık pozisyonlar · kapananlar · fiyat alarmları
let pfEdit=null;
const num=v=>{if(v==null)return null;const x=parseFloat(String(v).replace(/\s/g,'').replace(',','.'));return isNaN(x)?null:x};
const nv=v=>v==null?'':String(+(+v).toFixed(Math.abs(v)<5?4:2)).replace('.',',');
function suggest(t,kind){const r=ALL[t],win=s=>s&&{side:s.side,stop:s.stop,t1:s.t1,t2:s.t2,zones:[],src:WIN[kind]?.t+' kurulumu'};
  const inWin=w=>{const d=S.trades[w];return [...d.long,...d.short,...d.etf].find(x=>x.t===t)};
  const m=S.longterm.members.find(x=>x.t===t);
  const lt=()=>m?{side:'LONG',stop:m.stop,t1:m.targets[0]??null,t2:m.targets[1]??null,zones:m.zones.map(z=>z[0]).slice(0,3),src:'Uzun vade listesi'}
    :r&&r.buys&&r.buys.length?{side:'LONG',stop:r.stop,t1:r.sells?.[0]?.[0]??null,t2:r.sells?.[1]?.[0]??null,zones:r.buys.map(x=>x[0]).slice(0,3),src:'Günlük analiz: kademeli alım/satış'}:null;
  if(WIN[kind]){const s=inWin(kind);if(s)return{...win(s),src:WIN[kind].t+' kurulumu'}}
  if(kind==='uzun'){const o=lt();if(o)return o}
  for(const w of ['gunluk','haftalik','aylik']){const s=inWin(w);if(s)return{side:s.side,stop:s.stop,t1:s.t1,t2:s.t2,zones:[],src:WIN[w].t+' kurulumu'}}
  if(r&&r.swing)return{side:r.swing.side,stop:r.swing.stop,t1:r.swing.t1,t2:r.swing.t2,zones:[],src:'Günlük swing'};
  return lt()}
function guessKind(t){if(detail?.kind==='trade'&&detail.t===t)return detail.w;if(S.longterm.members.some(m=>m.t===t))return'uzun';
  for(const w of ['gunluk','haftalik','aylik']){const d=S.trades[w];if([...d.long,...d.short,...d.etf].some(x=>x.t===t))return w}return'serbest'}
function pfNew(t,kind){t=(t||'').toUpperCase();kind=kind||(t?guessKind(t):'serbest');const sg=t?suggest(t,kind):null;
  pfEdit={id:null,t,kind,side:sg?.side||'LONG',entry:t?price(t):null,qty:null,date:new Date().toISOString().slice(0,10),stop:sg?.stop??null,t1:sg?.t1??null,t2:sg?.t2??null,zones:sg?.zones||[],note:'',src:sg?.src||''};go('pfedit')}
function pfOpen(id){const x=PF().find(p=>p.id===id);if(!x)return;pfEdit={...x,zones:[...(x.zones||[])]};go('pfedit')}
function pfLevels(x){const L=x.side!=='SHORT',o=[];
  if(x.stop!=null)o.push(['stop','Stop',x.stop,!L]);
  if(x.t1!=null)o.push(['t1','Hedef 1',x.t1,L]);if(x.t2!=null)o.push(['t2','Hedef 2',x.t2,L]);
  (x.zones||[]).forEach((z,i)=>{if(z!=null)o.push(['a'+i,`Alım noktası A${i+1}`,z,!L])});return o}
// Portföy takibi: motor her hisse için ortak analizi üretir; telefon bunu kullanıcının kendi giriş fiyatı, tarihi ve stopuyla birleştirir.
// R = giriş ile İLK stop arası mesafe (stop0). Süre: SURE_IG (günlük 3 / haftalık 10 / aylık 40 işlem günü), sınamalarla aynı.
const LONGC=['SWING LONG','ALIM BÖLGESİNDE','TEKNİK OLUMLU'],SHORTC=['SWING SHORT','ZAYIF / BEKLE'];
function pfGun(x){if(!x.date)return null;return Math.max(0,isG(x.date,new Date())-1)}
function pfAnaliz(x){const r=ALL[x.t];if(!r)return{txt:'',zayif:false};const L=x.side!=='SHORT',w=x.kind,d=S&&S.trades&&S.trades[w],ins=d?[...(d.long||[]),...(d.short||[]),...(d.etf||[])].find(s=>s.t===x.t):null;
  const tr=r.wtrend==='↑'?'trend yukarı':r.wtrend==='↓'?'trend aşağı':'trend yatay',zayif=L?(SHORTC.includes(r.cls)||r.wtrend==='↓'):(LONGC.includes(r.cls)||r.wtrend==='↑');
  const ls=WIN[w]?(ins?(ins.side===x.side?'kurulum hâlâ listede, aynı yönde':'listede ters yönde kurulum var'):'kurulum bugün listede yok'):'';
  return{txt:[tr,ls,zayif?'analiz pozisyonun tersine döndü':(ls&&!ins?'analiz bozulmadı':'')].filter(Boolean).join(', '),zayif,ins}}
function pfGuide(x,p){const L=x.side!=='SHORT',E=x.entry,S0=x.stop0??x.stop,be=(lv,up)=>lv!=null&&(up?p>=lv:p<=lv),d=lv=>`%${Math.abs((lv/p-1)*100).toFixed(1).replace('.',',')}`,
    R=E!=null&&S0!=null?Math.abs(E-S0):null,r=R?((L?p-E:E-p)/R):null,rs=r==null?'':`${r>=0?'+':'−'}${Math.abs(r).toFixed(1).replace('.',',')}R, `,pc=E?(v=>`${v<0?'−':''}%${Math.abs(v).toFixed(1).replace('.',',')}`)((L?p/E-1:E/p-1)*100):'',
    N=SURE_IG[x.kind],g=pfGun(x),A=pfAnaliz(x),an=A.txt,ra=ALL[x.t],o=(a,why,c,ns)=>({a,why,c,ns,an,gun:N&&g!=null?`${Math.min(g,N)}/${N}. gün`:''});
  const better=v=>v!=null&&x.stop!=null&&(L?v>x.stop*1.001&&v<p:v<x.stop*0.999&&v>p);
  if(be(x.stop,!L))return o('STOP',`Stop ${fmt(x.stop)} ${L?'altında':'üstünde'}: pozisyonu kapat.`,R_);
  if(be(x.t2,L))return o('HEDEF 2',`H2 ${fmt(x.t2)} görüldü: kalan pozisyonu kapat.`,G);
  const h1=be(x.t1,L)||(x.hit&&x.hit.t1);
  if(h1){const ns=E!=null&&better(E)?E:null;return o('HEDEF 1',`H1 ${fmt(x.t1)} görüldü: yarısını sat, stopu girişe çek${ns?` (${fmt(E)})`:' (stop zaten girişte ya da üstünde)'}. Kalan için hedef H2 ${fmt(x.t2)}.`,G,ns)}
  const z=(x.zones||[]).filter(v=>v!=null);let k=-1;z.forEach((a,i)=>{if(L?p<=a*1.005:p>=a*0.995)k=i});
  if(k>=0)return o(`ALIM NOKTASI A${k+1}`,`A${k+1} ${fmt(z[k])} seviyesinde: kademe ekle.`,G);
  if(N&&g!=null&&g>=N){const T=S&&S.sure_sonu,kar=r!=null&&r>0,uz=T&&T.kural==='stop_giris_uzat';   // Motor-ABD süre sonu sınaması (S.sure_sonu)
    const ns=kar&&uz&&E!=null&&better(E)?E:null,h=`${N} işlem günü doldu${r!=null?` (${rs}${pc})`:''}.`;
    if(!T||!T.metin)return o('SÜRE DOLDU',`${h} Sınamada bu noktada işlem kapatılıyor. Kârdayken “stopu girişe çekip tut” ve “yarısını sat” seçenekleri sınanıyor; sonuç gelince burada gösterilecek.`,'var(--o)');
    if(kar)return o('SÜRE DOLDU',`${h} ${T.metin}${ns?` Yeni stop önerisi: ${fmt(E)} (giriş, eski ${fmt(x.stop)}).`:''}`,'var(--o)',ns);
    return o('SÜRE DOLDU',`${h} Kârda değil: sınamada bu noktada işlem kapatılıyor; süreyi uzatmak yalnız kârdaki işlemler için sınandı.`,'var(--o)')}
  if(r!=null&&r>=0.5){const sup=L&&ra&&ra.stop!=null?ra.stop:null,cand=r>=1?(L?Math.max(E,sup&&sup<p?sup:-Infinity):E):(sup&&sup<p?sup:null),ns=better(cand)?cand:null;
    const h=x.t1!=null?` H1’e ${d(x.t1)} kaldı.`:'';
    if(ns)return o('STOPU YUKARI ÇEK'.replace('YUKARI',L?'YUKARI':'AŞAĞI'),`Kârda (${rs}${pc}).${h} Yeni stop önerisi: ${fmt(ns)} (${ns===E?'giriş':'bugünkü destek'}, eski ${fmt(x.stop)}).`,G,ns);
    return o('TUT',`Kârda (${rs}${pc}).${h} Stop ${fmt(x.stop)} yerinde kalsın.`,Gr)}
  if(A.zayif&&r!=null&&r<0.5)return o('DİKKAT',`${r>=0?'Az kârda':'Zararda'} (${rs}${pc}) ve analiz döndü: stopu bekleme, küçültmeyi ya da kapatmayı düşün. Stop ${fmt(x.stop)} (${d(x.stop)}).`,'var(--o)');
  if(r!=null&&r<0)return o('TUT',`${r>-0.5?'Hafif zararda':'Zararda, stopa yakın'} (${rs}${pc}). Stop ${fmt(x.stop)}’e ${d(x.stop)} kaldı. Stopu ${L?'aşağı':'yukarı'} çekme; plan geçerli.`,Gr);
  const parts=[];if(z.length)parts.push(`A1 ${fmt(z[0])} (${d(z[0])})`);if(x.t1!=null)parts.push(`H1 ${fmt(x.t1)} (${d(x.t1)})`);if(x.stop!=null)parts.push(`stop ${fmt(x.stop)} (${d(x.stop)})`);
  return o('TUT',(r!=null?`Az kârda (${rs}${pc}). `:'')+(parts.join(' · ')||'Seviye girilmemiş: düzenleyip stop/hedef ekle.'),Gr)}
// Seviyenin kullanıcının KENDİ alış fiyatına göre kâr/zarar oranı (SHORT'ta ters): " +%4,6"
function pfKp(x,v){if(!x.entry||v==null)return'';const k=(x.side==='SHORT'?1-v/x.entry:v/x.entry-1)*100;return ` <small class="${k>=0?'up':'dn'}">${k>=0?'+':'−'}%${Math.abs(k).toFixed(1).replace('.',',')}</small>`}
function pfStatus(x,p){const g=pfGuide(x,p);return[g.a,g.why,g.c]}
function pfCheck(t,p){if(!p)return;const L=PF();let ch=false;
  L.filter(x=>x.t===t).forEach(x=>{x.hit=x.hit||{};pfLevels(x).forEach(([k,lab,lv,up])=>{const reached=up?p>=lv:p<=lv;
    if(reached&&!x.hit[k]){x.hit[k]=Date.now();ch=true;if(store.get('notif',true)){const pl=x.entry?((p/x.entry-1)*100*(x.side==='SHORT'?-1:1)):null;
      notify(`${t} · ${lab}`,`${t} ${lab.toLowerCase()} ${fmt(lv)} seviyesine geldi (şimdi ${fmt(p)})${pl!=null?` · K/Z ${pl>0?'+':''}${pl.toFixed(1).replace('.',',')}%`:''} · ${KIND[x.kind]||''}`,x.id+k)}}
    else if(!reached&&x.hit[k]&&Math.abs(p/lv-1)>0.015){delete x.hit[k];ch=true}})});  // seviyeden %1,5 uzaklaşınca yeniden kurulur
  if(ch)store.set('pf',L);
  const A=PFAL();let ca=false;A.filter(a=>a.t===t).forEach(a=>{const up=a.yon!=='alt',reached=up?p>=a.p:p<=a.p;
    if(reached&&!a.hit){a.hit=Date.now();ca=true;if(store.get('notif',true))notify(`${pfAd(t)} · Fiyat alarmı`,`${pfAd(t)} ${fmt(a.p)} ${up?'üstüne çıktı':'altına indi'} (şimdi ${fmt(p)})`,'al'+a.id)}
    else if(!reached&&a.hit&&Math.abs(p/a.p-1)>0.015){delete a.hit;ca=true}});
  if(ca)store.set('pfal',A)}
function pfHTML(){return `<h2>Portföy <small>giriş fiyatın · canlı K/Z · bildirim</small></h2><div id="pfl">${pfListHTML()}</div><button class="btn" id="pfnew">＋ Pozisyon ekle</button>${pfAlHTML()}${pfClosedHTML()}
  <h2>Yedek</h2><div class="card"><div class="note">Pozisyonlar, kapananlar ve alarmlar yalnız bu telefonda saklanır. Telefon değiştirmeden ya da tarayıcı verisini silmeden önce yedeği indir.</div><div class="grid2"><button class="btn sec" id="pfexp">Yedeği indir</button><button class="btn sec" id="pfimp">Yedeği yükle</button></div><input type="file" id="pfimpf" accept="application/json,.json" style="display:none"></div>
  <p class="note">Bildirim gelir: stop, Hedef 1, Hedef 2, (uzun vade) A1–A3 alım noktaları ve fiyat alarmlarına gelindiğinde. Uygulama kapalıyken de bildirim ve gün sonu özeti için Ayarlar → “Uygulama kapalıyken bildirim”. Yatırım tavsiyesi değildir.</p>`}
function pfAlHTML(){const A=PFAL().filter(a=>MK==='genel'||pzT(a.t)===MK);
  return `<h2>Fiyat alarmları <small>pozisyondan bağımsız</small></h2><div class="card">${A.map(a=>{const p=price(a.t);return `<div class="lv"><span><b>${esc(pfAd(a.t))}</b>${pzTag(a.t)} ${a.yon==='alt'?'↓ altına inerse':'↑ üstüne çıkarsa'} <b>${fmt(a.p)}</b>${p?` <small class="mt">şimdi ${fmt(p)} · ${pct((a.p/p-1)*100,1)}</small>`:''}${a.hit?' <small class="mt">· tetiklendi</small>':''}</span><span><button class="btn sec" data-aldel="${esc(a.id)}" style="width:auto;margin:0;padding:2px 10px;color:var(--r)">✕</button></span></div>`}).join('')||'<div class="note">Alarm yok.</div>'}
  <div class="grid2"><div><label>Hisse</label><input id="al_t" list="tklist2" autocapitalize="characters" autocomplete="off" autocorrect="off" spellcheck="false" placeholder="${MK==='bist'?'ör. THYAO':MK==='kripto'?'ör. BTC':'ör. NVDA'}"><datalist id="tklist2">${Object.keys(ALL).map(t=>`<option value="${esc(t)}">`).join('')}</datalist></div><div><label>Fiyat</label><input id="al_p" inputmode="decimal" autocomplete="off"></div></div>
  <div class="note">Yön kendiliğinden seçilir: fiyat şimdikinden yüksekse “üstüne çıkarsa”, düşükse “altına inerse”.</div><button class="btn sec" id="aladd">＋ Alarm ekle</button></div>`}
function pfClosedHTML(){const K=PFK().filter(x=>MK==='genel'||pzT(x.t)===MK);if(!K.length)return'';const T={};
  const rows=K.slice().reverse().map(x=>{const sg=x.side==='SHORT'?-1:1,r=(x.exit/x.entry-1)*100*sg,pl=x.qty?(x.exit-x.entry)*x.qty*sg:null,cu=pfCur(x.t);if(pl!=null){const k=T[cu]=T[cu]||{pl:0,cost:0};k.pl+=pl;k.cost+=x.entry*x.qty}
    return `<div class="lv"><span><b>${esc(pfAd(x.t))}</b>${pzTag(x.t)} <small class="mt">${x.side==='SHORT'?'SHORT · ':''}${x.qty?nv(x.qty)+' adet · ':''}${fmt(x.entry)} → ${fmt(x.exit)} · ${esc((x.exitDate||'').split('-').reverse().join('.'))}</small></span><span><b class="${r>=0?'up':'dn'}">${pct(r,1)}</b>${pl!=null?` <small class="${pl>=0?'up':'dn'}">${pl>=0?'+':''}${fmt(pl)} ${cu}</small>`:''} <button class="btn sec" data-pkdel="${esc(x.id)}" style="width:auto;margin:0;padding:2px 8px;color:var(--mt,inherit)">✕</button></span></div>`}).join('');
  const W=K.filter(x=>(x.exit-x.entry)*(x.side==='SHORT'?-1:1)>0).length;
  return `<h2>Kapanan pozisyonlar <small>${K.length} işlem · kazanan %${Math.round(W/K.length*100)}</small></h2>${Object.entries(T).map(([cu,k])=>`<div class="grid2" style="margin-bottom:10px"><div class="kpi"><small>Gerçekleşen K/Z ${cu}</small><b class="${k.pl>=0?'up':'dn'}">${k.pl>=0?'+':''}${fmt(k.pl)}</b></div><div class="kpi"><small>Maliyete göre</small><b>${pct(k.pl/k.cost*100,1)}</b></div></div>`).join('')}<div class="card">${rows}</div>`}
const pfCur=t=>pzT(t)==='bist'?'₺':'$',pfAd=t=>String(t).replace(/\.IS$|\d*-USD$/,'');
// Pazar adı cümle içinde (dile göre): "Kripto portföyünde…" / "Crypto portfolio…"
const pfPzAd=k=>((typeof LANG!=='undefined'&&LANG==='en')?{abd:'US',bist:'BIST',kripto:'Crypto'}:{abd:'ABD',bist:'BIST',kripto:'Kripto'})[k]||k;
function pfListHTML(){const A=PF(),L=A.filter(x=>MK==='genel'||pzT(x.t)===MK);if(!L.length)return `<div class="empty">${MK==='genel'?'Henüz pozisyon yok.':pfPzAd(MK)+' portföyünde pozisyon yok.'}<br>Bir hisse sayfasında “Portföye ekle”ye bas ya da aşağıdan ekle.${A.length>L.length?`<br><small>Diğer piyasalardaki ${A.length-L.length} pozisyonun o piyasanın sekmesinde ve Genel’de görünür.</small>`:''}</div>`;
  const T={};const rows=L.map(x=>{const cu=pfCur(x.t),K=T[cu]=T[cu]||{cost:0,val:0};const p=price(x.t,ALL[x.t]?.close??x.entry),sg=x.side==='SHORT'?-1:1,GD=pfGuide(x,p),[a,why,c]=[GD.a,GD.why,GD.c],plp=x.entry?(p/x.entry-1)*100*sg:null,pl=x.qty&&x.entry?(p-x.entry)*x.qty*sg:null;
    if(x.qty&&x.entry){K.cost+=x.entry*x.qty;K.val+=x.entry*x.qty+pl}
    return `<div class="row pf" data-pf="${esc(x.id)}"><div class="tk"><b>${esc(pfAd(x.t))}</b>${pzTag(x.t)}<span class="side ${x.side==='SHORT'?'S':'L'}">${x.side==='SHORT'?'SHORT':'LONG'}</span><small>${esc(KIND[x.kind]||'')}${GD.gun?' · '+GD.gun:''}</small><small>${x.qty?nv(x.qty)+' adet · ':''}@ ${fmt(x.entry)}</small></div>
    <div class="mid"><div class="act">${rz(a)}</div></div>
    <div class="px"><b>${fmt(p)}</b><small>${pct(plp)}</small>${pl!=null?`<small class="${pl>=0?'up':'dn'}">${pl>=0?'+':''}${fmt(pl)} ${cu}</small>`:''}</div>
    <div class="why full" style="-webkit-line-clamp:8">${esc(why)}${GD.an?`<br><span class="mt">Analiz bugün: ${esc(GD.an)}</span>`:''}</div>
    <div class="lvls full"><span>Stop <b>${fmt(x.stop)}</b>${pfKp(x,x.stop)}</span><span>H1 <b>${fmt(x.t1)}</b>${pfKp(x,x.t1)}</span><span>H2 <b>${fmt(x.t2)}</b>${pfKp(x,x.t2)}</span>${(x.zones||[]).map((z,i)=>z==null?'':`<span>A${i+1} <b>${fmt(z)}</b></span>`).join('')}</div></div>`}).join('');
  return Object.entries(T).filter(([c,k])=>k.cost).map(([cu,{cost,val}])=>`<div class="grid2" style="margin-bottom:10px"><div class="kpi"><small>Maliyet ${cu}</small><b>${fmt(cost)}</b></div><div class="kpi"><small>Güncel değer ${cu}</small><b>${fmt(val)}</b></div><div class="kpi"><small>Kâr/zarar ${cu}</small><b class="${val>=cost?'up':'dn'}">${val>=cost?'+':''}${fmt(val-cost)}</b></div><div class="kpi"><small>Kâr/zarar %</small><b>${pct((val/cost-1)*100)}</b></div></div>`).join('')+rows}
function pfFormHTML(){const x=pfEdit||{},f=(id,lab,v,ph='')=>`<div><label>${lab}</label><input id="${id}" inputmode="decimal" autocomplete="off" value="${esc(nv(v))}" placeholder="${ph}"></div>`;
  return `<button class="back" id="pfback">‹ Portföy</button><h2>${x.id?'Pozisyonu düzenle':'Portföye ekle'}</h2>
  <div class="card"><label>Hisse</label><input id="f_t" list="tklist" value="${esc(x.t||'')}" placeholder="${MK==='bist'?'ör. THYAO':MK==='kripto'?'ör. BTC':'ör. NVDA'}" autocapitalize="characters" autocomplete="off" autocorrect="off" spellcheck="false"><datalist id="tklist">${Object.keys(ALL).map(t=>`<option value="${esc(t)}">`).join('')}</datalist>
  <div class="grid2"><div><label>Yön</label><select id="f_side"><option value="LONG" ${x.side!=='SHORT'?'selected':''}>Long (alış)</option><option value="SHORT" ${x.side==='SHORT'?'selected':''}>Short (açığa satış)</option></select></div>
  <div><label>Pencere</label><select id="f_kind">${Object.entries(KIND).map(([k,l])=>`<option value="${k}" ${k===x.kind?'selected':''}>${l}</option>`).join('')}</select></div>
  ${f('f_entry','Giriş fiyatı',x.entry)}${f('f_qty','Adet',x.qty,'isteğe bağlı')}</div>
  <label>Tarih</label><input id="f_date" type="date" value="${esc(x.date||'')}"></div>
  <div class="card"><b>Bildirim seviyeleri</b><div class="note" style="margin:4px 0 6px">${x.src?'Öneri kaynağı: '+esc(x.src)+'. ':''}Boş bıraktığın seviye için bildirim gelmez.</div>
  <div class="grid2">${f('f_stop','Stop',x.stop)}${f('f_t1','Hedef 1',x.t1)}${f('f_t2','Hedef 2',x.t2)}<div></div>${f('f_a0','Alım noktası A1',x.zones?.[0],'uzun vade')}${f('f_a1','Alım noktası A2',x.zones?.[1],'uzun vade')}${f('f_a2','Alım noktası A3',x.zones?.[2],'uzun vade')}</div>
  ${x.id&&x.entry!=null?(()=>{const g=pfGuide(x,price(x.t,x.entry));return g.ns!=null?`<div class="note" style="margin:6px 0">Takip önerisi: stop ${fmt(g.ns)} (${esc(g.a.toLocaleLowerCase('tr-TR'))}).</div><button class="btn sec" id="pfns" data-ns="${g.ns}">Önerilen stopu yaz</button>`:''})():''}<button class="btn sec" id="pfsug">Analizden seviyeleri doldur</button></div>
  <label>Not</label><input id="f_note" value="${esc(x.note||'')}" placeholder="isteğe bağlı">
  ${x.id?`<div class="card"><b>Kademe ekle</b><div class="note" style="margin:4px 0 6px">Aynı hisseden yeniden aldıysan gir: giriş fiyatı ağırlıklı ortalama maliyete, adet toplama güncellenir.${(x.lots||[]).length?' Kademeler: '+x.lots.map(l=>`${nv(l.q)} @ ${fmt(l.p)}`).join(' · '):''}</div><div class="grid2">${f('f_lp','Fiyat',null)}${f('f_lq','Adet',null)}</div><button class="btn sec" id="pflot">Kademeyi ekle</button></div>
  <div class="card"><b>Pozisyonu kapat</b><div class="note" style="margin:4px 0 6px">Kapanan pozisyon gerçekleşen K/Z ile “Kapanan pozisyonlar”a taşınır, bildirimleri durur.</div><div class="grid2">${f('f_ex','Çıkış fiyatı',price(x.t))}<div><label>Çıkış tarihi</label><input id="f_exd" type="date" value="${new Date().toISOString().slice(0,10)}"></div></div><button class="btn sec" id="pfclose">Pozisyonu kapat</button></div>`:''}
  <button class="btn" id="pfsave">Kaydet</button>${x.id?'<button class="btn sec" id="pfstock">Hisse sayfası →</button><button class="btn sec" id="pfdel" style="color:var(--r)">Pozisyonu sil</button>':''}
  <p class="note">Ondalık için virgül veya nokta kullanabilirsin. Yatırım tavsiyesi değildir.</p>`}
const pfSym=s=>{s=s.trim().toUpperCase();if(!s||ALL[s]||/\.IS$|-USD$/.test(s))return s;if(MK==='bist')return s+'.IS';if(MK==='kripto'){const k=Object.keys(ALL).find(t=>pfAd(t)===s);return k||s+'-USD'}if(MK==='genel'){if(ALL[s+'.IS'])return s+'.IS';const k=Object.keys(ALL).find(t=>/-USD$/.test(t)&&pfAd(t)===s);if(k)return k}return s};
function pfRead(){const v=id=>$('#'+id)?.value??'';return{...pfEdit,t:pfSym(v('f_t')),side:v('f_side'),kind:v('f_kind'),entry:num(v('f_entry')),qty:num(v('f_qty')),date:v('f_date'),stop:num(v('f_stop')),t1:num(v('f_t1')),t2:num(v('f_t2')),zones:[num(v('f_a0')),num(v('f_a1')),num(v('f_a2'))].filter(z=>z!=null),note:v('f_note')}}
// Otomatik gönderim: portföy/alarm/ayar değişince, açılışta ve uygulama öne gelince; içerik değişmediyse GitHub'a gitmez.
var syncBusy=false,syncWarned=false,sHash=x=>{let h=5381;for(let i=0;i<x.length;i++)h=(h*33^x.charCodeAt(i))>>>0;return h.toString(36)};
async function syncPF(quiet){const tok=store.get('ghtok',''),topic=store.get('ntfy','');if(!tok||!topic){if(!quiet)toast('Önce ntfy konusu ve GitHub anahtarı gir');return}
  if(typeof ghSeal!=='function'){if(!quiet)toast('Şifreleme modülü yüklenemedi');return}
  const body=JSON.stringify({topic,pos:PF().map(x=>({id:x.id,t:x.t,side:x.side,kind:x.kind,entry:x.entry,qty:x.qty,stop:x.stop,t1:x.t1,t2:x.t2,zones:x.zones||[]})),al:PFAL().map(a=>({id:a.id,t:a.t,p:a.p,yon:a.yon})),ozet:store.get('ozet',true)}),hs=sHash(body+tok.slice(-6));
  if(quiet&&(hs===store.get('syncHash','')||syncBusy||!navigator.onLine))return;syncBusy=true;
  try{const h={Authorization:'Bearer '+tok,Accept:'application/vnd.github+json'};
    const kr=await fetch(`https://api.github.com/repos/${REPO}/actions/secrets/public-key`,{headers:h}),k=await kr.json();if(!k.key)throw new Error('anahtar '+kr.status);
    const r=await fetch(`https://api.github.com/repos/${REPO}/actions/secrets/PORTFOLIO`,{method:'PUT',headers:h,body:JSON.stringify({encrypted_value:ghSeal(body,k.key),key_id:k.key_id})});
    if(r.status!==201&&r.status!==204)throw new Error(String(r.status));
    store.set('syncHash',hs);store.set('syncErr','');store.set('synced',new Date().toLocaleString(LOC,{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}));if(!quiet)toast('Portföy GitHub’a gönderildi');if(view==='settings')render(true)}
  catch(e){store.set('syncErr',e.message);if(!quiet||!syncWarned){syncWarned=true;toast('Portföy GitHub’a gönderilemedi ('+e.message+'). Anahtarın Secrets yetkisini kontrol et; tekrar denenecek.')}if(view==='settings')render(true)}
  finally{syncBusy=false}}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)syncPF(true)});addEventListener('online',()=>syncPF(true));setTimeout(()=>syncPF(true),4000);  // veri yüklenemese de gönder
function bindPF(){const on=(id,f)=>{const e=$('#'+id);if(e)e.onclick=f};
  document.querySelectorAll('[data-pf]').forEach(e=>e.onclick=()=>pfOpen(e.dataset.pf));
  on('pfnew',()=>pfNew(''));on('pfback',()=>go('port'));
  on('pfsug',()=>{const d=pfRead();if(!d.t)return toast('Önce hisseyi yaz');const sg=suggest(d.t,d.kind);if(!sg)return toast('Bu hisse için analiz seviyesi yok');pfEdit={...d,side:sg.side||d.side,stop:sg.stop,t1:sg.t1,t2:sg.t2,zones:sg.zones||[],src:sg.src,entry:d.entry??price(d.t)};render(true)});
  on('pfsave',async()=>{const d=pfRead();if(!d.t)return toast('Hisse gir');if(d.entry==null)return toast('Giriş fiyatı gir');
    const L=PF(),i=L.findIndex(p=>p.id===d.id),h1=d.hit&&d.hit.t1;d.hit=h1&&d.t1===(L[i]||{}).t1?{t1:h1}:{};if(d.stop0==null||!d.id)d.stop0=d.stop;if(!d.id){d.id=Date.now().toString(36);L.push(d)}else L[i]=d;store.set('pf',L);pfEdit=null;
    if('Notification'in window&&Notification.permission==='default'){try{await Notification.requestPermission()}catch(e){}}
    toast('Kaydedildi · bildirimler açık');go('port');pfCheck(d.t,price(d.t,d.entry));syncPF(true)});
  on('pfdel',()=>{if(!pfEdit?.id)return;store.set('pf',PF().filter(p=>p.id!==pfEdit.id));pfEdit=null;toast('Silindi');go('port');syncPF(true)});
  on('pfstock',()=>{const t=pfEdit.t;openStock(t,S.longterm.members.find(m=>m.t===t))});
  const nf=$('#ntfy');if(nf)nf.onchange=()=>{store.set('ntfy',nf.value.trim());syncPF(true)};
  on('ntgen',()=>{const a=new Uint8Array(9);crypto.getRandomValues(a);store.set('ntfy','piyasa-'+[...a].map(b=>(b%36).toString(36)).join(''));render(true);syncPF(true)});
  on('nttest',async()=>{const tp=store.get('ntfy','');if(!tp)return toast('Önce konu oluştur');try{const r=await fetch('https://ntfy.sh/',{method:'POST',body:JSON.stringify({topic:tp,title:'Phantom Finance',message:'Test bildirimi: arka plan bildirimleri çalışıyor.',tags:['white_check_mark']})});toast(r.ok?'Gönderildi – ntfy uygulamasına bak':'Hata '+r.status)}catch(e){toast('Bağlantı hatası')}});
  on('sync',()=>syncPF(false));
  on('pfns',()=>{const e=$('#f_stop'),b=$('#pfns');if(e&&b){e.value=nv(+b.dataset.ns);toast('Stop yazıldı · Kaydet’e bas')}});
  on('pflot',()=>{const d=pfRead(),lp=num($('#f_lp').value),lq=num($('#f_lq').value);if(lp==null||!lq)return toast('Kademe fiyatı ve adedi gir');
    const q0=d.qty||0,lots=d.lots&&d.lots.length?d.lots:(q0&&d.entry!=null?[{p:d.entry,q:q0,d:d.date}]:[]);lots.push({p:lp,q:lq,d:new Date().toISOString().slice(0,10)});
    const Q=lots.reduce((a,l)=>a+l.q,0);pfEdit={...d,lots,qty:Q,entry:+(lots.reduce((a,l)=>a+l.p*l.q,0)/Q).toFixed(6)};render(true);toast('Kademe eklendi · Kaydet’e bas')});
  on('pfclose',()=>{const d=pfRead(),ex=num($('#f_ex').value);if(ex==null)return toast('Çıkış fiyatı gir');if(d.entry==null)return toast('Giriş fiyatı yok');
    const {hit,...c}=d;store.set('pfk',[...PFK(),{...c,exit:ex,exitDate:$('#f_exd').value||new Date().toISOString().slice(0,10)}]);store.set('pf',PF().filter(p=>p.id!==d.id));pfEdit=null;toast('Pozisyon kapatıldı');go('port');syncPF(true)});
  document.querySelectorAll('[data-pkdel]').forEach(e=>e.onclick=ev=>{ev.stopPropagation();store.set('pfk',PFK().filter(x=>x.id!==e.dataset.pkdel));toast('Kayıt silindi');render(true)});
  document.querySelectorAll('[data-aldel]').forEach(e=>e.onclick=ev=>{ev.stopPropagation();store.set('pfal',PFAL().filter(a=>a.id!==e.dataset.aldel));toast('Alarm silindi');render(true);syncPF(true)});
  on('aladd',()=>{const t=pfSym($('#al_t').value||''),v=num($('#al_p').value);if(!t||v==null)return toast('Hisse ve fiyat gir');const p=price(t);
    store.set('pfal',[...PFAL(),{id:Date.now().toString(36),t,p:v,yon:p!=null&&v<p?'alt':'ust'}]);toast(p==null?'Alarm eklendi (şimdiki fiyat bilinmiyor: üstüne çıkarsa)':'Alarm eklendi');render(true);try{resub()}catch(e){}syncPF(true)});
  on('pfexp',()=>{const b=new Blob([JSON.stringify({v:1,tarih:new Date().toISOString(),pf:PF(),pfk:PFK(),pfal:PFAL()},null,1)],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=`portfoy-yedek-${new Date().toISOString().slice(0,10)}.json`;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},1000)});
  on('pfimp',()=>$('#pfimpf')?.click());const fi=$('#pfimpf');if(fi)fi.onchange=async()=>{try{const j=JSON.parse(await fi.files[0].text());if(!Array.isArray(j.pf))throw 0;
    const mg=(a,b)=>{const ids=new Set(a.map(x=>x.id));return[...a,...(b||[]).filter(x=>x&&x.id&&!ids.has(x.id))]};
    store.set('pf',mg(PF(),j.pf));store.set('pfk',mg(PFK(),j.pfk));store.set('pfal',mg(PFAL(),j.pfal));toast('Yedek yüklendi (var olanlar korunarak birleştirildi)');render(true);syncPF(true)}catch(e){toast('Yedek dosyası okunamadı')}};}
function pfButton(){const t=detail.t,x=PF().find(p=>p.t===t),b=$('#pfa');if(!b)return;b.textContent=x?'✓ Portföyde – düzenle':'＋ Portföye ekle';
  b.onclick=()=>x?pfOpen(x.id):pfNew(t,detail.kind==='trade'?detail.w:detail.lt?'uzun':null)}
// ---------- haberler sekmesi ----------
let LIVEMKT=null,PFN={};
function nrow(x){return `<div class="nrow">${x.t?`<button class="ntk" data-t="${esc(x.t)}">${esc(x.t)}</button>`:''}<a class="news" href="${esc(safeU(x.url))}" target="_blank" rel="noopener"><b>${esc(NT(x))}</b><small>${esc(x.src||'')}${x.src&&x.ts?' · ':''}${ago(x.ts)}</small></a></div>`}
function newsViewHTML(){const f=store.get('nwf','piyasa'),N=S.news||{market:[],stocks:[]};
  const seg=`<div class="seg">${[['piyasa','Piyasa'],['hisse','Hisseler'],['port','Portföyüm']].map(([k,l])=>`<button data-nwf="${k}" class="${k===f?'on':''}">${l}</button>`).join('')}</div>`;
  let body='';
  if(f==='piyasa'){nwDot(null);if(LIVEMKT&&LIVEMKT.length)store.set('nwSeen',LIVEMKT[0].ts||0);const L=LIVEMKT||N.market||[];body=`<div class="card" style="padding:4px 14px" id="nwbox">${L.map(nrow).join('')||'<div class="note">Haber yok.</div>'}</div><div class="note">${LIVEMKT?'Finnhub (canlı) + ':''}${MK==='bist'?'Google Haberler (Borsa İstanbul, BIST 100, TCMB)':'Yahoo Finance · CNBC · MarketWatch · Google News'}</div>`;if(!LIVEMKT)liveMarket()}
  else if(f==='hisse'){const L=N.stocks||[];trTitles(L).then(ok=>{if(ok&&view==='news'&&store.get('nwf','piyasa')==='hisse')render(true)});body=`<div class="note" style="margin-top:0">İzleme ve tarama listesindeki hisselerin son 4 günlük haberleri. Hisse koduna dokun → hisse sayfası.</div><div class="card" style="padding:4px 14px">${L.map(nrow).join('')||'<div class="note">Haber yok.</div>'}</div>`}
  else{const T=[...new Set(PF().filter(x=>MK==='genel'||pzT(x.t)===MK).map(x=>x.t))];if(!T.length)body=`<div class="empty">${MK==='genel'?'Portföyün boş.':LN((MK==='kripto'?'Kripto':PZL[MK])+' portföyünde pozisyon yok.',(MK==='kripto'?'Crypto':PZL[MK])+' portfolio has no positions.')} Portföy sekmesinden hisse ekle.</div>`;
    else{const L=T.flatMap(t=>(PFN[t]||[]).map(x=>({...x,t}))).sort((a,b)=>(b.ts||0)-(a.ts||0));body=`<div class="card" style="padding:4px 14px" id="nwbox">${L.slice(0,80).map(nrow).join('')||'<div class="note">Yükleniyor…</div>'}</div>`;loadPFNews(T)}}
  return `<h2>Haberler <small>piyasa · hisseler · portföy</small></h2>${seg}${body}<p class="note">Her hissenin kendi haberleri hisse sayfasının altında da yer alır. Haberler bilgi amaçlıdır, yatırım tavsiyesi değildir.</p>`}
async function liveMarket(){const k=key();if(!k||MK==='bist'||!fhOK())return;try{const r=await fetch(`https://finnhub.io/api/v1/news?category=${MK==='kripto'?'crypto':'general'}&token=${encodeURIComponent(k)}`);if(!r.ok)return;const J=await r.json();if(!Array.isArray(J))return;
  const seen=new Set();LIVEMKT=[...J.map(x=>({title:x.headline,url:x.url,src:x.source,ts:x.datetime})),...((S.news||{}).market||[])].filter(n=>{const q=(n.title||'').slice(0,60).toLowerCase();if(!q||seen.has(q))return false;seen.add(q);return true}).sort((a,b)=>(b.ts||0)-(a.ts||0)).slice(0,60);
  const top=LIVEMKT.length?(LIVEMKT[0].ts||0):0,sn0=store.get('nwSeen',0),onNews=view==='news'&&store.get('nwf','piyasa')==='piyasa',fresh=LIVEMKT.filter(n=>(n.ts||0)>sn0);
  if(!sn0||onNews)store.set('nwSeen',top);
  else if(fresh.length){store.set('nwSeen',top);nwDot(fresh.length);trTitles(fresh.slice(0,1)).then(()=>toast(((typeof LANG!=='undefined'&&LANG==='en')?'News: ':'Haber: ')+NT(fresh[0])))}
  const rr=()=>{if(onNews&&view==='news')render(true);else if(view==='home'&&!detail&&fresh.length)render(true)};rr();if(await trTitles(LIVEMKT.slice(0,30)))rr()}catch(e){}}
let nwNew=0;function nwDot(n){nwNew=n==null?0:nwNew+n;document.querySelectorAll('#tabs button[data-v="more"],#tabs button[data-v="news"]').forEach(b=>b.classList.toggle('dot',nwNew>0))}
// portföy hisselerinin haberleri 5 dakikada bir yenilenir; yeni başlık gelirse bildirim
async function pfNewsPoll(){const k=key(),T=[...new Set(PF().map(x=>x.t))].slice(0,12);if(!k||!T.length||document.hidden)return;const to=new Date().toISOString().slice(0,10),fr=new Date(Date.now()-3*864e5).toISOString().slice(0,10),seen=store.get('pfnSeen',{});let ch=false;
  for(const t of T){if(!fhOK())break;try{const r=await fetch(`https://finnhub.io/api/v1/company-news?symbol=${encodeURIComponent(t)}&from=${fr}&to=${to}&token=${encodeURIComponent(k)}`);if(!r.ok)continue;const J=await r.json();if(!Array.isArray(J)||!J.length)continue;
      const L=J.slice(0,8).map(x=>({title:x.headline,url:x.url,src:x.source,ts:x.datetime})),top=Math.max(...L.map(x=>x.ts||0)),fresh=L.filter(x=>(x.ts||0)>(seen[t]||0));
      if(seen[t]&&fresh.length){await trTitles(fresh.slice(0,1));notify(t+((typeof LANG!=='undefined'&&LANG==='en')?': news':': yeni haber'),NT(fresh[0]),'nw'+t);nwDot(fresh.length)}
      if(top>(seen[t]||0)){seen[t]=top;ch=true}
      const sn=new Set();PFN[t]=[...L,...(PFN[t]||[])].filter(n=>{const q=(n.title||'').slice(0,60).toLowerCase();if(!q||sn.has(q))return false;sn.add(q);return true}).sort((a,b)=>(b.ts||0)-(a.ts||0)).slice(0,10)}catch(e){}}
  if(ch)store.set('pfnSeen',seen);if(view==='news'&&store.get('nwf','piyasa')==='port')render(true)}
setInterval(()=>{if(!document.hidden&&S&&key())liveMarket()},60000);setInterval(pfNewsPoll,300000);setTimeout(()=>{if(S&&key()){liveMarket();pfNewsPoll()}},4000);
async function loadPFNews(T){const todo=T.filter(t=>!PFN[t]);if(!todo.length)return;const k=key(),to=new Date().toISOString().slice(0,10),fr=new Date(Date.now()-7*864e5).toISOString().slice(0,10);
  await Promise.all(todo.slice(0,20).map(async t=>{let L=[];try{const r=await fetch(`${DBT(t)}t/${encodeURIComponent(t)}.json?`+S.built);if(r.ok)L=(await r.json()).news||[]}catch(e){}
    if(k){try{const r=await fetch(`https://finnhub.io/api/v1/company-news?symbol=${encodeURIComponent(t)}&from=${fr}&to=${to}&token=${encodeURIComponent(k)}`);if(r.ok){const J=await r.json();if(Array.isArray(J))L=[...J.slice(0,8).map(x=>({title:x.headline,url:x.url,src:x.source,ts:x.datetime})),...L]}}catch(e){}}
    const seen=new Set();PFN[t]=L.filter(n=>{const q=(n.title||'').slice(0,60).toLowerCase();if(!q||seen.has(q))return false;seen.add(q);return true}).slice(0,8)}));
  const rr=()=>{if(view==='news'&&store.get('nwf','piyasa')==='port')render(true)};rr();if(await trTitles(T.flatMap(t=>PFN[t]||[])))rr()}
// ---------- kaydırma (swipe) ----------
(function(){let x0=null,y0=0,t0=0;const V=document.getElementById('view');
  V.addEventListener('touchstart',e=>{if(detail||e.touches.length>1||e.target.closest('#chart,.chips,input,select,table,.dw,.tfb')){x0=null;return}x0=e.touches[0].clientX;y0=e.touches[0].clientY;t0=Date.now()},{passive:true});
  V.addEventListener('touchend',e=>{if(x0==null)return;const dx=e.changedTouches[0].clientX-x0,dy=e.changedTouches[0].clientY-y0;x0=null;
    if(Math.abs(dx)<70||Math.abs(dy)>Math.abs(dx)*0.6||Date.now()-t0>700)return;const d=dx<0?1:-1;
    if(LTG.includes(view)){const k=LTG.indexOf(view)+d;if(k>=0&&k<LTG.length)go(LTG[k],d)}else if(TRG.includes(view)){const k=TRG.indexOf(view)+d;if(k>=0&&k<TRG.length){store.set('swHint',store.get('swHint',0)+1);go(TRG[k],d)}}
    else if(view==='news'){const N=['piyasa','hisse','port'],k=N.indexOf(store.get('nwf','piyasa'))+d;if(k>=0&&k<N.length){store.set('nwf',N[k]);render();gecis(d>0?'sl':'sr')}}},{passive:true})})();
// ---------- tema ----------
function applyTheme(t){store.set('theme',t);let x=t;if(t==='auto')x=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';document.documentElement.dataset.theme=x;
  const m=document.querySelector('meta[name=theme-color]');if(m)m.content=x==='light'?'#FFFFFF':'#0A0A0A'}
// ---------- üyelik (kayıtlar sahibin anahtarıyla şifrelenir; yalnız sahibi okuyabilir) ----------
const GH=`https://api.github.com/repos/${REPO}`,RAW=`https://raw.githubusercontent.com/${REPO}/main/docs/`;let OWNER=null;
const ghH=()=>({Authorization:'Bearer '+store.get('ghtok',''),Accept:'application/vnd.github+json'});
async function loadOwner(){for(const u of [RAW+'owner.json?'+Math.floor(Date.now()/3e5),'owner.json?'+Date.now()]){try{const r=await fetch(u,{cache:'no-store'});if(r.ok){const j=await r.json();if(j&&j.pk){OWNER=j;return}}}catch(e){}}}
const hasSK=()=>!!store.get('ownerSK',''),isOwner=()=>hasSK()||!!store.get('ownerOK',false);
const tfetch=(u,o={},ms=8000)=>{const c=new AbortController(),t=setTimeout(()=>c.abort(),ms);return fetch(u,{...o,signal:c.signal}).finally(()=>clearTimeout(t))};
async function sendMember(rec){if(!OWNER?.pk||typeof ghSeal!=='function')return false;try{const r=await tfetch('https://ntfy.sh/',{method:'POST',body:JSON.stringify({topic:OWNER.topic,message:ghSeal(JSON.stringify(rec),OWNER.pk)})});return r.ok}catch(e){return false}}
const mHash=async e=>{const b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode((OWNER?.topic||'')+':'+String(e||'').trim().toLowerCase()));return [...new Uint8Array(b)].slice(0,8).map(x=>x.toString(16).padStart(2,'0')).join('')};
const myDid=()=>{let d=store.get('did','');if(!d){const a=new Uint8Array(12);crypto.getRandomValues(a);d=[...a].map(x=>x.toString(16).padStart(2,'0')).join('');store.set('did',d)}return d};
const davetOn=()=>!!OWNER&&OWNER.davet!==false,kodBitti=(kh,ts)=>{const t=OWNER?.kodSon?.[kh];return !!t&&(ts||new Date().toISOString())>t};
const bilinen=h=>!OWNER?.uyeler||[...(OWNER.uyeler||[]),...(OWNER.ok||[]),...Object.values(OWNER.kullanilan||{}),...Object.keys(OWNER.cihaz||{})].includes(h);
const kodSahip=kh=>OWNER?.kullanilan?.[kh],kodOk=(h,kh,ts)=>!!(davetOn()&&kh&&(OWNER.kodlar||[]).includes(kh)&&(kodSahip(kh)?true:!kodBitti(kh,ts))&&(!kodSahip(kh)||kodSahip(kh)===h));
const mSt=(h,dh,kh,ts)=>(OWNER?.ban||[]).includes(h)?'ban':(davetOn()&&kh&&kodSahip(kh)&&kodSahip(kh)!==h)?'kod':(davetOn()&&!bilinen(h)&&!kodOk(h,kh,ts))?'davetsiz':(OWNER?.onay&&!(OWNER?.ok||[]).includes(h)&&!kodOk(h,kh,ts))?'bekle':(dh&&OWNER?.tekCihaz&&OWNER?.cihaz?.[h]&&OWNER.cihaz[h]!==dh)?'cihaz':'ok';
function pingOpen(me){const d=new Date().toISOString().slice(0,10);if(store.get('mPing','')===d)return;sendMember({type:'acilis',did:myDid(),name:me.name||'',email:me.email,ts:new Date().toISOString(),dev:(navigator.platform||'')+' · '+(navigator.language||'')}).then(ok=>{if(ok)store.set('mPing',d)})}
async function gate(){const g=$('#gate');await loadOwner();
  const pend=store.get('memberPending',null);if(pend)sendMember(pend).then(ok=>{if(ok)store.set('memberPending',null)});
  if(!isOwner()&&store.get('ghtok','')){try{await ownerCheck();store.set('ownerOK',true)}catch(e){}}
  if(!OWNER?.pk||OWNER.gate===false||isOwner()){g.hidden=true;return}
  const me=store.get('member',null);if(me){let st='ok';try{st=mSt(await mHash(me.email),await mHash(myDid()),me.kod,me.ts)}catch(e){}
    if(st==='ok'){g.hidden=true;pingOpen(me);return}
    g.innerHTML=`<div class="in"><div class="logo">${$('#logo').innerHTML}</div>${st==='davetsiz'?`<h2 style="text-align:center">Davet gerekli</h2><p class="note" style="text-align:center">Bu uygulamaya yalnız davet edilenler girebilir. Uygulama sahibinden sana özel bir davet linki iste.</p><button class="btn" id="g_re">Tekrar kontrol et</button>`:st==='kod'?`<h2 style="text-align:center">Davet kodu başkasına ait</h2><p class="note" style="text-align:center">Bu davet kodu başka bir üye tarafından kullanılmış. Uygulama sahibinden yeni bir kod iste.</p><button class="btn" id="g_re">Tekrar kontrol et</button>`:st==='cihaz'?`<h2 style="text-align:center">Bu üyelik başka telefonda</h2><p class="note" style="text-align:center">Her üyelik tek telefonda kullanılabilir. Telefonunu değiştirdiysen uygulama sahibine haber ver; onaylayınca bu telefonda açılır.</p><button class="btn" id="g_re">Tekrar kontrol et</button>`:st==='ban'?`<h2 style="text-align:center">Erişimin kapatıldı</h2><p class="note" style="text-align:center">Uygulama sahibi bu hesabın erişimini kaldırdı. Yanlışlık olduğunu düşünüyorsan onunla iletişime geç.</p>`
      :`<h2 style="text-align:center">Onay bekleniyor</h2><p class="note" style="text-align:center">Merhaba ${esc((me.name||'').split(' ')[0])}, kaydın uygulama sahibine ulaştı. Onaylayınca uygulama açılır (onaydan sonra birkaç dakika sürebilir).</p><button class="btn" id="g_re">Tekrar kontrol et</button>`}
      <button class="btn sec" id="g_out">Farklı e-postayla gir</button></div>`;
    g.hidden=false;const re=$('#g_re');if(re)re.onclick=()=>gate();$('#g_out').onclick=()=>{store.set('member',null);gate()};return}
  const mode=gate.mode||'kayit',dk=store.get('davetKod',''),em=`<label>E-posta</label><input id="g_e" type="email" autocomplete="email" inputmode="email" autocapitalize="off" autocorrect="off" spellcheck="false">`;
  g.innerHTML=`<div class="in"><div class="logo">${$('#logo').innerHTML}</div><div class="tag2">ABD hisse senedi analizi · günlük / haftalık / aylık işlemler</div>
  <div class="seg"><button data-gm="kayit" class="${mode==='kayit'?'on':''}">Üye ol</button><button data-gm="giris" class="${mode==='giris'?'on':''}">Giriş yap</button><button data-gm="yonetici" class="${mode==='yonetici'?'on':''}">Yönetici</button></div>
  ${mode==='kayit'?`<label>Ad soyad</label><input id="g_n" autocomplete="name" autocapitalize="words">${em}<label>Telefon (isteğe bağlı)</label><input id="g_p" type="tel" autocomplete="tel" inputmode="tel">${davetOn()?`<label>Davet kodu</label><input id="g_k" autocomplete="off" autocapitalize="characters" autocorrect="off" spellcheck="false" placeholder="XXXX-XXXX-XXXX-XXXX" value="${esc(store.get('davetKod',''))}">`:''}
  ${dk?`<div class="note">Davetle geldin, kodun: <b>${esc(dk)}</b>. Not al; uygulamayı ana ekrana ekleyince orada yeniden isteyebilir.</div>`:''}<div class="chk" id="g_okrow"><span class="box" id="g_ok" role="checkbox" aria-checked="false"></span><span>Bilgilerimin yalnız uygulama sahibiyle paylaşılmasını kabul ediyorum. Bilgiler şifreli saklanır, başka kimse göremez.</span></div>`
  :mode==='giris'?`${em}<div class="note">Daha önce üye olduysan e-postanla giriş yap.</div>`
  :`<label>Yedek yönetici anahtarı</label><input id="g_sk" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="Üyeliği başlatırken verilen anahtar"><div class="note" style="margin:0 0 8px">ya da</div><label>GitHub anahtarı (github_pat_…)</label><input id="g_tok" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="github_pat_…"><div class="note">Uygulamanın sahibi sensen buradan girersin; üyelik ekranı sana bir daha çıkmaz.</div>`}
  <div id="g_err" class="gerr"></div><button class="btn" id="g_go">${mode==='kayit'?'Üye ol ve devam et':mode==='giris'?'Giriş yap':'Yönetici girişi'}</button><p class="note">Yatırım tavsiyesi değildir. Analizler eğitim ve bilgi amaçlıdır.</p></div>`;
  g.hidden=false;g.scrollTop=0;g.querySelectorAll('[data-gm]').forEach(b=>b.onclick=()=>{gate.mode=b.dataset.gm;gate()});
  const okr=$('#g_okrow');if(okr)okr.onclick=()=>{const b=$('#g_ok'),on=b.getAttribute('aria-checked')!=='true';b.setAttribute('aria-checked',on);b.classList.toggle('on',on);const e=$('#g_err');if(e)e.style.display='none'};
  const err=m=>{const e=$('#g_err');e.textContent=m;e.style.display=m?'block':'none'};
  $('#g_go').onclick=async()=>{const v=id=>($('#'+id)?.value||'').trim(),btn=$('#g_go');err('');
    if(mode==='yonetici'){const sk=v('g_sk'),tok=v('g_tok');if(!sk&&!tok)return err('Yedek anahtarı ya da GitHub anahtarını yapıştır.');
      btn.disabled=true;btn.textContent='Kontrol ediliyor…';
      if(sk){if(typeof dsPub==='function'&&dsPub(sk)===OWNER.pk){store.set('ownerSK',sk);store.set('ownerPK',OWNER.pk);g.hidden=true;toast('Yönetici olarak giriş yapıldı');return}
        if(!tok){btn.disabled=false;btn.textContent='Yönetici girişi';return err('Bu yedek anahtar eşleşmedi. GitHub anahtarıyla dene.')}}
      store.set('ghtok',tok);try{await ownerCheck();store.set('ownerOK',true);g.hidden=true;toast('Yönetici olarak giriş yapıldı')}catch(e){btn.disabled=false;btn.textContent='Yönetici girişi';err('Giriş olmadı: '+e.message)}return}
    const e=v('g_e').toLowerCase();if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e))return err('Geçerli bir e-posta gir (ör. ad@gmail.com).');
    if(mode==='kayit'){if(v('g_n').length<3)return err('Adını ve soyadını yaz.');if($('#g_ok').getAttribute('aria-checked')!=='true')return err('Devam etmek için onay kutusuna dokun.')}
    let kh='';if(mode==='kayit'&&davetOn()){const kd=v('g_k').toUpperCase().replace(/[^A-Z0-9]/g,'');if(!kd)return err('Davet kodunu yaz.');await loadOwner();kh=await mHash('kod:'+kd);
      if(!(OWNER.kodlar||[]).includes(kh))return err('Davet kodu geçersiz.');if(!kodSahip(kh)&&kodBitti(kh))return err('Bu davet linkinin süresi dolmuş. Yeni link iste.');if(kodSahip(kh)&&kodSahip(kh)!==await mHash(e))return err('Bu davet kodu daha önce kullanılmış.')}
    if(mode==='giris'&&davetOn()){await loadOwner();if(!bilinen(await mHash(e)))return err('Bu e-postayla kayıtlı üye yok. Davet linkinle “Üye ol”.')}
    const rec={type:mode,did:myDid(),kod:kh||undefined,name:v('g_n'),email:e,phone:v('g_p'),ts:new Date().toISOString(),dev:(navigator.platform||'')+' · '+(navigator.language||'')};
    btn.disabled=true;btn.textContent='Gönderiliyor…';const ok=await sendMember(rec);if(!ok)store.set('memberPending',rec);
    if(kh)try{await tfetch('https://ntfy.sh/',{method:'POST',body:JSON.stringify({topic:OWNER.topic,message:JSON.stringify(OWNER.kodKanit?.[kh]?{t:'kod',k:kh,p:await mHash('kanit:'+v('g_k').toUpperCase().replace(/[^A-Z0-9]/g,'')),h:await mHash(e)}:{t:'kod',c:v('g_k').toUpperCase().replace(/[^A-Z0-9]/g,''),h:await mHash(e)})})})}catch(x){}
    store.set('member',{name:rec.name,email:rec.email,ts:rec.ts,kod:kh||(store.get('member',null)||{}).kod||''});store.set('mPing',rec.ts.slice(0,10));if(mode==='kayit')store.set('davetKod','');toast(rec.name?`Hoş geldin, ${rec.name.split(' ')[0]}`:'Hoş geldin');gate()}}
async function ownerCheck(){const r=await fetch(GH,{headers:ghH()});if(!r.ok)throw new Error('GitHub '+r.status);const j=await r.json();if(!j.permissions?.admin)throw new Error('bu anahtar depo sahibine ait değil');return true}
async function ownerInit(){try{await ownerCheck();const k=dsKeyPair(),a=new Uint8Array(10);crypto.getRandomValues(a);
  const o={pk:k.pk,topic:'ds-uye-'+[...a].map(b=>(b%36).toString(36)).join(''),created:new Date().toISOString()};
  let sha;const g=await fetch(GH+'/contents/docs/owner.json',{headers:ghH()});if(g.ok)sha=(await g.json()).sha;
  const r=await fetch(GH+'/contents/docs/owner.json',{method:'PUT',headers:ghH(),body:JSON.stringify({message:'Üyelik anahtarı',content:btoa(JSON.stringify(o)),sha})});
  if(!r.ok)throw new Error('kaydedilemedi '+r.status+' (anahtara Contents: Read and write yetkisi ver)');
  store.set('ownerSK',k.sk);store.set('ownerPK',k.pk);OWNER=o;toast('Üyelik başlatıldı. Yedek anahtarı sakla!');render(true)}catch(e){toast(e.message)}}
async function ownerRestore(){const sk=($('#osk')?.value||'').trim();if(!sk)return toast('Yedek anahtarı yapıştır');await loadOwner();if(!OWNER)return toast('owner.json bulunamadı');
  if(!(typeof dsPub==='function'&&dsPub(sk)===OWNER.pk)){try{await ownerCheck()}catch(e){return toast('Anahtar eşleşmedi')}}store.set('ownerSK',sk);store.set('ownerPK',OWNER.pk);toast('Yönetici anahtarı yüklendi');render(true)}
let MEMBERS=null;
async function loadMembers(){const sk=store.get('ownerSK',''),pk=store.get('ownerPK','')||OWNER?.pk;if(!sk||!pk)return;const raw=[];
  try{const r=await fetch(RAW+'members.jsonl?'+Date.now(),{cache:'no-store'});if(r.ok)(await r.text()).split('\n').forEach(l=>{try{const j=JSON.parse(l);raw.push({id:j.id,time:j.time,c:j.c})}catch(e){}})}catch(e){}
  try{if(OWNER?.topic){const r=await fetch(`https://ntfy.sh/${OWNER.topic}/json?poll=1&since=12h`);if(r.ok)(await r.text()).split('\n').forEach(l=>{try{const j=JSON.parse(l);if(j.event==='message')raw.push({id:j.id,time:j.time,c:j.message})}catch(e){}})}}catch(e){}
  const seen=new Set(),by={};raw.forEach(x=>{if(seen.has(x.id))return;seen.add(x.id);const t=dsOpen(x.c,pk,sk);if(!t)return;let m;try{m=JSON.parse(t)}catch(e){return}
    const k=(m.email||'').toLowerCase();if(!k)return;const o=by[k]||(by[k]={email:k,name:'',phone:'',first:m.ts,last:m.ts,logins:0,dev:m.dev||'',dids:{},lastDid:'',lastDidT:''});
    if(m.name)o.name=m.name;if(m.phone)o.phone=m.phone;if(m.ts<o.first)o.first=m.ts;if(m.ts>o.last){o.last=m.ts;o.dev=m.dev||o.dev}o.logins++;if(m.kod&&!o.kod)o.kod=m.kod;if(m.did){o.dids[m.did]=1;if(m.ts>=o.lastDidT){o.lastDid=m.did;o.lastDidT=m.ts}}});
  const L=Object.values(by);for(const m of L){try{m.h=await mHash(m.email);m.dh=m.lastDid?await mHash(m.lastDid):'';m.nd=Object.keys(m.dids).length}catch(e){m.h=''}}
  const rk={bekle:0,cihaz:0,kod:0,davetsiz:0,ok:1,ban:2};MEMBERS=L.sort((a,b)=>(rk[mSt(a.h,a.dh,a.kod)]-rk[mSt(b.h,b.dh,b.kod)])||b.last.localeCompare(a.last));if(view==='settings')render(true);
  const kul={};if(false)L.slice().sort((a,b)=>a.first.localeCompare(b.first)).forEach(m=>{if(m.h&&m.kod&&(OWNER.kodlar||[]).includes(m.kod)&&!kodSahip(m.kod)&&!kul[m.kod]&&!(OWNER.ban||[]).includes(m.h))kul[m.kod]=m.h});
  const yeni=OWNER?.tekCihaz?L.filter(m=>m.h&&m.dh&&m.nd===1&&mSt(m.h,'',m.kod)==='ok'&&!OWNER.cihaz?.[m.h]):[];
  const uy=L.filter(m=>m.h&&!(OWNER?.ban||[]).includes(m.h)&&mSt(m.h,'',m.kod)!=='kod').map(m=>m.h),uyYeni=!OWNER?.uyeler||uy.some(h=>!OWNER.uyeler.includes(h));
  if(store.get('ghtok','')&&(yeni.length||Object.keys(kul).length||uyYeni)){ownerSave(o=>{o.uyeler=[...new Set([...(o.uyeler||[]),...uy])];o.cihaz=o.cihaz||{};yeni.forEach(m=>{if(!o.cihaz[m.h])o.cihaz[m.h]=m.dh});o.kullanilan=o.kullanilan||{};for(const k in kul)if(!o.kullanilan[k])o.kullanilan[k]=kul[k];return o},'Üyelik listesi').then(()=>{if(view==='settings')render(true)}).catch(()=>{})}}
async function ownerSave(f,msg){await ownerCheck();const g=await fetch(GH+'/contents/docs/owner.json',{headers:ghH()});if(!g.ok)throw new Error('owner.json okunamadı '+g.status);const j=await g.json();
  const o2=f(JSON.parse(atob(j.content.replace(/\n/g,''))));const r=await fetch(GH+'/contents/docs/owner.json',{method:'PUT',headers:ghH(),body:JSON.stringify({message:msg,content:btoa(JSON.stringify(o2)),sha:j.sha})});
  if(!r.ok)throw new Error('kaydedilemedi '+r.status);OWNER=o2;return o2}
function kodListHTML(){const now=new Date().toISOString(),son=x=>OWNER?.kodSon?.[x.h]||x.son||'';
  let K=store.get('kodlarim',[]);const K2=K.filter(x=>kodSahip(x.h)||(son(x)&&son(x)>now));if(K2.length!==K.length)store.set('kodlarim',K=K2);
  const ad=h=>{const m=(MEMBERS||[]).find(x=>x.h===h);return m?(m.name||m.email):'bir üye'},A=K.filter(x=>!kodSahip(x.h)).reverse(),U=K.filter(x=>kodSahip(x.h)).reverse();
  const dk=x=>Math.max(1,Math.ceil((new Date(son(x))-Date.now())/60e3)),tf=x=>x?new Date(x).toLocaleString(LOC,{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}):'';
  return `<details class="katla gel" data-katla="davetler" ${store.get('k_davetler',false)?'open':''}><summary><span>Davet linkleri</span><small>${A.length} aktif · ${U.length} kullanıldı</small></summary><div class="katla-ic">
  ${A.length?A.map(x=>`<div class="lv"><span><b>${esc(x.k)}</b><br><small class="mt">${dk(x)} dk geçerli</small></span><span><button class="btn sec" style="display:inline-block;width:auto;margin:0;padding:4px 12px" data-kshare="${esc(x.k)}">Paylaş</button></span></div>`).join(''):'<div class="note">Aktif davet linki yok.</div>'}
  ${U.length?`<div class="note" style="margin-top:8px">Kullanılan davetler</div>`+U.slice(0,30).map(x=>`<div class="lv"><span>${esc(ad(kodSahip(x.h)))}</span><span><small class="mt">${tf(((MEMBERS||[]).find(m=>m.h===kodSahip(x.h))||{}).first||x.ts)}</small></span></div>`).join(''):''}
  <div class="note">Süresi dolan kullanılmamış linkler kendiliğinden silinir. Liste yalnız bu telefonda görünür.</div></div></details>`}
function membersHTML(){if(!hasSK())return `<div class="note">Üyeliği başlatmak ya da üye listesini görmek için GitHub anahtarın (depo sahibi; <b>Contents: Read and write</b> yetkisi) aşağıdaki “Analizi şimdi çalıştır” alanında kayıtlı olmalı.</div>
  ${OWNER?`<label>Yedek yönetici anahtarı</label><input id="osk" placeholder="yedek anahtar"><button class="btn sec" id="orestore">Anahtarı yükle</button><div class="note">Üyelik zaten başlatılmış. Başka cihazda yönetici olmak için yedek anahtarı yapıştır.</div>`:''}
  <button class="btn sec" id="oinit">${OWNER?'Yeni anahtar oluştur (eski kayıtlar okunamaz)':'Üyeliği başlat'}</button>`;
  const L=MEMBERS;return `<div class="lv"><span>Toplam üye</span><span><b>${L?L.length:'…'}</b></span></div>
  ${L?`<div class="lv"><span>Onay bekleyen</span><span><b>${L.filter(m=>['bekle','cihaz','kod','davetsiz'].includes(mSt(m.h,m.dh,m.kod))).length}</b></span></div>`:''}
  ${L?L.map(m=>{const st=mSt(m.h,m.dh,m.kod),tf=x=>new Date(x).toLocaleString(LOC,{day:'2-digit',month:'2-digit',year:'2-digit',hour:'2-digit',minute:'2-digit'}),bt=(a,t)=>`<button class="btn sec" style="display:inline-block;margin:6px 6px 0 0;width:auto;padding:6px 14px" data-mact="${a}" data-mh="${m.h}" data-md="${m.dh||''}">${t}</button>`;
    return `<div class="log"><b>${esc(m.name||'—')}</b> <span class="tag sm">${st==='ok'?'Açık':st==='bekle'?'Onay bekliyor':st==='cihaz'?'Başka telefondan giriş':st==='kod'?'Kodu başkasına ait':st==='davetsiz'?'Davetsiz':'Kaldırıldı'}</span><br>${esc(m.email)}${m.phone?' · '+esc(m.phone):''}<br><small class="mt">kayıt ${tf(m.first)} · son ${tf(m.last)} · ${m.logins} açılış · ${m.nd||0} telefon · ${esc(m.dev||'')}</small><br>${st==='bekle'?bt('ok','Onayla')+bt('ban','Kaldır'):st==='cihaz'?bt('tasi','Yeni telefona taşı')+bt('ban','Kaldır'):(st==='kod'||st==='davetsiz')?bt('ok','Yine de onayla')+bt('ban','Kaldır'):st==='ok'?(OWNER?.tekCihaz&&!OWNER?.cihaz?.[m.h]&&m.nd>1?bt('tasi','Son telefona bağla'):'')+bt('ban','Kaldır'):bt('ok','Geri aç')}</div>`}).join('')||'<div class="note">Henüz üye yok.</div>':'<div class="note">Yükleniyor…</div>'}
  <div class="grid2"><button class="btn sec" id="mref">Yenile</button><button class="btn sec" id="mcsv">CSV indir</button></div>
  <div class="lv" style="margin-top:8px"><span>Üyelik ekranı zorunlu</span><span><input type="checkbox" id="ogate" ${OWNER&&OWNER.gate===false?'':'checked'} style="width:auto;margin:0"></span></div><div class="note">Kapatırsan uygulama herkese üyeliksiz açılır (değişiklik ~5 dk içinde yansır; GitHub anahtarı gerekir).</div>
  <div class="lv" style="margin-top:8px"><span>Yalnız davetliler girebilsin</span><span><input type="checkbox" id="odavet" ${davetOn()?'checked':''} style="width:auto;margin:0"></span></div><div class="note">Varsayılan açık. Yeni kayıt için senin ürettiğin tek kişilik link gerekir; link bir kez kullanılınca ya da 10 dakika dolunca geçersiz olur. Başkasına iletilen kullanılmış link işe yaramaz. Mevcut üyeler etkilenmez. Kodlar repoya karma olarak yazılır, kimse göremez.</div>
  <button class="btn sec" id="okod">Davet linki oluştur</button>${kodListHTML()}
  <div class="lv" style="margin-top:8px"><span>Her üyelik tek telefonda</span><span><input type="checkbox" id="otek" ${OWNER?.tekCihaz?'checked':''} style="width:auto;margin:0"></span></div><div class="note">Açınca her üye son kullandığı telefona bağlanır (onay da açılır). Aynı üyelikle başka telefondan girilirse “Başka telefondan giriş” olarak burada görünür; istersen “Yeni telefona taşı” dersin. iPhone’da Safari ile ana ekran uygulaması ayrı telefon sayılır; uygulamayı silip kuran da yeniden onay ister.</div>
  <div class="lv" style="margin-top:8px"><span>Yeni üyeler onayımı beklesin</span><span><input type="checkbox" id="oonay" ${OWNER?.onay?'checked':''} style="width:auto;margin:0"></span></div><div class="note">Açınca şu an listede olanlar otomatik onaylanır; sonra gelenler sen onaylayana kadar giremez. Kaldırdığın kişi uygulamayı bir sonraki açışında giremez. Listede yalnız e-postaların karması (hash) tutulur, isimler repoya yazılmaz.</div>
  <label style="margin-top:10px;display:block">Yedek yönetici anahtarı (gizli tut)</label><input readonly value="${esc(store.get('ownerSK',''))}"><div class="note">Bu anahtar olmadan üye listesi açılamaz. Kopyalayıp güvenli bir yere kaydet.</div>`}
function bindOwner(){const on=(id,f)=>{const e=$('#'+id);if(e)e.onclick=f};const og=$('#ogate');if(og)og.onchange=async()=>{try{await ownerCheck();const g=await fetch(GH+'/contents/docs/owner.json',{headers:ghH()});const j=await g.json();const o2={...OWNER,gate:og.checked};
    const r=await fetch(GH+'/contents/docs/owner.json',{method:'PUT',headers:ghH(),body:JSON.stringify({message:'Üyelik ekranı '+(og.checked?'açık':'kapalı'),content:btoa(JSON.stringify(o2)),sha:j.sha})});if(!r.ok)throw new Error('kaydedilemedi '+r.status);OWNER=o2;toast('Üyelik ekranı '+(og.checked?'açıldı':'kapatıldı'))}catch(e){og.checked=!og.checked;toast(e.message)}};on('oinit',ownerInit);
  const oo=$('#oonay');if(oo)oo.onchange=async()=>{const v=oo.checked;try{await ownerSave(o=>{o.onay=v;if(v){const b=new Set(o.ban||[]);o.ok=[...new Set([...(o.ok||[]),...(MEMBERS||[]).map(m=>m.h).filter(h=>h&&!b.has(h))])]}return o},'Üyelik onayı '+(v?'açık':'kapalı'));toast(v?'Yeni üyeler onay bekleyecek':'Onay kapatıldı');render(true)}catch(e){oo.checked=!v;toast(e.message)}};
  const od=$('#odavet');if(od)od.onchange=async()=>{const v=od.checked;try{await ownerSave(o=>{o.davet=v;return o},'Davet kodu '+(v?'açık':'kapalı'));toast(v?'Kayıt için davet kodu gerekli':'Davet kodu kapatıldı');render(true)}catch(e){od.checked=!v;toast(e.message)}};
  on('okod',async()=>{const A='ABCDEFGHJKLMNPRSTUVYZ23456789';let raw='';while(raw.length<16){const a=new Uint8Array(32);crypto.getRandomValues(a);for(const x of a)if(x<232&&raw.length<16)raw+=A[x%29]}const k=raw.match(/.{4}/g).join('-');
    try{const kh=await mHash('kod:'+raw),kk=await mHash('kk:'+await mHash('kanit:'+raw));await ownerSave(o=>{const sn=new Date(Date.now()-3600e3).toISOString();o.kodKanit={...(o.kodKanit||{}),[kh]:kk};o.kodlar=[...new Set([...(o.kodlar||[]).filter(x=>(o.kullanilan||{})[x]||!(o.kodSon||{})[x]||o.kodSon[x]>sn),kh])];o.kodSon={...(o.kodSon||{}),[kh]:new Date(Date.now()+10*60e3).toISOString()};return o},'Davet kodu');store.set('kodlarim',[...store.get('kodlarim',[]),{k,h:kh,ts:new Date().toISOString(),son:new Date(Date.now()+10*60e3).toISOString()}]);store.set('k_davetler',true);render(true);toast('Davet linki hazır · 10 dakika geçerli · “Paylaş”a dokun')}catch(e){toast(e.message)}});
  document.querySelectorAll('[data-kshare]').forEach(b=>b.onclick=async()=>{const k=b.dataset.kshare,u=davetLink(k),t=`Phantom Finance davetin hazır. Linke dokun, kaydol (kodun: ${k}).`;try{if(navigator.share)await navigator.share({title:'Phantom Finance daveti',text:t,url:u});else if(navigator.clipboard){await navigator.clipboard.writeText(t+'\n'+u);toast('Davet linki kopyalandı')}else{await navigator.clipboard.writeText(t);toast('Kopyalandı')}}catch(e){}});
  const ot=$('#otek');if(ot)ot.onchange=async()=>{const v=ot.checked;try{await ownerSave(o=>{o.tekCihaz=v;if(v){o.onay=true;const b=new Set(o.ban||[]);o.ok=[...new Set([...(o.ok||[]),...(MEMBERS||[]).map(m=>m.h).filter(h=>h&&!b.has(h))])];o.cihaz=o.cihaz||{};(MEMBERS||[]).forEach(m=>{if(m.h&&m.dh&&!o.cihaz[m.h])o.cihaz[m.h]=m.dh})}return o},'Tek telefon '+(v?'açık':'kapalı'));toast(v?'Üyelikler telefona bağlandı':'Tek telefon kapatıldı');render(true)}catch(e){ot.checked=!v;toast(e.message)}};
  document.querySelectorAll('[data-mact]').forEach(b=>b.onclick=async()=>{const h=b.dataset.mh,a=b.dataset.mact,dh=b.dataset.md;if(!h)return;b.disabled=true;
    try{await ownerSave(o=>{const add=k=>o[k]=[...new Set([...(o[k]||[]),h])],rm=k=>o[k]=(o[k]||[]).filter(x=>x!==h);if(a==='ban'){add('ban');rm('ok')}else{rm('ban');add('ok');if(dh&&(a==='tasi'||o.tekCihaz)){o.cihaz=o.cihaz||{};o.cihaz[h]=dh}}return o},'Üyelik listesi');toast(a==='ban'?'Erişim kaldırıldı':a==='tasi'?'Üyelik yeni telefona taşındı':'Onaylandı');render(true)}catch(e){b.disabled=false;toast(e.message)}});on('orestore',ownerRestore);on('mref',()=>{MEMBERS=null;render(true);loadMembers()});
  on('mcsv',()=>{const L=MEMBERS||[],q=x=>'"'+String(x??'').replace(/"/g,'""')+'"',csv='ad,eposta,telefon,kayit,son_giris,giris_sayisi\n'+L.map(m=>[m.name,m.email,m.phone,m.first,m.last,m.logins].map(q).join(',')).join('\n');
    const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['﻿'+csv],{type:'text/csv'}));a.download='phantom-finance-uyeler.csv';a.click()});
  document.querySelectorAll('[data-lang]').forEach(b=>b.onclick=()=>{store.set('lang',b.dataset.lang);location.reload()});
  document.querySelectorAll('[data-theme-set]').forEach(b=>b.onclick=()=>{applyTheme(b.dataset.themeSet);render(true)})}
// ---------- başlat ----------
// ---------- sürüm güncelleme ----------
// Yeni sürüm yayınlanınca sw.js değişir (önbellek adı APPV ile birlikte artar). Tarayıcı bunu fark edince:
// uygulama yeni açıldıysa (ya da uzun süre arka planda kaldıysa) sormadan yenilenir; kullanım sırasında ise altta "Güncelle" bandı çıkar.
let swBoot=Date.now(),swBand=false;
function swYeni(){if(swBand)return;if(Date.now()-swBoot<8000){toast('Yeni sürüm yükleniyor…');return hardReload()}swBand=true;
  const d=document.createElement('div');d.id='updband';d.innerHTML='<span>Yeni sürüm hazır</span><button id="updgo">Güncelle</button><button id="updx" aria-label="Kapat">✕</button>';document.body.appendChild(d);
  $('#updgo').onclick=()=>hardReload();$('#updx').onclick=()=>d.remove()}
if('serviceWorker'in navigator){const ilk=!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('controllerchange',()=>{if(!ilk)swYeni()});
  navigator.serviceWorker.register('sw.js').then(reg=>{let gizli=0;
    document.addEventListener('visibilitychange',()=>{if(document.hidden){gizli=Date.now();return}if(gizli&&Date.now()-gizli>10*60e3)swBoot=Date.now();reg.update().catch(()=>{})});
    setInterval(()=>{if(!document.hidden)reg.update().catch(()=>{})},30*60e3)}).catch(()=>{})}
if(view==='settings'||view==='detail'||view==='more')view='home';if(view==='trade')view=store.get('tradeWin','gunluk');if(view==='pfedit')view='port';
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&S){lastREST={};live();stampUp();quotePoll();if(key()){liveMarket();pfNewsPoll()}const age=Date.now()-new Date(S.built.replace('Z',':00Z'));if(age>2*3600e3)load()}});
matchMedia('(prefers-color-scheme: light)').addEventListener?.('change',()=>{if(store.get('theme','dark')==='auto')applyTheme('auto')});
const setHH=()=>document.documentElement.style.setProperty('--hh',$('#top').offsetHeight+'px');setHH();addEventListener('resize',setHH);addEventListener('load',setHH);
function davetLink(k){const u=new URL(location.href);u.search='';u.hash='';u.searchParams.set('davet',k.replace(/[^A-Za-z0-9]/g,'').toUpperCase());return u.toString()}
(()=>{try{const u=new URL(location.href),k=(u.searchParams.get('davet')||'').toUpperCase().replace(/[^A-Z0-9]/g,'');if(!k)return;
  store.set('davetKod',k.match(/.{1,4}/g).join('-'));if(!store.get('member',null)){gate.mode='kayit'}u.searchParams.delete('davet');history.replaceState(null,'',u.pathname+(u.search||'')+u.hash)}catch(e){}})();
gate();load();

// ---------- sayfa yakınlaşmasını kapat (grafikler kendi yakınlaşmasını kullanır) ----------
['gesturestart','gesturechange','gestureend'].forEach(e=>document.addEventListener(e,x=>x.preventDefault(),{passive:false}));
document.addEventListener('touchmove',e=>{if(e.touches.length>1&&!(e.target.closest&&e.target.closest('.chart,#dwwrap,[data-chart],canvas')))e.preventDefault()},{passive:false});
(()=>{let son=0;document.addEventListener('touchend',e=>{const n=Date.now(),g=e.target.closest&&e.target.closest('canvas,#dwwrap,input,select,textarea,button,a');if(n-son<320&&!g)e.preventDefault();son=n},{passive:false})})();
// iOS 26 Safari / ana ekran uygulaması: kaydırırken alt menünün ekranın ortasında kalması (WebKit görünüm alanı hatası).
// Alt menüyü görünen alanın (visualViewport) altına hizalar; görünüm doğruysa hiçbir şey yapmaz.
(function(){const vv=window.visualViewport,n=document.getElementById('tabs');if(!vv||!n)return;let raf=0,son='';
  const fix=()=>{raf=0;let t='';const ae=document.activeElement,yaz=ae&&/^(INPUT|TEXTAREA|SELECT)$/.test(ae.tagName);if(vv.scale<1.02&&!yaz){const gap=Math.round(window.innerHeight-(vv.offsetTop+vv.height));if(Math.abs(gap)>2&&Math.abs(gap)<window.innerHeight*.6)t=`translateY(${-gap}px)`}if(t!==son){son=t;n.style.transform=t}};
  const q=()=>{if(!raf)raf=requestAnimationFrame(fix)};
  vv.addEventListener('resize',q);vv.addEventListener('scroll',q);window.addEventListener('scroll',q,{passive:true});window.addEventListener('resize',q);
  window.addEventListener('orientationchange',()=>setTimeout(q,300));document.addEventListener('visibilitychange',q);document.addEventListener('focusout',()=>setTimeout(q,350));q()})();
// ---------- Gelişmiş grafik: uygulamanın kendi tam ekran grafiği (klAc, KLineChart) ----------

function tvAc(t,tf){return klAc(t,tf)}   // erdem 13.12: TradingView bağlantısı yok; gelişmiş grafik her piyasada uygulamanın kendi grafiği
function tvBtnHTML(id){const EN=(typeof LANG!=='undefined'&&LANG==='en');return `<button class="tvbtn" id="${id}">⛶ ${EN?'Advanced chart (indicators, drawing)':'Gelişmiş grafik (göstergeler, çizim)'}</button>`}
// ---------- Kendi verimizle gelişmiş grafik (KLineChart 10.1.1, Apache 2.0, docs/vendor'da sabit sürüm) ----------
// TradingView'in gömülü grafiği BIST verisi vermediği için BIST'te (ve verimiz olan her hissede) kullanılır.
// 27 gösterge, 16 çizim aracı; çizimler ve göstergeler telefonda saklanır. Üçüncü taraf kökenden betik yok.
let KLP=null;
function klYukle(){if(window.klinecharts)return Promise.resolve();if(!KLP)KLP=new Promise((ok,no)=>{const s=document.createElement('script');s.src='vendor/klinecharts-10.1.1.min.js';s.onload=ok;s.onerror=()=>{KLP=null;no()};document.head.appendChild(s)});return KLP}
const KLTF=[['h1','1s','1h',{type:'hour',span:1}],['h4','4s','4h',{type:'hour',span:4}],['d','G','D',{type:'day',span:1}],['w','H','W',{type:'week',span:1}],['mo','A','M',{type:'month',span:1}]];
const KLI=[['ICHIMOKU','Ichimoku bulutu',1],['SUPERTREND','Supertrend',1],['KELTNER','Keltner kanalı',1],['DONCHIAN','Donchian kanalı',1],['VWMA','Hacim ağırlıklı ort. (VWMA)',1],['ATR','ATR (oynaklık)',0],['ADX','ADX / DI',0],['STOCH','Stokastik',0],['STOCHRSI','Stokastik RSI',0],['MFI','Para akışı (MFI)',0],['MA','Hareketli ort. (MA)',1],['EMA','Üssel ort. (EMA)',1],['SMA','SMA',1],['BOLL','Bollinger',1],['SAR','Parabolik SAR',1],['BBI','BBI',1],['VOL','Hacim',0],['MACD','MACD',0],['RSI','RSI',0],['KDJ','KDJ (Stokastik)',0],['WR','Williams %R',0],['CCI','CCI',0],['DMI','DMI / ADX',0],['OBV','OBV',0],['ROC','ROC',0],['MTM','Momentum',0],['TRIX','TRIX',0],['BIAS','BIAS',0],['BRAR','BRAR',0],['CR','CR',0],['DMA','DMA',0],['EMV','EMV',0],['PSY','PSY',0],['PVT','PVT',0],['VR','VR',0],['AO','Awesome Osc.',0],['AVP','Ort. fiyat (AVP)',1]];
const KLC=[['segment','／','Trend'],['rayLine','↗','Işın'],['straightLine','⟋','Doğru'],['horizontalStraightLine','―','Yatay'],['horizontalRayLine','→','Yatay ışın'],['verticalStraightLine','│','Dikey'],['priceLine','$','Fiyat'],['parallelStraightLine','⫽','Paralel'],['priceChannelLine','▱','Kanal'],['fibonacciLine','φ','Fibo'],['kutu','▭','Kutu'],['ucgen','△','Üçgen'],['ok','➚','Ok'],['olcum','⇕','Ölçüm'],['uzunPoz','▲','Long poz.'],['kisaPoz','▼','Short poz.'],['simpleAnnotation','✎','Not'],['brush','✍','Kalem']];
async function klAc(t,tf){const EN=(typeof LANG!=='undefined'&&LANG==='en'),L=(a,b)=>EN?b:a;let o=document.getElementById('tvfs');if(o)o.remove();
  o=document.createElement('div');o.id='tvfs';o.className='tvfs klfs';
  o.innerHTML=`<div class="tvbar"><b>${esc(t)}</b><div class="kltf" id="kltf"></div><button id="tvx" aria-label="${L('Kapat','Close')}">✕</button></div>
  <div class="kltb"><button id="klind">ƒx ${L('Göstergeler','Indicators')}</button>${KLC.map(c=>`<button data-kc="${c[0]}" title="${c[2]}">${c[1]}<small>${L(c[2],({Trend:'Trend','Işın':'Ray','Doğru':'Line',Yatay:'Horiz.','Yatay ışın':'H-ray',Dikey:'Vert.',Fiyat:'Price',Paralel:'Parallel',Kanal:'Channel',Fibo:'Fib',Not:'Note',Kalem:'Pen',Kutu:'Box','Üçgen':'Triangle',Ok:'Arrow','Ölçüm':'Measure','Long poz.':'Long pos.','Short poz.':'Short pos.'})[c[2]])}</small></button>`).join('')}<button id="klmag" title="${L('Mıknatıs: çizim mumlara yapışır','Magnet: snap to candles')}">🧲<small>${L('Mıknatıs','Magnet')}</small></button><button id="klgeri">↶<small>${L('Geri al','Undo')}</small></button><button id="klsil">🗑<small>${L('Temizle','Clear')}</small></button></div>
  <div id="klpan" class="klpan" hidden></div><div id="klw" class="klw"><div class="empty">${L('yükleniyor…','loading…')}</div></div>
  <div class="tvnot" id="klnot">${L('Çizim: bir araç seç, grafiğe dokun. Çizime dokunup basılı tutarak taşı. Çizimler ve göstergeler bu telefonda saklanır. Veri: uygulamanın kendi fiyat verisi.','Drawing: pick a tool and tap the chart. Press and hold a drawing to move it. Drawings and indicators are saved on this phone. Data: the app’s own price data.')}</div>`;
  document.body.appendChild(o);document.documentElement.classList.add('tvacik');
  const kapat=()=>{try{if(o._ch)klinecharts.dispose(o._ch)}catch(e){}o.remove();document.documentElement.classList.remove('tvacik');window.removeEventListener('popstate',kapat);window.removeEventListener('resize',rs)};
  const rs=()=>{try{o._ch&&o._ch.resize()}catch(e){}};window.addEventListener('resize',rs);
  document.getElementById('tvx').onclick=()=>{if(history.state&&history.state.tv)history.back();else kapat()};
  try{history.pushState({tv:1},'');window.addEventListener('popstate',kapat)}catch(e){}
  let M;try{await klYukle();klEk();M=await mtfLoad(t)}catch(e){document.getElementById('klw').innerHTML=`<div class="empty">${L('Bu hisse için fiyat verisi yok: gelişmiş grafik, uygulamanın analiz ettiği (sade grafiği açılan) hisselerde çalışır. Aramada “analiz yok” görünen hisselerde veri tutulmuyor.','No price data for this stock: the advanced chart works for stocks the app analyses (where the simple chart opens). Stocks marked “no analysis” in search have no stored data.')}</div>`;return}
  if(!document.body.contains(o))return;
  const var_=KLTF.filter(x=>M[x[0]]&&M[x[0]].length>5);if(!var_.length){document.getElementById('klw').innerHTML=`<div class="empty">${L('Bu hisse için fiyat verisi yok: gelişmiş grafik, uygulamanın analiz ettiği (sade grafiği açılan) hisselerde çalışır. Aramada “analiz yok” görünen hisselerde veri tutulmuyor.','No price data for this stock: the advanced chart works for stocks the app analyses (where the simple chart opens). Stocks marked “no analysis” in search have no stored data.')}</div>`;return}
  let k=var_.find(x=>x[0]===tf)?tf:(var_.find(x=>x[0]==='d')||var_[0])[0];
  const kok=document.getElementById('klw');kok.innerHTML='';
  const koyu=document.documentElement.dataset.theme!=='light',cs=getComputedStyle(document.documentElement),V=n=>cs.getPropertyValue(n).trim(),tx=V('--mute')||'#878B96',ln=V('--grid')||'#1C202A',up=V('--g')||'#22AB94',dn=V('--r')||'#F23645';
  if(!klinecharts.getSupportedLocales().includes('tr-TR'))klinecharts.registerLocale('tr-TR',{time:'Zaman: ',open:'Açılış: ',high:'Yüksek: ',low:'Düşük: ',close:'Kapanış: ',volume:'Hacim: ',change:'Değişim: ',turnover:'Tutar: ',second:'sn',minute:'dk',hour:'sa',day:'G',week:'H',month:'A',year:'Y'});
  const ch=klinecharts.init(kok,{locale:EN?'en-US':'tr-TR',timezone:'Europe/Istanbul',styles:{grid:{horizontal:{color:ln},vertical:{color:ln}},
    candle:{bar:{upColor:up,downColor:dn,noChangeColor:tx,upBorderColor:up,downBorderColor:dn,noChangeBorderColor:tx,upWickColor:up,downWickColor:dn,noChangeWickColor:tx},tooltip:{text:{color:tx}},priceMark:{last:{upColor:up,downColor:dn}}},
    indicator:{tooltip:{text:{color:tx}}},xAxis:{axisLine:{color:ln},tickText:{color:tx},tickLine:{color:ln}},yAxis:{axisLine:{color:ln},tickText:{color:tx},tickLine:{color:ln}},separator:{color:ln},
    crosshair:{horizontal:{line:{color:tx},text:{backgroundColor:koyu?'#2A2E39':'#6A6D78'}},vertical:{line:{color:tx},text:{backgroundColor:koyu?'#2A2E39':'#6A6D78'}}}}});
  o._ch=ch;const px=Math.max(...M[k].slice(-50).map(b=>b[4]))<1?6:Math.max(...M[k].slice(-50).map(b=>b[4]))<10?4:2;
  const veri=kk=>(M[kk]||[]).map(b=>({timestamp:b[0]*1000,open:+b[1],high:+b[2],low:+b[3],close:+b[4],volume:+(b[5]||0)}));
  ch.setSymbol({ticker:t,pricePrecision:px,volumePrecision:0});
  ch.setDataLoader({getBars:({type,callback})=>{if(type!=='init'){callback([],false);return}const d=veri(k);if(d.length&&LIVE[t]&&LIVE[t].p&&['d','w','mo'].includes(k)){const x=d[d.length-1],p=LIVE[t].p;x.close=p;x.high=Math.max(x.high,p);x.low=Math.min(x.low,p)}callback(d,false)}});
  // göstergeler (hepsi için ortak, saklanır)
  const IK='klInd',ind=()=>store.get(IK,['MA','VOL']),gAc=n=>{const m=(KLI.find(x=>x[0]===n)||[])[2];return m?ch.createIndicator({name:n,paneId:'candle_pane'},true):ch.createIndicator(n)};
  const cizK='klCiz_'+t,kaydet=()=>{try{store.set(cizK,ch.getOverlays().filter(x=>x.name&&KLC.some(c=>c[0]===x.name)).map(x=>({name:x.name,points:x.points.map(p=>({timestamp:p.timestamp,value:p.value})),extendData:x.extendData}))) }catch(e){}};
  const ciz=(n)=>ch.createOverlay({name:n,mode:store.get('klMag',false)?'weak_magnet':'normal',onDrawEnd:()=>{kaydet();aracSec(null);return false},onPressedMoveEnd:()=>{kaydet();return false},onRemoved:()=>{kaydet();return false}});
  const aracSec=n=>{o.querySelectorAll('[data-kc]').forEach(b=>b.classList.toggle('on',b.dataset.kc===n))};
  const geriYukle=()=>{(store.get(cizK,[])||[]).forEach(x=>{try{ch.createOverlay({name:x.name,points:x.points,extendData:x.extendData,onPressedMoveEnd:()=>{kaydet();return false},onRemoved:()=>{kaydet();return false}})}catch(e){}})};
  const periyot=()=>{ch.setPeriod((KLTF.find(x=>x[0]===k)||KLTF[2])[3])};
  const tfCiz=()=>{document.getElementById('kltf').innerHTML=var_.map(x=>`<button data-ktf="${x[0]}" class="${x[0]===k?'on':''}">${EN?x[2]:x[1]}</button>`).join('');
    document.querySelectorAll('[data-ktf]').forEach(b=>b.onclick=()=>{if(b.dataset.ktf===k)return;k=b.dataset.ktf;tfCiz();ch.removeOverlay();periyot();setTimeout(geriYukle,60)})};
  tfCiz();periyot();ind().forEach(gAc);setTimeout(geriYukle,60);
  // gösterge paneli
  const pan=document.getElementById('klpan');
  document.getElementById('klind').onclick=()=>{if(!pan.hidden){pan.hidden=true;return}const A=ind();
    pan.innerHTML=`<div class="klph"><b>${L('Göstergeler','Indicators')}</b><small>${L('Ana grafik üstünde','On the price chart')}</small></div>${KLI.filter(x=>x[2]).map(x=>`<label><input type="checkbox" data-ki="${x[0]}" ${A.includes(x[0])?'checked':''}> ${esc(L(x[1],x[0]))}</label>`).join('')}<div class="klph"><small>${L('Alt panelde','In a lower pane')}</small></div>${KLI.filter(x=>!x[2]).map(x=>`<label><input type="checkbox" data-ki="${x[0]}" ${A.includes(x[0])?'checked':''}> ${esc(L(x[1],x[0]))}</label>`).join('')}`;
    pan.hidden=false;pan.querySelectorAll('[data-ki]').forEach(c=>c.onchange=()=>{const n=c.dataset.ki,B=ind().filter(x=>x!==n);if(c.checked){B.push(n);gAc(n)}else ch.removeIndicator({name:n});store.set(IK,B)})};
  o.querySelectorAll('[data-kc]').forEach(b=>b.onclick=()=>{pan.hidden=true;aracSec(b.dataset.kc);ciz(b.dataset.kc)});
  const mg=document.getElementById('klmag');mg.classList.toggle('on',store.get('klMag',false));mg.onclick=()=>{store.set('klMag',!store.get('klMag',false));mg.classList.toggle('on')};
  document.getElementById('klgeri').onclick=()=>{const O=ch.getOverlays().filter(x=>KLC.some(c=>c[0]===x.name));if(O.length){ch.removeOverlay({id:O[O.length-1].id});kaydet()}};
  document.getElementById('klsil').onclick=()=>{ch.removeOverlay();store.set(cizK,[])}}
// ---------- Gelişmiş grafik için ek göstergeler ve çizim araçları (TradingView'dekilere yakın) ----------
let KLX=false;
function klEk(){if(KLX||!window.klinecharts)return;KLX=true;const K=window.klinecharts;
  const sma=(a,n,i)=>{if(i<n-1)return null;let s=0;for(let j=i-n+1;j<=i;j++)s+=a[j];return s/n};
  const trA=D=>D.map((d,i)=>i?Math.max(d.high-d.low,Math.abs(d.high-D[i-1].close),Math.abs(d.low-D[i-1].close)):d.high-d.low);
  const rma=(a,n)=>{const o=[];let r=null;a.forEach((v,i)=>{if(i<n-1){o.push(null);return}r=r==null?a.slice(0,n).reduce((x,y)=>x+y,0)/n:(r*(n-1)+v)/n;o.push(r)});return o};
  const ema=(a,n)=>{const k=2/(n+1),o=[];let e=null;a.forEach((v,i)=>{e=e==null?v:v*k+e*(1-k);o.push(i<n-1?null:e)});return o};
  const hh=(D,n,i)=>{let m=-Infinity;for(let j=Math.max(0,i-n+1);j<=i;j++)m=Math.max(m,D[j].high);return m},ll=(D,n,i)=>{let m=Infinity;for(let j=Math.max(0,i-n+1);j<=i;j++)m=Math.min(m,D[j].low);return m};
  const R=(o)=>{try{K.registerIndicator(o)}catch(e){}};
  R({name:'ATR',shortName:'ATR',calcParams:[14],figures:[{key:'atr',title:'ATR: ',type:'line'}],calc:(D,ind)=>{const n=ind.calcParams[0],a=rma(trA(D),n);return a.map(v=>({atr:v}))}});
  R({name:'STOCH',shortName:'Stoch',calcParams:[14,3,3],figures:[{key:'k',title:'%K: ',type:'line'},{key:'d',title:'%D: ',type:'line'}],calc:(D,ind)=>{const[n,s1,s2]=ind.calcParams,raw=D.map((d,i)=>{if(i<n-1)return null;const H=hh(D,n,i),L=ll(D,n,i);return H===L?50:(d.close-L)/(H-L)*100});
    const k=raw.map((v,i)=>{const w=raw.slice(Math.max(0,i-s1+1),i+1);return w.length<s1||w.some(x=>x==null)?null:w.reduce((a,b)=>a+b,0)/s1}),d=k.map((v,i)=>{const w=k.slice(Math.max(0,i-s2+1),i+1);return w.length<s2||w.some(x=>x==null)?null:w.reduce((a,b)=>a+b,0)/s2});return D.map((_,i)=>({k:k[i],d:d[i]}))}});
  R({name:'STOCHRSI',shortName:'Stoch RSI',calcParams:[14,14,3,3],figures:[{key:'k',title:'K: ',type:'line'},{key:'d',title:'D: ',type:'line'}],calc:(D,ind)=>{const[rn,sn,s1,s2]=ind.calcParams,c=D.map(d=>d.close),up=c.map((v,i)=>i?Math.max(v-c[i-1],0):0),dw=c.map((v,i)=>i?Math.max(c[i-1]-v,0):0),au=rma(up,rn),ad=rma(dw,rn),rsi=au.map((u,i)=>u==null?null:100-100/(1+u/(ad[i]||1e-9)));
    const st=rsi.map((v,i)=>{if(v==null||i<sn-1)return null;const w=rsi.slice(i-sn+1,i+1);if(w.some(x=>x==null))return null;const H=Math.max(...w),L=Math.min(...w);return H===L?50:(v-L)/(H-L)*100});
    const av=(a,n)=>a.map((v,i)=>{const w=a.slice(Math.max(0,i-n+1),i+1);return w.length<n||w.some(x=>x==null)?null:w.reduce((x,y)=>x+y,0)/n}),k=av(st,s1),d=av(k,s2);return D.map((_,i)=>({k:k[i],d:d[i]}))}});
  R({name:'MFI',shortName:'MFI',calcParams:[14],figures:[{key:'mfi',title:'MFI: ',type:'line'}],calc:(D,ind)=>{const n=ind.calcParams[0],tp=D.map(d=>(d.high+d.low+d.close)/3);return D.map((d,i)=>{if(i<n)return{mfi:null};let p=0,q=0;for(let j=i-n+1;j<=i;j++){const f=tp[j]*(D[j].volume||0);if(tp[j]>tp[j-1])p+=f;else if(tp[j]<tp[j-1])q+=f}return{mfi:q?100-100/(1+p/q):100}})}});
  R({name:'ICHIMOKU',shortName:'Ichimoku',series:'price',calcParams:[9,26,52],figures:[{key:'ten',title:'Tenkan: ',type:'line'},{key:'kij',title:'Kijun: ',type:'line'},{key:'a',title:'Span A: ',type:'line'},{key:'b',title:'Span B: ',type:'line'},{key:'chi',title:'Chikou: ',type:'line'}],
    calc:(D,ind)=>{const[t,k,b]=ind.calcParams,mid=(n,i)=>i<n-1?null:(hh(D,n,i)+ll(D,n,i))/2,ten=D.map((_,i)=>mid(t,i)),kij=D.map((_,i)=>mid(k,i)),A=ten.map((v,i)=>v==null||kij[i]==null?null:(v+kij[i])/2),B=D.map((_,i)=>mid(b,i));
      return D.map((d,i)=>({ten:ten[i],kij:kij[i],a:i>=k?A[i-k]:null,b:i>=k?B[i-k]:null,chi:i+k<D.length?D[i+k].close:null}))}});
  R({name:'SUPERTREND',shortName:'Supertrend',series:'price',calcParams:[10,3],figures:[{key:'up',title:'↑ ',type:'line',styles:()=>({color:'#22AB94'})},{key:'dn',title:'↓ ',type:'line',styles:()=>({color:'#F23645'})}],
    calc:(D,ind)=>{const[n,m]=ind.calcParams,a=rma(trA(D),n);let fu=null,fl=null,dir=1;return D.map((d,i)=>{if(a[i]==null)return{up:null,dn:null};const hl=(d.high+d.low)/2,bu=hl+m*a[i],bl=hl-m*a[i],pc=i?D[i-1].close:d.close;
      fu=fu==null||bu<fu||pc>fu?bu:fu;fl=fl==null||bl>fl||pc<fl?bl:fl;if(dir===1&&d.close<fl)dir=-1;else if(dir===-1&&d.close>fu)dir=1;return dir===1?{up:fl,dn:null}:{up:null,dn:fu}})}});
  R({name:'DONCHIAN',shortName:'Donchian',series:'price',calcParams:[20],figures:[{key:'u',title:'Üst: ',type:'line'},{key:'m',title:'Orta: ',type:'line'},{key:'l',title:'Alt: ',type:'line'}],calc:(D,ind)=>{const n=ind.calcParams[0];return D.map((_,i)=>{if(i<n-1)return{};const u=hh(D,n,i),l=ll(D,n,i);return{u,m:(u+l)/2,l}})}});
  R({name:'KELTNER',shortName:'Keltner',series:'price',calcParams:[20,10,2],figures:[{key:'u',title:'Üst: ',type:'line'},{key:'m',title:'Orta: ',type:'line'},{key:'l',title:'Alt: ',type:'line'}],calc:(D,ind)=>{const[n,an,m]=ind.calcParams,e=ema(D.map(d=>d.close),n),a=rma(trA(D),an);return D.map((_,i)=>e[i]==null||a[i]==null?{}:{u:e[i]+m*a[i],m:e[i],l:e[i]-m*a[i]})}});
  R({name:'VWMA',shortName:'VWMA',series:'price',calcParams:[20],figures:[{key:'v',title:'VWMA: ',type:'line'}],calc:(D,ind)=>{const n=ind.calcParams[0];return D.map((_,i)=>{if(i<n-1)return{};let pv=0,v=0;for(let j=i-n+1;j<=i;j++){pv+=D[j].close*(D[j].volume||0);v+=D[j].volume||0}return{v:v?pv/v:null}})}});
  R({name:'ADX',shortName:'ADX',calcParams:[14],figures:[{key:'adx',title:'ADX: ',type:'line'},{key:'p',title:'+DI: ',type:'line'},{key:'m',title:'−DI: ',type:'line'}],calc:(D,ind)=>{const n=ind.calcParams[0],pd=D.map((d,i)=>{if(!i)return 0;const u=d.high-D[i-1].high,w=D[i-1].low-d.low;return u>w&&u>0?u:0}),md=D.map((d,i)=>{if(!i)return 0;const u=d.high-D[i-1].high,w=D[i-1].low-d.low;return w>u&&w>0?w:0});
    const tr=rma(trA(D),n),P=rma(pd,n),M=rma(md,n),pi=P.map((v,i)=>v==null||!tr[i]?null:100*v/tr[i]),mi=M.map((v,i)=>v==null||!tr[i]?null:100*v/tr[i]),dx=pi.map((v,i)=>v==null||mi[i]==null||v+mi[i]===0?0:100*Math.abs(v-mi[i])/(v+mi[i]));const ax=rma(dx.map(v=>v||0),n);return D.map((_,i)=>({adx:pi[i]==null?null:ax[i],p:pi[i],m:mi[i]}))}});
  // çizim araçları
  const yuz=(a,b)=>((b/a-1)*100).toFixed(2).replace('.',',')+'%',O=o=>{try{K.registerOverlay(o)}catch(e){}};
  O({name:'kutu',totalStep:3,needDefaultPointFigure:true,needDefaultXAxisFigure:true,needDefaultYAxisFigure:true,createPointFigures:({coordinates:c})=>c.length<2?[]:[{type:'rect',attrs:{x:Math.min(c[0].x,c[1].x),y:Math.min(c[0].y,c[1].y),width:Math.abs(c[1].x-c[0].x),height:Math.abs(c[1].y-c[0].y)},styles:{style:'stroke_fill',color:'rgba(41,98,255,.15)',borderColor:'#2962FF'}}]});
  O({name:'ucgen',totalStep:4,needDefaultPointFigure:true,needDefaultXAxisFigure:true,needDefaultYAxisFigure:true,createPointFigures:({coordinates:c})=>c.length<2?[]:[{type:c.length>2?'polygon':'line',attrs:{coordinates:c},styles:{style:'stroke_fill',color:'rgba(255,152,0,.15)',borderColor:'#FF9800'}}]});
  O({name:'ok',totalStep:3,needDefaultPointFigure:true,needDefaultXAxisFigure:true,needDefaultYAxisFigure:true,createPointFigures:({coordinates:c})=>{if(c.length<2)return[];const[a,b]=c,ang=Math.atan2(b.y-a.y,b.x-a.x),L=12;return[{type:'line',attrs:{coordinates:[a,b]},styles:{color:'#2962FF',size:2}},{type:'line',attrs:{coordinates:[{x:b.x-L*Math.cos(ang-0.45),y:b.y-L*Math.sin(ang-0.45)},b,{x:b.x-L*Math.cos(ang+0.45),y:b.y-L*Math.sin(ang+0.45)}]},styles:{color:'#2962FF',size:2}}]}});
  O({name:'olcum',totalStep:3,needDefaultPointFigure:true,needDefaultXAxisFigure:true,needDefaultYAxisFigure:true,createPointFigures:({coordinates:c,overlay:o,chart:ch})=>{if(c.length<2)return[];const p=o.points,yuk=p[1].value>=p[0].value,col=yuk?'#22AB94':'#F23645';let bar=null;try{const D=ch.getDataList(),ix=ts=>D.findIndex(d=>d.timestamp>=ts);const i0=ix(p[0].timestamp),i1=ix(p[1].timestamp);if(i0>=0&&i1>=0)bar=Math.abs(i1-i0)}catch(e){}
    return[{type:'rect',attrs:{x:Math.min(c[0].x,c[1].x),y:Math.min(c[0].y,c[1].y),width:Math.abs(c[1].x-c[0].x),height:Math.abs(c[1].y-c[0].y)},styles:{style:'stroke_fill',color:yuk?'rgba(34,171,148,.18)':'rgba(242,54,69,.18)',borderColor:col,borderSize:1}},{type:'text',attrs:{x:(c[0].x+c[1].x)/2,y:c[1].y+(yuk?-6:6),text:`${yuz(p[0].value,p[1].value)}${bar!=null?' · '+bar+' mum':''}`,align:'center',baseline:yuk?'bottom':'top'},styles:{color:'#fff',backgroundColor:col,size:12,paddingLeft:4,paddingRight:4,paddingTop:2,paddingBottom:2}}]}});
  const poz=(ad,L)=>O({name:ad,totalStep:4,needDefaultPointFigure:true,needDefaultXAxisFigure:true,needDefaultYAxisFigure:true,createPointFigures:({coordinates:c,overlay:o})=>{if(c.length<2)return[];const p=o.points,x0=c[0].x,x1=Math.max(c[c.length-1].x,x0+60),w=x1-x0,F=[],metin=(y,t,col)=>({type:'text',attrs:{x:x0+4,y,text:t,baseline:'middle'},styles:{color:'#fff',backgroundColor:col,size:11,paddingLeft:3,paddingRight:3,paddingTop:1,paddingBottom:1}});
      F.push({type:'rect',attrs:{x:x0,y:Math.min(c[0].y,c[1].y),width:w,height:Math.abs(c[1].y-c[0].y)},styles:{style:'stroke_fill',color:'rgba(242,54,69,.2)',borderColor:'rgba(242,54,69,.5)',borderSize:1}});
      if(c.length>2)F.push({type:'rect',attrs:{x:x0,y:Math.min(c[0].y,c[2].y),width:w,height:Math.abs(c[2].y-c[0].y)},styles:{style:'stroke_fill',color:'rgba(34,171,148,.2)',borderColor:'rgba(34,171,148,.5)',borderSize:1}});
      F.push({type:'line',attrs:{coordinates:[{x:x0,y:c[0].y},{x:x1,y:c[0].y}]},styles:{color:'#878B96'}});
      const e=p[0].value,st=p[1].value,risk=Math.abs(e-st);F.push(metin(c[1].y,`Stop ${yuz(e,st)}`,'#F23645'));
      if(c.length>2){const tg=p[2].value,od=Math.abs(tg-e);F.push(metin(c[2].y,`Hedef ${yuz(e,tg)} · R/Ö ${(risk?od/risk:0).toFixed(1).replace('.',',')}`,'#22AB94'))}
      F.push(metin(c[0].y,`${L?'Long':'Short'} giriş`,'#2962FF'));return F}});
  poz('uzunPoz',true);poz('kisaPoz',false)}
