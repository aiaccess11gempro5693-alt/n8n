// HTML -> PDF + координаты полей анкеты (для add_form.py)
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:900}});
await p.goto('file://'+__dirname+'/levomekol-deck.html');await p.waitForLoadState('networkidle');await p.waitForTimeout(800);
const fields=await p.evaluate(()=>{const out=[];document.querySelectorAll('section').forEach((s,i)=>{const r=s.getBoundingClientRect();
 s.querySelectorAll('.cb[data-name],.tf[data-name]').forEach(e=>{const q=e.getBoundingClientRect();out.push({page:i,name:e.dataset.name,type:e.classList.contains('cb')?'cb':'tf',x:q.left-r.left,y:q.top-r.top,w:q.width,h:q.height,label:(e.parentElement.textContent||'').trim()});});});return out;});
fs.writeFileSync(__dirname+'/fields.json',JSON.stringify(fields,null,1));
await p.emulateMedia({media:'screen'});await p.pdf({path:__dirname+'/deck-raw.pdf',width:'1600px',height:'900px',scale:1.5,printBackground:true,margin:{top:0,bottom:0,left:0,right:0}});
await b.close();console.log(fields.length,'fields');})();
