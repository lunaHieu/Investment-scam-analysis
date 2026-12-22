import assert from 'node:assert/strict'
import {writeFile} from 'node:fs/promises'
import {browserSession} from './core-cdp.mjs'
const {ENG01_WORKBENCH_URL:base,ENG01_BROWSER_ARTIFACTS:dir,ENG01_B10_TOKEN:admin,ENG01_B10_BATCH_OWNER:owner}=process.env
assert(base?.startsWith('http://127.0.0.1:')&&admin&&owner)
const b=await browserSession(dir),{cmd,js,wait,click,input}=b,outside=[]
try {
 await cmd('Page.enable');await cmd('Runtime.enable');await cmd('Network.enable')
 b.on('Network.requestWillBeSent',({request})=>{if(/^https?:/.test(request.url)&&!request.url.startsWith(base+'/'))outside.push(new URL(request.url).origin)})
 await cmd('Page.navigate',{url:base})
 await wait("document.querySelector('#access')")
 await input('#access',owner);await click('Kết nối');await wait("document.querySelector('#disconnect')")
 await click('Lịch sử');await wait("!document.body.innerText.includes('Đang tải…')")
 await click('Ngắt kết nối');await wait("document.querySelector('#access')")
 assert.equal(await js("document.querySelector('#access').value"),'')
 await cmd('Page.navigate',{url:base+'/?surface=admin#admin-A01'})
 await wait("document.querySelector('input[type=password]')")
 assert.equal(await js("document.querySelector('input[type=password]').value"),'')
 await input('input[type=password]',admin);await click('Kết nối')
 await wait("document.querySelector('[data-admin-loaded=yes]')")
 await cmd('Page.reload')
 await wait("document.querySelector('input[type=password]')")
 assert.equal(await js("document.querySelector('input[type=password]').value"),'')
 assert.equal(await js('localStorage.length'),0)
 assert.equal(outside.length,0)
 await writeFile(dir+'/results.json',JSON.stringify({status:'PASS',observations:['user_history','disconnect','separate_admin_credential','reload_clears_credential','no_persisted_token','no_outbound']}))
} finally {await b.close()}
