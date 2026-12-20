(()=>{window.__PL=[];let LW;Object.defineProperty(window,'LightweightCharts',{configurable:true,get(){return LW},set(v){
  const cc=v.createChart,csm=v.createSeriesMarkers;LW=Object.assign({},v,{createSeriesMarkers:(se,ms,...r)=>{window.__MK=(window.__MK||[]).concat([{se,ms}]);return csm(se,ms,...r)},createChart:(...a)=>{const ch=cc(...a);window.__PL=[];window.__MK=[];window.__CH=ch;const as=ch.addSeries.bind(ch);
    ch.addSeries=(...b)=>{const s=as(...b);const cp=s.createPriceLine.bind(s);s.createPriceLine=o=>{const l=cp(o);window.__PL.push({s,o,l});return l};return s};return ch}});}});
  const gz=()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true};setInterval(gz,300);})();
