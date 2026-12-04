import fs from 'node:fs/promises';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const code=(await fs.readFile(new URL('../assets/js/assistant-guide.js',import.meta.url),'utf8')).replace(/^import .*\n/,'').replace('export function','function').replace("new URL('../data/portfolio.json', import.meta.url)","'data'");
async function scenario(kind) {
 class El {
  constructor(){this.hidden=true;this.dataset={};this.children=new Map();this.handlers={};this.textContent='';this.disabled=false;}
  addEventListener(type,handler){(this.handlers[type]??=[]).push(handler);}
  dispatchEvent(event){for(const handler of this.handlers[event.type]??[])handler(event);}
  querySelector(selector){if(!this.children.has(selector))this.children.set(selector,new El());return this.children.get(selector);}
  querySelectorAll(){return [];}
  setAttribute(){} appendChild(){}
 }
 const panel=new El(),doc=new El(),win=new El();doc.getElementById=id=>id==='assistant-panel'?panel:null;doc.createElement=()=>new El();doc.body=new El();
 let finish;const spoken=[];win.speechSynthesis={cancel(){},getVoices(){return [];},speak(u){spoken.push(u.text);}};win.SpeechSynthesisUtterance=class{constructor(text){this.text=text;}};
 const answer=()=>({title:'Answer',text:'Delayed answer',href:''});
 const context={window:win,document:doc,fetch:()=>new Promise(resolve=>{finish=resolve;}),CustomEvent:class{constructor(type,options){this.type=type;this.detail=options.detail;}},SpeechSynthesisUtterance:win.SpeechSynthesisUtterance,speechSynthesis:win.speechSynthesis,innerWidth:390,setTimeout:()=>1,clearTimeout(){},setInterval:()=>1,clearInterval(){},findResearchAnswer:answer,publicationAnswer:answer,projectAnswer:answer};
 vm.runInNewContext(code+'\ninitResearchGuide();',context);
 const status=kind=>win.dispatchEvent(new context.CustomEvent('companion-status',{detail:{kind}}));
 panel.querySelector('[data-guide-voice]').dispatchEvent({type:'click'});
 if(kind==='interaction-hide'||kind==='switch') {status('live2d');win.dispatchEvent({type:'companion-interaction'});}
 else {panel.querySelector('[data-guide-input]').value='hello';panel.querySelector('[data-guide-form]').dispatchEvent({type:'submit',preventDefault(){}});}
 if(kind==='question-hide'||kind==='interaction-hide')status(null);
 if(kind==='switch')status('pixel-weaver');
 if(kind==='panel-close')win.dispatchEvent(new context.CustomEvent('research-guide-panel',{detail:{open:false}}));
 finish({ok:true,json:async()=>({publications:[{}],projects:[]})});await new Promise(r=>setTimeout(r,0));
 assert.equal(spoken.length,kind==='active-question'?1:0,kind+': deferred speech must respect lifecycle cancellation');
}
for(const kind of ['question-hide','interaction-hide','switch','panel-close','active-question'])await scenario(kind);
console.log('Guide lifecycle: delayed question, interaction, switch, close and active response passed.');
