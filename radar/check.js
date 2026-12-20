// Opens every built page at phone width and reports sideways overflow and script errors.
// NODE_PATH=$(npm root -g) node src/la2028/radar/check.js [shots dir]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const OUT=path.join(__dirname,'out'),SH=process.argv[2];
function walk(d){return fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(d,e.name)):e.name==='index.html'?[path.join(d,e.name)]:[])}
(async()=>{const b=await chromium.launch();const pages=walk(OUT);let bad=0;
const p=await b.newPage({viewport:{width:390,height:844}});const errs=[];p.on('pageerror',e=>errs.push(String(e)));
for(const f of pages){errs.length=0;await p.goto('file://'+f);await p.waitForTimeout(SH?500:60);
  const w=await p.evaluate(()=>document.documentElement.scrollWidth);
  const ch=await p.evaluate(()=>[...document.querySelectorAll('[data-chart]')].every(e=>e.querySelector('svg path')));
  if(w>390||errs.length||!ch){bad++;console.log('BAD',path.relative(OUT,f),w,ch,errs.join(' | '))}
  if(SH&&/^(en\/)?(index|j\/hershko\/index|w\/w78p\/index|e\/3343\/index|e\/index|how\/index)\.html$/.test(path.relative(OUT,f)))
    await p.screenshot({path:path.join(SH,path.relative(OUT,f).replace(/\//g,'_').replace('.html','.png')),fullPage:true})}
console.log(pages.length,'pages,',bad,'with problems');await b.close();process.exit(bad?1:0)})()
