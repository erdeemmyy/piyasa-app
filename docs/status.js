// wl_status.py'nin birebir JS karşılığı: anlık fiyata göre net aksiyon -> [aksiyon, açıklama, renk]
const G='#22C55E',R_='#F87171',O='#F59E0B',Gr='#94A3B8';
const f2=v=>v==null?'—':Number(v).toLocaleString((window.LOC||'tr-TR'),{minimumFractionDigits:2,maximumFractionDigits:2});
const f1=v=>Number(v).toLocaleString((window.LOC||'tr-TR'),{minimumFractionDigits:1,maximumFractionDigits:1});
const pc=(a,b)=>(a/b-1)*100;
function swing(sw,p){const E=sw.entry,S=sw.stop,T1=sw.t1,T2=sw.t2;
 if(sw.side==='LONG'){
  if(p<=S)return['STOP','Fiyat stopun altında: long pozisyonu kapat, kurgu bozuldu.',R_];
  if(p>=T2)return['KÂR AL','H2 hedefi görüldü: pozisyonu kapat.',G];
  if(p>=T1)return['KÂR AL (yarı)',`H1 görüldü: yarısını sat, stopu girişe (${f2(E)}) çek.`,G];
  const d=pc(p,E);
  if(Math.abs(d)<=1.5)return['AL',`Fiyat giriş bölgesinde (${f2(E)}). Stop ${f2(S)}.`,G];
  if(d>1.5)return['BEKLE',`Girişin %${f1(d)} üstünde: kovalama, ${f2(E)} civarına geri çekilmede al.`,O];
  return['BEKLE',`Girişin %${f1(-d)} altında, stopa %${f1(pc(p,S))}: ${f2(E)} üstü kapanış gelmeden alma.`,O];}
 if(p>=S)return['STOP','Fiyat stopun üstünde: short pozisyonu kapat.',R_];
 if(p<=T2)return['KÂR AL','H2 hedefi görüldü: short pozisyonu kapat.',G];
 if(p<=T1)return['KÂR AL (yarı)',`H1 görüldü: yarısını kapat, stopu girişe (${f2(E)}) çek.`,G];
 const d=pc(p,E);
 if(Math.abs(d)<=1.5)return['SHORT AÇ',`Fiyat short giriş bölgesinde (${f2(E)}). Stop ${f2(S)}.`,R_];
 if(d<-1.5)return['BEKLE',`Girişin %${f1(-d)} altında: kovalama, ${f2(E)} civarına tepkide short.`,O];
 return['BEKLE',`Girişin %${f1(d)} üstünde, stopa yakın: ${f2(E)} altı kapanış gelmeden açma.`,O];}
function pattern(q,p){const T=q.trigger,S=q.stop,Tg=q.target;
 if(T==null||S==null)return['İZLE','Kırılım yönü belli değil; sınır çizgilerinin kapanışla kırılmasını izle.',Gr];
 const done=/KIRILDI|TAMAMLANDI/.test(q.name);
 if(q.bull){
  if(p<=S)return['UZAK DUR',`Formasyon bozuldu: fiyat formasyon stopunun (${f2(S)}) altında.`,R_];
  if(Tg&&p>=Tg)return['KÂR AL',`Formasyon hedefi (${f2(Tg)}) görüldü.`,G];
  if(p>=T)return[done?'TUT / AL':'AL (teyit kapanışla)',(done?'Kırılım geçerli':`Kırılım seviyesi ${f2(T)} seans içinde aşıldı; günlük kapanış üstünde kalırsa teyit`)+(Tg?`; hedefe %${f1(pc(Tg,p))} kaldı.`:'.'),G];
  const lv=T/1.01;
  if(done&&p>=lv*0.985)return['AL (geri test)',`Kırılan seviye (${f2(lv)}) artık destek ve test ediliyor: alım bölgesi, ${f2(S)} altı kapanışta çık.`,G];
  if(done)return['BEKLE',`Kırılım başarısız olabilir, fiyat ${f2(lv)} seviyesinin altına döndü: ${f2(T)} üstü kapanış gelirse al, ${f2(S)} altı kapanışta iptal.`,O];
  return['BEKLE',`Kırılıma %${f1(pc(T,p))} kaldı: ${f2(T)} üstü günlük kapanışta al, stop ${f2(S)}.`,O];}
 if(p>=S)return['İPTAL',`Düşüş formasyonu bozuldu: fiyat ${f2(S)} üstünde.`,G];
 if(Tg&&p<=Tg)return['HEDEF',`Düşüş hedefi (${f2(Tg)}) görüldü; short kâr al.`,G];
 if(p<=T)return['SAT / ALMA',(done?'Düşüş teyitli':`${f2(T)} seans içinde kırıldı; kapanış altında kalırsa teyit`)+(Tg?`; hedef ${f2(Tg)}.`:'.'),R_];
 const lv=T/0.99;
 if(done&&p<=lv*1.015)return['SAT / SHORT (geri test)',`Kırılan seviye (${f2(lv)}) artık direnç ve test ediliyor: short bölgesi, ${f2(S)} üstü kapanışta çık.`,R_];
 if(done)return['DİKKAT',`Fiyat kırılan seviyenin (${f2(lv)}) üstüne döndü: düşüş zayıfladı, ${f2(S)} üstü kapanışta formasyon iptal.`,O];
 return['DİKKAT',`Düşüş kırılımına %${f1(pc(p,T))} var: ${f2(T)} altı kapanışta sat / alma.`,O];}
function buyzone(r,p){const bs=(r.buys||[]).map(x=>x[0]),S=r.stop,W=['%40','%35','%25'];
 if(p<=S)return['STOP',`Fiyat stopun (${f2(S)}) altında: alım planı iptal.`,R_];
 if(!bs.length)return['İZLE','Kademe yok.',Gr];
 for(let k=0;k<bs.length;k++)if(Math.abs(pc(p,bs[k]))<=1.5)return[`AL (A${k+1})`,`A${k+1} bölgesinde (${f2(bs[k])}): ${W[k]} kademe al, stop ${f2(S)}.`,G];
 if(p>bs[0])return['BEKLE',`A1'e (${f2(bs[0])}) %${f1(pc(p,bs[0]))} var: o seviyeye gelmeden alma.`,O];
 let k=0;bs.forEach((a,i)=>{if(p<a)k=i});const nxt=bs[k+1];const alin=bs.slice(0,k+1).map((_,i)=>'A'+(i+1)).join(' + ');
 return[`AL (${alin})`,`Fiyat A${k+1} altında: ${alin} kademe${k?'leri':'si'} alınabilir`+(nxt?`; sıradaki A${k+2} ${f2(nxt)} (%${f1(pc(p,nxt))} aşağıda)`:'')+`, stop ${f2(S)}.`,G];}
function swingR(r,p){const a=swing(r.swing,p),q=r.pattern;
 if(q&&r.swing.why.startsWith(q.name.slice(0,10))&&!/^(STOP|KÂR AL)/.test(a[0]))return pattern(q,p);return a;}
function general(r,p){
 if(r.swing)return swingR(r,p);
 if(r.cls==='ALIM BÖLGESİNDE')return buyzone(r,p);
 if(r.pattern)return pattern(r.pattern,p);
 const s1=r.sells&&r.sells.length?r.sells[0][0]:null,a1=r.buys&&r.buys.length?r.buys[0][0]:null;
 if(r.cls==='TEKNİK OLUMLU'){if(a1&&p<=a1*1.015)return['AL (A1)',`Trend olumlu ve fiyat A1 geri çekilme bölgesinde (${f2(a1)}).`,G];
  return['BEKLE',a1?`Trend olumlu ama fiyat yukarıda: A1 ${f2(a1)} civarına geri çekilmede al.`:'Trend olumlu; geri çekilme bekle.',O];}
 if(r.cls==='ZAYIF / BEKLE')return['ALMA','Haftalık trend aşağı'+(s1?`: ${f2(s1)} üstü kapanış ve dip oluşumu olmadan alma.`:'.'),R_];
 return['BEKLE',a1&&s1?`${f2(a1)} desteği ile ${f2(s1)} direnci arasında: hangi yöne kapanışla kırarsa o yönde işlem.`:'Yön belirsiz.',Gr];}
