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
const MOCK="\nwindow.fixture={denied:false,fail:false,conflict:false,revision:1,deleted:false,requests:[],feedback:[]};\nconst item=()=>({request_id:'case-A',label:'H\u1ed3 s\u01a1 m\u1eabu',metadata_revision:1,input_revision:fixture.revision,created_at:'2026-12-16T10:00:00Z',expires_at:'2030-01-01T00:00:00Z',expired:false,p1:{decision_status:'WARNING',calibrated_risk_score:.6,policy_version:'p'}});\nwindow.fetch=async(path,init={})=>{\nconst f=fixture;f.requests.push({path,...init});const body=init.body?JSON.parse(init.body):{};\nif(path.includes('/health'))return Response.json({engine_id:'ENG-01',version:'test',model_ready:false,database_ready:true,rule_detectors_ready:false,knowledge_ready:true,policy_version:'p'});\nif(f.denied)return new Response('{}',{status:401});\nif(path==='/api/v1/scam/cases')return Response.json({items:f.deleted?[]:[item(),{...item(),request_id:'case-expired',label:'H\u1ed3 s\u01a1 h\u1ebft h\u1ea1n',expired:true,p1:null}],next_cursor:null});\nif(path==='/api/v1/scam/cases/case-A/feedback'){\n if(init.method==='POST'){\n  if(f.fail){f.fail=false;throw Error('lost')}\n  const result={feedback_id:'feedback-A',request_id:'case-A',p1_id:'p1',input_revision:body.input_revision,\n   category:body.category,note:body.note,status:'OPEN',revision:1,created_at:'2026-12-16T10:00:00Z',reason:null,conclusion:null,reviewer_id:null,resolved_at:null};\n  f.feedback=[result];return Response.json(result);\n }return Response.json({items:f.feedback,next_cursor:null});\n}\nif(path.endsWith('/resolve')){\n if(f.conflict){f.conflict=false;f.feedback[0]={...f.feedback[0],revision:2,status:'RESOLVED',reason:'\u0110\u00e3 x\u1eed l\u00fd \u1edf n\u01a1i kh\u00e1c',conclusion:'CONFIRMED',reviewer_id:'reviewer',resolved_at:'2026-12-16T11:00:00Z'};return new Response('{}',{status:409});}\n f.feedback[0]={...f.feedback[0],revision:2,status:'RESOLVED',reason:body.reason,conclusion:body.conclusion,reviewer_id:'reviewer',resolved_at:'2026-12-16T11:00:00Z'};return Response.json(f.feedback[0]);\n}\nif(path==='/api/v1/scam/feedback/feedback-A')return Response.json(f.feedback[0]);\nif(path==='/api/v1/scam/cases/case-A/export')return Response.json(item());\nif(path==='/api/v1/scam/cases/case-A'&&init.method==='DELETE'){f.deleted=true;return Response.json({deleted:true})}\nreturn new Response('{}',{status:404});\n};\n";

try{
 await cmd('Page.enable');await cmd('Page.addScriptToEvaluateOnNewDocument',{source:MOCK})
 await cmd('Page.navigate',{url:(process.env.ENG01_WORKBENCH_URL||'http://127.0.0.1:5173')+'#workbench'})
 await wait("document.querySelector('#history-credential')")
 await input('#history-credential','owner')
 await click('Mở lịch sử');await wait("document.querySelector('.history-row')")
 await click('Hồ sơ mẫu');await wait("document.querySelector('#feedback-note')")
 await input('#feedback-note','Cần thêm nguồn');await js("fixture.fail=true")
 await click('Gửi phản hồi');await wait("document.querySelector('.retry')")
 await click('Gửi lại phản hồi');await wait("document.body.innerText.includes('Đang chờ rà soát')")
 assert(await js("(()=>{const r=fixture.requests.filter(x=>x.method==='POST'&&x.path.endsWith('/feedback'));return r.length===2&&r[0].body===r[1].body&&r[0].headers['Idempotency-Key']===r[1].headers['Idempotency-Key']})()"))
 await js("fixture.revision=2")
 await click('Tải lại hồ sơ');await wait("document.body.innerText.includes('Đầu vào đã thay đổi')")
 assert(await js("document.querySelector('#feedback-note').disabled"))
 await click('Mở phiên bản hiện hành');await wait("document.querySelector('#feedback-note')?.disabled===false")
 assert(await js("document.body.innerText.includes('Phản hồi của phiên bản đầu vào trước')"))
 await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true})
 assert(await js("document.documentElement.scrollWidth<=innerWidth"))
 await js("document.querySelector('#history-title').scrollIntoView({block:'start'})")
 await writeFile(dir+'history-mobile.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'))
 await click('Đăng xuất hồ sơ');await wait("document.querySelector('#history-role') && !document.querySelector('.history-row')")
 await input('#history-role','reviewer');await input('#history-credential','reviewer')
 await input('#feedback-lookup','feedback-A');await click('Mở phản hồi');await wait("document.querySelector('#review-reason')")
 await input('#review-reason','Đã kiểm tra');await js("fixture.conflict=true")
 await click('Lưu kết luận');await wait("document.body.innerText.includes('Phiên đã thay đổi')")
 await click('Tải lại hồ sơ');await wait("document.body.innerText.includes('Đã xử lý ở nơi khác')")
 assert.equal(await js("document.querySelector('#review-reason')"),null)
 await click('Đăng xuất hồ sơ');await wait("document.querySelector('#history-role') && !document.querySelector('.history-row')")
 await input('#history-role','owner');await input('#history-credential','owner');await click('Mở lịch sử')
 await wait("document.querySelector('.history-row')")
 await click('Hồ sơ mẫu');await wait("document.body.innerText.includes('Đã có kết luận')")
 await click('Xuất hồ sơ JSON');await wait("document.body.innerText.includes('Đã tải bản xuất JSON')")
 await click('Xóa hồ sơ');await wait("document.body.innerText.includes('Xóa hồ sơ sẽ xóa')")
 assert(await js("!fixture.deleted"))
 await click('Giữ lại hồ sơ');await wait("!document.querySelector('.delete-confirm')")
 await click('Xóa hồ sơ');await click('Xác nhận xóa hồ sơ');await wait("document.body.innerText.includes('Đã xóa hồ sơ')")
 await click('Đăng xuất hồ sơ');await wait("document.querySelector('#history-credential')")
 await js("fixture.denied=true");await input('#history-credential','foreign');await click('Mở lịch sử')
 await wait("document.querySelector('[role=alert]')")
 assert.equal(await js("document.querySelectorAll('.history-row').length"),0)
 assert.equal(await js("localStorage.length+sessionStorage.length"),0)
 console.log('History browser PASS: owner/reviewer, feedback retry, revision change, review conflict, conclusion, export, delete confirmation, expired list, 390px, credential clearing.')
}finally{await cmd('Browser.close').catch(()=>{});socket.close();chrome.kill()}
