import {spawn} from 'node:child_process'
import {mkdir,readFile,writeFile} from 'node:fs/promises'
import {resolve} from 'node:path'
const pause=ms=>new Promise(r=>setTimeout(r,ms))
export async function browserSession(dir){
 await mkdir(dir,{recursive:true})
 const profile=resolve(dir,'profile-'+process.pid+'-'+Date.now())
 const chrome=spawn(process.env.ENG01_CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',[
  '--headless=new','--disable-gpu','--disable-background-networking','--disable-sync','--remote-debugging-port=0','--user-data-dir='+profile,'--no-first-run','about:blank'
 ],{windowsHide:true,stdio:'ignore'})
 let socket
 try{
  let port
  for(let i=0;i<100;i++){try{port=Number((await readFile(profile+'/DevToolsActivePort','utf8')).split('\n')[0]);break}catch{await pause(100)}}
  if(!port)throw Error('Isolated Chrome did not start')
  const tabs=await (await fetch('http://127.0.0.1:'+port+'/json')).json()
  socket=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl)
  await new Promise((resolve,reject)=>{socket.onopen=resolve;socket.onerror=reject})
  let id=0;const pending=new Map(),listeners=new Map(),errors=[]
  socket.onmessage=e=>{const x=JSON.parse(e.data);if(x.id){const p=pending.get(x.id);if(p){clearTimeout(p.timer);pending.delete(x.id);x.error?p.reject(Error(JSON.stringify(x.error))):p.resolve(x.result)}}
   else {if(x.method==='Runtime.exceptionThrown')errors.push(Error(x.params.exceptionDetails?.text||'Browser exception'))
    for(const fn of listeners.get(x.method)||[])Promise.resolve(fn(x.params)).catch(e=>errors.push(e))}}
  const cmd=(method,params={})=>new Promise((resolve,reject)=>{
   const n=++id,timer=setTimeout(()=>{pending.delete(n);reject(Error('CDP timeout '+method))},10000)
   pending.set(n,{resolve,reject,timer});socket.send(JSON.stringify({id:n,method,params}))
  })
  const js=async expression=>{const r=await cmd('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value}
  const wait=async expression=>{for(let i=0;i<100;i++){if(await js('Boolean('+expression+')'))return;await pause(60)}throw Error('UI timeout '+expression)}
  const click=async text=>{await wait(`[...document.querySelectorAll('button')].some(b=>b.textContent.trim()===${JSON.stringify(text)}&&!b.disabled)`);const found=await js(`(()=>{const b=[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===${JSON.stringify(text)}&&!b.disabled);if(b){b.click();return true}return false})()`);if(!found)throw Error('No enabled button '+text)}
  const input=async(selector,value)=>js(`(()=>{const e=document.querySelector(${JSON.stringify(selector)});if(!e)throw Error('Missing control');Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e),'value').set.call(e,${JSON.stringify(value)});e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))})()`)
  return {cmd,js,wait,click,input,errors,on:(event,fn)=>{const set=listeners.get(event)||new Set();set.add(fn);listeners.set(event,set);return()=>set.delete(fn)},screenshot:async name=>writeFile(resolve(dir,name),Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64')),
   close:async()=>{await cmd('Browser.close').catch(()=>{});socket.close();chrome.kill()}}
 }catch(e){socket?.close();chrome.kill();throw e}
}
