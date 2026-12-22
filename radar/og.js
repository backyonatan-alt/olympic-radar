// Share images, 1200x630: one for the home page and one per judoka, in each language.
// Run after build.py:  NODE_PATH=$(npm root -g) node src/la2028/radar/og.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const D=JSON.parse(fs.readFileSync(path.join(__dirname,'data.json'))),S=JSON.parse(fs.readFileSync(path.join(__dirname,'strings.json')));
const OUT=path.join(__dirname,'out'),pct=x=>Math.round(x*100)+'%';
const FP=path.join(__dirname,'floor.json'),F=fs.existsSync(FP)?JSON.parse(fs.readFileSync(FP)):null;
// the main radar's number: judo plus floor
const TOT=F?{exp:D.now.exp+F.now.exp,one:1-(1-D.now.one)*(1-F.now.one)}:D.now;
function wname(T,L,w){const men=['-60','-66','-73','-81','-90','-100','+100'].includes(w);
  const t=T[w[0]==='+'?'over':'upto'].replace('{n}',w.slice(1)),g=T[men?'men':'women'];return L==='he'?g+', '+t:g+' '+t}
function page(L,kick,h,big,lab,sub,fill,ctx){const T=S[L];return `<!doctype html><html lang="${L}" dir="${L==='he'?'rtl':'ltr'}"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;700;800&family=IBM+Plex+Sans+Hebrew:wght@700&family=IBM+Plex+Sans:wght@700&display=swap">
<style>body{margin:0;width:1200px;height:630px;background:#fff;color:#14181f;font-family:Heebo,sans-serif;overflow:hidden}
.p{padding:54px 72px}.top{display:flex;align-items:center;gap:14px;font:700 30px "IBM Plex Sans Hebrew","IBM Plex Sans",sans-serif}
.top i{width:16px;height:16px;border-radius:50%;background:#1d5fb4}.top span{color:#5b6270;font:400 24px Heebo;margin-inline-start:10px}
h1{font:700 ${h.length>44?50:58}px/1.15 "IBM Plex Sans Hebrew","IBM Plex Sans",sans-serif;margin:44px 0 0;max-width:1000px;text-wrap:balance}
.k{color:#1d5fb4;font-weight:700;font-size:26px;margin:40px 0 -34px}
.h{display:flex;align-items:flex-end;gap:30px;margin-top:38px}.b{font:800 190px/.8 Heebo;color:#1d5fb4;letter-spacing:-.03em;direction:ltr}
.s b{display:block;font-size:40px;font-weight:800;line-height:1.2}.s span{font-size:30px;color:#5b6270}
.m{direction:ltr;position:relative;height:22px;border-radius:11px;background:#f3f5f8;margin-top:52px}
.m i{position:absolute;left:0;top:0;bottom:0;border-radius:11px;background:#1d5fb4}
</style></head><body><div class="p"><div class="top"><i></i>${T.brand}<span>${ctx||T.ctx}</span></div>
${kick?`<div class="k">${kick}</div>`:''}<h1>${h}</h1><div class="h"><div class="b">${big}</div><div class="s"><b>${lab}</b><span>${sub}</span></div></div>
${fill==null?'':`<div class="m"><i style="width:${fill}%"></i></div>`}</div></body></html>`}
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});let n=0;
async function shot(html,file){await p.setContent(html,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
  fs.mkdirSync(path.dirname(file),{recursive:true});await p.screenshot({path:file});n++}
for(const L of ['he','en']){const T=S[L],pre=L==='he'?'':'en/';
  await shot(page(L,'',T.h1,TOT.exp.toFixed(1),T.exp_lab,T.one_lab.replace('{p}',pct(TOT.one)),null,F?T.ctx_home:null),path.join(OUT,pre,'preview.png'));
  if(F)await shot(page(L,'',T.f_h1,pct(F.me.medal),T.f_lab,T.f_sub.replace('{g}',pct(F.me.gold)).replace('{f}',pct(F.me.final)),Math.min(100,F.me.medal*100),T.ctx_floor),path.join(OUT,pre,'floor','preview.png'));
  for(const j of D.judoka)await shot(page(L,wname(T,L,j.w)+' · '+(j.wrl?T.rank.replace('{n}',j.wrl):T.unranked),L==='he'?j.he:j.en,pct(j.medal),T.j_medal,T.j_gold.replace('{p}',pct(j.gold)),Math.min(100,j.medal*100)),path.join(OUT,pre,'j',j.slug,'preview.png'))}
console.log('share images:',n);await b.close()})()
