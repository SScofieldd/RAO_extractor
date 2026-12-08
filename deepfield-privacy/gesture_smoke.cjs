const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {hand}=require(process.env.RUNNER_TEMP+'/gesture_test.cjs');
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:900},permissions:['camera']});
  const logs=[],errors=[];
  page.on('console',m=>{const s=m.text();console.log(s);logs.push(s);if(/SCRIPT ERROR|Parse Error|Failed to load script|Shader compilation failed/.test(s))errors.push(s);});
  page.on('pageerror',e=>errors.push(e.message));
  await page.route('**/vendor/mediapipe/vision_bundle.mjs',r=>r.fulfill({contentType:'application/javascript',headers:{'access-control-allow-origin':'*'},body:'export class FilesetResolver {static async forVisionTasks(){return {}}} export class HandLandmarker {static async createFromOptions(){return new HandLandmarker()} detectForVideo(){return {landmarks:window.__handPose?[window.__handPose]:[]}}}'}));
  await page.goto('http://127.0.0.1:8765/index.html',{waitUntil:'load',timeout:120000});
  const deadline=Date.now()+120000;while(!logs.some(s=>s.includes('DEEPFIELD V1.3 | ROV, construction, pipelay and risers initialized'))&&Date.now()<deadline&&!errors.length)await page.waitForTimeout(500);
  assert(logs.some(s=>s.includes('DEEPFIELD V1.3 | ROV, construction, pipelay and risers initialized')),errors.join('; ')||'Scene not initialized');
  const pose=async(p)=>{await page.evaluate(v=>window.__handPose=v,p);};
  const status=async(s)=>{await page.waitForFunction(v=>document.querySelector('#dg-state')?.textContent.includes(v),s,{timeout:15000});};
  const log=async(s,from=0)=>{const limit=Date.now()+15000;while(!logs.slice(from).some(v=>v.includes(s))&&Date.now()<limit&&!errors.length)await page.waitForTimeout(200);assert(logs.slice(from).some(v=>v.includes(s)),s+' missing: '+errors.join('; '));};
  await pose(hand(0));await page.evaluate(()=>window.deepfieldGesture.open());await page.locator('#dg-camera').click();await status('Office mode');assert(await page.locator('#dg-video').evaluate(v=>v.srcObject===null),'Office camera locked');await page.locator('#dp-toggle').click();await page.locator('#dg-camera').click();await status('Armed');
  await pose(hand(2));await log('DEEPFIELD gesture motion started');await status('Armed');
  await pose(null);await log('DEEPFIELD gesture motion released');await status('Tracking lost');
  await pose(hand(0));await status('Armed');
  const mark=logs.length;await pose(hand(2));await log('DEEPFIELD gesture motion started',mark);
  await pose(hand(4));await log('DEEPFIELD gesture stop',mark);await status('Stopped');
  await pose(hand(0,'up','up'));await log('DEEPFIELD gesture lights_on');
  await pose(hand(0,'up','down'));await log('DEEPFIELD gesture lights_off');
  await page.locator('#dg-grip').click();await log('DEEPFIELD gesture gripper_open');
  await pose(hand(0));await status('Armed');const mark2=logs.length;await pose(hand(2));await log('DEEPFIELD gesture motion started',mark2);
  await page.locator('#dg-video').evaluate(v=>v.pause());await log('DEEPFIELD gesture motion released',mark2);
  await page.screenshot({path:process.env.RUNNER_TEMP+'/deepfield-gesture.png'});
  await page.locator('#dp-toggle').click();assert(await page.locator('#dg-video').evaluate(v=>v.srcObject===null),'Office lock stops camera');await page.locator('#dg-close').click();assert(await page.locator('#dg-video').evaluate(v=>v.srcObject===null),'Camera shutdown');
  assert.equal(errors.length,0,errors.join('; '));console.log('Fake camera + synthetic hand tracking: gesture bridge, motion release, stop, lights, gripper and camera shutdown passed. Real webcam/model accuracy remains manual.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
