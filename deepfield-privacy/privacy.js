(()=>{
'use strict';
let office=true;
const panel=document.createElement('aside');
panel.id='df-privacy';panel.style.cssText='position:fixed;z-index:10002;right:12px;bottom:12px;max-width:260px;background:#102735f5;color:#e0f0f5;border:1px solid #6098a8;border-radius:8px;padding:8px;font:12px system-ui,sans-serif';
panel.innerHTML='<strong id="dp-state" role="status">Office mode — sensors locked</strong><br><button id="dp-toggle" style="margin-top:5px">Allow local sensors</button><details><summary>Privacy information</summary><p>Office mode disables camera and microphone. Local pilot mode requires individual activation. Speech requires an installed on-device language pack; no cloud fallback. Camera tracking uses same-origin model files. Language pack installation requires internet. This is not a security certification.</p></details>';
document.body.append(panel);
function setOffice(value){office=!!value;document.getElementById('dp-state').textContent=office?'Office mode — sensors locked':'Local pilot — sensors available';document.getElementById('dp-toggle').textContent=office?'Allow local sensors':'Lock sensors / office mode';window.dispatchEvent(new CustomEvent('df-privacy-change',{detail:{office}}));}
window.deepfieldPrivacy=Object.freeze({isOffice:()=>office});
document.getElementById('dp-toggle').onclick=()=>setOffice(!office);
window.addEventListener('pagehide',()=>setOffice(true));
})();