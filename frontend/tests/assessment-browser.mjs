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
const MOCK="\nwindow.fixture={fail:false,requests:[],rows:[],sources:{},receipts:{}};\nwindow.fetch=async(path,init={})=>{\nconst f=fixture;f.requests.push({path,...init});const body=init.body?JSON.parse(init.body):{};\nif(path.endsWith('/health'))return Response.json({engine_id:'ENG-01',version:'test',model_ready:false,database_ready:true,rule_detectors_ready:false,knowledge_ready:true,policy_version:'p'});\nif(path==='/api/v1/scam/cases')return Response.json({items:[...f.rows].reverse(),next_cursor:null});\nif(path.endsWith('/feedback'))return Response.json({items:[],next_cursor:null});\nif(path==='/api/v1/scam/case-assessments'){\n if(f.fail){f.fail=false;throw Error('lost')}\n const id='case-'+(f.rows.length+1),has=!!body.url||body.text.includes('https');\n const value={request_id:id,parent_request_id:body.parent_request_id??null,input_revision:(body.expected_input_revision??0)+1,\n state:has?'MODEL_UNAVAILABLE':'CONTEXT_REVIEW_REQUIRED',gate1:has?'PASSED_INPUT_SIZE':'UNDETERMINED',\n guidance:has?'C\u1ea7n m\u00f4 h\u00ecnh \u0111\u1ec3 \u0111\u00e1nh gi\u00e1':'B\u1ed5 sung ng\u1eef c\u1ea3nh',word_count:2,char_count:body.text.length,has_url:has,result:null};\n f.receipts[id]=value;f.sources[id]=[{source_id:'text',kind:'TEXT',content:body.text}];\n f.rows.push({request_id:id,label:'',metadata_revision:1,input_revision:value.input_revision,created_at:'2026-12-16T10:00:00Z',\n expires_at:'2030-01-01T00:00:00Z',expired:false,p1:null,parent_request_id:value.parent_request_id,assessment_state:value.state});\n return Response.json(value);\n}\nif(path.startsWith('/api/v1/scam/case-assessments/')){\n const id=path.split('/').at(-1);return Response.json({assessment:f.receipts[id],sources:f.sources[id]});\n}\nreturn new Response('{}',{status:404});\n};\n";

try{
 await cmd('Page.enable');await cmd('Page.addScriptToEvaluateOnNewDocument',{source:MOCK})
 await cmd('Page.navigate',{url:(process.env.ENG01_WORKBENCH_URL||'http://127.0.0.1:5173')+'#workbench'})
 await wait("document.querySelector('#history-credential')")
 await input('#history-credential','owner');await click('Mở lịch sử');await wait("document.querySelector('#assessment-text')")
 await input('#assessment-text','á 😀 lời mời');await js("document.querySelector('.confirm-intake input').click();fixture.fail=true")
 await click('Tạo assessment mới');await wait("document.body.innerText.includes('Yêu cầu lưu đang chờ')")
 await click('Gửi lại assessment');await wait("document.body.innerText.includes('Cần bổ sung ngữ cảnh')")
 assert(await js("(()=>{const r=fixture.requests.filter(x=>x.method==='POST');return r.length===2&&r[0].body===r[1].body&&r[0].headers['Idempotency-Key']===r[1].headers['Idempotency-Key']})()"))
 await click('Sửa đầu vào thành assessment mới');await wait("document.querySelector('#assessment-text')")
 await input('#assessment-text','URL https://example.org')
 assert(await js("[...document.querySelectorAll('.history-row button')].every(x=>x.disabled)"))
 await click('Giữ phiếu đã lưu');await wait("!document.querySelector('#assessment-text')")
 assert(await js("document.querySelector('.source-detail pre').textContent==='á 😀 lời mời'"))
 await click('Sửa đầu vào thành assessment mới');await input('#assessment-text','URL https://example.org')
 await js("document.querySelector('.confirm-intake input').click()");await click('Tạo assessment mới')
 await wait("document.body.innerText.includes('Đang chờ thành phần phân tích')")
 assert.equal(await js("fixture.rows.length"),2)
 assert.equal(await js("fixture.receipts['case-2'].parent_request_id"),'case-1')
 assert.equal(await js("fixture.receipts['case-2'].input_revision"),2)
 await click('case-1');await wait("document.body.innerText.includes('Cần bổ sung ngữ cảnh')")
 assert(await js("document.querySelector('.source-detail pre').textContent==='á 😀 lời mời'"))
 console.log('Assessment browser PASS: confirmation, retries, draft isolation, cancel edit, new lineage and retained originals.')
}finally{await cmd('Browser.close').catch(()=>{});socket.close();chrome.kill()}
