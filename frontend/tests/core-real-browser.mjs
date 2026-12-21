import assert from 'node:assert/strict'
import {mkdir,writeFile} from 'node:fs/promises'
import {browserSession} from './core-cdp.mjs'
const base=process.env.ENG01_WORKBENCH_URL,token=process.env.ENG01_E2E_TOKEN,id=process.env.ENG01_E2E_REQUEST
const dir=process.env.ENG01_BROWSER_ARTIFACTS
assert(base&&token&&id&&dir,'E2E requires dedicated harness configuration')
await mkdir(dir,{recursive:true})
const b=await browserSession(dir),{cmd,js,wait,click,input}=b
const timeline=async()=>{
 const r=await fetch(base+'/internal/v1/core/cases/'+encodeURIComponent(id)+'/session/timeline',{headers:{Authorization:'Bearer '+token}})
 assert.equal(r.status,200);return r.json()
}
try{
 await cmd('Page.enable');await cmd('Runtime.enable');await cmd('Network.enable')
 await cmd('Page.navigate',{url:(base)+'#workbench'})
 await wait("document.querySelector('#history-credential')")
 await input('#history-credential',token);await click('Mở lịch sử')
 await wait("document.querySelector('.history-row button')")
 await js(`[...document.querySelectorAll('.history-row button')].find(b=>b.textContent.trim()===${JSON.stringify(id)})?.click()`)
 await wait("document.querySelector('[data-testid=core-timeline]')")
 await click('Mở diễn biến');await wait("document.querySelector('[data-core-empty]')")
 await click('Khởi tạo từ hồ sơ này');await wait("document.querySelector('.core-overall')")
 const first=await timeline()
 assert.equal(first.state_version,1)
 assert(first.case_input.messages.every(m=>m.speaker===null),'seed must not invent speakers')
 assert.equal(await js("document.querySelectorAll('[data-core-answer]').length"),0,'unknown initial speaker must not fabricate an answerable question')
 await js("document.querySelector('.core-add summary').click()")
 await input('input[name=core-speaker]','Chuyên viên tư vấn A')
 const added=process.env.ENG01_E2E_CONTEXT==='true'?'Lệnh rút vốn đầu tư bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.':'Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.'
 await input('[data-core-message]',added);await click('Bổ sung tin nhắn')
 await wait("document.querySelector('[data-core-answer]')")
 assert.equal((await timeline()).state_version,2)
 const answers=[]
 b.on('Network.requestWillBeSent',({request})=>{if(request.url.endsWith('/session/answers'))answers.push(request)})
 let dropped=false,interceptedStatus=null,interceptedBody=null
 const off=b.on('Fetch.requestPaused',async p=>{
  if(!dropped&&p.responseStatusCode){dropped=true;interceptedStatus=p.responseStatusCode
    if(p.responseStatusCode!==200)interceptedBody=await cmd('Fetch.getResponseBody',{requestId:p.requestId})
    await cmd('Fetch.failRequest',{requestId:p.requestId,errorReason:'ConnectionReset'});await cmd('Fetch.disable')}
  else await cmd('Fetch.continueRequest',{requestId:p.requestId})
 })
 await cmd('Fetch.enable',{patterns:[{urlPattern:'*/internal/v1/core/*/session/answers',requestStage:'Response'}]})
 await click('Không biết');await wait("document.querySelector('[data-core-retry] button:not(:disabled)')")
 assert.equal(interceptedStatus,200,JSON.stringify(interceptedBody))
 assert.equal((await timeline()).state_version,3,'real database committed before response was dropped')
 await click('Gửi lại yêu cầu');await wait("document.querySelector('[data-testid=core-timeline]')?.innerText.includes('Phiên bản 3')")
 off()
 assert.equal(answers.length,2)
 assert.equal(answers[0].postData,answers[1].postData)
 const key=r=>Object.entries(r.headers).find(([name])=>name.toLowerCase()==='idempotency-key')?.[1]
 assert.equal(key(answers[0]),key(answers[1]))
 assert(key(answers[0]))
 const actual=await timeline()
 assert.equal(actual.state_version,3)
 assert.equal(actual.case_input.messages.length,first.case_input.messages.length+1)
 assert(actual.receipt.result.turns_used<=3)
 if(process.env.ENG01_E2E_CONTEXT==='true'){
  assert(actual.receipt.result.trace.some(e=>e.event_type==='CONTEXT_REVIEW'&&e.component_versions.agent_version===(process.env.ENG01_E2E_REFERENCE==='true'?'core-context-kn-1':'core-context-1')))
  assert(actual.receipt.result.targets.every(t=>t.risk_maturity!=='FINAL'))
 }
 assert.equal(await js("document.querySelectorAll('.core-target').length"),actual.receipt.result.targets.length)
 if(process.env.ENG01_E2E_REFERENCE==='true'){
  assert(actual.receipt.result.targets.some(t=>t.reference_context?.status==='FOUND'))
  assert(await js("document.querySelector('.core-reference')?.innerText.includes('Không phải bằng chứng xác minh vụ việc')"))
  assert(await js("document.querySelectorAll('.core-reference a').length>0"))
  assert.equal(await js("document.querySelectorAll('.core-evidence a').length"),0)
  assert.equal(actual.receipt.result.trace.filter(e=>e.event_type==='REFERENCE_LOOKUP').reduce((n,e)=>n+e.kn_calls,0),1)
 }
 const quote=actual.targets.flatMap(t=>t.evidence).find(e=>e.availability==='AVAILABLE')
 if(quote)assert(await js(`document.querySelector('[data-testid=core-timeline]').innerText.includes(${JSON.stringify(quote.matched_text)})`))
 await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true})
 assert(await js("document.documentElement.scrollWidth<=innerWidth"))
 await js("document.querySelector('[data-testid=core-timeline]').scrollIntoView({block:'start'})")
 await b.screenshot('real-core-mobile.png')
 await click('Đăng xuất hồ sơ');await wait("!document.querySelector('[data-testid=core-timeline]')")
 await input('#history-credential',token);await click('Mở lịch sử');await wait("document.querySelector('.history-row button')")
 await js(`[...document.querySelectorAll('.history-row button')].find(b=>b.textContent.trim()===${JSON.stringify(id)})?.click()`)
 await wait("document.querySelector('[data-testid=core-timeline]')")
 await click('Mở diễn biến');await wait("document.querySelector('[data-testid=core-timeline]')?.innerText.includes('Phiên bản 3')")
 assert.equal((await timeline()).state_version,3,'resume does not create another assessment')
 assert.equal(await js("localStorage.length+sessionStorage.length"),0)
 assert.equal(b.errors.length,0)
 await writeFile(dir+'/result.json',JSON.stringify({status:'PASS',seed_version:1,append_version:2,answer_version:3,
  lost_response_after_real_commit:true,identical_answer_retry:true,restored_without_mutation:true,targets:actual.targets.length,model_called:false})+'\n')
 console.log('Real CORE browser PASS: owned history, seed without invented speaker, genuine PostgreSQL commit with lost HTTP response, identical retry, append, evidence, mobile, logout and resume.')
}catch(e){
 await b.screenshot('failure.png').catch(()=>{})
 await writeFile(dir+'/failure.txt',await js('document.body.innerText').catch(()=>''),'utf8')
 throw e
}finally{await b.close()}
