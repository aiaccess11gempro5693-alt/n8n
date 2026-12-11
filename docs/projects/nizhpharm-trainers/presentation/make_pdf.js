// Слайды -> PNG 1:1 (deviceScaleFactor 1.5) + координаты полей анкеты. PDF собирает build_pdf.py.
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const dir=__dirname+'/.render';fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:1.5});
await p.goto('file://'+__dirname+'/levomekol-deck.html');await p.waitForLoadState('networkidle');
await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r})));});
await p.waitForTimeout(500);
const fields=await p.evaluate(()=>{const out=[];document.querySelectorAll('section').forEach((s,i)=>{const r=s.getBoundingClientRect();
 s.querySelectorAll('.cb[data-name],.tf[data-name]').forEach(e=>{const q=e.getBoundingClientRect();out.push({page:i,name:e.dataset.name,type:e.classList.contains('cb')?'cb':'tf',x:q.left-r.left,y:q.top-r.top,w:q.width,h:q.height,label:(e.parentElement.textContent||'').trim()});});});return out;});
fs.writeFileSync(dir+'/fields.json',JSON.stringify(fields,null,1));
const s=await p.$$('section');for(let i=0;i<s.length;i++)await s[i].screenshot({path:`${dir}/s${String(i+1).padStart(2,'0')}.png`});
await b.close();console.log(s.length,'slides,',fields.length,'fields');})();
