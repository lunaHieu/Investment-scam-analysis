import {useState,useRef,useEffect} from 'react'
import {request} from './agent-api'
import {saveJSON} from './admin-api'
type Batch={job_id:string;status:string;rows?:{row_id:string;status:string;error_code:string|null;result:unknown}[]}
export function BatchAudit(){
 const epoch=useRef(0)
 useEffect(()=>()=>{epoch.current++},[])
 const [token,auth]=useState(''),[csv,text]=useState('row_id,text,url\n'),[job,show]=useState<Batch|null>(null)
 const [jobs,setJobs]=useState<Batch[]>([]),[rowStatus,setRowStatus]=useState('')
 const [error,warn]=useState(''),[busy,wait]=useState(false),[pending,setPending]=useState<{key:string;body:string}|null>(null)
 async function run(action:string){
  if(busy)return
  const ticket=epoch.current
  wait(true);warn('')
  try{
   if(action==='CREATE'){
    const next=pending??{key:crypto.randomUUID(),body:csv};setPending(next)
    const r=await fetch('/api/v1/scam/batches',{method:'POST',cache:'no-store',
     headers:{Authorization:'Bearer '+token,'Content-Type':'text/csv','Idempotency-Key':next.key},body:next.body})
    if(!r.ok)throw Error('Chưa tạo được lô. Mã '+r.status)
    const receipt=await r.json();if(ticket!==epoch.current)return;show(receipt);setPending(null)
   }else if(job){
    const base='/api/v1/scam/batches/'+encodeURIComponent(job.job_id)
    const next=await request(base+(action==='CANCEL'?'/cancellation':''),token,action==='CANCEL'?'POST':'GET') as Batch
    if(ticket===epoch.current)show(next)
   }
  }catch(e){warn((e as Error).message)}finally{wait(false)}
 }
 return <section>
  <p>Lô thuộc chủ hồ sơ. Dùng mã của chủ lô được cấp, quyền đọc vận hành không thay quyền này. Mã chỉ giữ trong tab.</p>
  <label>Mã chủ lô<input type="password" value={token} onChange={e=>{epoch.current++;auth(e.target.value);show(null);setJobs([]);setPending(null)}} autoComplete="off"/></label>
  <button disabled={busy||!token} onClick={async()=>{
   const ticket=epoch.current;wait(true);warn('')
   try{const data=await request('/api/v1/scam/batches',token) as {jobs:Batch[]};if(ticket===epoch.current)setJobs(data.jobs)}
   catch(e){if(ticket===epoch.current)warn((e as Error).message)}finally{wait(false)}
  }}>Mở các lô của chủ hồ sơ</button>
  <ul>{jobs.map(j=><li key={j.job_id}><button disabled={busy} onClick={async()=>{
   const ticket=epoch.current;wait(true)
   try{const data=await request('/api/v1/scam/batches/'+j.job_id,token) as Batch;if(ticket===epoch.current)show(data)}
   catch(e){if(ticket===epoch.current)warn((e as Error).message)}finally{wait(false)}
  }}>{j.job_id} · {j.status}</button></li>)}</ul>
  <label>CSV UTF-8<textarea rows={5} value={csv} disabled={!!pending} onChange={e=>text(e.target.value)}/></label>
  <label>Chọn tệp CSV<input type="file" accept=".csv,text/csv" disabled={!!pending} onChange={async e=>{
   const f=e.target.files?.[0];if(!f)return
   if(f.size>1000000){warn('Tối đa 1.000.000 byte.');return}
   const ticket=epoch.current
   try{const content=new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer());if(ticket===epoch.current)text(content)}catch{warn('Tệp cần UTF-8 hợp lệ.')}
  }}/></label>
  <p>Header row_id,text,url. Tối đa100 dòng và1MB. Luật và classifier tắt có thể làm kết quả UNAVAILABLE.</p>
  <button disabled={busy||!token} onClick={()=>void run('CREATE')}>{pending?'Gửi lại cùng lô':'Tạo lô'}</button>
  {pending&&<button onClick={()=>{if(confirm('Kiểm tra lô đã tạo trước khi bỏ yêu cầu chờ?'))setPending(null)}}>Bỏ yêu cầu chờ</button>}
  {error&&<p role="alert">{error}</p>}
  {job&&<><label>Lọc trạng thái dòng<select value={rowStatus} onChange={e=>setRowStatus(e.target.value)}>
   <option value="">Tất cả</option>{['INVALID','UNAVAILABLE','FAILED','COMPLETED','CANCELLED','EXPIRED'].map(s=><option key={s}>{s}</option>)}</select></label><p>{job.job_id} · {job.status}</p>
   <button disabled={busy} onClick={()=>void run('READ')}>Tải trạng thái</button>
   <button disabled={busy} onClick={()=>{if(confirm('Hủy phần chưa xử lý của lô?'))void run('CANCEL')}}>Hủy lô</button>
   <button onClick={async()=>{
    if(!confirm('Tải kết quả CSV của lô này?'))return
    const ticket=epoch.current
    try{
     const r=await fetch('/api/v1/scam/batches/'+job.job_id+'/results.csv'+(rowStatus?'?status='+encodeURIComponent(rowStatus):''),{headers:{Authorization:'Bearer '+token},cache:'no-store'})
     if(!r.ok)throw Error('Không có quyền tải hoặc lô đã hết hạn.')
     const blob=await r.blob();if(ticket!==epoch.current)return;const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='batch-results.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),0)
    }catch(e){warn((e as Error).message)}
   }}>{rowStatus?'Xuất các dòng đã lọc':'Xuất toàn bộ lô'}</button>
   <ul>{job.rows?.filter(r=>!rowStatus||r.status===rowStatus).map(r=><li key={r.row_id}>{r.row_id} · {r.status} · {r.error_code}</li>)}</ul></>}
 </section>
}
