const {chromium}=require("playwright");
(async()=>{
 const b=await chromium.launch({headless:true,args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});
 try{
  const p=await b.newPage({viewport:{width:1440,height:900}});
  let ready=false;const failures=[];
  p.on("console",m=>{const s=m.text();console.log(s);if(s.includes("TRANSPOOLING ANIMATOR V1.4 | scene initialized"))ready=true;if(/SCRIPT ERROR|Parse Error|Failed to load script|Shader compilation failed/.test(s))failures.push(s);});
  p.on("pageerror",e=>failures.push(e.message));
  await p.goto("http://127.0.0.1:8765/index.html",{waitUntil:"load",timeout:120000});
  const deadline=Date.now()+120000;while(!ready&&Date.now()<deadline&&!failures.length)await p.waitForTimeout(500);
  if(!ready)throw Error("Scene initialization not observed: "+failures.join("; "));
  await p.locator("canvas").click({position:{x:700,y:400}});
  await p.keyboard.press("9");
  await p.waitForTimeout(3000);
  if(failures.length)throw Error(failures.join("; "));
  await p.screenshot({path:process.env.RUNNER_TEMP+"/transpooling-smoke.png"});
  console.log("Transpooling scene initialized; full gameplay and audio listening require manual validation.");
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
