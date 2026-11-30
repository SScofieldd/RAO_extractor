const { chromium } = require("playwright");
(async () => {
  const browser = await chromium.launch({headless:true,args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});
  try {
    const page = await browser.newPage({viewport:{width:1152,height:648}});
    let ready = false;
    const failures = [];
    page.on("console",msg=>{
      const s = msg.text();
      console.log(s);
      if(s.includes("DEEPFIELD V0.8 | ROV, construction, pipelay and risers initialized")) ready=true;
      if(/SCRIPT ERROR|Parse Error|Failed to load script/.test(s)) failures.push(s);
    });
    page.on("pageerror",e=>failures.push(e.message));
    await page.goto("http://127.0.0.1:8765/index.html",{waitUntil:"load",timeout:120000});
    const deadline=Date.now()+120000;
    while(!ready && Date.now()<deadline && !failures.length) await page.waitForTimeout(500);
    if(!ready) throw Error("Godot world initialization log not observed: "+failures.join("; "));
    await page.waitForTimeout(3000);
    if(failures.length) throw Error(failures.join("; "));
    await page.screenshot({path:process.env.RUNNER_TEMP+"/deepfield-smoke.png"});
    console.log("DEEPFIELD initialized in Chromium; full gameplay testing remains manual.");
  } finally { await browser.close(); }
})().catch(e=>{ console.error(e); process.exit(1); });
