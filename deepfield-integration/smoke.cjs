const { chromium } = require("playwright");
(async () => {
  const browser = await chromium.launch({headless:true,args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});
  try {
    const page = await browser.newPage({viewport:{width:1440,height:900}});
    await page.addInitScript(()=>{
      window.SpeechRecognition=class {
        start(){this.onstart?.();setTimeout(()=>{this.onresult?.({resultIndex:0,results:[[{transcript:window.__testSpeech}]]});this.onend?.();},80);}
        abort(){this.onend?.();}
      };
    });
    let ready = false;
    const modes = new Set();
    const failures = [];
    page.on("console",msg=>{
      const s = msg.text();
      console.log(s);
      const mode = s.match(/DEEPFIELD mode: (\d)/); if(mode) modes.add(Number(mode[1]));
      if(s.includes("DEEPFIELD V1.0 | ROV, construction, pipelay and risers initialized")) ready=true;
      if(/SCRIPT ERROR|Parse Error|Failed to load script|Shader compilation failed/.test(s)) failures.push(s);
    });
    page.on("pageerror",e=>failures.push(e.message));
    await page.goto("http://127.0.0.1:8765/index.html",{waitUntil:"load",timeout:120000});
    const deadline=Date.now()+120000;
    while(!ready && Date.now()<deadline && !failures.length) await page.waitForTimeout(500);
    if(!ready) throw Error("Godot world initialization log not observed: "+failures.join("; "));
    await page.waitForTimeout(2000);
    await page.locator("canvas").focus();
    for(let i=0;i<5;i++){
      await page.keyboard.press("Semicolon");
      await page.waitForTimeout(1000);
      if(failures.length) throw Error("Mode transition failed: "+failures.join("; "));
    }
    if(modes.size!==5) throw Error("Missing mode transitions: "+[...modes].join(","));
    await page.evaluate(()=>window.deepfieldVoice.open());
    for(const command of ["lights off","lights on","move forward","stop","turn left","stop","report status"]){
      await page.evaluate(c=>window.__testSpeech=c,command);
      await page.locator("#df-mic").click();
      await page.waitForTimeout(400);
      const state=await page.locator("#df-state").textContent();
      if(/not recognized|unavailable|unknown|listening|no command/i.test(state))throw Error("Voice command failed: "+command+" "+state);
      console.log("Voice test: "+command+" => "+state);
    }
    await page.locator("#df-close").click();
    await page.setViewportSize({width:1366,height:768});
    await page.waitForTimeout(1500);
    await page.screenshot({path:process.env.RUNNER_TEMP+"/deepfield-laptop.png"});
    await page.setViewportSize({width:1920,height:1080});
    await page.waitForTimeout(1500);
    if(failures.length) throw Error(failures.join("; "));
    if(failures.length) throw Error(failures.join("; "));
    await page.screenshot({path:process.env.RUNNER_TEMP+"/deepfield-smoke.png"});
    console.log("DEEPFIELD initialized in Chromium; full gameplay testing remains manual.");
  } finally { await browser.close(); }
})().catch(e=>{ console.error(e); process.exit(1); });
