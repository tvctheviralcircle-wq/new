// Render the graphics layer frame by frame and overlay it onto the base video.
// usage: node frames_ov.js <gfxdir> <timeline.json> <startFrame> <endFrame> <out.mp4> <base.mp4>
const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{const [,,dir,tl,a,b,out,base]=process.argv;const T=JSON.parse(fs.readFileSync(tl));
const ff=spawn('ffmpeg',['-v','error','-y','-ss',String(a/30),'-i',base,'-f','image2pipe','-framerate','30','-c:v','png','-i','-',
  '-filter_complex','[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p','-frames:v',String(b-a),'-c:v','libx264','-preset','veryfast','-crf','15','-g','30',out],{stdio:['pipe','inherit','inherit']});
const br=await chromium.launch();const p=await br.newPage({viewport:{width:1920,height:1080}});
p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto('file://'+dir+'/render.html');await p.evaluate(()=>document.fonts.ready);
await p.evaluate(([ev,lay])=>setup(ev,lay),[T.events,T.layout||null]);await p.waitForTimeout(300);
const cdp=await p.context().newCDPSession(p);await cdp.send('Emulation.setDefaultBackgroundColorOverride',{color:{r:0,g:0,b:0,a:0}});
const t0=Date.now();
for(let f=+a;f<+b;f++){await p.evaluate(t=>render(t),f/30);const r=await cdp.send('Page.captureScreenshot',{format:'png',optimizeForSpeed:true});
  const buf=Buffer.from(r.data,'base64');if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
  if(f%500==0)console.error(out,f,((Date.now()-t0)/(f-a+1)).toFixed(0)+'ms/f')}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await br.close()})()
