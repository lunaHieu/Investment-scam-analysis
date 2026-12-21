import assert from 'node:assert/strict'
import {writeFile,readFile} from 'node:fs/promises'
import {browserSession} from './core-cdp.mjs'
const {ENG01_WORKBENCH_URL:base,ENG01_BROWSER_ARTIFACTS:dir,ENG01_B10_TOKEN:token}=process.env
const b=await browserSession(dir),{cmd,js,wait,click,input}=b,results=[],outbound=[]
try{
 await cmd('Page.enable');
 b.on('Page.javascriptDialogOpening',()=>cmd('Page.handleJavaScriptDialog',{accept:true}))
await cmd('Runtime.enable');await cmd('Network.enable')
 b.on('Network.requestWillBeSent',({request})=>{if(/^https?:/.test(request.url)&&!request.url.startsWith(base+'/'))outbound.push(request.url)})
 await cmd('Page.navigate',{url:base+'/#admin-A01'})
 await wait("document.querySelector('input[type=password]')")
 await input('input[type=password]',token);await click('Kết nối')
 await wait("document.body.innerText.includes('Quyền hiện tại')")
 for(let i=1;i<=17;i++){
  const code='A'+String(i).padStart(2,'0')
  if(await js('innerWidth<768&&getComputedStyle(document.querySelector("#admin-navigation")).display==="none"'))await click('Chức năng quản trị')
  await js('Array.from(document.querySelectorAll("nav button")).find(b=>b.textContent.startsWith('+JSON.stringify(code)+')).click()')
  await wait('document.querySelector("#admin-title").innerText.startsWith('+JSON.stringify(code)+')')
  await wait('document.querySelector("[data-admin-loaded=yes]") && !document.body.innerText.includes("Đang tải…")')
  assert.equal(await js('document.activeElement.id'),'admin-title')
  for(const type of ['keyDown','keyUp'])await cmd('Input.dispatchKeyEvent',{type,key:'Tab',windowsVirtualKeyCode:9})
  assert(await js('["INPUT","BUTTON","SELECT","TEXTAREA"].includes(document.activeElement.tagName)'),'keyboard traversal '+code)
  assert(await js('document.activeElement.tagName==="BUTTON"||!!document.activeElement.labels?.[0]?.textContent.trim()'),'named control '+code)
  await cmd('Emulation.setDeviceMetricsOverride',{width:360,height:850,deviceScaleFactor:1,mobile:false})
  assert(await js('document.documentElement.scrollWidth<=innerWidth'),'overflow '+code)
  assert(!await js('!!document.querySelector("[role=alert]")'),await js('document.querySelector("[role=alert]")?.textContent'))
  const tree=(await cmd('Accessibility.getFullAXTree')).nodes
  assert(tree.some(n=>!n.ignored&&n.role?.value==='heading'&&n.name?.value?.startsWith(code)))
  results.push(code+'-06')
 }
 await cmd('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false})
 await b.screenshot('admin-settings.png')
 await js('Array.from(document.querySelectorAll("nav button")).find(b=>b.textContent.startsWith("A14")).click()')
 await wait('document.querySelector("#admin-title").innerText.startsWith("A14")')
 await wait('!document.body.innerText.includes("Đang tải…")')
 await input('label:nth-of-type(1) input','one')
 // Locate controls by their enclosing label, independent of table row count.
 await js('(()=>{for(const [text,value] of [["ID policy thứ nhất","one"],["ID policy thứ hai","two"]]){const l=[...document.querySelectorAll("label")].find(l=>l.textContent.startsWith(text));const e=l.querySelector("input");Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set.call(e,value);e.dispatchEvent(new Event("input",{bubbles:true}))}})()')
 await js('(()=>{const e=document.querySelector("input[type=number]");Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set.call(e,"70");e.dispatchEvent(new Event("input",{bubbles:true}))})()')
 await click('Chạy mô phỏng')
 await wait('document.querySelector("section.paper>pre")?.textContent.includes("levels")')
 assert(await js('document.querySelector("section.paper>pre").textContent.includes("HIGH")'))
 await b.screenshot('admin-policy.png')

 const nav=async code=>{
  await js('Array.from(document.querySelectorAll("nav button")).find(b=>b.textContent.startsWith('+JSON.stringify(code)+')).click()')
  await wait('document.querySelector("#admin-title").innerText.startsWith('+JSON.stringify(code)+')')
  await wait('document.querySelector("[data-admin-loaded=yes]") && !document.body.innerText.includes("Đang tải…")')
 }
 const label=async(text,value)=>js('(()=>{const l=[...document.querySelectorAll("label")].find(l=>l.textContent.startsWith('+JSON.stringify(text)+'));const e=l.querySelector("input,textarea,select");Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e),"value").set.call(e,'+JSON.stringify(value)+');e.dispatchEvent(new Event("input",{bubbles:true}));e.dispatchEvent(new Event("change",{bubbles:true}))})()')
 const subject=process.env.ENG01_B10_SUBJECT
 const pick=async()=>{
  await click('Áp dụng');await wait('!document.body.innerText.includes("Đang tải…")')
  await js('Array.from(document.querySelectorAll(".admin-records button")).find(b=>b.textContent.includes('+JSON.stringify(subject)+')).click()')
  await wait('document.body.innerText.includes("source_locator") && !document.body.innerText.includes("Đang tải…")')
 }
 await nav('A06')
 await input('section input[type=password]',process.env.ENG01_B10_BATCH_OWNER)
 await input('section textarea','row_id,text,url\n1,Synthetic investment message,\n')
 await click('Tạo lô');await wait('document.body.innerText.includes("QUEUED")')
 await click('Hủy lô');await wait('document.body.innerText.includes("CANCELLED")')
 await click('Mở các lô của chủ hồ sơ');await wait('document.querySelectorAll("section ul button").length>0')
 await js('document.querySelector("section ul button").click()')
 await wait('!document.body.innerText.includes("Đang tải…")')
 await js('(()=>{const e=[...document.querySelectorAll("label")].find(l=>l.textContent.startsWith("Lọc trạng thái dòng")).querySelector("select");Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,"value").set.call(e,"CANCELLED");e.dispatchEvent(new Event("change",{bubbles:true}))})()')
 await cmd('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:dir})
 await click('Xuất các dòng đã lọc')
 let csv=''
 for(let n=0;n<40;n++){try{csv=await readFile(dir+'/batch-results.csv','utf8');break}catch{await new Promise(r=>setTimeout(r,50))}}
 assert(csv.startsWith('row_id,status,error_code,request_id'))
 assert(csv.includes('CANCELLED'))
 await nav('A11')
 await label('ID',subject);await label('Mã lý do','UI_REVIEW')
 await label('Document',JSON.stringify({rights_until:new Date(Date.now()+86400000).toISOString(),
  documents:[{source_id:'ui-source',title:'UI rights fixture',text:'Synthetic knowledge text for review.',source_url:'https://example.invalid',source_locator:'article1',rights_record:'Own synthetic fixture'}]}))
 await click('CREATE');await wait('document.body.innerText.includes("Đã ghi CREATE")')
 await pick();await label('Mã lý do','UI_SUBMIT')
 await click('SUBMIT');await wait('document.body.innerText.includes("Đã ghi SUBMIT")')
 await click('Ngắt kết nối');await input('input[type=password]',process.env.ENG01_B10_REVIEWER);await click('Kết nối')
 await wait('document.body.innerText.includes("Quyền hiện tại")')
 await nav('A11');await pick();await label('Mã lý do','UI_APPROVE')
 let lost=false
 const off=b.on('Fetch.requestPaused',async p=>{
  if(!lost&&p.responseStatusCode===200){lost=true;await cmd('Fetch.failRequest',{requestId:p.requestId,errorReason:'ConnectionReset'})}
  else await cmd('Fetch.continueRequest',{requestId:p.requestId})
 })
 await cmd('Fetch.enable',{patterns:[{urlPattern:'*/APPROVE',requestStage:'Response'}]})
 await click('APPROVE');await wait('document.body.innerText.includes("Chưa xác nhận kết quả ghi")')
 await click('Gửi lại cùng yêu cầu');await wait('document.body.innerText.includes("Đã ghi APPROVE")')
 await cmd('Fetch.disable');off();assert(lost)
 await pick();await label('Mã lý do','UI_PUBLISH');await click('PUBLISH');await wait('document.body.innerText.includes("Đã ghi PUBLISH")')
 await label('Mã lý do','UI_REVOKE');await click('REVOKE');await wait('document.body.innerText.includes("Đã ghi REVOKE")')
 await click('Ngắt kết nối');await input('input[type=password]',process.env.ENG01_B10_FEEDBACK_TOKEN);await click('Kết nối')
 await wait('document.body.innerText.includes("Quyền hiện tại")')
 await nav('A13');await wait('document.querySelectorAll(".admin-records button").length>0');await js('Array.from(document.querySelectorAll(".admin-records button")).find(b=>b.textContent.includes('+JSON.stringify(process.env.ENG01_B10_FEEDBACK_ID)+')).click()')
 await wait('document.body.innerText.includes("calibrated_risk_score")')
 await label('Lý do','Reviewed original revision and P1')
 await click('Ghi kết luận rà soát');await wait('document.body.innerText.includes("Đã ghi kết luận")')
 await click('Ngắt kết nối')
 assert(!await js('document.body.innerText.includes("SYNTHETIC")'))
 assert(await js('!localStorage.length&&!sessionStorage.length'))
 assert.deepEqual(outbound,[]);assert.deepEqual(b.errors,[])
 await writeFile(dir+'/results.json',JSON.stringify(results))
}catch(e){console.error(await js('document.body.innerText.slice(-1500)'));throw e}finally{await b.close()}
