/* Olympic Radar: one small line chart, drawn at the width it gets. Charts run left to right in both languages. */
(function(){
var NS='http://www.w3.org/2000/svg',HE=false,COL='#1d5fb4';
function el(n,a,p){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
function fmt(v,k){return k==='pct'?Math.round(v*100)+'%':k==='num1'?v.toFixed(1):k==='num2'?v.toFixed(2):k==='nx'?(v>=.095?v.toFixed(1):v<.005?'0':v.toFixed(2)):String(Math.round(v))}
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
  var H=Math.max(c.h||0,parseInt(getComputedStyle(box).getPropertyValue('--ch'))||(W<480?210:250)),m={l:c.y.fmt==='int'?38:34,r:c.r||44,t:22,b:24},pw=W-m.l-m.r,ph=H-m.t-m.b;
  COL=getComputedStyle(box).getPropertyValue('--blue').trim()||COL;
  box.innerHTML='';
  var svg=el('svg',{viewBox:'0 0 '+W+' '+H,height:H,role:'img','aria-label':c.label||''},box);
  var MULTI=c.s.length>1&&!!c.s[0].col;
  var S=c.s.map(function(s){return{o:s,p:s.p.map(function(q){return{t:T(q[0]),v:q[1],d:q[0],l:q[2]||''}})}});
  var t0=Infinity,t1=-Infinity;S.forEach(function(s){s.p.forEach(function(q){t0=Math.min(t0,q.t);t1=Math.max(t1,q.t)})});
  if(c.x0)t0=Math.min(t0,T(c.x0));if(c.x1)t1=Math.max(t1,T(c.x1));if(t1===t0)t1=t0+864e5*30;
  var X=function(t){return m.l+(t-t0)/(t1-t0)*pw},Y=function(v){return m.t+(1-(v-c.y.min)/(c.y.max-c.y.min))*ph};
  c.y.ticks.forEach(function(v){var y=Y(v);
    el('line',{x1:m.l,x2:m.l+pw,y1:y,y2:y,stroke:v===c.y.min?'#c9cdd5':'#e7e9ee','stroke-width':1},svg);
    txt(svg,m.l-7,y+4,fmt(v,c.y.fmt),'','end')});
  var y0=new Date(t0).getUTCFullYear(),lastX=-99;
  for(var yr=y0;yr<=new Date(t1).getUTCFullYear()+1;yr++){var tt=Date.UTC(yr,0,1);if(tt<t0||tt>t1)continue;var x=X(tt);
    el('line',{x1:x,x2:x,y1:m.t+ph,y2:m.t+ph+5,stroke:'#c9cdd5'},svg);
    if(x-lastX>34&&x<m.l+pw-10){txt(svg,x,H-5,String(yr),'','middle');lastX=x}}
  var ends=[];
  S.forEach(function(s,si){var d='',hi=s.o.c!=='ref',col=s.o.col||(hi?COL:'#9aa1ad');
    if(s.o.smooth){d=curve(s.p.map(function(q){return[X(q.t),Y(q.v)]}))}
    else s.p.forEach(function(q,i){var x=X(q.t),y=Y(q.v);
      if(!i)d+='M'+x.toFixed(1)+' '+y.toFixed(1);else d+=(s.o.step?'H'+x.toFixed(1)+'V'+y.toFixed(1):'L'+x.toFixed(1)+' '+y.toFixed(1))});
    var last=s.p[s.p.length-1];if(s.o.step&&X(last.t)<m.l+pw)d+='H'+(m.l+pw);
    el('path',{d:d,fill:'none',stroke:col,'stroke-width':s.o.w||(hi?2.5:2),'stroke-linejoin':'round','stroke-linecap':'round'},svg);
    var ex=s.o.step?m.l+pw:X(last.t);
    if(hi)el('circle',{cx:ex,cy:Y(last.v),r:4.5,fill:col,stroke:'#fff','stroke-width':2},svg);
    if(s.o.dots)s.p.forEach(function(q){if(X(q.t)<ex-6)el('circle',{cx:X(q.t),cy:Y(q.v),r:3,fill:'#fff',stroke:col,'stroke-width':2},svg)});
    ends.push({y:Y(last.v),s:fmt(last.v,c.vf||c.y.fmt),hi:hi,x:ex,n:MULTI?s.o.sh:'',c:col,y0:Y(last.v)})});
  ends.sort(function(a,b){return a.y-b.y});for(var i=1;i<ends.length;i++)if(ends[i].y-ends[i-1].y<16)ends[i].y=ends[i-1].y+16;
  for(i=ends.length-1,yr=m.t+ph+4;MULTI&&i>=0;i--,yr-=16)if(ends[i].y>yr)ends[i].y=yr;
  ends.forEach(function(e){if(e.n){if(Math.abs(e.y-e.y0)>3)el('circle',{cx:e.x+13,cy:e.y,r:4,fill:e.c},svg);var g=txt(svg,e.x+21,e.y+5,e.s,'v','start');txt(svg,e.x+25+g.getComputedTextLength(),e.y+4.5,e.n,'a','start');return}
    txt(svg,e.x+9,e.y+5,e.s,e.hi?'v':'','start')});
  (c.ann||[]).forEach(function(a){var q=S[0].p[a.i];if(!q)return;var x=X(q.t),y=Y(q.v);
    el('circle',{cx:x,cy:y,r:3.5,fill:'#fff',stroke:COL,'stroke-width':2},svg);
    txt(svg,x+(a.dx||0),y+(a.below?18:-10),a.text,'a',a.anchor||'start')});
  var tip=document.createElement('div');tip.className='tip';box.appendChild(tip);
  var cross=el('line',{y1:m.t,y2:m.t+ph,stroke:'#14181f','stroke-width':1,opacity:0},svg);
  var dot=el('circle',{r:5,fill:c.s[0].col||COL,stroke:'#fff','stroke-width':2,opacity:0},svg);
  var P=S[0].p;if(MULTI){P=[];S.forEach(function(s){P=P.concat(s.p)});P.sort(function(a,b){return a.t-b.t})}
  function show(px){var best=0,bd=1e9;P.forEach(function(q,i){var dd=Math.abs(X(q.t)-px);if(dd<bd){bd=dd;best=i}});
    if(S[0].o.step&&!S[0].o.smooth){for(var i=P.length-1;i>=0;i--)if(X(P[i].t)<=px+3){best=i;break}}
    var q=P[best],x=X(q.t),y=Y(q.v);if(MULTI)dot.setAttribute('r',0);
    cross.setAttribute('x1',x);cross.setAttribute('x2',x);cross.setAttribute('opacity',.35);
    dot.setAttribute('cx',x);dot.setAttribute('cy',y);dot.setAttribute('opacity',1);
    var h='<b>'+fmt(q.v,c.vf||c.y.fmt)+'</b>';
    if(MULTI){h='';S.forEach(function(s){var r=null;s.p.forEach(function(z){if(z.t<=q.t)r=z});if(r)h+='<div><i style="background:'+s.o.col+'"></i>'+s.o.name+' <b>'+fmt(r.v,c.vf)+'</b></div>'})}
    else if(S[1]){var r=null;S[1].p.forEach(function(z){if(z.t<=q.t)r=z});if(r)h+=' <span style="display:inline">· '+(S[1].o.name||'')+' '+fmt(r.v,c.y.fmt)+'</span>'}
    tip.dir=HE?'rtl':'ltr';tip.innerHTML=h+'<span>'+(q.l&&!MULTI?q.l+' · ':'')+fdate(q.d)+'</span>';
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
/* the breakdown by sport under the main line: each button turns one line on or off, the total too */
function axis(v){var t=Math.max(v,.1),st=[.02,.05,.1,.2,.5,1].filter(function(s){return t/s<=5})[0]||1,n=Math.ceil(t/st-1e-9),k=[];
  for(var i=0;i<=n;i++)k.push(+(i*st).toFixed(4));return{min:0,max:n*st,ticks:k,fmt:st<.1?'num2':'num1'}}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.chips button');if(!b)return;
  var sec=b.closest('.pick'),box=sec.querySelector('[data-chart]'),h=sec.querySelector('h2'),sub=sec.querySelector('.sub'),note=sec.querySelector('.pn'),
    B=[].slice.call(sec.querySelectorAll('.chips button')),C=JSON.parse(sec.getAttribute('data-pick'));
  if(!sec._all)sec._all={c:box.getAttribute('data-chart'),h:h.textContent,s:sub.textContent,y:B[0].parentNode.offsetTop-sec.offsetTop};
  var is=function(x){return x.getAttribute('aria-pressed')==='true'};
  b.setAttribute('aria-pressed',String(!is(b)));if(!B.some(is))B[0].setAttribute('aria-pressed','true');      // never an empty chart
  var tot=is(B[0]),on=C.sports.filter(function(s){return B.some(function(x){return x.dataset.k===s.k&&is(x)})});
  if(!on.length){box.setAttribute('data-chart',sec._all.c);h.textContent=sec._all.h;sub.textContent=sec._all.s;note.hidden=true}
  else{var T0=JSON.parse(sec._all.c),mx=0,wide=box.clientWidth>=480,blue=function(x){return getComputedStyle(x).getPropertyValue('--blue').trim()},
      L=on.map(function(s){return{p:s.p,name:s.name,sh:wide?s.name:s.sh,smooth:!s.few,step:s.few,dots:s.few,col:blue(B.filter(function(x){return x.dataset.k===s.k})[0])}});
    if(tot)L.unshift({p:T0.s[0].p,name:C.all,sh:C.all,smooth:true,w:3.5,col:blue(B[0])});
    L.forEach(function(s){s.p.forEach(function(q){mx=Math.max(mx,q[1])})});
    var ax=axis(mx);if(C.vf1)ax.fmt=C.vf1;var many=L.length>1,nt=on.filter(function(s){return s.note}).map(function(s){return s.note});
    box.setAttribute('data-chart',JSON.stringify({label:C.label,x0:T0.s[0].p[0][0],x1:T0.x1,vf:tot?(C.vf||'nx'):(C.vf1||'nx'),y:tot?T0.y:ax,r:many?(wide?172:116):44,h:L.length>5?300:0,s:L}));
    h.textContent=tot?sec._all.h:many?C.h:on[0].h;sub.textContent=tot?C.both:C.sub;note.textContent=nt.join(' ');note.hidden=!nt.length}
  /* a shorter title must not pull the buttons up from under the finger */
  var cb=sec.querySelector('.cmpb'),tg=sec.querySelector('.tags');
  if(cb&&cb.offsetParent){tg.innerHTML=on.map(function(x){return '<button type="button" class="tag s-'+x.k+'"'+(x.col?' style="--blue:'+x.col+'"':'')+' data-k="'+x.k+'">'+x.name+'<i></i></button>'}).join('')}       /* a computer: the picked sports show as tags next to the button */
  else{sub.style.paddingBottom=0;sub.style.paddingBottom=Math.max(0,sec._all.y-(B[0].parentNode.offsetTop-sec.offsetTop))+'px'}
  draw(box);if(window.gtag)gtag('event','chart_sports',{sports:on.map(function(s){return s.k}).concat(tot?['all']:[]).join(','),page_lang:document.documentElement.lang})});
/* a computer: the list of sports is closed until "compare sports" is pressed; a tag takes its sport off the chart */
document.addEventListener('click',function(e){var t=e.target,sec=document.querySelector('.pick');if(!sec||!t.closest)return;
  var b=t.closest('.cmpb'),tag=t.closest('.tags .tag'),open=sec.classList.contains('open');
  if(tag){var c=sec.querySelector('.chips [data-k="'+tag.dataset.k+'"]');if(c)c.click();return}
  if(b||(open&&!t.closest('.pkl'))){sec.classList.toggle('open',b?!open:false);sec.querySelector('.cmpb').setAttribute('aria-expanded',String(sec.classList.contains('open')))}});
document.addEventListener('keydown',function(e){var sec=document.querySelector('.pick.open');if(sec&&e.key==='Escape'){sec.classList.remove('open');var b=sec.querySelector('.cmpb');b.setAttribute('aria-expanded','false');b.focus()}});
/* the "i" next to Paris's 7 opens a small list that floats over the chart; the x, a tap outside, the "i" again or Escape closes it */
function pp(o,foc){var sec=document.querySelector('.past'),b=sec&&sec.querySelector('.ppi'),box=sec&&sec.querySelector('.pp');if(!b||!box)return;
  box.hidden=!o;sec.classList.toggle('open',o);b.setAttribute('aria-expanded',String(o));
  if(o)box.style.top=(b.getBoundingClientRect().bottom-sec.getBoundingClientRect().top+8)+'px';
  if(foc)(o?box.querySelector('.ppx'):b).focus();if(o&&window.gtag)gtag('event','paris_info',{page_lang:document.documentElement.lang})}
document.addEventListener('click',function(e){var t=e.target,sec=document.querySelector('.past');if(!sec||!t.closest)return;var open=sec.classList.contains('open');
  if(t.closest('.ppi'))pp(!open,!open);else if(open&&(t.closest('.ppx')||!t.closest('.pp')))pp(false,!!t.closest('.ppx'))});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&document.querySelector('.past.open'))pp(false,true)});
/* a computer: "how it works" on a sport's dashboard opens and closes on its title */
function hw(){[].forEach.call(document.querySelectorAll('.ds>.hws>h2'),function(h){if(h._hw)return;h._hw=1;h.tabIndex=0;h.setAttribute('role','button');h.setAttribute('aria-expanded','false')})}
document.addEventListener('click',function(e){var h=e.target.closest&&e.target.closest('.ds>.hws>h2');if(!h||!matchMedia('(min-width:1200px)').matches)return;var o=h.parentNode.classList.toggle('open');h.setAttribute('aria-expanded',String(o))});
document.addEventListener('keydown',function(e){var h=e.target.matches&&e.target.matches('.ds>.hws>h2')?e.target:null;if(h&&(e.key==='Enter'||e.key===' ')){e.preventDefault();h.click()}});
hw();
window.radarDraw=function(){all();hw()};
})();
