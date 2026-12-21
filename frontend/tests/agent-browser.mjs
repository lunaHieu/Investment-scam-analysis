import {spawn} from 'node:child_process'
import {mkdir,writeFile} from 'node:fs/promises'
import assert from 'node:assert/strict'
const dir=(process.env.ENG01_BROWSER_ARTIFACTS || process.cwd()+'/../reports/local/fe05')+'/'
await mkdir(dir+'chrome',{recursive:true})
const chrome=spawn(process.env.ENG01_CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',[
 '--headless=new','--disable-gpu','--remote-debugging-port=9336','--user-data-dir='+dir+'chrome','--no-first-run','about:blank'
],{windowsHide:true,stdio:'ignore'})
const pause=ms=>new Promise(r=>setTimeout(r,ms))
let tabs
for(let n=0;n<40;n++){try{tabs=await (await fetch('http://127.0.0.1:9336/json')).json();break}catch{await pause(200)}}
const socket=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl)
await new Promise(r=>socket.onopen=r)
let id=0;const callbacks=new Map()
socket.onmessage=e=>{const x=JSON.parse(e.data);if(x.id){callbacks.get(x.id)?.(x);callbacks.delete(x.id)}}
async function cmd(method,params={}){const next=++id;socket.send(JSON.stringify({id:next,method,params}));const r=await new Promise(resolve=>callbacks.set(next,resolve));if(r.error)throw Error(JSON.stringify(r.error));return r.result}
async function js(expression){const r=await cmd('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value}
async function wait(expression){for(let i=0;i<80;i++){if(await js("Boolean("+expression+")"))return;await pause(70)}throw Error('timeout '+expression)}
async function click(text){await js(`[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===${JSON.stringify(text)} && !b.disabled)?.click()`)}
async function input(selector,value){await js(`(()=>{const x=document.querySelector(${JSON.stringify(selector)});Object.getOwnPropertyDescriptor(Object.getPrototypeOf(x),'value').set.call(x,${JSON.stringify(value)});x.dispatchEvent(new Event('input',{bubbles:true}));x.dispatchEvent(new Event('change',{bubbles:true}))})()`)}
const mock=`
window.fixture={fail:false,conflict:false,requests:[],denied:false};
const state={session_id:'S',revision:1,input_revision:1,status:'ACTIVE',context_index:null,p1_score_ref:.6,
questions:[{code:'CTX_R07',prompt:'Có yêu cầu phí để rút tiền không?'},{code:'CTX_R06',prompt:'Có yêu cầu chuyển khoản cá nhân không?'}],facts:[]};
window.fetch=async(path,init={})=>{
if(!path.startsWith('/api')) return fetch(path,init);
const f=window.fixture;f.requests.push({path,...init});
if(path.includes('/health'))return Response.json({engine_id:'ENG-01',version:'test',model_ready:false,database_ready:true,rule_detectors_ready:false,knowledge_ready:true,policy_version:'p'});
if(path.includes('knowledge-preview'))return Response.json({status:'EVIDENCE_FOUND',answer:'Căn cứ được cung cấp.',clauses:[],citations:[{chunk_id:'c',instrument:'Luật mẫu',article:'Điều 1',summary:'Đoạn căn cứ kiểm thử.',effective_from:'2026-01-01',official_url:'https://example.org/legal'}]});
if(path.includes('verification-token'))return f.denied?new Response('{}',{status:404}):Response.json({token:'a'.repeat(43)});
if(f.conflict && init.method==='POST' && path.endsWith('/answer')){f.conflict=false;state.revision++;return new Response('{}',{status:409})}
if(f.fail){f.fail=false;throw Error('lost network')}
if(path.endsWith('/answer')){
const body=JSON.parse(init.body);const fact={code:body.code,answer:body.answer,source_id:crypto.randomUUID(),fact_id:body.code,provenance:'user_reported',verification_status:'UNVERIFIED'};
state.facts=state.facts.filter(x=>x.code!==fact.code).concat(fact);state.revision++;state.status=state.facts.length===2?'COMPLETED':'ACTIVE';
const clear=state.facts.filter(x=>['YES','NO'].includes(x.answer));
state.context_index=clear.length?clear.reduce((n,x)=>n+(x.answer==='YES'?(x.code==='CTX_R07'?.2:.18):0),0):null;
}
if(path.endsWith('/stop')){state.revision++;state.status='EARLY_STOPPED'}
return Response.json(state);
};`
try{
 await cmd('Page.enable');await cmd('Page.addScriptToEvaluateOnNewDocument',{source:mock})
 await cmd('Page.navigate',{url:(process.env.ENG01_WORKBENCH_URL || 'http://127.0.0.1:5173')+'#workbench'})
 await wait("document.querySelector('#case-id')")
 await input('#case-id','case-A');await input('#account-credential','owner-credential')
 await click('Mở hỏi đáp');await wait("document.body.innerText.includes('Đang bổ sung')")
 assert.equal(await js("document.querySelector('#account-credential')"),null)
 await js("fixture.fail=true");await click('Có');await wait("document.querySelector('[role=alert]')")
 await click('Gửi lại yêu cầu');await wait("document.body.innerText.includes('Đã trả lời')")
 assert(await js("(()=>{const a=fixture.requests.filter(x=>x.path.endsWith('/answer'));return a.length===2&&a[0].body===a[1].body&&a[0].headers['Idempotency-Key']===a[1].headers['Idempotency-Key']})()"))
 await js("fixture.conflict=true");await click('Có');await wait("document.body.innerText.includes('Phiên đã thay đổi')")
 await click('Tải phiên mới');await wait("!document.querySelector('[role=alert]')")
 await click('Có');await wait("document.body.innerText.includes('Đã trả lời đầy đủ')")
 await input('#edit-CTX_R07','UNKNOWN');await click('Lưu thay đổi');await wait("document.body.innerText.includes('0.18')")
 await input('#knowledge-question','Căn cứ nào?');await click('Tra cứu');await wait("document.querySelector('.citation a')")
 assert.equal(await js("document.querySelector('.citation a').href"),'https://example.org/legal')
 assert.equal(await js("localStorage.length+sessionStorage.length"),0)
 await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true})
 assert(await js("document.documentElement.scrollWidth<=window.innerWidth"))
 await writeFile(dir+'mobile.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'))
 await click('Ngắt kết nối');await wait("document.querySelector('#case-id')")
 assert.equal(await js("document.querySelector('#case-id').value"),'')
 await js("fixture.denied=true");await input('#case-id','other');await input('#account-credential','foreign')
 await click('Mở hỏi đáp');await wait("document.body.innerText.includes('không khả dụng')")
 assert.equal(await js("document.querySelectorAll('.answer').length"),0)
 await js("fixture.denied=false");await click('Mở hỏi đáp');await wait("document.body.innerText.includes('Đã trả lời đầy đủ')")
 await click('Ngắt kết nối');await wait("document.querySelector('#case-id')")
 await cmd('Page.navigate',{url:'about:blank'});await wait("location.href==='about:blank'");
 await cmd('Page.navigate',{url:(process.env.ENG01_WORKBENCH_URL||'http://127.0.0.1:5173')+'#workbench'})
 await wait("document.querySelector('#case-id')")
 await input('#case-id','case-stop');await input('#account-credential','owner')
 await click('Mở hỏi đáp');await wait("document.body.innerText.includes('Đang bổ sung')")
 await click('Dừng hỏi tại đây');await wait("document.body.innerText.includes('Đã dừng sớm')")
 assert.equal(await js("document.querySelectorAll('fieldset').length"),0)
 await cmd('Emulation.setDeviceMetricsOverride',{width:1280,height:900,deviceScaleFactor:1,mobile:false})
 await writeFile(dir+'desktop.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'))
 console.log('Browser PASS: connect, retry identity, conflict/reload, completion/edit, KN links, no browser storage, 390px, denied owner.')
}finally{await cmd('Browser.close').catch(()=>{});socket.close();chrome.kill()}
