// Share images, 1200x630: one for the main radar, one per sport and one per judoka, in each language.
// Run after build.py:  NODE_PATH=$(npm root -g) node src/la2028/radar/og.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const D=JSON.parse(fs.readFileSync(path.join(__dirname,'data.json'))),S=JSON.parse(fs.readFileSync(path.join(__dirname,'strings.json')));
const OUT=path.join(__dirname,'out'),pct=x=>Math.round(x*100)+'%';
const FP=path.join(__dirname,'floor.json'),F=fs.existsSync(FP)?JSON.parse(fs.readFileSync(FP)):null;
// the main radar's number: every sport added up
const WP=path.join(__dirname,'sail.json'),W=fs.existsSync(WP)?JSON.parse(fs.readFileSync(WP)):null;
const J=f=>{const q=path.join(__dirname,f);return fs.existsSync(q)?JSON.parse(fs.readFileSync(q)):null},G=J('rhythmic.json'),K=J('keirin.json'),A=J('swim.json'),M=J('marathon.json'),N=J('team.json');
// the mixed team counts inside judo
if(N){D.now.one=1-(1-D.now.one)*(1-N.now.one);D.now.exp+=N.now.exp}
const TOT=[D,F,G,W,K,A,M].filter(Boolean).reduce((a,s)=>({exp:a.exp+s.now.exp,one:1-(1-a.one)*(1-s.now.one)}),{exp:0,one:0});
function wname(T,L,w){const men=['-60','-66','-73','-81','-90','-100','+100'].includes(w);
  const t=T[w[0]==='+'?'over':'upto'].replace('{n}',w.slice(1)),g=T[men?'men':'women'];return L==='he'?g+', '+t:g+' '+t}
function page(L,kick,h,big,lab,sub,fill){const T=S[L];return `<!doctype html><html lang="${L}" dir="${L==='he'?'rtl':'ltr'}"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;700;800&family=IBM+Plex+Sans+Hebrew:wght@700&family=IBM+Plex+Sans:wght@700&display=swap">
<style>body{margin:0;width:1200px;height:630px;background:#fff;color:#14181f;font-family:Heebo,sans-serif;overflow:hidden}
.p{padding:54px 72px}.top{display:flex;align-items:center;gap:14px;font:700 30px "IBM Plex Sans Hebrew","IBM Plex Sans",sans-serif}
.top i{width:16px;height:16px;border-radius:50%;background:#1b7a4b}.top span{color:#5b6270;font:400 24px Heebo;margin-inline-start:10px}
h1{font:700 ${h.length>44?50:58}px/1.15 "IBM Plex Sans Hebrew","IBM Plex Sans",sans-serif;margin:44px 0 0;max-width:1000px;text-wrap:balance}
.k{color:#1b7a4b;font-weight:700;font-size:26px;margin:40px 0 -34px}
.h{display:flex;align-items:flex-end;gap:30px;margin-top:38px}.b{font:800 190px/.8 Heebo;color:#1b7a4b;letter-spacing:-.03em;direction:ltr}
.s b{display:block;font-size:40px;font-weight:800;line-height:1.2}.s span{font-size:30px;color:#5b6270}
.m{direction:ltr;position:relative;height:22px;border-radius:11px;background:#f3f5f8;margin-top:52px}
.m i{position:absolute;left:0;top:0;bottom:0;border-radius:11px;background:#1b7a4b}
</style></head><body><div class="p"><div class="top"><i></i>${T.brand}<span>${T.ctx}</span></div>
${kick?`<div class="k">${kick}</div>`:''}<h1>${h}</h1><div class="h"><div class="b">${big}</div><div class="s"><b>${lab}</b><span>${sub}</span></div></div>
${fill==null?'':`<div class="m"><i style="width:${fill}%"></i></div>`}</div></body></html>`}
const art=k=>fs.readFileSync(path.join(__dirname,'art',k+'.svg'),'utf8');
const COL={main:['#1d5fb4','#edf3fa'],judo:['#1b7a4b','#e8f3ec'],floor:['#c2560c','#fbeee4'],sail:['#7a3fb0','#f2ebf9'],rg:['#b3246b','#fbeaf2'],keirin:['#8a6400','#f7f0dc'],swim:['#0b7487','#e4f3f6'],run:['#47566b','#eceff4']};
// A radar's own image: the question, the number and the picture of its sport. The main one shows every sport and the top names.
function radar(L,k,h,big,lab,sub,arts,names){const T=S[L],[c,t]=COL[k];return `<!doctype html><html lang="${L}" dir="${L==='he'?'rtl':'ltr'}"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;700;800&family=IBM+Plex+Sans+Hebrew:wght@700&family=IBM+Plex+Sans:wght@700&display=swap">
<style>body{margin:0;width:1200px;height:630px;background:${t};color:#14181f;font-family:Heebo,sans-serif;overflow:hidden;position:relative}
.top{position:absolute;top:44px;inset-inline-start:64px;display:flex;align-items:center;gap:14px;font:700 30px "IBM Plex Sans Hebrew","IBM Plex Sans",sans-serif}
.top i{width:16px;height:16px;border-radius:50%;background:${c}}.top span{color:#5b6270;font:400 24px Heebo;margin-inline-start:10px}
h1{position:absolute;top:104px;inset-inline:64px;font:700 ${!names||h.length>48?50:56}px/1.14 "IBM Plex Sans Hebrew","IBM Plex Sans",sans-serif;margin:0;text-wrap:balance}
.n{position:absolute;bottom:${names?150:62}px;inset-inline-start:64px}.b{font:800 ${names&&h.length>48?140:170}px/.8 Heebo;color:${c};letter-spacing:-.03em;direction:ltr;text-align:${L==='he'?'right':'left'}}
.s{margin-top:30px}.s b{display:block;font-size:36px;font-weight:800;line-height:1.2}.s span{font-size:27px;color:#5b6270}
.a{position:absolute;bottom:${names?112:40}px;inset-inline-end:48px;display:flex;flex-wrap:wrap;justify-content:center;width:${arts.length>5?620:arts.length>3?570:'auto'}${arts.length>3?'px':''}}.a svg{width:${[460,330,218,190,190,152,152][arts.length-1]}px;display:block}
.c{position:absolute;bottom:0;left:0;right:0;height:88px;background:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 64px;font-size:27px;font-weight:700}
.c b{font-weight:800;margin-inline-start:12px}</style></head><body><div class="top"><i></i>${T.brand}<span>${T.ctx_home}</span></div><h1>${h}</h1>
<div class="n"><div class="b">${big}</div><div class="s"><b>${lab}</b><span>${sub}</span></div></div><div class="a">${arts.map(art).join('')}</div>
${names?`<div class="c">${names.map(([n,m,k])=>`<span>${n}<b style="color:${COL[k][0]}">${pct(m)}</b></span>`).join('')}</div>`:''}</body></html>`}
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});let n=0;
async function shot(html,file){await p.setContent(html,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
  fs.mkdirSync(path.dirname(file),{recursive:true});await p.screenshot({path:file});n++}
for(const L of ['he','en']){const T=S[L],pre=L==='he'?'':'en/',best=(x,n)=>T.best.replace('{name}',n||(L==='he'?x.he:x.en)).replace('{p}',pct(x.medal));
  const names=D.judoka.filter(j=>j.no1).map(j=>[L==='he'?j.he:j.en,j.medal,'judo']).concat(F?[[T.f_name,F.me.medal,'floor']]:[],G?[[T.rg_name,G.me.medal,'rg']]:[],K?[[T.k_name,K.me.medal,'keirin']]:[],W?['W','M'].map(g=>{const [a,b]=W.sailors.filter(s=>s.g===g),n=s=>L==='he'?s.he:s.en;return [b&&a.medal-b.medal<.05?T.cand_or.replace('{a}',n(a)).replace('{b}',n(b)):n(a),a.medal,'sail']}):[]).sort((a,b)=>b[1]-a[1]).slice(0,3);
  await shot(radar(L,'main',T.h1,TOT.exp.toFixed(1),T.exp_lab,T.one_lab.replace('{p}',pct(TOT.one)),['judo',F&&'floor',G&&'rg',W&&'sail',K&&'keirin',A&&'swim',M&&'run'].filter(Boolean),names),path.join(OUT,pre,'preview.png'));
  await shot(radar(L,'judo',T.jd_h1,pct(D.now.one),T.one_big,best(D.judoka[0]),['judo']),path.join(OUT,pre,'judo','preview.png'));
  if(F)await shot(radar(L,'floor',T.f_h1,pct(F.now.one),T.one_big,best(F.me,T.f_name),['floor']),path.join(OUT,pre,'floor','preview.png'));
  if(W)await shot(radar(L,'sail',T.s_h1,pct(W.now.one),T.one_big,T.sp_sail_sub.replace('{w}',pct(W.w)).replace('{m}',pct(W.m)),['sail']),path.join(OUT,pre,'sailing','preview.png'));
  for(const [X,k,t,dir] of [[G,'rg','rg','rhythmic'],[K,'keirin','k','cycling']])if(X)await shot(radar(L,k,T[t+'_h1'],pct(X.me.medal),T.one_big,t==='k'?best(X.me,T.k_name):T[t+'_sub'].replace('{g}',pct(X.me.gold)).replace('{f}',pct(X.me.final)),[k]),path.join(OUT,pre,dir,'preview.png'));
  for(const [X,k,t,dir] of [[A,'swim','sw','swimming'],[M,'run','r','marathon']])if(X)await shot(radar(L,k,T[t+'_h1'],pct(X.now.one),T.one_big,best(X.people[0]),[k]),path.join(OUT,pre,dir,'preview.png'));
  for(const j of D.judoka)await shot(page(L,wname(T,L,j.w)+' · '+(j.wrl?T.rank.replace('{n}',j.wrl):T.unranked),L==='he'?j.he:j.en,pct(j.medal),T.j_medal,T.j_gold.replace('{p}',pct(j.gold)),Math.min(100,j.medal*100)),path.join(OUT,pre,'j',j.slug,'preview.png'))}
console.log('share images:',n);await b.close()})()
