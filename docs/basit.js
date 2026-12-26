// ---------- Basit mod (erdem 15 Ara: dört fikir birlikte; "samimi değil, net") ----------
// Uzman = bugünkü ekran. Basit modda yalnız dil ve düzen değişir; rakamlar motor planından birebir gelir (entry, stop, t1, t2, stop2, SURE_IG).
// Kurallar: sade-mod/oneri.md. 1. hedefte yarısı satılır, zarar kes yerinde kalır ("stopu girişe çek" yazılmaz).
// app.js'den sonra değil ÖNCE yüklenir; burada yalnız fonksiyon tanımı var, app.js'nin değişkenleri çağrı anında kullanılır.
(function(){try{if(localStorage.getItem('mod')==null)localStorage.setItem('mod',JSON.stringify(localStorage.getItem('view2')?'uzman':'basit'))}catch(e){}})();
function BASIT(){return store.get('mod','uzman')==='basit'}
const BSW=()=>{const w=store.get('bsW','haftalik');return w==='aylik'?'aylik':'haftalik'};
const bsCur=()=>MK==='bist'?' ₺':MK==='genel'?'':' $';
const bsF=v=>fmt(v)+bsCur();
const bsP=(v,d=1)=>v==null||isNaN(v)?'—':(v>0?'+':v<0?'−':'')+'%'+Math.abs(v).toFixed(d).replace('.',LANG==='en'?'.':',');
const bsSure=w=>w==='aylik'?LN('≤2 ay','≤2 mo'):LN('≤2 hf','≤2 wk');
function bsNav(){const n=document.getElementById('tabs');if(!n)return;const b=BASIT(),k=b?'b':'u';if(n.dataset.mod===k)return;n.dataset.mod=k;
  if(!n._uz)n._uz=n.innerHTML;if(!b&&!n._bs){document.documentElement.classList.remove('basit');return}n._bs=1;   // ilk açılış Uzman: menüye dokunma
  n.innerHTML=b?[['home','⌂',LN('Bugün','Today')],['aldik','✓',LN('Aldıklarım','My trades')],['ara','⌕',LN('Ara','Search')]].map(([v,i,t])=>`<button data-v="${v}"><i>${i}</i>${t}</button>`).join(''):n._uz;
  n.querySelectorAll('button').forEach(x=>x.onclick=()=>go(x.dataset.v));document.documentElement.classList.toggle('basit',b)}
function bsSwitch(){return `<div class="bssw" role="group" aria-label="${LN('Görünüm','View')}"><button data-mod="basit" class="${BASIT()?'on':''}">${LN('Basit','Simple')}</button><button data-mod="uzman" class="${BASIT()?'':'on'}">${LN('Uzman','Expert')}</button></div>`}
function bsMod(m){store.set('mod',m);bsNav();if(m==='uzman'&&['aldik','ara'].includes(view))view='home';if(view==='more'&&m==='uzman')view='home';detail=null;render()}
// Basit modda ele alınan görünümler; null → app.js kendi ekranını çizer
function bsHTML(){if(!BASIT()||!S)return null;
  if(view==='home')return bsHome();if(view==='aldik')return bsAldik();if(view==='ara')return bsAra();if(view==='more')return bsMore();return null}
function bsBind(){const v=document.getElementById('view');if(!v)return;
  if(!BASIT()&&view==='home'&&!v.querySelector('.bssw')){v.insertAdjacentHTML('afterbegin',`<div class="bstop">${bsSwitch()}</div>`)}
  if(view==='settings'&&!v.querySelector('.bssw'))v.insertAdjacentHTML('afterbegin',`<div class="bstop bsset"><span>${LN('Görünüm','View')}</span>${bsSwitch()}</div>`);
  v.querySelectorAll('[data-mod]').forEach(b=>b.onclick=()=>bsMod(b.dataset.mod));
  v.querySelectorAll('[data-bsw]').forEach(b=>b.onclick=()=>{store.set('bsW',b.dataset.bsw);render()});
  v.querySelectorAll('[data-bsgo]').forEach(b=>b.onclick=()=>go(b.dataset.bsgo));
  v.querySelectorAll('[data-bsk]').forEach(b=>b.onclick=e=>{e.stopPropagation();const[w,t]=b.dataset.bsk.split('|');bsKac(w,t)});
  v.querySelectorAll('[data-bsc]').forEach(b=>b.onclick=()=>b.classList.toggle('acik'))}
// ---------- 1 · Bugünün ilk 3'ü ----------
function bsPiyasa(){const R=S.regime;if(!R)return'';
  // ABD/Genel: liste kuralı SPY'ye bakar (summary.kirilim_kurali.durum) → başlık da SPY'yi söyler. BIST/kripto: kendi endeksi (BN), SPY kuralı yok.
  const kk=(MK==='abd'||MK==='genel')?kkDur():'';let c,m;
  if(kk==='normal'){c=0;m=LN('SPY 200 günlük ortalamanın üstünde: AL var.','SPY is above its 200-day average: BUY on.')}
  else if(kk==='acik'){c=1;m=LN('SPY 200 günlüğün altında, 50 günlüğün üstünde: AL var; 2 aylıkta yarım risk.','SPY is below its 200-day, above its 50-day: BUY on; half risk in 2-month.')}
  else if(kk==='kapali'){c=2;m=LN('SPY 200 ve 50 günlüğün altında: AL bekliyor.','SPY is below its 200-day and 50-day: BUY waiting.')}
  else{const q=price(BN(),R.qqq);c=q>R.s200?(q>R.s50?0:1):2;
    m=[LN('Ana trend yukarı, kısa vade güçlü.','Main trend up, short term strong.'),LN('Ana trend yukarı, kısa vade zayıf.','Main trend up, short term weak.'),LN(BNA()+' 200 günlük ortalamanın altında.',BNA()+' is below its 200-day average.')][c]}
  const ad=[LN('Olumlu','Positive'),LN('Temkinli','Cautious'),LN('Olumsuz','Negative')][c];
  return `<div class="bspy"><i style="background:${['var(--g)','var(--o)','var(--r)'][c]}"></i><div><b>${LN('Piyasa','Market')}: ${ad}</b><small>${m}</small></div></div>`}
function bsListe(w){const d=(S.trades||{})[w]||{};return (d.long||[]).filter(s=>s.side!=='SHORT'&&!s.izleme)}
function bsNok(s){if(s.risk_sev==null)return'';const n=Math.min(5,Math.max(1,(+s.risk_sev)+2)),c=['var(--g)','var(--o)','var(--r)','var(--r)'][s.risk_sev]||'var(--o)';
  return `<div class="bsrk"><small>${LN('Risk','Risk')}: ${esc(rkAd(s))}</small><span>${[1,2,3,4,5].map(i=>`<i style="${i<=n?'background:'+c:''}"></i>`).join('')}</span></div>`}
function bsHome(){const w=BSW(),L=bsListe(w),ilk=L.slice(0,3),nR=(((S.trades||{})[w]||{}).risk||[]).length,nI=((((S.trades||{})[w]||{}).long)||[]).filter(s=>s.side!=='SHORT'&&s.izleme).length,op=(MK==='abd'||MK==='genel')&&TRG.includes('opsiyon');
  const kart=(s,i)=>{const r=ALL[s.t]||s,p=price(s.t,s.close);return `<div class="bskart" data-tr="${w}|${esc(s.t)}|${s.side}"><div class="bsk1"><span class="bsno">${i+1}</span><div class="bsad"><b>${esc(s.t)}</b><small>${esc(r.name?r.name.split(' (')[0]:'')}${r.name?' · ':''}${bsF(p)}</small></div>${bsNok(s)}</div>
    <div class="bs3"><div><small>${LN('1. hedef','Target 1')}</small><b class="up">${bsP(kp(s,s.t1))}</b></div><div><small>${LN('Zarar kes','Stop loss')}</small><b class="dn">${bsP(kp(s,s.stop))}</b></div><div><small>${LN('Süre','Time')}</small><b>${bsSure(w)}</b></div></div>
    ${i===0?`<button class="btn bsbtn">${LN('Nasıl alırım?','How do I buy?')}</button>`:''}</div>`};
  return `<div class="bstop">${bsSwitch()}</div>${window.kilRow?kilRow():''}${bsPiyasa()}
  <p class="bsq">${LN('Ne kadar süre tutacaksın?','How long will you hold?')}</p>
  <div class="bsseg">${[['haftalik',LN('~2 hafta','~2 weeks'),LN(SURE_IG.haftalik+' iş günü',SURE_IG.haftalik+' trading days')],['aylik',LN('~2 ay','~2 months'),LN(SURE_IG.aylik+' iş günü',SURE_IG.aylik+' trading days')]].map(([k,a,b])=>`<button data-bsw="${k}" class="${k===w?'on':''}"><b>${a}</b><small>${b}</small></button>`).join('')}</div>
  <h2>${LN('Bugünün ilk 3’ü','Today’s top 3')}</h2>
  ${ilk.length?ilk.map(kart).join(''):`<div class="card bsyok">${LN('Bugün AL yok. Yeni AL gelince bildirim gelir.','No BUY today. You get a notification when a new BUY comes.')}</div>`}
  ${ilk.length?`<p class="note bsnot">${LN('Sıra: kırılım günü hacmi (sınandı). Sınamada her taramada ilk 3-5 hisse alındı.','Order: breakout-day volume (tested). In testing, the top 3-5 were bought at each scan.')}</p>`:''}
  <p class="bslink"><a data-bsgo="${w}">${LN('Tüm liste','Full list')} (${L.length} ${LN('AL','BUY')}${nI?` · ${nI} ${LN('İZLEME','WATCH')}`:''})</a> · <a data-bsgo="risk">${LN('Riskli','Risky')} (${nR})</a>${op?` · <a data-bsgo="opsiyon">${LN('Opsiyon','Options')} →</a>`:''}</p>`}
// ---------- 2 · Hisse sayfası: cetvel + 3 adım ----------
function bsCetvel(s,p){const X=[s.stop,s.entry,s.t1,s.t2].filter(v=>v!=null),lo0=Math.min(...X),hi0=Math.max(...X),pd=(hi0-lo0)*0.04,lo=Math.min(lo0,Math.max(p,lo0-pd*2)),hi=Math.max(hi0,Math.min(p,hi0+pd*2)),k=v=>hi>lo?Math.min(100,Math.max(0,((v-lo)/(hi-lo))*100)):50,dis=p<lo?'◂ ':p>hi?'▸ ':'▲ ',
    n=(v,t,c)=>v==null?'':`<div class="bsnk" style="left:${k(v).toFixed(1)}%"><small>${t}</small><b style="color:${c}">${fmt(v)}</b></div>`;
  return `<div class="bscet"><div class="bsnr">${n(s.stop,LN('Zarar kes','Stop'),'var(--r)')}${n(s.entry,LN('Al','Buy'),'var(--txt)')}${n(s.t1,LN('1. hedef','T1'),'var(--g)')}${n(s.t2,LN('2. hedef','T2'),'var(--g)')}</div>
    <div class="bsbar"><i class="bsz" style="left:${Math.min(k(s.stop),k(s.entry))}%;width:${Math.abs(k(s.entry)-k(s.stop))}%"></i><i class="bsk" style="left:${k(s.entry)}%;width:${Math.max(0,k(s.t2??s.t1)-k(s.entry))}%"></i></div>
    <div class="bssim" style="left:${Math.min(88,Math.max(12,k(p))).toFixed(1)}%">${dis}${LN('şimdi','now')} ${fmt(p)}</div></div>`}
function bsAlCumle(w,s,p){const tk=tkKay(s.t,w);
  if(tk&&tk.tavsiye==='AL')return LN(`Giriş bugün ${bsF(tk.giris??s.entry)}’dan tetiklendi.`,`Entry triggered today at ${bsF(tk.giris??s.entry)}.`);
  if(tk&&tk.tavsiye==='TUT')return LN(`Giriş ${tkG(tk.giris_t)} günü ${bsF(tk.giris??s.entry)}’dan oldu. Şimdi ${bsF(p)} (${bsP(kp(s,p))}).`,`Entry was on ${tkG(tk.giris_t)} at ${bsF(tk.giris??s.entry)}. Now ${bsF(p)} (${bsP(kp(s,p))}).`);
  const [a,why]=tradeStatus(s,p);
  if(a==='İZLEME')return LN(`Bugün alma. ${why}`,`Don't buy today. ${why}`);
  if(a==='STOP'||a==='HEDEF 2'||/^H1/.test(a))return LN(`Alma: fiyat (${bsF(p)}) planın dışında.`,`Don't buy: price (${bsF(p)}) is outside the plan.`);
  if(s.pending||a==='BEKLE')return LN(`Günlük kapanış ${bsF(s.entry)} üstünde olursa al.`,`Buy if the daily close is above ${bsF(s.entry)}.`);
  return LN(`Bugün kapanışta, ${bsF(s.entry)} civarında.`,`Today at the close, around ${bsF(s.entry)}.`)}
function bsDet(w,s){if(!BASIT()||!s)return;const v=document.getElementById('view');if(!v)return;const p=price(s.t,s.close),N=sureW(w,s),dv=!S.mkt;
  const adim=(n,c,t,m)=>`<div class="bsad2"><span class="bsno" style="background:${c}">${n}</span><div><b>${t}</b><p>${m}</p></div></div>`;
  const h=`<div id="bsd">${bsCetvel(s,p)}
  ${(iz=>adim(1,iz?'var(--mute)':'var(--g)',iz?LN('Bekle','Wait'):LN('Al','Buy'),bsAlCumle(w,s,p)))(!tkKay(s.t,w)&&s.izleme)}
  ${adim(2,'var(--r)',LN('Zarar kes','Stop loss'),LN(`Fiyat ${bsF(s.stop)} altına inerse elindekinin hepsini sat. En çok ${bsP(kp(s,s.stop))}.`,`If the price falls below ${bsF(s.stop)}, sell all of it. At most ${bsP(kp(s,s.stop))}.`))}
  ${adim(3,'var(--b)',LN('Kâr al','Take profit'),s.h1sat===false?LN(`${bsF(s.t1)}’da satma, tut (${bsP(kp(s,s.t1))}). Tamamını ${bsF(s.t2)}’da sat (${bsP(kp(s,s.t2))}); zarar kes yerinde kalır.`,`Don’t sell at ${bsF(s.t1)}, hold (${bsP(kp(s,s.t1))}). Sell all of it at ${bsF(s.t2)} (${bsP(kp(s,s.t2))}); the stop stays where it is.`):LN(`${bsF(s.t1)}’da yarısını sat (${bsP(kp(s,s.t1))}). Kalanı ${bsF(s.t2)}’da sat (${bsP(kp(s,s.t2))}); zarar kes yerinde kalır.${dv?' Yükseliş sürerse uygulama “Elinde tut · zarar kes yükseldi” der.':''}`,`Sell half at ${bsF(s.t1)} (${bsP(kp(s,s.t1))}). Sell the rest at ${bsF(s.t2)} (${bsP(kp(s,s.t2))}); the stop stays where it is.${dv?' If the rise continues, the app says “Hold · stop raised”.':''}`))}
  ${adim('⏱','var(--card2)',LN(`En çok ${N} iş günü`,`At most ${N} trading days`),LN(`${N} iş günü dolunca: zarardaysan sat; kârdaysan zarar kes alış fiyatına çekilir ve kısa bir süre daha tutulur.`,`When ${N} trading days are up: if at a loss, sell; if in profit, the stop moves to the buy price and it is held a little longer.`))}
  <div class="bsbt"><button class="btn" data-bsk="${w}|${esc(s.t)}">${LN('Ne kadar alayım?','How much to buy?')}</button><button class="btn sec" id="bsaldim">${LN('Aldım','I bought')}</button></div>
  <button class="bsayr" id="bsayr">${LN('Ayrıntılar: grafik, R/R, kurulum türü, tam plan','Details: chart, R/R, setup type, full plan')} ▾</button></div>`;
  const bk=v.querySelector('#bk2');if(bk)bk.insertAdjacentHTML('afterend',h);else v.insertAdjacentHTML('afterbegin',h);v.classList.add('bsdet');
  v.querySelector('#bsayr').onclick=()=>{v.classList.toggle('bsdet');v.querySelector('#bsayr').innerHTML=v.classList.contains('bsdet')?LN('Ayrıntılar: grafik, R/R, kurulum türü, tam plan','Details: chart, R/R, setup type, full plan')+' ▾':LN('Ayrıntıları gizle','Hide details')+' ▴';setTimeout(()=>window.dispatchEvent(new Event('resize')),30)};
  v.querySelector('#bsaldim').onclick=()=>pfNew(s.t,w);
  v.querySelectorAll('[data-bsk]').forEach(b=>b.onclick=()=>bsKac(w,s.t))}
// ---------- 3 · Ne kadar alayım? ----------
function bsKac(w,t){const s=Object.values(S.trades[w]||{}).flat().find(x=>x.t===t&&x.side!=='SHORT');if(!s)return;const o=document.createElement('div');o.className='bsmod';document.body.appendChild(o);
  // Para hesabı tamsayıyla: tutar ve fiyatlar 1/10000 birimde BigInt; adet aşağı yuvarlanır (kripto 4 basamak), gösterim için bölmeler yarı-çift (banker) yuvarlama
  const kr=MK==='kripto',D4=10000n,b4=v=>{if(v==null||v==='')return null;let t=String(v).replace(/\s/g,'');if(typeof v==='number'){if(!isFinite(v))return null;t=v.toFixed(4)}else{if(t.includes('.')&&t.includes(','))t=t.replace(/\./g,'');t=t.replace(',','.')}if(!/^-?\d+(\.\d+)?$/.test(t))return null;const ng=t[0]==='-';if(ng)t=t.slice(1);const [a,f='']=t.split('.'),x=BigInt(a)*D4+BigInt((f+'0000').slice(0,4));return ng?-x:x},
    bol=(a,b)=>{if(b===0n)return 0n;const ng=(a<0n)!==(b<0n),A=a<0n?-a:a,B=b<0n?-b:b;let q=A/B;const r=A%B;if(r*2n>B||(r*2n===B&&q%2n===1n))q+=1n;return ng?-q:q},n4=x=>Number(x)/1e4,
    E=b4(s.entry),risk=E!=null&&b4(s.stop)!=null?E-b4(s.stop):null,T1=b4(s.t1),T2=b4(s.t2),yarim=!!s.yarim_risk;let ad=0;
  const sonuc=()=>{const para=b4(store.get('bsPara',''))||0n,yol=store.get('bsYol','esit'),sin=b4(store.get('bsSinir',''))||0n,nf=x=>x.toLocaleString(LOC,{maximumFractionDigits:kr?4:0});
    let sh4=0n;   // adet × 10000
    if(E&&E>0n&&para>=0n&&sin>=0n){const ham4=yol==='esit'?(para/3n)*D4/E:(risk&&risk>0n?sin*D4/risk:0n);sh4=kr?ham4:(ham4/D4)*D4;if(yarim)sh4=kr?sh4/2n:(sh4/D4/2n)*D4}
    ad=n4(sh4);const kay4=risk?bol(sh4*risk,D4):0n,kaz4=T1!=null&&T2!=null?(s.h1sat===false?bol(sh4*(T2-E),D4):bol(sh4*((T1-E)+(T2-E)),2n*D4)):0n,mal4=bol(sh4*E,D4),pay=para>0n?bol(kay4*D4*100n,para):null;
    o.querySelector('#bsres').innerHTML=sh4>0n?`<div class="card bssonuc">${yol==='esit'?`<div>${LN('Bu hisseye','For this stock')}: <b>~${bsF(n4(para/3n))}</b></div>`:''}${yarim?`<div class="bsyar">${LN('Yarım risk: SPY 200 günlük ortalamanın altında, adet yarıya indirildi.','Half risk: SPY is below its 200-day average, the share count is halved.')}</div>`:''}<div class="bsadet">${nf(ad)} ${LN('adet','shares')} <small>(${bsF(n4(mal4))})</small></div>
      <div>${LN('Zarar kes olursa','If the stop is hit')}: <b class="dn">−${bsF(n4(kay4))}</b>${pay!=null?` <small>(${LN('paranın '+bsP(n4(pay)).replace(/^[−+]/,'')+'’i',bsP(n4(pay)).replace(/^[−+]/,'')+' of your money')})</small>`:''}</div>
      <div>${LN('1. ve 2. hedef gelirse','If targets 1 and 2 are hit')}: <b class="up">+${bsF(n4(kaz4))}</b></div></div>`:`<div class="card bsyok">${yol==='esit'?LN('Parayı yaz; adet hesaplanır.','Enter the amount; the share count is calculated.'):LN('Kayıp sınırını yaz; adet hesaplanır.','Enter your loss limit; the share count is calculated.')}</div>`;
    const al=o.querySelector('#bsal');al.hidden=!(ad>0);al.textContent=`${nf(ad)} ${LN('adet aldım','shares bought')}`};
  const ciz=()=>{const yol=store.get('bsYol','esit');
    o.innerHTML=`<div class="bsmi"><div class="bsmh"><div><b>${LN('Ne kadar alayım?','How much to buy?')}</b><small>${esc(t)} · ${bsF(price(t,s.close))}</small></div><button class="bsx" aria-label="${LN('Kapat','Close')}">×</button></div>
    <label>${LN('Bu işe ayırdığım toplam para','Total money for this')}<input id="bspara" inputmode="decimal" value="${esc(store.get('bsPara',''))}" placeholder="10000"></label>
    <div class="bsseg"><button data-yol="esit" class="${yol==='esit'?'on':''}"><b>${LN('3 hisseye eşit böl','Split across 3')}</b></button><button data-yol="sinir" class="${yol==='sinir'?'on':''}"><b>${LN('Kayıp sınırıma göre','By my loss limit')}</b></button></div>
    ${yol==='sinir'?`<label>${LN('Bir işte en çok kaybedeceğim tutar','Most I will lose on one trade')}<input id="bssin" inputmode="decimal" value="${esc(store.get('bsSinir',''))}" placeholder="100"></label>`:''}
    <div id="bsres"></div><button class="btn" id="bsal" hidden></button>
    <p class="note">${LN('Bu bir hesaptır, yatırım tavsiyesi değildir. Zarar kes açılışta boşlukla geçilirse kayıp biraz daha büyük olabilir.','This is a calculation, not investment advice. If the stop is gapped through at the open, the loss can be a little larger.')}</p></div>`;
    o.querySelector('.bsx').onclick=()=>o.remove();o.onclick=e=>{if(e.target===o)o.remove()};
    o.querySelectorAll('[data-yol]').forEach(b=>b.onclick=()=>{store.set('bsYol',b.dataset.yol);ciz()});
    [['#bspara','bsPara'],['#bssin','bsSinir']].forEach(([id,k])=>{const i=o.querySelector(id);if(i)i.oninput=()=>{store.set(k,i.value);sonuc()}});
    o.querySelector('#bsal').onclick=()=>{o.remove();pfNew(t,w);if(pfEdit){pfEdit.qty=ad;render()}};sonuc()};
  ciz()}
// ---------- 4 · Aldıklarım: motor durumu → tek cümle (oneri.md tablosu) ----------
const BITEN=['h2','stop','h1stop','iptal','sure','tetiklenmedi','bozuldu'];
function bsDurum(k,w){const kal=v=>{const p=price(k.t,k.son);return v!=null&&p?bsP((v/p-1)*100):'—'};
  if(k.durum==='h2')return['ys',LN('Sat · 2. hedef geldi','Sell · target 2 hit'),LN(`${bsF(k.t2)} görüldü: kalanı sat, sonra “Sattım”a bas.`,`${bsF(k.t2)} reached: sell the rest, then tap “Sold”.`)];
  if(k.durum==='stop'||k.durum==='h1stop'){const z=k.stop2??k.stop;return['kr',LN('Sat · zarar kes geldi','Sell · stop hit'),LN(`Zarar kes ${bsF(z)} görüldü: kalanın hepsini sat, sonra “Sattım”a bas.`,`Stop ${bsF(z)} reached: sell all of the rest, then tap “Sold”.`)]}
  if(k.durum==='sure')return['gr',LN('Sat · süre doldu','Sell · time up'),LN(`${sureW(w,k)} iş günü doldu: kalanı sat.`,`${sureW(w,k)} trading days are up: sell the rest.`)];
  if(k.durum==='bozuldu')return['kr',LN('Sat · teknik bozuldu','Sell · technical breakdown'),LN(`${esc(k.neden||'Kurulum bozuldu')}: kalanı sat.`,`${esc(k.neden||'Setup broke down')}: sell the rest.`)];
  if(k.durum==='iptal'||k.durum==='tetiklenmedi')return['gr',LN('Alınmadı','Not bought'),LN('Giriş gelmeden süre doldu ya da zarar kes görüldü.','Time ran out or the stop was hit before entry.')];
  if(k.durum==='devam')return['mv',LN('Elinde tut · zarar kes yükseldi','Hold · stop raised'),LN(`2. hedef (${bsF(k.t2)}) geçildi. Yeni zarar kes ${bsF(k.stop2)}: altına inerse kalanı sat.`,`Target 2 (${bsF(k.t2)}) passed. New stop ${bsF(k.stop2)}: sell the rest if it falls below.`)];
  if(k.uzatildi)return['mv',LN('Süre doldu · zarar kes alışa çekildi','Time up · stop moved to buy price'),LN(`Zarar kes ${bsF(k.giris)}. En geç ${tkG(k.bitis2)} tarihinde sat.`,`Stop ${bsF(k.giris)}. Sell by ${tkG(k.bitis2)} at the latest.`)];
  if(k.durum==='h1'&&k.h1sat===false)return['ys',LN('Elinde tut · 1. hedef geçildi','Hold · target 1 passed'),LN(`1. hedef (${bsF(k.t1)}) geldi; bu kuralda satış yok. Tamamını 2. hedefe ${bsF(k.t2)} (${kal(k.t2)} kaldı) kadar tut; zarar kes yerinde: ${bsF(k.stop)}.`,`Target 1 (${bsF(k.t1)}) hit; this rule does not sell there. Hold all of it up to target 2 ${bsF(k.t2)} (${kal(k.t2)} to go); stop stays at ${bsF(k.stop)}.`)];
  if(k.durum==='h1')return['tr',LN('Yarısını sat · kalanı tut','Sell half · hold the rest'),LN(`1. hedef (${bsF(k.t1)}) geldi. Kalanı 2. hedefe ${bsF(k.t2)} (${kal(k.t2)} kaldı) kadar tut; zarar kes yerinde: ${bsF(k.stop)}.`,`Target 1 (${bsF(k.t1)}) hit. Hold the rest up to target 2 ${bsF(k.t2)} (${kal(k.t2)} to go); stop stays at ${bsF(k.stop)}.`)];
  if(k.tavsiye==='AL'||k.yeni_tetik)return['ys',LN('Al · bugün','Buy · today'),LN(`Al ${bsF(k.giris??k.entry)}. Zarar kes ${bsF(k.stop)} · 1. hedef ${bsF(k.t1)}.`,`Buy ${bsF(k.giris??k.entry)}. Stop ${bsF(k.stop)} · target 1 ${bsF(k.t1)}.`)];
  if(k.durum==='bekliyor'||k.tavsiye==='BEKLE')return['gr',LN('Bekle','Wait'),LN(`Günlük kapanış ${bsF(k.entry)} üstünde olursa al. Zarar kes ${bsF(k.stop)}.`,`Buy if the daily close is above ${bsF(k.entry)}. Stop ${bsF(k.stop)}.`)];
  return['ys',LN('Elinde tut','Hold'),LN(`1. hedefe ${kal(k.t1)} kaldı. Zarar kes ya da hedef gelene, süre dolana kadar tut.`,`${kal(k.t1)} to target 1. Hold until the stop or a target is hit, or time runs out.`)]}
// Portföy pozisyonu: aynı hissenin motor takip kaydı varsa onun durumu; yoksa portföy yönlendirmesi (pfGuide)
function bsPfDurum(x,p){const g=pfGuide(x,p),N=g&&g.N||SURE_IG[x.kind],gun=pfGun(x);
  // Portföy kolu (kol/portfoy 5728678) pfGuide'ı oneri.md durumlarıyla döndürüyor: etiket + tek cümle (.why). Varsa onu kullan, Basit dilde "stop" → "zarar kes".
  if(g&&g.why&&/·|Elinde tut/.test(g.a||'')){const zk=t=>String(t).replace(/\bstop\b/gi,m=>LN('zarar kes','stop'));const c=/^Sat · (stop|zarar)/.test(g.a)?'kr':/^Sat/.test(g.a)?(/2\. hedef/.test(g.a)?'ys':'gr'):/Yarısını/.test(g.a)?'tr':/yükseldi|alışa/.test(g.a)?'mv':'ys';return[c,zk(g.a),zk(g.why)]}
  if(g.a==='STOP')return['kr',LN('Sat · zarar kes geldi','Sell · stop hit'),LN(`Zarar kes ${bsF(x.stop)} görüldü: kalanın hepsini sat, sonra “Sattım”a bas.`,`Stop ${bsF(x.stop)} reached: sell all of the rest, then tap “Sold”.`)];
  if(g.a==='HEDEF 2')return['ys',LN('Sat · 2. hedef geldi','Sell · target 2 hit'),LN(`${bsF(x.t2)} görüldü: kalanı sat, sonra “Sattım”a bas.`,`${bsF(x.t2)} reached: sell the rest, then tap “Sold”.`)];
  if(g.a==='HEDEF 1')return['tr',LN('Yarısını sat · kalanı tut','Sell half · hold the rest'),LN(`1. hedef (${bsF(x.t1)}) geldi. Kalanı 2. hedefe ${bsF(x.t2)} kadar tut; zarar kes yerinde: ${bsF(x.stop)}.`,`Target 1 (${bsF(x.t1)}) hit. Hold the rest up to target 2 ${bsF(x.t2)}; stop stays at ${bsF(x.stop)}.`)];
  if(N&&gun!=null&&gun>=N)return['gr',LN('Süre doldu','Time up'),LN(`${N} iş günü doldu: zarardaysan sat; kârdaysan zarar kes alış fiyatına (${bsF(x.entry)}) çekilir.`,`${N} trading days are up: if at a loss, sell; if in profit, the stop moves to the buy price (${bsF(x.entry)}).`)];
  return['ys',LN('Elinde tut','Hold'),x.stop!=null?LN(`Zarar kes ${bsF(x.stop)}${x.t1!=null?` · 1. hedef ${bsF(x.t1)}`:''}.`,`Stop ${bsF(x.stop)}${x.t1!=null?` · target 1 ${bsF(x.t1)}`:''}.`):LN('Zarar kes girilmemiş: Portföy’de pozisyona dokunup ekle.','No stop entered: tap the position in Portfolio to add one.')]}
function bsGun(g,N){if(g==null||!N)return'';g=Math.min(Math.max(g,0),N);return `<div class="bsgun"><small>${LN('Gün','Day')} ${g} / ${N}</small><span><i style="width:${(g/N*100).toFixed(0)}%"></i></span></div>`}
// Giriş ve çıkış seviyeleri (erdem 21 Ara: "Giriş çıkış yerleri de yazmıyor"): takip ve portföy kartlarında her zaman görünür
function bsSev(e,st,t1,t2,h1){const c=(a,v,x)=>`<div><small>${a}</small><b${x?` class="${x}"`:''}>${v!=null?fmt(v):'—'}</b></div>`;
  return `<div class="bs3 bs4">${c(LN('Giriş','Entry'),e)}${c(LN('Zarar kes','Stop'),st,'dn')}${c(LN('1. hedef','Target 1')+(h1?' ✓':''),t1,'up')}${c(LN('2. hedef','Target 2'),t2,'up')}</div>`}
function bsKart(t,p,ch,d,gun,ek,ayr,fn){const[c,a,m]=d;return `<div class="bskart bsal" data-bsc><div class="bsk1"><div class="bsad"><b>${esc(t)}</b></div><div class="bspx">${p!=null?`<b>${bsF(p)}</b>`:`<b class="dn">${LN('Fiyat yok','No price')}</b>`}${ch!=null?` <small>${bsP(ch)}</small>`:''}${fn?`<div>${fn}</div>`:''}</div></div>
  <div class="bsdr ${c}">${a}</div><p class="bsm">${m}</p>${gun}${ek||''}<div class="bsayd">${ayr}</div></div>`}
function bsAldik(){const pz=MK,P=PF().filter(x=>pz==='genel'||pzT(x.t)===pz),T=S.takip||{},o=[];
  const tkBul=(t,w)=>(((T[w]||{}).acik||[]).find(k=>k.t===t&&k.giris!=null));
  P.forEach(x=>{const F=pfFiyat(x.t),p=F.p,k=WIN[x.kind]?tkBul(x.t,x.kind):null,d=k?bsDurum(k,x.kind):p==null?['gr',LN('Durum yok','No status'),LN('Bu hisse için fiyat alınamadı; durum gösterilmiyor.','No price for this stock; status not shown.')]:bsPfDurum(x,p),N=k?sureW(x.kind,k):SURE_IG[x.kind],ch=kzYuz(x.side,x.entry,p);   // denetim #19: Uzman ile aynı fiyat ve formül
    o.push(bsKart(x.t,p,ch,d,bsGun(pfGun(x),N),bsSev(x.entry,x.stop,x.t1,x.t2,k&&k.h1),LN(`Alış ${bsF(x.entry)}${x.qty?` · ${x.qty} adet`:''}${x.date?` · ${tkG(x.date)}`:''}${k?` · takip: ${k.tavsiye||k.durum}`:''}`,`Bought ${bsF(x.entry)}${x.qty?` · ${x.qty} shares`:''}${x.date?` · ${tkG(x.date)}`:''}${k?` · tracking: ${k.tavsiye||k.durum}`:''}`)+(p==null?'':(g=>g.an?' · '+esc(g.an):'')(pfGuide(x,p))),p==null?'':pfFiyatNot(F)))});
  const tk=[];['haftalik','aylik'].forEach(w=>((T[w]||{}).acik||[]).forEach(k=>{if(k.side==='SHORT'||P.some(x=>x.t===k.t))return;const F0=pfFiyat(k.t),F=F0.p!=null?F0:{p:k.son??null,kaynak:k.son!=null?'kapanis':'yok',guncel:false},p=F.p,g=k.giris_t?Math.max(0,isG(k.giris_t,new Date())-1):null,
    ch=kzYuz('LONG',k.giris,p);tk.push(bsKart(k.t,p,ch,bsDurum(k,w),k.giris!=null&&!BITEN.includes(k.durum)?bsGun(g,tkSure(w)):'',bsSev(k.giris??k.entry,k.uzatildi?k.giris:(k.stop2??k.stop),k.t1,k.t2,k.h1)+`<small class="bsw">${w==='aylik'?LN('~2 ay','~2 months'):LN('~2 hafta','~2 weeks')}</small>`,
      LN(`Açılış ${tkG(k.acildi)}${k.R!=null?` · sonuç ${String((Math.round(k.R*100)/100)).replace('.',',')}R`:''}`,`Opened ${tkG(k.acildi)}${k.R!=null?` · result ${Math.round(k.R*100)/100}R`:''}`)+(k.why?' · '+esc(k.why):''),p==null?'':pfFiyatNot(F)))}));
  return `<h2>${LN('Aldıklarım','My trades')}</h2>${o.length?o.join(''):`<div class="card bsyok">${LN('Portföyde pozisyon yok. Bir hissede “Aldım”a basınca burada görünür.','No positions in your portfolio. Tap “I bought” on a stock and it appears here.')}</div>`}
  ${tk.length?`<h3 class="tkh">${LN('Önerilerin durumu (takip)','Status of the picks (tracking)')}</h3><p class="note">${LN('Uygulamanın kendi kâğıt üstü takibi; almadıysan bilgi içindir.','The app’s own paper tracking; for information if you did not buy.')}</p>${tk.join('')}`:''}
  <p class="bslink"><a data-bsgo="port">${LN('Varlıklarım ayrıntısı','My holdings details')} →</a></p>`}
// ---------- Ara · Daha fazla ----------
function bsAra(){return `<h2>${LN('Ara','Search')}</h2><input id="q" type="search" placeholder="${LN('Hisse ara (ör. NVDA)','Search a stock (e.g. NVDA)')}" value="${esc(store.get('q',''))}" autocapitalize="characters" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="search"><div id="sres">${sresHTML()}</div>`}
function bsMoreIt(){return [['kilavuz','?',LN('Kullanım kılavuzu','User guide')],['arac','✚',LN('Para planı · paranı nasıl bölersin','Money plan · how to split your money')],['uzun','◆',LN('Uzun vade','Long term')],['trade','⇅',LN('İşlemler (tüm liste)','Trades (full list)')],['draw','✎',LN('Grafik ve çizim','Chart & drawing')],['news','≡',LN('Haberler','News')],...(MK==='kripto'?[]:[['analist','★',LN('Fonlar ve analistler','Funds & analysts')]]),['port','$',LN('Varlıklarım ayrıntısı','My holdings details')],['settings','⚙',LN('Ayarlar','Settings')]]}
function bsMore(){const it=bsMoreIt();
  return `<div class="bstop">${bsSwitch()}</div><h2>${LN('Daha fazla','More')}</h2>`+it.map(([v,i,t])=>`<button class="mrow" data-bsgo="${v}"><i>${i}</i><span><b>${t}</b></span><em>›</em></button>`).join('')}
