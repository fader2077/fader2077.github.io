// Rasterize code-native HTML covers; no image edits or external browser dependencies.
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawn} from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const base=(process.env.PREVIEW_URL||'http://127.0.0.1:8765').replace(/\/$/,'');
const manifest=JSON.parse(await fs.readFile(path.join(root,'.preview/share-cards/index.json'),'utf8'));
const output=path.join(root,'assets/img/shares');await fs.mkdir(output,{recursive:true});
const cachePath=path.join(output,'manifest.json');
let cache={};try{cache=JSON.parse(await fs.readFile(cachePath,'utf8'));}catch{}
const pendingItems=[];
for(const item of manifest){if(!process.argv.includes('--force')&&cache[item.id]===item.sha256&&await fs.stat(path.join(root,item.output)).then(()=>true,()=>false))continue;pendingItems.push(item);}
if(!pendingItems.length){console.log('All '+manifest.length+' share images are current.');process.exit(0);}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const profile=await fs.mkdtemp(path.join(root,'.preview/share-browser-'));
const chrome=spawn(process.env.CHROME_BIN||'C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--no-first-run','--no-default-browser-check','--disable-gpu','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:'ignore',windowsHide:true});
let ws;
try{
 let port;
 for(let i=0;i<100;i++){try{port=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0];break;}catch{await sleep(100);}}
 if(!port)throw Error('Chrome did not start. Set CHROME_BIN to its executable.');
 const targets=await fetch('http://127.0.0.1:'+port+'/json/list').then(r=>r.json());
 ws=new WebSocket(targets.find(p=>p.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
 let sequence=0;const calls=new Map();const errors=[];
 ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const call=calls.get(m.id);calls.delete(m.id);m.error?call.reject(Error(JSON.stringify(m.error))):call.resolve(m.result);}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);};
 ws.onclose=()=>{for(const call of calls.values())call.reject(Error('Browser connection closed'));calls.clear();};
 const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence;calls.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
 const evaluate=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 await send('Page.enable');await send('Runtime.enable');await send('Emulation.setDeviceMetricsOverride',{width:1200,height:630,deviceScaleFactor:1,mobile:false});
 for(const item of pendingItems){
  const url=base+'/'+item.source;await send('Page.navigate',{url});
  let loaded=false;for(let i=0;i<100;i++){if(await evaluate('location.href==='+JSON.stringify(url)+'&&document.readyState==="complete"')){loaded=true;break;}await sleep(50);}
  if(!loaded)throw Error('Timed out loading '+item.id);
  await evaluate('document.fonts.ready.then(()=>Promise.all([...document.images].map(i=>i.decode()))).then(()=>true)');
  const layout=await evaluate('(()=>{const f=document.querySelector(".cover-footer").getBoundingClientRect(),copy=document.querySelector(".abstract").getBoundingClientRect(),note=document.querySelector(".image-note").getBoundingClientRect(),h=document.querySelector("h1").getBoundingClientRect();return {ok:document.documentElement.scrollWidth===1200&&copy.bottom<f.top-8&&note.bottom<f.top-8&&h.right<=1200,copyBottom:copy.bottom,noteBottom:note.bottom,footerTop:f.top}})()');
  if(!layout.ok)throw Error(item.id+' overflows its cover: '+JSON.stringify(layout));
  const shot=await send('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width:1200,height:630,scale:1}});
  await fs.writeFile(path.join(root,item.output),Buffer.from(shot.data,'base64'));cache[item.id]=item.sha256;
 }
 if(errors.length)throw Error(JSON.stringify(errors));
 await fs.writeFile(cachePath,JSON.stringify(cache,null,2)+'\n');
 console.log('Rendered '+pendingItems.length+' paper covers (1200×630); '+(manifest.length-pendingItems.length)+' cached.');
}finally{
 ws?.close();chrome.kill();await sleep(400);
 const resolved=path.resolve(profile);if(resolved.startsWith(path.resolve(root)+path.sep))await fs.rm(resolved,{recursive:true,force:true,maxRetries:5,retryDelay:300});
}
