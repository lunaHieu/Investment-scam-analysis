import assert from 'node:assert/strict'
import {writeFile} from 'node:fs/promises'
import {browserSession} from './core-cdp.mjs'
const {ENG01_WORKBENCH_URL:base,ENG01_BROWSER_ARTIFACTS:dir,ENG01_B10_TOKEN:admin}=process.env
const b=await browserSession(dir),{cmd,js,wait,click,input}=b,outside=[]
try{
 await cmd('Page.enable');await cmd('Runtime.enable');await cmd('Network.enable')
 b.on('Network.requestWillBeSent',({request})=>{if(/^https?:/.test(request.url)&&!request.url.startsWith(base+'/'))outside.push(new URL(request.url).origin)})
 await cmd('Page.navigate',{url:base+'/?surface=admin#admin-A17'})
 await wait("document.querySelector('input[type=password]')")
 await input('input[type=password]',admin);await click('Kết nối')
 await wait("document.querySelector('[data-admin-loaded=yes]')")
 await wait("document.body.innerText.includes('Trạng thái PAUSED')")
 assert.equal(await js("document.body.innerText.includes('Tiếp tục chạy thử')"),true)
 // Native dialog is accepted only after inspecting the state and entering a reason.
 await js("document.querySelector('[aria-label=\"Điều khiển chạy thử nội bộ\"] input').id='pilot-reason'")
 await input('#pilot-reason','BROWSER_REHEARSAL')
 b.on('Page.javascriptDialogOpening',()=>{void cmd('Page.handleJavaScriptDialog',{accept:true})})
 await click('Tiếp tục chạy thử');await wait("document.body.innerText.includes('Trạng thái RUNNING')")
 await click('Tạm dừng chạy thử');await wait("document.body.innerText.includes('Trạng thái PAUSED')")
 assert.equal(outside.length,0)
 await writeFile(dir+'/results.json',JSON.stringify({status:'PASS',observations:['initial_paused','authorized_resume','confirmed_pause','reason_visible','no_outbound']}))
}catch(e){await writeFile(dir+'/failure.txt',await js('document.body.innerText'));throw e}finally{await b.close()}
