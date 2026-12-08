// Piyasa – izleme listesi + tarama: canlı fiyat (Finnhub), anlık aksiyon, TradingView grafikleri
const REPO='erdeemmyy/piyasa-app', WORKFLOW='piyasa.yml';
const CATS=['SWING LONG','SWING SHORT','ALIM BÖLGESİNDE','TEKNİK OLUMLU','İZLE','ZAYIF / BEKLE'];
const CATCOL={'SWING LONG':'#22C55E','SWING SHORT':'#F87171','ALIM BÖLGESİNDE':'#60A5FA','TEKNİK OLUMLU':'#2DD4BF','İZLE':'#94A3B8','ZAYIF / BEKLE':'#F59E0B'};
const SHORTCAT=['SWING SHORT','ZAYIF / BEKLE'];
const FH_SYM={'BTC-USD':'BINANCE:BTCUSDT'};
const store={get:(k,d)=>{try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
let S=null, ALL={}, LIVE={}, view=store.get('view','home'), cat=store.get('cat','SWING LONG'), detailT=null, chartObj=null, dirty=false;
const $=s=>document.querySelector(s), esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=v=>v==null||isNaN(v)?'—':Number(v).toLocaleString('tr-TR',{minimumFractionDigits:v>=1000?1:2,maximumFractionDigits:v>=1000?1:2});
const pct=v=>v==null||isNaN(v)?'':`<span class="${v>0?'up':v<0?'dn':'mt'}">${v>0?'+':''}${v.toLocaleString('tr-TR',{maximumFractionDigits:2,minimumFractionDigits:2})}%</span>`;
function toast(m){const t=$('#toast');t.textContent=m;t.classList.add('on');clearTimeout(toast.h);toast.h=setTimeout(()=>t.classList.remove('on'),3500)}
const price=t=>LIVE[t]?.p ?? ALL[t]?.close;
const act=t=>general(ALL[t],price(t));
const arrows=m=>m?['d','w','m'].map(k=>`<span class="${m[k]>0?'up':m[k]<0?'dn':'mt'}">${m[k]>0?'↑':m[k]<0?'↓':'→'}</span>`).join(''):'';

// ---------- veri ----------
async function load(){
  try{const r=await fetch('data/summary.json?'+Date.now(),{cache:'no-store'});S=await r.json();}catch(e){$('#view').innerHTML='<div class="empty">Veri yüklenemedi. Analiz henüz çalışmamış olabilir.</div>';return}
  ALL={};[...S.macro,...S.rows].forEach(r=>ALL[r.t]=r);
  const b=new Date(S.built.replace('Z',':00Z'));
  $('#stamp').textContent=`analiz ${S.close_date.split('-').reverse().join('.')} kapanışı · üretim ${b.toLocaleString('tr-TR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})}`;
  render(); startLive();
}
// ---------- canlı fiyat (Finnhub) ----------
let ws=null, subs=new Set(), qQueue=[], qBusy=false;
const key=()=>store.get('fhkey','');
function wanted(){
  const w=new Set(S?S.macro.map(m=>m.t):[]);
  if(view==='detail'&&detailT)w.add(detailT);
  const list=view==='cats'?catList(cat):view==='home'?topLists().flat():view==='alarm'?alarmList().map(a=>a.t):[];
  list.slice(0,40).forEach(t=>w.add(t)); return [...w].slice(0,50);
}
function startLive(){
  if(!key()){$('#livebadge').textContent='● canlı kapalı';return}
  if(ws&&ws.readyState<2){resub();return}
  ws=new WebSocket('wss://ws.finnhub.io?token='+encodeURIComponent(key()));
  ws.onopen=()=>{$('#livebadge').textContent='● canlı';$('#livebadge').classList.add('on');subs=new Set();resub()};
  ws.onclose=()=>{$('#livebadge').textContent='● yeniden bağlanıyor';$('#livebadge').classList.remove('on');setTimeout(startLive,5000)};
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.type!=='trade')return;m.data.forEach(d=>{const t=Object.keys(FH_SYM).find(k=>FH_SYM[k]===d.s)||d.s;tick(t,d.p,d.t)})};
}
function resub(){
  const w=new Set(wanted().map(t=>FH_SYM[t]||t));
  if(ws&&ws.readyState===1){subs.forEach(s=>{if(!w.has(s)){ws.send(JSON.stringify({type:'unsubscribe',symbol:s}));subs.delete(s)}});w.forEach(s=>{if(!subs.has(s)){ws.send(JSON.stringify({type:'subscribe',symbol:s}));subs.add(s)}})}
  wanted().forEach(t=>{if(!LIVE[t]&&!qQueue.includes(t))qQueue.push(t)}); pump();
}
async function pump(){ // ilk fiyatlar REST /quote ile (ücretsiz plan: dakikada 60)
  if(qBusy||!key())return; qBusy=true;
  while(qQueue.length){const t=qQueue.shift();
    try{const r=await fetch(`https://finnhub.io/api/v1/quote?symbol=${encodeURIComponent(FH_SYM[t]||t)}&token=${encodeURIComponent(key())}`);if(r.status===429){qQueue.unshift(t);await new Promise(z=>setTimeout(z,15000));continue}
      const q=await r.json(); if(q&&q.c)tick(t,q.c,(q.t||0)*1000);}catch(e){}
    await new Promise(z=>setTimeout(z,1100));}
  qBusy=false;
}
function tick(t,p,ts){
  if(!ALL[t]||!p)return; const prev=LIVE[t]?.p; LIVE[t]={p,ts:ts||Date.now()}; dirty=true;
  if(prev!=null)checkAlerts(t,prev,p);
  if(view==='detail'&&t===detailT)updateChartLive(p);
}
setInterval(()=>{if(dirty&&view!=='settings'&&view!=='detail'){dirty=false;render(true)}else if(dirty&&view==='detail'){dirty=false;renderDetailHead()}},1500);
// ---------- alarmlar ----------
function levelsOf(r){const L=[];const q=r.pattern;
  if(q&&q.trigger&&!/KIRILDI|TAMAMLANDI/.test(q.name))L.push(['Kırılım ('+q.name.split(' (')[0]+')',q.trigger]);
  if(r.swing){L.push(['Swing stop',r.swing.stop]);L.push(['Swing H1',r.swing.t1])}
  if(r.buys&&r.buys[0])L.push(['A1 destek',r.buys[0][0]]); if(r.sells&&r.sells[0])L.push(['S1 direnç',r.sells[0][0]]);
  if(r.poc)L.push(['POC (hacim)',r.poc]); return L}
function checkAlerts(t,a,b){
  if(!store.get('notif',true))return;
  const day=new Date().toDateString(), seen=store.get('seen',{});
  levelsOf(ALL[t]).forEach(([lab,lv])=>{if((a-lv)*(b-lv)<0){const k=t+lab+day;if(seen[k])return;seen[k]=1;store.set('seen',seen);
    const [ac]=act(t), msg=`${t} ${lab} ${fmt(lv)} ${b>lv?'yukarı':'aşağı'} geçildi · şimdi ${fmt(b)} → ${ac}`;toast(msg);
    if('Notification'in window&&Notification.permission==='granted'){try{navigator.serviceWorker?.getRegistration().then(g=>g?g.showNotification('Piyasa alarmı',{body:msg,icon:'icon-192.png',tag:k}):new Notification('Piyasa alarmı',{body:msg}))}catch(e){}}}});
}
function alarmList(){if(!S)return[];const out=[];
  S.rows.forEach(r=>{const p=price(r.t);let best=null;levelsOf(r).forEach(([lab,lv])=>{const d=Math.abs(p/lv-1);if(!best||d<best.d)best={d,lab,lv}});if(best&&best.d<=0.015)out.push({t:r.t,...best})});
  return out.sort((a,b)=>a.d-b.d).slice(0,40)}
// ---------- liste yardımcıları ----------
function catList(k){if(!S)return[];return S.rows.filter(r=>r.cls===k).sort((a,b)=>b.puan-a.puan).map(r=>r.t)}
function topLists(){if(!S)return[[],[]];
  const L=S.rows.filter(r=>['SWING LONG','ALIM BÖLGESİNDE','TEKNİK OLUMLU'].includes(r.cls)&&/^(AL|TUT)/.test(act(r.t)[0])).sort((a,b)=>b.puan-a.puan).slice(0,8).map(r=>r.t);
  const Sh=S.rows.filter(r=>SHORTCAT.includes(r.cls)&&/^(SHORT|SAT)/.test(act(r.t)[0])).sort((a,b)=>b.puan-a.puan).slice(0,8).map(r=>r.t);return[L,Sh]}
function rowHTML(t,opt={}){const r=ALL[t];if(!r)return'';const p=price(t),[a,why,c]=act(t),ch=(p/r.close-1)*100;
  const cls=r.src==='tarama'?'tr':r.src==='etf'?'etf':r.src==='izleme'?'iz':'';
  const tag=(r.src==='tarama'?'<span class="tag t">T</span>':r.src==='etf'?'<span class="tag e">ETF</span>':'')+(r.risk?'<span class="tag k">RİSK</span>':'');
  const sub=r.name?t:(r.under||(r.pattern?r.pattern.name:'')||r.sector||'');
  const pu=opt.nopuan?'':`<div class="puan" style="color:${SHORTCAT.includes(r.cls)?'var(--r)':'var(--g)'}">${Math.round(r.puan||0)}</div>`;
  return `<div class="row ${cls}" data-t="${esc(t)}">${pu}<div class="tk"><b>${esc(r.name?r.name.split(' (')[0]:t)}</b>${tag}<small>${opt.extra?esc(opt.extra):esc(sub)}</small><small>${arrows(r.mtf)}</small></div>
  <div class="mid"><div class="act" style="color:${c}">${esc(a)}</div><div class="why">${esc(why)}</div></div>
  <div class="px"><b>${fmt(p)}</b><small>${pct(ch)}</small></div></div>`}
function bindRows(){document.querySelectorAll('.row[data-t]').forEach(e=>e.onclick=()=>openDetail(e.dataset.t))}
// ---------- görünümler ----------
function render(soft){
  if(!S)return; const y=soft?window.scrollY:0; const v=$('#view');
  if(view==='home')v.innerHTML=homeHTML(); else if(view==='cats')v.innerHTML=catsHTML(); else if(view==='alarm')v.innerHTML=alarmHTML(); else if(view==='search')v.innerHTML=searchHTML(); else if(view==='settings')v.innerHTML=settingsHTML();
  bindRows(); bindView(); if(soft)window.scrollTo(0,y); else window.scrollTo(0,0);
  document.querySelectorAll('#tabs button').forEach(b=>b.classList.toggle('on',b.dataset.v===view));
}
function homeHTML(){
  const R=S.regime, q=price('QQQ')||R.qqq, reg=q>R.s200?(q>R.s50?['LONG ağırlık','var(--g)','Ana trend yukarı, kısa vade güçlü. Long’lar kademeli ve stoplu.']:['TEMKİNLİ','var(--o)','Ana trend yukarı ama kısa vade zayıf (SMA50 altı). Pozisyonları küçült.']):['SHORT ağırlık','var(--r)','QQQ 200 günlük ortalamanın altında. Yeni long açma; SQQQ yalnız kısa vadeli koruma.'];
  const cnt=k=>S.rows.filter(r=>r.cls===k).length; const [L,Sh]=topLists();
  return `<div class="card regime"><b style="color:${reg[1]}">Endeks yönü: ${reg[0]}</b><div class="why" style="-webkit-line-clamp:3">QQQ ${fmt(q)} · SMA50 ${fmt(R.s50)} · SMA200 ${fmt(R.s200)} — ${reg[2]}</div></div>
  <h2>Makro <small>endeks · altın · gümüş · bitcoin</small></h2>${S.macro.map(m=>rowHTML(m.t,{nopuan:true})).join('')}
  <h2>Kategoriler</h2><div class="grid2">${CATS.map(k=>`<div class="kpi" data-cat="${k}" style="border-left:4px solid ${CATCOL[k]}"><b>${cnt(k)}</b><small>${k}</small></div>`).join('')}</div>
  <h2 style="color:var(--g)">Şimdi LONG <small>puanı en yüksek, aksiyonu AL/TUT</small></h2>${L.map(t=>rowHTML(t)).join('')||'<div class="empty">Şu an uygun long yok</div>'}
  <h2 style="color:var(--r)">Şimdi SHORT <small>aksiyonu SHORT/SAT</small></h2>${Sh.map(t=>rowHTML(t)).join('')||'<div class="empty">Şu an uygun short yok</div>'}
  <p class="note">Mor = Claude taraması · turkuaz = kaldıraçlı ETF (yalnız kendi grafiği alım verdiğinde) · ZD okları: günlük/haftalık/aylık trend. Short yalnız açığa satış imkânı olan hesaplar içindir. Yatırım tavsiyesi değildir.</p>`}
function catsHTML(){const L=catList(cat);
  return `<div class="chips">${CATS.map(k=>`<button class="chip ${k===cat?'on':''}" data-c="${k}">${k}<b>${S.rows.filter(r=>r.cls===k).length}</b></button>`).join('')}</div>
  ${L.map(t=>rowHTML(t)).join('')||'<div class="empty">Bu kategoride hisse yok</div>'}`}
function alarmHTML(){const A=alarmList();
  return `<h2>Yaklaşan seviyeler <small>anlık fiyata %1,5’ten yakın</small></h2>${A.map(a=>rowHTML(a.t,{extra:`${a.lab} ${fmt(a.lv)} · %${(a.d*100).toFixed(2).replace('.',',')}`})).join('')||'<div class="empty">Şu an seviyeye yakın hisse yok</div>'}
  <p class="note">Uygulama açıkken fiyat bir seviyeyi geçince bildirim gelir (Ayarlar’dan izin ver).</p>`}
function searchHTML(){const qv=store.get('q','');const L=qv?Object.keys(ALL).filter(t=>t.includes(qv.toUpperCase())||(ALL[t].name||'').toUpperCase().includes(qv.toUpperCase())).slice(0,60):[];
  return `<input id="q" placeholder="Hisse ara (ör. NVDA)" value="${esc(qv)}" autocapitalize="characters">${L.map(t=>rowHTML(t)).join('')}`}
function settingsHTML(){const np='Notification'in window?Notification.permission:'yok';
  return `<h2>Canlı fiyat</h2><div class="card"><label>Finnhub API anahtarı</label><input id="fh" value="${esc(key())}" placeholder="finnhub.io ücretsiz anahtar"><div class="note">Anahtar yalnız bu telefonda saklanır.</div></div>
  <h2>Bildirimler</h2><div class="card"><div class="lv"><span>Seviye alarmları</span><span><input type="checkbox" id="nt" ${store.get('notif',true)?'checked':''} style="width:auto;margin:0"></span></div><div class="note">Bildirim izni: ${np}. iPhone’da bildirim için uygulamayı Ana Ekrana ekleyip oradan açmalısın.</div><button class="btn sec" id="np">Bildirim izni ver</button></div>
  <h2>Analizi şimdi çalıştır</h2><div class="card"><div class="note">GitHub’da analizi hemen başlatır (≈10 dk). Bunun için yalnız bu depoya “Actions: Read and write” yetkili bir GitHub anahtarı gerekir.</div><input id="gh" value="${esc(store.get('ghtok',''))}" placeholder="github_pat_…"><button class="btn" id="run">Analizi başlat</button></div>
  <button class="btn sec" id="reload">Veriyi yenile</button>
  <p class="note">Analiz: J. J. Murphy kuralları + çoklu zaman dilimi, çapalı VWAP, hacim profili, mum formasyonları. Temel veri SEC EDGAR. Grafik: TradingView Lightweight Charts. Yatırım tavsiyesi değildir.</p>`}
function bindView(){
  document.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{cat=b.dataset.c;store.set('cat',cat);render();resub()});
  document.querySelectorAll('.kpi[data-cat]').forEach(b=>b.onclick=()=>{cat=b.dataset.cat;store.set('cat',cat);go('cats')});
  const q=$('#q');if(q){q.oninput=()=>{store.set('q',q.value);const p=q.selectionStart;render(true);const n=$('#q');n.focus();n.setSelectionRange(p,p)}}
  const fh=$('#fh');if(fh)fh.onchange=()=>{store.set('fhkey',fh.value.trim());if(ws)ws.close();startLive();toast('Kaydedildi')};
  const nt=$('#nt');if(nt)nt.onchange=()=>store.set('notif',nt.checked);
  const np=$('#np');if(np)np.onclick=async()=>{if(!('Notification'in window))return toast('Bu tarayıcı bildirim desteklemiyor');const r=await Notification.requestPermission();toast('Bildirim izni: '+r);render()};
  const gh=$('#gh');if(gh)gh.onchange=()=>store.set('ghtok',gh.value.trim());
  const run=$('#run');if(run)run.onclick=async()=>{const tok=store.get('ghtok','');if(!tok)return toast('Önce GitHub anahtarını gir');
    try{const r=await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW}/dispatches`,{method:'POST',headers:{Authorization:'Bearer '+tok,Accept:'application/vnd.github+json'},body:JSON.stringify({ref:'main'})});toast(r.status===204?'Analiz başladı, ~10 dk sonra veriyi yenile':'Başlatılamadı ('+r.status+')')}catch(e){toast('Bağlantı hatası')}};
  const rl=$('#reload');if(rl)rl.onclick=()=>load();
}
function go(v){view=v;store.set('view',v);detailT=null;if(chartObj){chartObj.remove();chartObj=null}render();resub()}
document.querySelectorAll('#tabs button').forEach(b=>b.onclick=()=>go(b.dataset.v));
// ---------- detay ----------
let D=null, candle=null, lastBar=null;
async function openDetail(t){
  detailT=t;view='detail';window.scrollTo(0,0);
  const r=ALL[t];$('#view').innerHTML=`<button class="back" id="bk">‹ Geri</button><div id="dh"></div><div id="chart"></div><div id="dbody" class="empty">yükleniyor…</div>`;
  $('#bk').onclick=()=>go(store.get('view','home')==='detail'?'home':store.get('view','home'));
  renderDetailHead(); resub();
  try{D=await (await fetch(`data/t/${encodeURIComponent(t)}.json?`+(S.built||''))).json()}catch(e){$('#dbody').textContent='Detay verisi yok';return}
  drawChart(); renderDetailBody('plan');
}
function renderDetailHead(){const t=detailT,r=ALL[t];if(!r||!$('#dh'))return;const p=price(t),[a,why,c]=act(t);
  const live=LIVE[t]?`canlı ${new Date(LIVE[t].ts).toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'})}`:'kapanış';
  $('#dh').innerHTML=`<div class="detail-h"><div><h1>${esc(r.name?r.name:t)}</h1><div class="sub">${esc(r.cls)} · puan ${Math.round(r.puan||0)} · ZD ${arrows(r.mtf)}${r.under?' · '+esc(r.under):''}${r.src==='tarama'?' · tarama':''}</div></div>
  <div><div class="big">${fmt(p)}</div><div class="sub" style="text-align:right">${pct((p/r.close-1)*100)} · ${live}</div></div></div>
  <div class="now" style="border-color:${c};background:${c}18"><b style="color:${c}">ŞİMDİ: ${esc(a)}</b><p>${esc(why)}</p></div>`}
function renderDetailBody(tab){const r=ALL[detailT];if(!D||!$('#dbody'))return;const b=$('#dbody');b.className='';
  const seg=`<div class="seg">${[['plan','Plan'],['tek','Teknik'],['tem','Temel']].map(([k,l])=>`<button data-tab="${k}" class="${k===tab?'on':''}">${l}</button>`).join('')}</div>`;let h='';
  if(tab==='plan'){const p=price(detailT),d=x=>`<small class="mt"> ${x?((x/p-1)*100).toFixed(1).replace('.',',')+'%':''}</small>`;
    if(r.swing){const s=r.swing;h+=`<div class="card"><b style="color:${s.side==='LONG'?'var(--g)':'var(--r)'}">Swing ${s.side}</b> <span class="mt">· ${esc(s.why)}</span>${[['Giriş',s.entry],['Stop',s.stop],['H1',s.t1],['H2',s.t2]].map(([l,v])=>`<div class="lv"><span><b>${l}</b></span><span>${fmt(v)}${d(v)}</span></div>`).join('')}<div class="lv"><span><b>R/R</b></span><span>${(s.rr||0).toFixed(1).replace('.',',')}</span></div></div>`}
    h+=`<div class="card"><b style="color:var(--b)">Kademeli alım</b>${(r.buys||[]).map((x,i)=>`<div class="lv"><span><b>A${i+1}</b>${esc((x[1]||'').slice(0,40))}</span><span>${fmt(x[0])}${d(x[0])}</span></div>`).join('')}
      <b style="color:var(--g);display:block;margin-top:8px">Kademeli satış</b>${(r.sells||[]).map((x,i)=>`<div class="lv"><span><b>S${i+1}</b>${esc((x[1]||'').slice(0,40))}</span><span>${fmt(x[0])}${d(x[0])}</span></div>`).join('')}
      <div class="lv"><span><b style="color:var(--r)">Stop</b> günlük kapanış altı</span><span>${fmt(r.stop)}${d(r.stop)}</span></div></div>`;
    if(r.pattern)h+=`<div class="card"><b>${r.pattern.bull?'▲':'▼'} ${esc(r.pattern.name)}</b><div class="lv"><span>Kırılım seviyesi</span><span>${fmt(r.pattern.trigger)}</span></div><div class="lv"><span>Hedef</span><span>${fmt(r.pattern.target)}</span></div><div class="lv"><span>Formasyon stop</span><span>${fmt(r.pattern.stop)}</span></div></div>`}
  if(tab==='tek'){const i=D.info;h+=`<div class="card"><ul class="tx"><li>SMA50 ${fmt(i.s50)} · SMA200 ${fmt(i.s200)} · 52H zirveden ${pct(i.dhi)}</li><li>RSI(14) ${Math.round(r.rsi)} · MACD ${i.macd_up?'yukarı':'aşağı'} · ATR %${(i.atrp||0).toFixed(1)} · 3A QQQ’ya göre ${pct(i.rs3)}</li>${i.up?`<li>Yükselen trend çizgisi ≈ ${fmt(i.up)} (destek)</li>`:''}${i.dn?`<li>Düşen trend çizgisi ≈ ${fmt(i.dn)} (direnç)</li>`:''}${(i.pats||[]).map(p=>`<li><b>${esc(p.name)}</b>${p.trigger?' · kırılım '+fmt(p.trigger):''}${p.target?' · hedef '+fmt(p.target):''}</li>`).join('')}${(D.texts||[]).map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`}
  if(tab==='tem'){const f=D.fund||{};if(!f.Q||!f.Q.length)h+='<div class="card note">ETF / temel veri yok – yalnız teknik değerlendirme.</div>';else{const Q=[...f.Q].reverse(),B=v=>v==null?'—':Math.abs(v)>=1e9?(v/1e9).toFixed(1).replace('.',',')+' Mr$':(v/1e6).toFixed(0)+' M$';
    h+=`<div class="card" style="overflow-x:auto"><table><tr><th>Çeyrek</th>${Q.map(q=>`<th>${q.q}</th>`).join('')}</tr><tr><td>Gelir</td>${Q.map(q=>`<td>${B(q.rev)}</td>`).join('')}</tr><tr><td>YoY</td>${Q.map(q=>`<td>${pct(q.yoy)}</td>`).join('')}</tr><tr><td>Faal. marjı</td>${Q.map(q=>`<td>${q.om==null?'—':'%'+Math.round(q.om)}</td>`).join('')}</tr><tr><td>Net kâr</td>${Q.map(q=>`<td>${B(q.ni)}</td>`).join('')}</tr><tr><td>EPS</td>${Q.map(q=>`<td>${q.eps==null?'—':q.eps.toFixed(2).replace('.',',')}</td>`).join('')}</tr><tr><td>Serbest NA</td>${Q.map(q=>`<td>${B(q.fcf)}</td>`).join('')}</tr></table><div class="note">Kaynak: ${esc(f.src||'—')}</div></div>`;
    const d=f.fd||{},e=f.ext||{},M=v=>v==null||v<=0?'—':v.toFixed(1).replace('.',',');
    h+=`<div class="card"><table><tr><th>Çarpan</th><th>Hesaplanan</th><th>stockanalysis</th></tr><tr><td>F/K</td><td>${M(d.pe)}</td><td>${M(e.pe)}</td></tr><tr><td>İleri F/K</td><td>—</td><td>${M(e.fpe)}</td></tr><tr><td>F/S</td><td>${M(d.ps)}</td><td>${M(e.ps)}</td></tr><tr><td>PD/DD</td><td>${M(d.pb)}</td><td>${M(e.pb)}</td></tr><tr><td>F/SNA</td><td>${M(d.pfcf)}</td><td>${M(e.pfcf)}</td></tr><tr><td>FD/FAVÖK</td><td>${M(d.eve)}</td><td>${M(e.eve)}</td></tr></table>${e.pt?`<div class="note">Analist: ${esc(e.cons)} (${e.n}) · hedef ${fmt(e.pt)} (${pct((e.pt/price(detailT)-1)*100)})</div>`:''}</div>`}}
  b.innerHTML=seg+h;b.querySelectorAll('[data-tab]').forEach(x=>x.onclick=()=>renderDetailBody(x.dataset.tab));}
function drawChart(){
  const el=$('#chart');if(chartObj){chartObj.remove();chartObj=null}const L=LightweightCharts;
  const ch=L.createChart(el,{autoSize:true,layout:{background:{color:'#0B1A2A'},textColor:'#A9B8CC',fontFamily:'Fira Sans',panes:{separatorColor:'#1E3A56'}},grid:{vertLines:{color:'#11283d'},horzLines:{color:'#11283d'}},rightPriceScale:{borderColor:'#1E3A56'},timeScale:{borderColor:'#1E3A56',rightOffset:4},crosshair:{mode:0}});
  chartObj=ch;const bars=D.bars, times=bars.map(b=>b[0]);
  candle=ch.addSeries(L.CandlestickSeries,{upColor:'#26a69a',downColor:'#ef5350',borderVisible:false,wickUpColor:'#26a69a',wickDownColor:'#ef5350',priceLineVisible:false});
  candle.setData(bars.map(b=>({time:b[0],open:b[1],high:b[2],low:b[3],close:b[4]}))); lastBar={time:bars.at(-1)[0],open:bars.at(-1)[1],high:bars.at(-1)[2],low:bars.at(-1)[3],close:bars.at(-1)[4]};
  const line=(pts,color,w,dashed,noscale,pane)=>{if(!pts.length)return;const o={color,lineWidth:w,lineStyle:dashed?2:0,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false};if(noscale)o.autoscaleInfoProvider=()=>null;const s=ch.addSeries(L.LineSeries,o,pane||0);
    const seen=new Set();s.setData(pts.filter(p=>{if(seen.has(p.time))return false;seen.add(p.time);return true}).sort((a,b)=>a.time<b.time?-1:1));return s};
  const ser=k=>(D.ind[k]||[]).map((v,i)=>v==null?null:{time:times[i],value:v}).filter(Boolean);
  line(ser('EMA20'),'#3B82F6',1.3,false,true);line(ser('SMA50'),'#F59E0B',1.3,false,true);line(ser('SMA200'),'#94A3B8',1.8,false,true);
  const sp=D.spec||{}, idx=d=>times.indexOf(d);
  (sp.lines||[]).forEach(l=>{let p1={time:l.p1[0],value:l.p1[1]},p2={time:l.p2[0],value:l.p2[1]};if(l.extend){const i1=idx(l.p1[0]),i2=idx(l.p2[0]);if(i1>=0&&i2>i1){const m=(l.p2[1]-l.p1[1])/(i2-i1),n=times.length-1;p2={time:times[n],value:l.p1[1]+m*(n-i1)}}}line([p1,p2],l.color||'#3B82F6',l.width||2,l.dashed,true)});
  (sp.polys||[]).forEach(pl=>line(pl.pts.map(p=>({time:p[0],value:p[1]})),pl.color||'#F97316',pl.width||2,pl.dashed,true));
  (sp.boxes||[]).forEach(bx=>{line([{time:bx.t1,value:bx.top},{time:bx.t2,value:bx.top}],bx.color||'#60A5FA',2,false,true);line([{time:bx.t1,value:bx.bottom},{time:bx.t2,value:bx.bottom}],bx.color||'#60A5FA',2,false,true)});
  (sp.levels||[]).forEach(v=>candle.createPriceLine({price:v.price,color:v.color,lineWidth:1,lineStyle:v.dashed===false?0:2,axisLabelVisible:true,title:(v.title||'').replace(/\s[\d.,]+$/,'')}));
  if(sp.markers&&sp.markers.length)L.createSeriesMarkers(candle,sp.markers.filter(m=>times.includes(m.time)));
  const vs=ch.addSeries(L.HistogramSeries,{priceFormat:{type:'volume'},priceLineVisible:false,lastValueVisible:false},1);vs.setData(bars.map(b=>({time:b[0],value:b[5],color:b[4]>=b[1]?'rgba(38,166,154,.45)':'rgba(239,83,80,.45)'})));
  const rs=ch.addSeries(L.LineSeries,{color:'#A78BFA',lineWidth:1.4,priceLineVisible:false},2);rs.setData(ser('RSI'));[70,30].forEach(p=>rs.createPriceLine({price:p,color:'#475569',lineWidth:1,lineStyle:2,axisLabelVisible:false}));
  const hi=ch.addSeries(L.HistogramSeries,{priceLineVisible:false,lastValueVisible:false},3);hi.setData((D.ind.HIST||[]).map((v,i)=>v==null?null:{time:times[i],value:v,color:v>=0?'#26a69a':'#ef5350'}).filter(Boolean));
  line(ser('MACD'),'#3B82F6',1.1,false,false,3);line(ser('SIG'),'#F97316',1.1,false,false,3);
  const ps=ch.panes();[5,1,1.3,1.3].forEach((f,i)=>ps[i]&&ps[i].setStretchFactor&&ps[i].setStretchFactor(f));
  ch.timeScale().fitContent(); if(LIVE[detailT])updateChartLive(LIVE[detailT].p);
}
function updateChartLive(p){if(!candle||!lastBar)return;const b={...lastBar};const today=new Date().toISOString().slice(0,10);
  if(today>lastBar.time&&new Date().getUTCDay()%6!==0){b.time=today;b.open=lastBar.close;b.high=Math.max(lastBar.close,p);b.low=Math.min(lastBar.close,p)}else{b.high=Math.max(b.high,p);b.low=Math.min(b.low,p)}
  b.close=p;try{candle.update(b);if(b.time!==lastBar.time){lastBar.pending=b}}catch(e){}}
// ---------- başlat ----------
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
if(view==='detail')view='home';
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&S){startLive();const age=Date.now()-new Date(S.built.replace('Z',':00Z'));if(age>3*3600e3)load()}});
load();
