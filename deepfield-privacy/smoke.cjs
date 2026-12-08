const {chromium}=require("playwright");
const assert=require("node:assert/strict");
(async()=>{
 const browser=await chromium.launch({headless:true,args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:900}});
  await page.addInitScript(()=>{
   window.__starts=0;
   window.SpeechRecognition=class{
    static async available(o){if(o.processLocally!==true)throw Error('Cloud availability check');return window.__localAvailability||'available';}
    get processLocally(){return this._local===true;}set processLocally(v){this._local=v;}
    start(){if(this.processLocally!==true)throw Error('Cloud fallback');window.__mockRec=this;window.__starts++;this.onstart?.();}
    abort(){if(window.__mockRec===this)window.__mockRec=null;this.onend?.();}
   };
   window.__emitSpeech=(transcript)=>{const r=window.__mockRec;if(!r)throw Error("Microphone not active");r.onresult?.({resultIndex:0,results:[Object.assign([{transcript}],{isFinal:true})]});};
   window.__endSpeech=()=>{const r=window.__mockRec;window.__mockRec=null;r?.onend?.();};
  });
  let ready=false;const modes=new Set(),errors=[],reached=[];
  page.on("console",m=>{const s=m.text();console.log(s);if(s.includes("DEEPFIELD V1.3 | ROV, construction, pipelay and risers initialized"))ready=true;const mode=s.match(/DEEPFIELD mode: (\d)/);if(mode)modes.add(Number(mode[1]));if(/SCRIPT ERROR|Parse Error|Failed to load script|Shader compilation failed/.test(s))errors.push(s);if(s.includes("DEEPFIELD voice target reached:"))reached.push(s);});
  page.on("pageerror",e=>errors.push(e.message));
  await page.goto("http://127.0.0.1:8765/index.html",{waitUntil:"load",timeout:120000});
  const deadline=Date.now()+120000;while(!ready&&Date.now()<deadline&&!errors.length)await page.waitForTimeout(500);
  assert(ready,errors.join("; ")||"Scene not initialized");
  await page.locator("#canvas").focus();
  for(let i=0;i<5;i++){await page.keyboard.press("Semicolon");await page.waitForTimeout(1000);}
  assert.equal(modes.size,5,"Five mode transitions");
  await page.keyboard.press("Home");
  await page.waitForTimeout(1500);
  await page.evaluate(()=>window.deepfieldVoice.open());
  await page.locator("#df-mic").click();
  assert.equal(await page.evaluate(()=>window.__starts),0,"Office microphone locked");
  await page.locator("#df-text").fill("current depth");await page.locator("#df-type button").click();
  await page.waitForFunction(()=>document.querySelector("#df-state").textContent.includes("Current depth"));
  await page.locator("#dp-toggle").click();
  await page.evaluate(()=>window.__localAvailability="downloadable");await page.locator("#df-mic").click();
  await page.waitForFunction(()=>document.querySelector("#df-listen").textContent.includes("downloadable"));
  assert.equal(await page.evaluate(()=>window.__starts),0,"Missing pack must not start mic");
  await page.evaluate(()=>window.__localAvailability="available");await page.locator("#df-mic").click();
  await page.locator("#df-speak").uncheck();
  await page.waitForFunction(()=>window.__starts>0);
  const send=async(command,expected)=>{
   await page.evaluate(c=>window.__emitSpeech(c),command);
   await page.waitForFunction(e=>document.querySelector("#df-state")?.textContent.includes(e),expected,{timeout:10000});
   console.log("Voice command passed: "+command);
  };
  await send("lights off","Headlights off");
  await send("lights on","Headlights on");
  await send("what is your current depth","Current depth");
  await send("locate nearest manifold","Nearest mapped manifold");
  await send("go forward 10m","Executing forward 10.0 metres");
  await page.waitForFunction(()=>document.querySelector("#df-state")?.textContent.includes("Target reached: forward 10.0"),null,{timeout:240000});
  const m=reached.find(x=>x.includes("forward 10.0"))?.match(/displacement ([\d.]+) \| error ([\d.]+)/);
  assert(m,"Measured target completion missing");assert(Math.abs(Number(m[1])-10)<=0.35,"Distance tolerance exceeded");assert(Number(m[2])<0.35,"Position tolerance exceeded");
  await send("turn right 90 degrees","Executing right 90.0 degrees");
  await send("stop","Holding position");
  await send("report status","Depth ");
  const count=await page.evaluate(()=>window.__starts);
  await page.evaluate(()=>window.__endSpeech());
  await page.waitForFunction(n=>window.__starts>n,count,{timeout:10000});
  await send("locate the nearest manifold","Nearest mapped manifold");
  await send("navigate to nearest manifold","Navigating to");
  await send("stop","Holding position");
  await page.locator("#dp-toggle").click();
  assert.equal(await page.evaluate(()=>window.__mockRec===null),true,"Office lock stops mic");
  await page.locator("#df-close").click();
  assert.equal(await page.evaluate(()=>window.__mockRec===null),true,"Mic shutdown");
  await page.setViewportSize({width:1366,height:768});await page.waitForTimeout(1200);await page.screenshot({path:process.env.RUNNER_TEMP+"/deepfield-laptop.png"});
  await page.setViewportSize({width:1920,height:1080});await page.waitForTimeout(1200);await page.screenshot({path:process.env.RUNNER_TEMP+"/deepfield-smoke.png"});
  assert.equal(errors.length,0,errors.join("; "));
  console.log("Mock speech, continuous listening, measured 10m motion, manifold query, route start and stop, and viewport tests passed. Real speech and navigation arrival remain manual.");
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
