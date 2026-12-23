import {readFile,mkdir,writeFile} from 'node:fs/promises'
import assert from 'node:assert/strict'
import {browserSession} from './core-cdp.mjs'
const fixture=JSON.parse(await readFile(new URL('./fixtures/core-timeline.json',import.meta.url),'utf8'))
// Reference IDs may collide textually with case evidence IDs; namespaces stay separate.
fixture.initial.receipt.result.targets[0].reference_context={
 purpose:'REFERENCE_ONLY',verification_status:'NOT_CASE_VERIFICATION',
 target_id:fixture.initial.receipt.result.targets[0].target_id,snapshot_hash:fixture.initial.receipt.result.snapshot_hash,
 status:'FOUND',query_code:'REMOTE_FEE_INFORMATION',question:'Quy định chung',
 as_of:'2026-12-17',release:'kn-uts-vlc-v1',
 citations:[{chunk_id:fixture.initial.targets[0].evidence[0].reference.evidence_id,instrument:'Văn bản tham chiếu',instrument_number:'19/2023/QH15',
 article:'Điều37',official_url:'https://vanban.chinhphu.vn/',effective_from:'2024-07-01',summary:'<img src=x onerror=alert(1)> Chỉ là căn cứ chung.'}],
 clauses:[{question:'Quy định chung',status:'CANDIDATE_RETURNED',citation_ids:[fixture.initial.targets[0].evidence[0].reference.evidence_id],reason:null}]}
const dir=process.env.ENG01_BROWSER_ARTIFACTS||new URL('../../reports/local/core022/browser',import.meta.url).pathname.replace(/^\/([A-Za-z]:)/,'$1')
await mkdir(dir,{recursive:true})
const b=await browserSession(dir)
const {js,cmd,wait,click,input}=b
const mock=`
window.caseFixture=${JSON.stringify(fixture)};
window.fixture={current:structuredClone(caseFixture.initial),fail:false,conflict:false,delay:false,disabled:false,expires:'2030-01-01T00:00:00Z',calls:[],receipts:{}};
window.fetch=async(path,init={})=>{
 const f=fixture;f.calls.push({path,method:init.method||'GET',body:init.body||null,key:init.headers?.['Idempotency-Key']});
 if(path.includes('/health'))return Response.json({engine_id:'ENG-01',version:'test',model_ready:false,database_ready:true,rule_detectors_ready:false,knowledge_ready:false,policy_version:'p'});
 if(path==='/api/v1/scam/cases')return Response.json({items:[{request_id:'request-A',label:'Phiên hai khoản',metadata_revision:1,input_revision:1,created_at:'2026-12-17T01:00:00Z',expires_at:f.expires,expired:false,p1:null}],next_cursor:null});
 if(path.endsWith('/feedback'))return Response.json({items:[],next_cursor:null});
 if(path==='/api/v1/scam/case-assessments/request-A')return Response.json({assessment:{request_id:'request-A',parent_request_id:null,input_revision:1,state:'CONTEXT_REVIEW_REQUIRED',gate1:'UNDETERMINED',guidance:'Cần bổ sung thông tin',char_count:600,word_count:100,has_url:false,result:null},sources:caseFixture.initial.case_input.sources.map(x=>x.source)});
 if(path.startsWith('/internal/v1/core/')){
  if(f.authError)return new Response('{}',{status:401});
  if(f.disabled)return new Response('{}',{status:404});
  if(path.endsWith('/timeline')){
   if(f.readError){f.readError=false;throw Error('read failed')}
   const value=structuredClone(f.current);if(f.foreign)value.request_id='foreign';
   if(f.delay){f.delay=false;return new Promise(resolve=>{window.resolveCore=()=>resolve(Response.json(value))})}
   return Response.json(value);
  }
  const key=init.headers?.['Idempotency-Key'],body=JSON.parse(init.body);
  if(f.conflict){f.conflict=false;f.current=structuredClone(caseFixture.after_answer);return new Response('{}',{status:409})}
  if(f.receipts[key])return Response.json(f.receipts[key]);
  if(path.endsWith('/answers'))f.current=structuredClone(caseFixture.after_answer);
  else if(init.method==='PUT'){f.current=structuredClone(caseFixture.after_append);f.current.case_input=body.case_input}
  else f.current=structuredClone(caseFixture.initial);
  f.receipts[key]=structuredClone(f.current.receipt);
  if(f.fail){f.fail=false;throw Error('response lost after commit')}
  return Response.json(f.current.receipt);
 }
 return new Response('{}',{status:404});
};
`
try{
 await cmd('Page.enable');await cmd('Runtime.enable');await cmd('Page.addScriptToEvaluateOnNewDocument',{source:mock})
 await cmd('Page.navigate',{url:(process.env.ENG01_WORKBENCH_URL||'http://127.0.0.1:5187')+'#workbench'})
 await wait("document.querySelector('#history-credential')")
 await input('#history-credential','owner')
 await click('Mở lịch sử');await wait("document.querySelector('.history-row')")
 await click('Phiên hai khoản');await wait("document.querySelector('[data-testid=core-timeline]')")
 await click('Mở diễn biến');await wait("document.querySelectorAll('.core-target').length===2")
 assert(await js("document.querySelector('[data-testid=core-timeline]').innerText.includes('Đánh giá tạm')"))
 assert(await js("document.querySelector('[data-testid=core-timeline]').innerText.includes('Môi trường thử nghiệm')"))
 assert.equal(await js("document.querySelectorAll('[data-testid=core-timeline] img').length"),0)
 assert(await js("document.querySelector('[data-testid=core-timeline]').innerText.includes('<img src=x onerror=alert(1)>')"))
 assert(await js("document.querySelector('.core-reference')?.innerText.includes('Không phải bằng chứng xác minh vụ việc')"))
 assert.equal(await js("document.querySelectorAll('.core-reference button,.core-reference img').length"),0)
 assert.equal(await js("document.querySelectorAll('.core-evidence a').length"),0)
 await js("document.querySelector('.core-evidence button').click()")
 await wait("document.querySelector('.core-messages mark')")
 assert(await js("document.querySelector('.core-messages mark').textContent.length>0"))
 await js("document.querySelectorAll('.core-target')[1].querySelector('.core-evidence button').click()")
 await wait("document.activeElement?.dataset.coreSource?.startsWith('b')")
 assert(await js("[...document.querySelectorAll('.core-messages mark')].every(m=>m.closest('[data-core-source]').dataset.coreSource.startsWith('b'))"))
 await input('[data-core-answer]','Thông tin đang soạn')
 await wait("document.querySelector('.history-row button').disabled")
 assert(await js("[...document.querySelectorAll('button')].find(x=>x.textContent==='Sửa đầu vào thành assessment mới').disabled"))
 await input('[data-core-answer]','')
 await js("fixture.fail=true")
 await click('Không biết');await wait("document.querySelector('[data-core-retry]')")
 await click('Gửi lại yêu cầu');await wait("document.querySelector('[data-testid=core-timeline]').innerText.includes('2/3')")
 assert(await js("(()=>{const calls=fixture.calls.filter(x=>x.path.endsWith('/answers'));return calls.length===2&&calls[0].key===calls[1].key&&calls[0].body===calls[1].body})()"))
 assert(await js("document.activeElement?.hasAttribute('data-core-answer')"))
 await js("document.querySelector('.core-add summary').click()")
 await input('[data-core-message]','Tôi bổ sung thông tin để kiểm tra.')
 await click('Bổ sung tin nhắn');await wait("document.querySelector('.core-messages')?.innerText.includes('Tôi bổ sung thông tin để kiểm tra.')")
 assert(await js("fixture.calls.some(x=>x.method==='PUT'&&JSON.parse(x.body).expected_version===2)"))
 await cmd('Emulation.setDeviceMetricsOverride',{width:1200,height:1000,deviceScaleFactor:1,mobile:false})
 await js("document.querySelector('[data-testid=core-timeline]').scrollIntoView({block:'start'})")
 await b.screenshot('core-desktop.png')
 await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true})
 assert(await js("document.documentElement.scrollWidth<=innerWidth"))
 await b.screenshot('core-mobile.png')
 // Reconnect; a pending read must never return data to an unmounted owner scope.
 await click('Đăng xuất hồ sơ');await wait("document.querySelector('#history-credential')")
 await input('#history-credential','owner');await click('Mở lịch sử');await wait("document.querySelector('.history-row')")
 await click('Phiên hai khoản');await wait("document.querySelector('[data-testid=core-timeline]')")
 await js("fixture.delay=true");await click('Mở diễn biến');await wait("typeof window.resolveCore==='function'")
 await click('Đăng xuất hồ sơ');await js("window.resolveCore()")
 await wait("!document.querySelector('[data-testid=core-timeline]')")
 assert.equal(await js("document.querySelectorAll('.core-target').length"),0)
 assert.equal(await js("localStorage.length+sessionStorage.length"),0)
 // Feature absent is an honest empty state and must not manufacture a LOW result.
 await input('#history-credential','owner');await click('Mở lịch sử');await wait("document.querySelector('.history-row')")
 await click('Phiên hai khoản');await js("fixture.disabled=true")
 await click('Mở diễn biến');await wait("document.querySelector('[data-core-empty]')")
 assert.equal(await js("document.querySelectorAll('.core-target').length"),0)
 // New lifecycle confirmation U09-U13, without changing any risk policy.
 await js("fixture.disabled=false;fixture.current=structuredClone(caseFixture.initial);fixture.receipts={}")
 await click('Tải lại diễn biến');await wait("document.querySelector('[data-core-answer]')")
 await js("document.querySelector('[data-core-answer]').focus()")
 await cmd('Input.insertText',{text:'Thông tin từ bàn phím'})
 await wait("[...document.querySelectorAll('button')].some(x=>x.textContent==='Gửi câu trả lời'&&!x.disabled)")
 await cmd('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9})
 await cmd('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9})
 assert(await js("document.activeElement?.textContent==='Gửi câu trả lời'"))
 await js("fixture.conflict=true");await click('Gửi câu trả lời')
 await wait("document.querySelector('[data-testid=core-timeline]')?.innerText.includes('Phiên đã thay đổi')")
 assert.equal(await js("document.querySelectorAll('[data-core-answer]').length"),0)
 assert.equal(await js("document.querySelectorAll('[data-core-retry]').length"),0)
 await click('Tải lại diễn biến');await wait("document.querySelector('[data-core-answer]')")
 assert(await js("document.querySelector('[data-testid=core-timeline]').innerText.includes('Phiên bản 2')"))
 await js("fixture.foreign=true");await click('Tải lại diễn biến')
 await wait("document.querySelector('[data-testid=core-timeline] [role=alert]')")
 assert.equal(await js("document.querySelectorAll('.core-target').length"),0)
 await js("fixture.foreign=false");await click('Tải lại diễn biến');await wait("document.querySelector('.core-target')")
 await js("fixture.readError=true");await click('Tải lại diễn biến')
 await wait("document.querySelector('[data-testid=core-timeline] [role=alert]')")
 assert.equal(await js("document.querySelectorAll('.core-target').length"),0)
 await click('Tải lại diễn biến');await wait("document.querySelector('.core-target')")
 await js("fixture.disabled=true");await click('Tải lại diễn biến')
 await wait("!document.querySelector('[data-testid=core-timeline]')")
 assert(await js("document.body.innerText.includes('quyền truy cập không còn khả dụng')"))
 await js("fixture.disabled=false");await click('Phiên hai khoản')
 await wait("document.querySelector('[data-testid=core-timeline]')")
 await js("fixture.authError=true");await click('Mở diễn biến')
 await wait("document.querySelector('#history-credential')")
 assert.equal(await js("document.querySelectorAll('.history-row').length"),0)
 await js("fixture.authError=false")
 await input('#history-credential','owner');await click('Mở lịch sử');await wait("document.querySelector('.history-row')")
 await click('Phiên hai khoản');await wait("document.querySelector('[data-testid=core-timeline]')")
 await click('Mở diễn biến');await wait("document.querySelector('.core-target')")
 await js("fixture.expires=new Date(Date.now()+350).toISOString()")
 await click('Tải lại hồ sơ')
 await wait("!document.querySelector('[data-testid=core-timeline]')")
 assert(await js("document.body.innerText.includes('Hồ sơ đã hết hạn')"))
 assert.equal(await js("document.querySelectorAll('.core-target,[data-core-answer],.core-messages').length"),0)
 assert.equal(await js("localStorage.length+sessionStorage.length"),0)
 assert.equal(b.errors.length,0)
 console.log('CORE browser PASS: targets, original evidence, escaped HTML, pending draft guard, idempotent lost-response retry, new question focus, append, mobile, logout and late read, no storage, disabled endpoint, keyboard, conflict/reload, foreign data, failed read, known404,401, expiry.')
}catch(error){
 console.error(await js("JSON.stringify({calls:fixture.calls.map(c=>({path:c.path,method:c.method})),html:document.querySelector('[data-testid=core-timeline]')?.outerHTML})"));
 await b.screenshot('core-failure.png').catch(()=>{})
 await writeFile(dir+'/core-failure.txt',await js('document.body.innerText').catch(()=>''),'utf8')
 throw error
}finally{await b.close()}
