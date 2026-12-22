/* Olympic Radar: one small line chart, drawn at the width it gets. Charts run left to right in both languages. */
(function(){
var NS='http://www.w3.org/2000/svg',HE=false,COL='#1d5fb4';
function el(n,a,p){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
function fmt(v,k){return k==='pct'?Math.round(v*100)+'%':k==='num1'?v.toFixed(1):String(Math.round(v))}
function T(s){return Date.parse(s+'T00:00:00Z')}
function fdate(s){var p=s.split('-');return HE?(+p[2])+'.'+(+p[1])+'.'+p[0]:(+p[2])+' '+['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][p[1]-1]+' '+p[0]}
function txt(p,x,y,s,cls,anchor){var t=el('text',{x:x,y:y,'class':cls||''},p);
  if(/[\u0590-\u05ff]/.test(s)){t.setAttribute('direction','rtl');anchor=anchor==='start'?'end':anchor==='end'?'start':anchor}
  t.setAttribute('text-anchor',anchor||'start');t.textContent=s;return t}
/* A smooth line through the points that never overshoots them (monotone cubic). Points on the same day keep the last. */
function curve(P){var p=[],i;P.forEach(function(q){if(p.length&&q[0]-p[p.length-1][0]<.5)p[p.length-1]=q;else p.push(q)});
  var n=p.length;if(n<3)return'M'+p.map(function(q){return q[0].toFixed(1)+' '+q[1].toFixed(1)}).join('L');
  var dx=[],s=[],t=[];for(i=0;i<n-1;i++){dx[i]=p[i+1][0]-p[i][0];s[i]=(p[i+1][1]-p[i][1])/dx[i]}
  t[0]=s[0];t[n-1]=s[n-2];for(i=1;i<n-1;i++)t[i]=s[i-1]*s[i]<=0?0:3*(dx[i-1]+dx[i])/((2*dx[i]+dx[i-1])/s[i-1]+(dx[i]+2*dx[i-1])/s[i]);
  var d='M'+p[0][0].toFixed(1)+' '+p[0][1].toFixed(1);
  for(i=0;i<n-1;i++){var h=dx[i]/3;d+='C'+(p[i][0]+h).toFixed(1)+' '+(p[i][1]+t[i]*h).toFixed(1)+' '+(p[i+1][0]-h).toFixed(1)+' '+(p[i+1][1]-t[i+1]*h).toFixed(1)+' '+p[i+1][0].toFixed(1)+' '+p[i+1][1].toFixed(1)}
  return d}
function draw(box){
  var c=JSON.parse(box.getAttribute('data-chart')),W=box.clientWidth;if(!W)return;
  var H=c.h||(W<480?210:250),m={l:c.y.fmt==='int'?38:34,r:c.r||44,t:22,b:24},pw=W-m.l-m.r,ph=H-m.t-m.b;
  COL=getComputedStyle(box).getPropertyValue('--blue').trim()||COL;
  box.innerHTML='';
  var svg=el('svg',{viewBox:'0 0 '+W+' '+H,height:H,role:'img','aria-label':c.label||''},box);
  var S=c.s.map(function(s){return{o:s,p:s.p.map(function(q){return{t:T(q[0]),v:q[1],d:q[0],l:q[2]||''}})}});
  var t0=Infinity,t1=-Infinity;S.forEach(function(s){s.p.forEach(function(q){t0=Math.min(t0,q.t);t1=Math.max(t1,q.t)})});
  if(c.x1)t1=Math.max(t1,T(c.x1));if(t1===t0)t1=t0+864e5*30;
  var X=function(t){return m.l+(t-t0)/(t1-t0)*pw},Y=function(v){return m.t+(1-(v-c.y.min)/(c.y.max-c.y.min))*ph};
  c.y.ticks.forEach(function(v){var y=Y(v);
    el('line',{x1:m.l,x2:m.l+pw,y1:y,y2:y,stroke:v===c.y.min?'#c9cdd5':'#e7e9ee','stroke-width':1},svg);
    txt(svg,m.l-7,y+4,fmt(v,c.y.fmt),'','end')});
  var y0=new Date(t0).getUTCFullYear(),lastX=-99;
  for(var yr=y0;yr<=new Date(t1).getUTCFullYear()+1;yr++){var tt=Date.UTC(yr,0,1);if(tt<t0||tt>t1)continue;var x=X(tt);
    el('line',{x1:x,x2:x,y1:m.t+ph,y2:m.t+ph+5,stroke:'#c9cdd5'},svg);
    if(x-lastX>34&&x<m.l+pw-10){txt(svg,x,H-5,String(yr),'','middle');lastX=x}}
  var ends=[];
  S.forEach(function(s,si){var d='',hi=s.o.c!=='ref',col=hi?COL:'#9aa1ad';
    if(s.o.smooth){d=curve(s.p.map(function(q){return[X(q.t),Y(q.v)]}))}
    else s.p.forEach(function(q,i){var x=X(q.t),y=Y(q.v);
      if(!i)d+='M'+x.toFixed(1)+' '+y.toFixed(1);else d+=(s.o.step?'H'+x.toFixed(1)+'V'+y.toFixed(1):'L'+x.toFixed(1)+' '+y.toFixed(1))});
    var last=s.p[s.p.length-1];if(s.o.step&&X(last.t)<m.l+pw)d+='H'+(m.l+pw);
    el('path',{d:d,fill:'none',stroke:col,'stroke-width':hi?2.5:2,'stroke-linejoin':'round','stroke-linecap':'round'},svg);
    var ex=s.o.step?m.l+pw:X(last.t);
    if(hi)el('circle',{cx:ex,cy:Y(last.v),r:4.5,fill:col,stroke:'#fff','stroke-width':2},svg);
    ends.push({y:Y(last.v),s:fmt(last.v,c.y.fmt),hi:hi,x:ex})});
  ends.sort(function(a,b){return a.y-b.y});for(var i=1;i<ends.length;i++)if(ends[i].y-ends[i-1].y<16)ends[i].y=ends[i-1].y+16;
  ends.forEach(function(e){txt(svg,e.x+9,e.y+5,e.s,e.hi?'v':'','start')});
  (c.ann||[]).forEach(function(a){var q=S[0].p[a.i];if(!q)return;var x=X(q.t),y=Y(q.v);
    el('circle',{cx:x,cy:y,r:3.5,fill:'#fff',stroke:COL,'stroke-width':2},svg);
    txt(svg,x+(a.dx||0),y+(a.below?18:-10),a.text,'a',a.anchor||'start')});
  var tip=document.createElement('div');tip.className='tip';box.appendChild(tip);
  var cross=el('line',{y1:m.t,y2:m.t+ph,stroke:'#14181f','stroke-width':1,opacity:0},svg);
  var dot=el('circle',{r:5,fill:COL,stroke:'#fff','stroke-width':2,opacity:0},svg);
  var P=S[0].p;
  function show(px){var best=0,bd=1e9;P.forEach(function(q,i){var dd=Math.abs(X(q.t)-px);if(dd<bd){bd=dd;best=i}});
    if(S[0].o.step&&!S[0].o.smooth){for(var i=P.length-1;i>=0;i--)if(X(P[i].t)<=px+3){best=i;break}}
    var q=P[best],x=X(q.t),y=Y(q.v);
    cross.setAttribute('x1',x);cross.setAttribute('x2',x);cross.setAttribute('opacity',.35);
    dot.setAttribute('cx',x);dot.setAttribute('cy',y);dot.setAttribute('opacity',1);
    var h='<b>'+fmt(q.v,c.y.fmt)+'</b>';
    if(S[1]){var r=null;S[1].p.forEach(function(z){if(z.t<=q.t)r=z});if(r)h+=' <span style="display:inline">· '+(S[1].o.name||'')+' '+fmt(r.v,c.y.fmt)+'</span>'}
    tip.dir=HE?'rtl':'ltr';tip.innerHTML=h+'<span>'+(q.l?q.l+' · ':'')+fdate(q.d)+'</span>';
    tip.style.display='block';var tw=tip.offsetWidth,l=x+12;if(l+tw>W)l=x-12-tw;if(l<0)l=0;
    tip.style.left=l+'px';tip.style.top=Math.max(0,y-tip.offsetHeight-10)+'px'}
  function hide(){tip.style.display='none';cross.setAttribute('opacity',0);dot.setAttribute('opacity',0)}
  function mv(e){var r=svg.getBoundingClientRect();show(e.clientX-r.left)}
  svg.addEventListener('pointermove',mv);svg.addEventListener('pointerdown',mv);svg.addEventListener('pointerleave',hide);
}
function all(){HE=document.documentElement.lang==='he';[].forEach.call(document.querySelectorAll('[data-chart]'),draw)}
var w=0;window.addEventListener('resize',function(){if(window.innerWidth!==w){w=window.innerWidth;all()}});
if(document.readyState!=='loading')all();else document.addEventListener('DOMContentLoaded',all);
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(all);
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a.wa');
  if(a&&window.gtag)gtag('event','share',{method:'whatsapp',item_id:a.getAttribute('data-item')||'home',page_lang:document.documentElement.lang})});
window.radarDraw=all;
})();
