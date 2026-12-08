(()=>{
'use strict';
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const dead=v=>Math.abs(v)<.18?0:Math.sign(v)*clamp((Math.abs(v)-.18)/.82,0,1)*.65;
function straight(a,b,c){const u=[a.x-b.x,a.y-b.y,a.z-b.z],v=[c.x-b.x,c.y-b.y,c.z-b.z];return u.reduce((s,x,i)=>s+x*v[i],0)/(Math.hypot(...u)*Math.hypot(...v)||1)<-.75;}
function classify(p){
 if(!Array.isArray(p)||p.length!==21||p.some(q=>!Number.isFinite(q.x)||!Number.isFinite(q.y)||!Number.isFinite(q.z)))return 'lost';
 const scale=dist(p[0],p[9]);if(scale<.055||scale>.65)return 'lost';
 const fingers=[5,9,13,17].map(i=>straight(p[i],p[i+1],p[i+2])&&straight(p[i+1],p[i+2],p[i+3])&&dist(p[i+3],p[i])>dist(p[i+1],p[i])*2.1);
 const n=fingers.filter(Boolean).length;
 const thumb=straight(p[1],p[2],p[3])&&straight(p[2],p[3],p[4])&&dist(p[4],p[9])>scale*.82;
 if(n===4)return 'stop';
 if(n===0&&thumb){const dx=-(p[4].x-p[2].x),dy=-(p[4].y-p[2].y);if(Math.abs(dy)>Math.abs(dx)*1.2&&Math.abs(dy)>scale*.45)return dy>0?'lights_on':'lights_off';}
 if(n===0&&dist(p[4],p[8])<scale*.24&&dist(p[8],p[0])>scale*.95)return 'gripper_close';
 if(n===1&&fingers[0]){const dx=-(p[8].x-p[5].x),dy=-(p[8].y-p[5].y);if(Math.abs(dx)>Math.abs(dy)*1.2)return dx>0?'right':'left';if(Math.abs(dy)>Math.abs(dx)*1.2)return dy>0?'ascend':'descend';}
 if(n===2&&fingers[0]&&fingers[1])return 'forward';
 if(n===3&&fingers[0]&&fingers[1]&&fingers[2])return 'backward';
 if(n===0&&!thumb)return 'fist';
 return 'neutral';
}
function axes(kind,p,origin){let a=[0,0,0,0];switch(kind){case 'forward':a[0]=.65;break;case 'backward':a[0]=-.65;break;case 'left':a[3]=.65;break;case 'right':a[3]=-.65;break;case 'ascend':a[2]=.65;break;case 'descend':a[2]=-.65;break;case 'fist':if(origin){a[3]=-dead((origin.x-p[9].x)/.23);a[2]=dead((origin.y-p[9].y)/.23);}break;}return a.map(v=>v||0);}
if(typeof module!=='undefined'&&module.exports){module.exports={classify,axes};return;}
const panel=document.createElement('section');panel.id='df-gesture';panel.hidden=true;panel.style.cssText='position:fixed;z-index:10001;right:12px;top:32%;width:min(300px,90vw);max-height:57vh;overflow:auto;box-sizing:border-box;background:#102735f5;color:#e0f0f5;border:1px solid #6098a8;border-radius:10px;padding:10px;font:13px system-ui,sans-serif;box-shadow:0 3px 20px #0008';
panel.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center"><strong>GESTURE PILOT</strong><button id="dg-close" aria-label="Close gesture panel">×</button></div><p id="dg-state" role="status">Camera off</p><div style="position:relative;aspect-ratio:4/3;background:#061620"><video id="dg-video" muted playsinline style="width:100%;height:100%;object-fit:fill;transform:scaleX(-1)"></video><canvas id="dg-overlay" width="320" height="240" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none"></canvas></div><p id="dg-pose">Hand: —</p><p id="dg-axes">Thrust: neutral</p><div style="display:flex;gap:5px;flex-wrap:wrap"><button id="dg-camera">Enable camera</button><button id="dg-stop">Stop / hold</button><button id="dg-grip">Open gripper</button></div><details open><summary>Gesture guide</summary><p>Fist: arm / calibrate joystick. Move fist left/right to yaw, up/down to heave. Two fingers: forward. Three fingers: reverse. Point: yaw or heave. Open palm: stop/disarm. Thumb up/down: lights. Pinch: close gripper.</p><p>Hold a pose briefly. Keep one hand visible. Keyboard or voice motion takes priority. Camera frames are processed locally. Tracking model is loaded from this website, not a third-party CDN.</p></details>';
for(const b of panel.querySelectorAll('button'))b.style.cssText='background:#275669;color:white;border:1px solid #76a6b4;border-radius:5px;padding:6px;cursor:pointer';document.body.append(panel);
const $=id=>panel.querySelector('#dg-'+id),video=$('video'),canvas=$('overlay'),ctx=canvas.getContext('2d');
let cb=null,available=false,stream=null,model=null,active=false,loading=false,generation=0,raf=0,armed=false,origin=null,previous='',since=0,fired='',last=0,lastVideo=-1,owned=false,needsRelease=false;
function send(s){if(cb)cb(s);}
function neutral(){if(owned){send('release');owned=false;}$('axes').textContent='Thrust: neutral';}
function disarm(reason){neutral();armed=false;needsRelease=true;origin=null;previous='';fired='';$('state').textContent=reason;}
function stop(){send('stop');owned=false;disarm('Stopped — show fist to arm');needsRelease=false;}
function closeCamera(reason='Camera off'){generation++;active=false;loading=false;cancelAnimationFrame(raf);if(stream){stream.getTracks().forEach(t=>t.stop());stream=null;}video.srcObject=null;ctx.clearRect(0,0,320,240);disarm(reason);$('camera').textContent='Enable camera';$('pose').textContent='Hand: —';}
const edges=[[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],[13,17],[0,17],[17,18],[18,19],[19,20]];
function draw(p){ctx.clearRect(0,0,320,240);if(!p)return;ctx.strokeStyle='#66e1c3';ctx.lineWidth=2;for(const [a,b] of edges){ctx.beginPath();ctx.moveTo((1-p[a].x)*320,p[a].y*240);ctx.lineTo((1-p[b].x)*320,p[b].y*240);ctx.stroke();}ctx.fillStyle='#efffff';for(const q of p){ctx.beginPath();ctx.arc((1-q.x)*320,q.y*240,3,0,Math.PI*2);ctx.fill();}}
function frame(p,now){const kind=classify(p);draw(kind==='lost'?null:p);$('pose').textContent='Hand: '+kind.replaceAll('_',' ');if(kind==='lost'){disarm('Tracking lost — hold; show fist to re-arm');needsRelease=false;return;}
 if(kind!==previous){previous=kind;since=now;fired='';neutral();}if(kind==='stop'){if(fired!==kind){stop();previous=kind;fired=kind;}return;}if(now-since<250)return;
 if(kind!=='fist')needsRelease=false;
 if(kind==='fist'&&!armed&&!needsRelease){armed=true;origin={x:p[9].x,y:p[9].y};$('state').textContent='Armed — fist joystick calibrated';return;}
 if(['lights_on','lights_off','gripper_close'].includes(kind)){neutral();if(fired!==kind){send(kind);fired=kind;}return;}
 if(!armed){$('state').textContent='Show fist to arm';return;}
 const a=axes(kind,p,origin);if(a.some(v=>Math.abs(v)>.01)){send('axes:'+a.map(v=>v.toFixed(3)).join(':'));owned=true;$('axes').textContent='Thrust: '+a.map(v=>Math.round(v*100)+'%').join(' / ');$('state').textContent='Armed — gesture control';}else neutral();
}
async function enable(){if(window.deepfieldPrivacy?.isOffice()!==false){$('state').textContent='Office mode: camera locked.';return;}if(active||loading||!available||!cb)return;const id=++generation;loading=true;$('camera').textContent='Cancel';$('state').textContent='Requesting camera…';try{
 if(!navigator.mediaDevices?.getUserMedia)throw Error('Camera access requires HTTPS and browser permission');
 const s=await navigator.mediaDevices.getUserMedia({audio:false,video:{width:{ideal:320},height:{ideal:240},frameRate:{ideal:20,max:30}}});if(id!==generation){s.getTracks().forEach(t=>t.stop());return;}stream=s;for(const t of s.getVideoTracks())t.addEventListener('ended',()=>{if(id===generation)closeCamera('Camera disconnected');});video.srcObject=s;await video.play();if(id!==generation)return;
 $('state').textContent='Loading hand-tracking model…';if(!model){const {FilesetResolver,HandLandmarker}=await import('./vendor/mediapipe/vision_bundle.mjs');const files=await FilesetResolver.forVisionTasks('./vendor/mediapipe/wasm');model=await HandLandmarker.createFromOptions(files,{baseOptions:{modelAssetPath:'./vendor/mediapipe/hand_landmarker.task',delegate:'CPU'},runningMode:'VIDEO',numHands:1,minHandDetectionConfidence:.65,minHandPresenceConfidence:.65,minTrackingConfidence:.65});}
 if(id!==generation)return;loading=false;active=true;last=0;lastVideo=-1;disarm('Camera ready — show fist to arm');needsRelease=false;$('camera').textContent='Disable camera';
 const tick=now=>{if(!active||id!==generation)return;try{if(now-last>=67&&video.readyState>=2&&video.currentTime!==lastVideo){last=now;lastVideo=video.currentTime;const r=model.detectForVideo(video,now);frame(r.landmarks?.[0],now);}if(now-last>400)disarm('Camera stalled — hold');raf=requestAnimationFrame(tick);}catch(e){closeCamera('Tracking error: '+e.message);}};raf=requestAnimationFrame(tick);
 }catch(e){if(id===generation)closeCamera('Camera/model unavailable: '+e.message);}}
$('camera').onclick=()=>active||loading?closeCamera():enable();$('close').onclick=()=>{closeCamera();panel.hidden=true;};$('stop').onclick=stop;$('grip').onclick=()=>send('gripper_open');window.addEventListener('blur',()=>closeCamera('Camera paused: inactive window'));document.addEventListener('visibilitychange',()=>{if(document.hidden)closeCamera('Camera paused: hidden tab');});
window.addEventListener('df-privacy-change',e=>{if(e.detail.office)closeCamera('Office mode: camera locked.');});window.addEventListener('pagehide',()=>closeCamera());
window.deepfieldGesture={bindCommand(fn){cb=fn;},setAvailable(v){available=v;if(!v){closeCamera();panel.hidden=true;}},open(){if(!available)return;panel.hidden=false;},suspend(reason){disarm(reason||'Manual/voice override — show fist again');},status(reason){$('state').textContent=reason;}};
})();
