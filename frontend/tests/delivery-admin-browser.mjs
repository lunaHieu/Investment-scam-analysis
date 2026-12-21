import assert from 'node:assert/strict'
import {writeFile} from 'node:fs/promises'
import {browserSession} from './core-cdp.mjs'
const {ENG01_WORKBENCH_URL:base,ENG01_BROWSER_ARTIFACTS:dir,ENG01_B10_TOKEN:token}=process.env
const b=await browserSession(dir),{cmd,js,wait,click,input}=b,results=[],outbound=[]
try{
 await cmd('Page.enable');await cmd('Runtime.enable');await cmd('Network.enable')
 b.on('Network.requestWillBeSent',({request})=>{if(/^https?:/.test(request.url)&&!request.url.startsWith(base+'/'))outbound.push(request.url)})
 await cmd('Page.navigate',{url:base+'/#admin-A01'})
 await wait("document.querySelector('input[type=password]')")
 await input('input[type=password]',token);await click('Kết nối')
 await wait("document.body.innerText.includes('Quyền hiện tại')")
 for(let i=1;i<=17;i++){
  const code='A'+String(i).padStart(2,'0')
  await js('Array.from(document.querySelectorAll("nav button")).find(b=>b.textContent.startsWith('+JSON.stringify(code)+')).click()')
  await wait('document.querySelector("#admin-title").innerText.startsWith('+JSON.stringify(code)+')')
  await wait('!document.body.innerText.includes("Đang tải…")')
  assert.equal(await js('document.activeElement.id'),'admin-title')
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
 await click('Chạy mô phỏng')
 await wait('document.body.innerText.includes("SIMULATION_ONLY")')
 await b.screenshot('admin-policy.png')
 await click('Ngắt kết nối')
 assert(!await js('document.body.innerText.includes("SYNTHETIC")'))
 assert(await js('!localStorage.length&&!sessionStorage.length'))
 assert.deepEqual(outbound,[]);assert.deepEqual(b.errors,[])
 await writeFile(dir+'/results.json',JSON.stringify(results))
}catch(e){console.error(await js('document.body.innerText.slice(-1500)'));throw e}finally{await b.close()}
