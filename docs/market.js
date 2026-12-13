// Piyasa sekmesi: genel durum (Türkçe yorum), göstergeler, sektör rotasyonu / para akışı, haberler (Türkçe).
// Veri: data/market.json (engine/market_news.py). Portföyde olup haber dosyasında bulunmayan hisseler için Finnhub'dan canlı (İngilizce) haber.
let MK=null, FHN={};
let mkPer=store.get('mkper','w1'), mkNews=store.get('mknews','port');
const PER={d1:'1G',w1:'1H',m1:'1A',m3:'3A'};
const QC={'Lider':'var(--g)','Toparlanıyor':'var(--b)','Zayıflıyor':'var(--o)','Geride':'var(--r)'};
async function loadMarket(){try{const r=await fetch('data/market.json?'+Date.now(),{cache:'no-store'});if(r.ok)MK=await r.json()}catch(e){}
  if(!detail&&(view==='piyasa'||view==='home'))render(true)}
function ago(ts){const m=Math.max(1,Math.round((Date.now()/1000-ts)/60));return m<60?`${m} dk önce`:m<1440?`${Math.round(m/60)} sa önce`:`${Math.round(m/1440)} gün önce`}
const SENT_P=/beat|surge|soar|jump|rall|record|upgrade|raise|boost|tops|strong|wins|contract|partnership|approv|bullish|outperform|expands|gain/i,
      SENT_N=/miss|plunge|tumble|slump|drop|fall|sink|downgrade|cut|lawsuit|probe|investigat|recall|weak|warn|bearish|underperform|halt|delay|loss|decline|layoff|fraud|offering/i;
function newsItem(x,t){const ttl=x.tr||x.en||'',sm=x.str||x.sen||'',s=x.s||0;
  return `<a class="news" href="${esc(typeof safeU=='function'?safeU(x.url):(/^https?:\/\//i.test(x.url||'')?x.url:'#'))}" target="_blank" rel="noopener"><div class="nh"><span class="sd ${s>0?'p':s<0?'n':''}" title="${s>0?'olumlu':s<0?'olumsuz':'nötr'}"></span><b>${esc(ttl)}</b></div>
  ${sm?`<div class="ns">${esc(sm)}</div>`:''}<div class="nm">${t?`<span class="ntk" data-nt="${esc(t)}">${esc(t)}</span>`:''}${esc(x.src||'')} · ${ago(x.ts)}${!x.tr&&x.en?' · <i>EN</i>':''}${s?` · <span class="${s>0?'up':'dn'}">${s>0?'olumlu':'olumsuz'}</span>`:''}</div></a>`}
function stockNews(t){return (MK&&MK.news.stocks[t])||FHN[t]||null}
async function fhNews(t){if(FHN[t]||!key())return;FHN[t]=[];const to=new Date(),fr=new Date(Date.now()-7*864e5),d=x=>x.toISOString().slice(0,10);
  try{const r=await fetch(`https://finnhub.io/api/v1/company-news?symbol=${encodeURIComponent(t)}&from=${d(fr)}&to=${d(to)}&token=${encodeURIComponent(key())}`);const j=await r.json();
    FHN[t]=(Array.isArray(j)?j:[]).slice(0,6).map(n=>({en:n.headline,sen:(n.summary||'').slice(0,240),src:n.source,url:n.url,ts:n.datetime,s:SENT_P.test(n.headline)&&!SENT_N.test(n.headline)?1:SENT_N.test(n.headline)&&!SENT_P.test(n.headline)?-1:0}))}catch(e){}}
const pp=v=>v==null?'—':`<span class="${v>0?'up':v<0?'dn':'mt'}">${v>0?'+':''}${v.toFixed(1).replace('.',',')} p</span>`;
function heat(v,max){if(v==null)return'var(--card2)';const a=Math.min(1,Math.abs(v)/max)*0.75+0.1;return v>=0?`rgba(34,197,94,${a})`:`rgba(248,113,113,${a})`}
function secVal(s){if(mkPer==='d1'&&LIVE[s.t]?.pc)return(price(s.t,s.close)/LIVE[s.t].pc-1)*100;return s[mkPer]}
function mkHTML(){if(!MK)return'<h2>Piyasa</h2><div class="empty">Piyasa verisi henüz üretilmedi. Analizi bir kez çalıştırınca gelir.</div>';
  const b=new Date(MK.built.replace('Z',':00Z')),sec=[...MK.sectors].sort((a,b)=>(secVal(b)??-99)-(secVal(a)??-99)),mx={d1:2.5,w1:5,m1:9,m3:15}[mkPer];
  const pr=(v,u)=>v==null?'—':u==='%'?'%'+v.toLocaleString('tr-TR',{maximumFractionDigits:2,minimumFractionDigits:2}):fmt(v);
  return `<h2>Piyasa <small>üretim ${b.toLocaleString('tr-TR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})}</small></h2>
  <div class="card regime"><b>Genel piyasa durumu</b><ul class="tx">${MK.overview.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>
  <div class="card" style="overflow-x:auto"><table><tr><th>Gösterge</th><th>Son</th><th>1G</th><th>1H</th><th>1A</th></tr>${MK.indicators.map(x=>{const p=x.t==='SPY'||x.t==='QQQ'||x.t==='IWM'||x.t==='DIA'?price(x.t,x.close):x.close;return `<tr><td>${esc(x.name)}</td><td>${pr(p,x.u)}</td><td>${pct(x.d1,1)}</td><td>${pct(x.w1,1)}</td><td>${pct(x.m1,1)}</td></tr>`}).join('')}</table></div>
  <div class="sec">Sektör rotasyonu · para nereye kaydı</div>
  <div class="card" style="border-left:4px solid var(--gold)"><ul class="tx">${MK.rotation.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>
  <div class="seg">${Object.entries(PER).map(([k,l])=>`<button data-mkper="${k}" class="${k===mkPer?'on':''}">${l}</button>`).join('')}</div>
  <div class="heat">${sec.map(s=>{const v=secVal(s);return `<div class="hc" style="background:${heat(v,mx)}"><b>${esc(s.name)}</b><span>${v==null?'—':(v>0?'+':'')+v.toFixed(1).replace('.',',')+'%'}</span><small>${esc(s.t)} · <i style="color:${QC[s.quad]}">●</i> ${esc(s.quad)}${s.a200?' · ↑200G':' · ↓200G'}</small></div>`}).join('')}</div>
  <div class="card" style="overflow-x:auto"><table><tr><th>Para akışı</th><th>S&P'ye göre 1H</th><th>1A</th><th>Hacim</th><th>Durum</th></tr>${MK.sectors.map(s=>`<tr><td>${esc(s.name)}</td><td>${pp(s.rs1w)}</td><td>${pp(s.rs1m)}</td><td>${s.vr==null?'—':'×'+s.vr.toFixed(2).replace('.',',')}</td><td style="color:${QC[s.quad]}">${esc(s.quad)}</td></tr>`).join('')}</table>
  <div class="note">Sıralama para akışı skoruna göre: S&P 500'e göre göreli getiri (1 hafta ağırlıklı) + son 5 günün işlem hacmi / 50 gün ortalaması + Chaikin para akışı. Durum (RRG): <b style="color:var(--g)">Lider</b> güçlü ve hızlanıyor · <b style="color:var(--o)">Zayıflıyor</b> güçlü ama ivme kaybediyor · <b style="color:var(--r)">Geride</b> · <b style="color:var(--b)">Toparlanıyor</b> zayıf ama ivme kazanıyor.</div></div>
  <div class="sec">Haberler</div>
  <div class="seg">${[['port','Portföy'],['iz','Hisseler'],['mk','Piyasa'],['tr','Türkçe kaynak']].map(([k,l])=>`<button data-mknews="${k}" class="${k===mkNews?'on':''}">${l}</button>`).join('')}</div>
  <div id="mkn">${mkNewsHTML()}</div>
  <p class="note">Başlıklar İngilizce kaynaklardan otomatik Türkçeye çevrilir (EN işaretli olanlar çevrilemedi). Yeşil/kırmızı nokta başlığa göre kaba bir olumlu/olumsuz sınıflamadır. Habere dokununca kaynağı açılır. Yatırım tavsiyesi değildir.</p>`}
function mkNewsHTML(){const N=MK.news;
  if(mkNews==='mk')return N.market.map(x=>newsItem(x)).join('')||'<div class="empty">Piyasa haberi yok</div>';
  if(mkNews==='tr')return N.tr.map(x=>newsItem(x)).join('')||'<div class="empty">Türkçe kaynaktan haber alınamadı</div>';
  if(mkNews==='iz'){const all=Object.entries(N.stocks).flatMap(([t,L])=>L.map(x=>[t,x])).sort((a,b)=>b[1].ts-a[1].ts).slice(0,80);return all.map(([t,x])=>newsItem(x,t)).join('')||'<div class="empty">Hisse haberi yok</div>'}
  const P=[...new Set(PF().map(x=>x.t))];if(!P.length)return'<div class="empty">Portföyün boş. Portföy sekmesinden pozisyon ekleyince haberleri burada görünür.</div>';
  const miss=P.filter(t=>!stockNews(t));if(miss.length&&key())Promise.all(miss.slice(0,15).map(fhNews)).then(()=>{const e=$('#mkn');if(e&&mkNews==='port'){e.innerHTML=mkNewsHTML();mkBind()}});
  const all=P.flatMap(t=>(stockNews(t)||[]).map(x=>[t,x])).sort((a,b)=>b[1].ts-a[1].ts);
  return (all.map(([t,x])=>newsItem(x,t)).join('')||'<div class="empty">Portföy hisseleri için son günlerde haber yok</div>')+(miss.length&&!key()?`<div class="note">${esc(miss.join(', '))} haber dosyasında yok; ayarlara Finnhub anahtarı girersen canlı (İngilizce) haberleri gelir.</div>`:'')}
function mkBind(){document.querySelectorAll('[data-mkper]').forEach(b=>b.onclick=()=>{mkPer=b.dataset.mkper;store.set('mkper',mkPer);render(true)});
  document.querySelectorAll('[data-mknews]').forEach(b=>b.onclick=()=>{mkNews=b.dataset.mknews;store.set('mknews',mkNews);render(true)});
  document.querySelectorAll('[data-nt]').forEach(e=>e.onclick=ev=>{ev.preventDefault();ev.stopPropagation();openStock(e.dataset.nt)})}
function stockNewsHTML(t){const L=stockNews(t);
  if(!L&&key()&&!FHN[t]){fhNews(t).then(()=>{if(detail&&detail.t===t&&$('#dbody .seg [data-tab="hab"].on'))body('hab')});return'<div class="empty">haberler yükleniyor…</div>'}
  return (L||[]).map(x=>newsItem(x)).join('')||'<div class="card note">Son günlerde bu hisse için haber yok.</div>'}
function mkHomeCard(){if(!MK)return'';const top=(MK.news.market||[]).slice(0,3);
  return `<div class="card" data-go="piyasa" style="cursor:pointer;border-left:4px solid var(--gold)"><b>Piyasa özeti</b><ul class="tx">${MK.overview.slice(0,2).map(x=>`<li>${esc(x)}</li>`).join('')}${MK.rotation.slice(0,1).map(x=>`<li>${esc(x)}</li>`).join('')}</ul><div class="note" style="margin:4px 0 0">Sektör rotasyonu ve haberler için dokun →</div></div>
  ${top.length?`<div class="sec">Öne çıkan haberler</div>${top.map(x=>newsItem(x)).join('')}`:''}`}
