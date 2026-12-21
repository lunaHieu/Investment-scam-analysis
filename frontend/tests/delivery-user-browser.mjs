import assert from 'node:assert/strict'
import {writeFile} from 'node:fs/promises'
import {browserSession} from './core-cdp.mjs'
const {ENG01_WORKBENCH_URL:base,ENG01_E2E_TOKEN:token,ENG01_BROWSER_ARTIFACTS:dir}=process.env
assert(base?.startsWith('http://127.0.0.1:') && token && dir)
const b=await browserSession(dir),{js,wait,click,input,cmd}=b
const observations=[],outside=[],writes=[]
const visible=text=>wait('document.body.innerText.includes('+JSON.stringify(text)+')')
const screen=async(width,height=870)=>cmd('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false})
const fits=async()=>assert(await js('document.documentElement.scrollWidth<=innerWidth'))
const tab=async()=>{for(const type of ['keyDown','keyUp'])await cmd('Input.dispatchKeyEvent',{type,key:'Tab',windowsVirtualKeyCode:9})}
const check=async(id,expr)=>{await wait(expr);observations.push(id)}
const message='😀 Lệnh rút vốn đầu tư bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.'
try{
 await cmd('Page.enable');await cmd('Runtime.enable');await cmd('Network.enable')
 b.on('Network.requestWillBeSent',({request:r})=>{
   if(/^https?:/.test(r.url)&&!r.url.startsWith(base+'/'))outside.push(new URL(r.url).origin)
   if(r.method==='POST')writes.push(new URL(r.url).pathname)
 })
 await screen(1440)
 await cmd('Page.navigate',{url:base})
 await wait("document.querySelector('#access')")
 await input('#access',token);await click('Kết nối')
 await check('U01-02',"document.querySelector('#disconnect')")
 await wait("document.querySelector('#speaker-0')");await click('Gửi kiểm tra');await visible('Hãy nhập nội dung');observations.push('U01-01')
 await input('#content-0',message);await input('#speaker-0','Chuyên viên tư vấn A')
 await check('U01-03',"document.querySelector('#speaker-0').value.endsWith(' A')")
 await click('Thêm liên kết');await input('#content-1','https://example.invalid')
 await check('U01-04',"document.querySelector('#content-1').value.startsWith('https:')")
 await screen(360);await fits();await b.screenshot('entry-mobile.png');observations.push('U01-11')
 await js("document.querySelectorAll('.add')[3].focus()");await tab()
 await check('U01-12',"document.activeElement.id==='submit'")
 await screen(1440);await js("scrollTo(0,0)");await b.screenshot('entry.png')
 let dropped=false
 const attempts=[]
 const off=b.on('Fetch.requestPaused',async p=>{
   if(p.request.method==='POST'&&p.request.url.endsWith('/session')){
     attempts.push({body:p.request.postData,key:Object.entries(p.request.headers).find(([k])=>k.toLowerCase()==='idempotency-key')?.[1]})
     if(!dropped&&p.responseStatusCode===200){
       dropped=true;await cmd('Fetch.failRequest',{requestId:p.requestId,errorReason:'ConnectionReset'});return
     }
   }
   await cmd('Fetch.continueRequest',{requestId:p.requestId})
 })
 await cmd('Fetch.enable',{patterns:[{urlPattern:'*/session',requestStage:'Response'}]})
 await js("document.querySelector('#submit').click();document.querySelector('#submit')?.click()")
 await visible('Đã lưu nguồn chính')
 await click('Hướng dẫn');await js('history.back()')
 await click('Thử lại cùng yêu cầu')
 await wait("document.querySelector('#prompt')")
 await cmd('Fetch.disable');off()
 assert(dropped&&attempts.length===2&&attempts[0].key)
 assert.deepEqual(attempts[0],attempts[1])
 assert.equal(writes.filter(x=>x.endsWith('case-assessments')).length,1);observations.push('U01-05')
 const command=writes.find(x=>x.endsWith('/session')),request=command.split('/').at(-2)
 const timeline=async()=>{const r=await fetch(base+command+'/timeline',{headers:{Authorization:'Bearer '+token}});assert.equal(r.status,200);return r.json()}
 const first=await timeline()
 assert.equal(first.case_input.sources[0].source.content,message);assert.equal(first.case_input.sources.length,2);observations.push('U01-06')
 const q=first.receipt.result.targets.find(t=>t.pending_question_id)
 await visible(q.pending_question_prompt);assert.equal(await js("document.querySelector('#prompt').dataset.target"),q.target_id);observations.push('U02-01')
 await visible(first.receipt.result.turns_used+' / '+first.receipt.result.max_turns);observations.push('U02-02')
 await check('U02-11',"document.activeElement.id==='prompt'")
 await screen(360);await fits();await b.screenshot('context.png');observations.push('U02-12')
 await click('Để sau');await visible('Phiếu đánh giá')
 assert.equal((await timeline()).state_version,1);observations.push('U02-03')
 await click('Tiếp tục trả lời');await visible(q.pending_question_prompt);observations.push('U02-04')
 await click('Tôi không biết');await wait("document.querySelector('[data-version=\"2\"]')")
 assert.equal(writes.filter(x=>x.endsWith('/answers')).length,1);observations.push('U02-05')
 if(await js("!!document.querySelector('#prompt')"))await click('Để sau')
 const second=await timeline()
 assert.equal(second.state_version,2);await visible('Phiên bản 2');observations.push('U03-06')
 await visible('Thử nghiệm');observations.push('U03-01')
 const target=second.receipt.result.targets[0]
 await check('U03-02',"document.querySelector('[data-status]')?.dataset.status==="+JSON.stringify(target.processing_status))
 await check('U03-03',"document.querySelector('#reason')?.innerText.trim()")
 assert(!await js("document.body.innerText.includes('DEFAULT_TARGET')"))
 await fits();await b.screenshot('report-mobile.png');observations.push('U03-11')
 await screen(1440)
 await js("document.querySelector('#original').focus()")
 for(const type of ['rawKeyDown','keyUp'])await cmd('Input.dispatchKeyEvent',{type,key:' ',code:'Space',windowsVirtualKeyCode:32})
 await check('U03-12',"document.querySelector('#original').parentElement.open")
 await visible(message);observations.push('U03-05')
 const ev=second.targets[0].evidence.find(e=>e.availability==='AVAILABLE')
 assert(ev);await visible(ev.matched_text);assert.equal(await js("document.querySelector('mark').textContent"),ev.matched_text);observations.push('U03-04')
 await b.screenshot('report.png')
 await click('Lịch sử');await check('U04-01',"document.querySelectorAll('.record').length===2")
 await screen(360);await fits();observations.push('U04-11')
 await js("document.querySelector('.record').focus()");await check('U04-12',"document.activeElement.matches('.record')")
 await js("document.querySelector('.record').click()");await visible('Phiên bản 2');observations.push('U04-02','U02-06')
 await click('Sửa đầu vào');await check('U04-03',"document.querySelector('#content-0')?.value==="+JSON.stringify(message))
 await click('Hủy sửa');await visible('Phiên bản 2');assert.equal(writes.length,4);observations.push('U04-04')
 await click('Hướng dẫn');await visible('Cách nhập');observations.push('U05-01')
 await visible('mô phỏng');observations.push('U05-02')
 await visible('10 phút');observations.push('U05-03')
 await visible('Bộ phân loại · Đang tắt');observations.push('U05-04')
 await screen(768);await fits();await screen(720);await cmd('Emulation.setPageScaleFactor',{pageScaleFactor:2});await fits();observations.push('U05-11')
 await js('history.back()');await visible('Phiên bản 2');observations.push('U05-05')
 await click('Hướng dẫn')
 await cmd('Accessibility.enable')
 const ax=(await cmd('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored)
 assert(ax.some(n=>n.role.value==='heading'&&n.name.value==='Cách nhập'))
 assert(ax.some(n=>n.role.value==='button'&&n.name.value==='Ngắt kết nối'))
 assert(ax.some(n=>n.role.value==='navigation'&&n.name.value==='Điều hướng chính'))
 await js("document.querySelector('.preferences summary').click()")
 await js("document.querySelector('.preferences input').click()")
 await click('Kiểm tra');await click('Thêm tin nhắn');await click('Thêm tin nhắn')
 await visible('Thêm tiếp tin nhắn')
 await js("document.querySelector('.preferences input').click()")
 await wait("!document.body.innerText.includes('Thêm tiếp tin nhắn')")
 await click('Ngắt kết nối');await wait("document.querySelector('#access')")
 assert(!await js("document.body.innerText.includes('phí mở khóa')"));observations.push('U04-05')
 await cmd('Page.reload');await wait("document.querySelector('#access')?.value===''")
 assert(await js('!localStorage.length&&!sessionStorage.length'));observations.push('U04-06')
 assert.deepEqual(outside,[]);observations.push('U05-06')
 assert.deepEqual(b.errors,[])
 await writeFile(dir+'/observations.json',JSON.stringify({request,observations}))
} catch(e){
 console.error(await js("fetch('/api/v1/scam/capabilities').then(r=>r.json()).then(c=>c.capabilities?.map(p=>p.name+' '+p.reason))"),observations,await js('document.body.innerText.slice(-600)'))
 throw e
} finally {await b.close()}
