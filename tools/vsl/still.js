// Render graphics stills (transparent PNG) at given times for preview.
// usage: node still.js <gfxdir> <timeline.json> <outdir> t1 t2 ...
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,dir,tl,outdir,...ts]=process.argv;const T=JSON.parse(fs.readFileSync(tl));
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto('file://'+dir+'/render.html');await p.evaluate(()=>document.fonts.ready);
await p.evaluate(([ev,lay])=>setup(ev,lay),[T.events,T.layout||null]);await p.waitForTimeout(500);
for(const t of ts){await p.evaluate(t=>render(t),+t);await p.screenshot({path:`${outdir}/g_${t}.png`,omitBackground:true})}
await b.close()})()
