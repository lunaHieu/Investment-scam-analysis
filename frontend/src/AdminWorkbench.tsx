import {useEffect,useRef,useState} from 'react'
import {ApiError,request} from './agent-api'
import {screens,screen,allowedScreens,readAdmin,collectSnapshot,canCompare,saveJSON,type Page,type Entry} from './admin-api'
import {BatchAudit} from './BatchAudit'
import {PilotControl} from './PilotControl'
import './user.css'
import './admin.css'
const base='/internal/v1/admin'
const display=(v:unknown)=>v===null||v===undefined?'Chưa có dữ liệu':typeof v==='object'?JSON.stringify(v,null,2):String(v)
export function AdminWorkbench(){
 const [menuOpen,setMenuOpen]=useState(false)
 const [capability,setCapability]=useState<Entry|null>(null)
 const [token,auth]=useState(''),[keyText,setKey]=useState(''),[who,setWho]=useState<Entry|null>(null)
 const [code,setCode]=useState(()=>screen(location.hash.replace('#admin-','')).code)
 const [page,setPage]=useState<Page|null>(null),[selected,select]=useState<Entry|null>(null)
 const [fromTime,setFromTime]=useState(''),[untilTime,setUntilTime]=useState(''),[cohort,setCohort]=useState('')
 const [search,setSearch]=useState(''),[state,setState]=useState(''),[busy,wait]=useState(false),[error,warn]=useState(''),[notice,say]=useState('')
 const [document,setDocument]=useState(''),[subject,setSubject]=useState(''),[kind,setKind]=useState('KN'),[reason,setReason]=useState('')
 const [pending,savePending]=useState<null|(()=>Promise<void>)>(null)
 const [conclusion,setConclusion]=useState('CORRECTION_NEEDED')
 const [first,setFirst]=useState(''),[second,setSecond]=useState(''),[score,setScore]=useState('50'),[comparison,setComparison]=useState<Entry|null>(null)
 const [remember,toggleRemember]=useState(false),[filters,setFilters]=useState<Record<string,{search:string;state:string}>>({})
 const generation=useRef(0),lock=useRef(false)
 const api=async(...args:Parameters<typeof request>)=>{
  const epoch=generation.current
  const result=await request(...args)
  if(epoch!==generation.current)throw Error('Phiên đã đổi.')
  return result
 }
 const read=async(...args:Parameters<typeof readAdmin>)=>{
  const epoch=generation.current
  const result=await readAdmin(...args)
  if(epoch!==generation.current)throw Error('Phiên đã đổi.')
  return result
 }
 const s=screen(code),grants=(who?.grants??[]) as string[]
 const reader=who?.role==='CASE_REVIEWER'
 useEffect(()=>{
  if(!token)return
  let gone=false
  const refresh=async()=>{
   try{
    const next=await read(token,{section:'session'})
    if(gone)return
    if(selected&&code==='A13'){
     const access=await read(token,{section:'feedback-detail',subject:String(selected.id)})
     if(!access.items.length){select(null);setPage(null);setReason('');say('Phân công hồ sơ không còn hiệu lực.')}
    }
    if(JSON.stringify(next.items[0].grants)!==JSON.stringify(who?.grants)){
     setWho(next.items[0]);setPage(null);select(null);setDocument('');savePending(null)
     say('Quyền đã thay đổi. Hãy chọn lại chức năng được cấp.')
     setCode('A17')
    }
   }catch(e){if(!gone&&e instanceof ApiError&&[401,403].includes(e.status))logout()}
  }
  window.addEventListener('focus',refresh)
  const timer=setInterval(()=>{if(!window.document.hidden)void refresh()},30000)
  return ()=>{gone=true;clearInterval(timer);window.removeEventListener('focus',refresh)}
 },[token,who,selected,code])
 function logout(){
  generation.current++;auth('');setKey('');setWho(null);setCapability(null);setPage(null);select(null);setDocument('');setReason('');setSubject('');setFirst('');setSecond('');setComparison(null);setSearch('');setState('');setFromTime('');setUntilTime('');setCohort('');setFilters({});toggleRemember(false);savePending(null);lock.current=false;wait(false)
 }
 useEffect(()=>()=>{
  generation.current++
 },[])
 useEffect(()=>{
  if(!who?.expires_at)return
  const timer=setTimeout(logout,Math.max(0,Date.parse(String(who.expires_at))-Date.now()))
  return ()=>clearTimeout(timer)
 },[who])
 useEffect(()=>{
  const declared=selected?.expires_at??(selected?.document as Entry|undefined)?.rights_until
  if(typeof declared!=='string')return
  const timer=setTimeout(()=>{
   select(null);setPage(null);setReason('');setDocument('');savePending(null)
   warn('Hồ sơ hoặc quyền nguồn đã hết hạn. Nội dung đã được đóng.')
  },Math.max(0,Date.parse(declared)-Date.now()))
  return ()=>clearTimeout(timer)
 },[selected])
 useEffect(()=>{
  window.document.title=s.title+' · ENG01 Admin'
  window.document.getElementById('admin-title')?.focus()
 },[code])
 async function run(job:()=>Promise<void>,mutation=false){
  if(lock.current)return
  lock.current=true;wait(true);warn('');say('')
  const epoch=generation.current
  try{await job();if(epoch===generation.current&&mutation)savePending(null)}
  catch(e){
   if(epoch!==generation.current)return
   if(e instanceof ApiError&&[401,403,410].includes(e.status)){logout();warn('Quyền không còn hợp lệ. Hãy kết nối bằng mã phù hợp.');return}
   warn((e as Error).message)
   if(mutation&&(!(e instanceof ApiError)||e.status>=500))savePending(()=>job)
  }finally{if(epoch===generation.current){wait(false);lock.current=false}}
 }
 async function load(nextCode=code,offset=0,snapshot?:string){
  const cfg=screen(nextCode);if(cfg.section==='batch'){setPage(null);return}
  const epoch=generation.current
  const result=await read(token,{section:cfg.section,kind:cfg.kind,search,state,offset,snapshot_id:snapshot,from:fromTime?new Date(fromTime).toISOString():undefined,until:untilTime?new Date(untilTime).toISOString():undefined,cohort:cohort||undefined})
  if(epoch===generation.current){setPage(result);select(null)}
  if(['A07','A15','A17'].includes(nextCode)){
   try{const c=await api('/api/v1/scam/capabilities',token) as Entry;if(epoch===generation.current)setCapability(c)}
   catch{if(epoch===generation.current)setCapability(null)}
  }
 }
 async function connect(){
  const value=keyText.trim(),epoch=generation.current
  const result=await read(value,{section:'session'})
  if(epoch!==generation.current)return
  setWho(result.items[0]);auth(value);setKey('')
  if(!allowedScreens(result.items[0]).some(x=>x.code===code))setCode(allowedScreens(result.items[0])[0]?.code??'A17')
 }
 function navigate(next:string){
  if(next===code)return
  if(pending){warn('Hoàn tất hoặc đối chiếu yêu cầu chờ trước khi đổi màn.');return}
  if((document||reason)&&!confirm('Đổi màn sẽ bỏ bản nháp chưa gửi. Tiếp tục?'))return
  if(remember)setFilters({...filters,[code]:{search,state}})
  const f=remember?filters[next]:null;setSearch(f?.search??'');setState(f?.state??'')
  setFromTime('');setUntilTime('');setCohort('');setMenuOpen(false);setCode(next);history.replaceState(null,'','#admin-'+next)
  setPage(null);select(null);setDocument('');setSubject('');setReason('');setComparison(null)
 }
 useEffect(()=>{
  if(!token)return
  const timer=setTimeout(()=>void run(()=>load()),0)
  return ()=>clearTimeout(timer)
 },[code,token])
 async function choose(row:Entry){
  if((document||reason)&&selected?.id!==row.id&&!confirm('Chọn đối tượng khác sẽ bỏ bản nháp đang nhập. Tiếp tục?'))return
  const epoch=generation.current
  if(['A11','A12'].includes(code)){
   const detail=await read(token,{section:'release-detail',kind:String(row.kind),subject:String(row.id)})
   if(epoch!==generation.current)return
   row=detail.items[0]
   if(!row)throw Error('Bản này không còn khả dụng.')
  }else if(code==='A13'){
   const detail=await read(token,{section:'feedback-detail',subject:String(row.id)})
   if(epoch!==generation.current)return
   row=detail.items[0]
   if(!row)throw Error('Không có quyền xem bằng chứng hoặc hồ sơ đã hết hạn.')
  }
  setDocument('');setReason('');select(row);setKind(String(row.kind==='PRODUCT'?'PRODUCT':'KN'));setSubject(String(row.id??''))
 }
 function act(action:string){
  const id=String(selected?.id??subject),revision=Number(selected?.revision??0),digest=selected?.digest
  if(!reason.trim()){warn('Hãy nhập mã lý do trước khi thực hiện.');return}
  const body={expected_revision:revision,expected_digest:digest??null,reason_code:reason,
   document:['CREATE','EDIT'].includes(action)?JSON.parse(document):null}
  if(!confirm(action+' · '+id+' · phiên bản '+revision+'? Công bố không kích hoạt dịch vụ.'))return
  const epoch=generation.current,key=crypto.randomUUID()
  let sent=false
  void run(async()=>{
   if(!sent&&action!=='CREATE'){
    const latest=await read(token,{section:'release-detail',kind,subject:id})
    if(!latest.items[0]||latest.items[0].revision!==revision||latest.items[0].digest!==digest){
     select(latest.items[0]??null)
     throw new ApiError(409)
    }
   }
   sent=true
   const result=await api(base+'/releases/'+kind+'/'+encodeURIComponent(id)+'/'+action,token,'POST',body,key) as Entry
   if(epoch!==generation.current)return
   say('Đã ghi '+action+' · revision '+result.revision);setDocument('');select({...result,id,kind});setPage(null)
  },true)
 }
 return <div className="product admin">
  <header><div className="bar"><strong>ENG01 · Quản trị</strong><span>Phần mềm nội bộ · AI mặc định tắt</span>
   {token&&<button onClick={logout}>Ngắt kết nối</button>}</div></header>
  <div className="admin-layout">
   <button className="admin-menu" aria-expanded={menuOpen} aria-controls="admin-navigation" onClick={()=>setMenuOpen(!menuOpen)}>Chức năng quản trị</button>
   <nav id="admin-navigation" className={menuOpen?'is-open':''} aria-label="Chức năng quản trị">
    {[
     ['Vận hành',['A01','A02','A03','A04','A05']],
     ['Dữ liệu và tri thức',['A06','A09','A10','A11']],
     ['Model và đánh giá',['A07','A08','A14']],
     ['Phát hành và tích hợp',['A12','A15']],
     ['Rà soát và quản trị',['A13','A16','A17']]
    ].map(([title,codes])=>{
     const items=(who?allowedScreens(who):screens).filter(x=>(codes as string[]).includes(x.code))
     return items.length?<section key={String(title)} aria-label={String(title)}><h2>{title}</h2>
      {items.map(x=><button key={x.code} disabled={busy} aria-current={code===x.code?'page':undefined} onClick={()=>navigate(x.code)}>{x.code} · {x.title}</button>)}
     </section>:null
    })}
   </nav>
   <main>
    <h1 id="admin-title" tabIndex={-1}>{s.code} · {s.title}</h1>
    <p>Thông tin theo quyền của phiên. Thiếu dữ liệu được ghi rõ, các kết quả tổng hợp không xác nhận chất lượng phát hiện.</p>
    {!token&&<form onSubmit={e=>{e.preventDefault();void run(connect)}}>
     <label>Mã quản trị hoặc reviewer<input type="password" required autoComplete="off" value={keyText} onChange={e=>setKey(e.target.value)}/></label><button disabled={busy}>Kết nối</button></form>}
    {error&&<p role="alert">{error}</p>}<p role="status">{busy?'Đang tải…':notice}</p>
    {pending&&<div className="notice"><p>Chưa xác nhận kết quả ghi. Gửi lại giữ nguyên nội dung.</p><button onClick={()=>void run(pending,true)}>Gửi lại cùng yêu cầu</button></div>}
    {token&&<section className="paper" data-admin-loaded={s.section==='batch'||page?'yes':'no'}>
     <p>Quyền hiện tại · {display(who?.role)} · {grants.join(', ')||'Theo phân công hồ sơ'}</p>
     {s.section==='batch'?<BatchAudit key={token}/>:<>
      <form className="row" onSubmit={e=>{e.preventDefault();void run(()=>load())}}>
       <label>Tìm theo ID hoặc metadata<input value={search} onChange={e=>setSearch(e.target.value)}/></label>
       <label>Trạng thái<input value={state} onChange={e=>setState(e.target.value)}/></label>
       {['ops','sessions','agentops','audit'].includes(s.section)&&<>
        <label>Từ thời điểm (giờ địa phương)<input type="datetime-local" value={fromTime} onChange={e=>setFromTime(e.target.value)}/></label>
        <label>Đến thời điểm<input type="datetime-local" value={untilTime} onChange={e=>setUntilTime(e.target.value)}/></label>
       </>}
       {s.section==='ops'&&<label>Nhóm lượt chạy<select value={cohort} onChange={e=>setCohort(e.target.value)}>
        <option value="">Tất cả, gồm chưa phân loại</option><option value="UNCLASSIFIED">Chưa phân loại</option><option value="RUNTIME">Runtime đã gắn nhãn</option><option value="SIMULATED">Mô phỏng đã gắn nhãn</option>
       </select></label>}
       <button disabled={busy||!!pending}>Áp dụng</button>
       <button type="button" disabled={busy} onClick={()=>{setSearch('');setState('');setFromTime('');setUntilTime('');setCohort('');setPage(null)}}>Xóa bộ lọc</button>
      </form>
      {page&&<>
       <p>{page.total} bản ghi · Tại {new Date(page.as_of).toLocaleString('vi-VN')}</p>
       {s.section==='ops'&&<div className="notice">Mẫu số {page.summary.sample_count} · Lỗi máy chủ {page.summary.errors??'Chưa đo'} · Thời gian xử lý HTTP trung bình {page.summary.mean_duration_ms===null?'Chưa đo':page.summary.mean_duration_ms.toFixed(2)+' ms'}. Chưa có số đo inference thì không suy ra độ trễ model.</div>}
       {!page.items.length&&<p>Chưa có bản ghi phù hợp. Kiểm tra bộ lọc hoặc đăng ký metadata có quyền.</p>}
       <div className="admin-records">{page.items.map((r,i)=><button key={String(r.kind??r.kb_version??"")+"-"+String(r.id??i)} disabled={busy||!!pending} onClick={()=>void run(()=>choose(r))}>
        <strong>{display(r.id??r.subject_id)}</strong><span>{display(r.state??r.role??r.provenance)}</span><small>{display(r.kind??r.route??r.created_at)}</small>
       </button>)}</div>
       {page.next_offset!==null&&<button onClick={()=>void run(()=>load(code,page.next_offset!,page.snapshot_id))}>Trang tiếp</button>}
       <button disabled={busy||!!pending} onClick={()=>void run(async()=>{
        if(!confirm('Xuất metadata của cùng bộ lọc và snapshot này?'))return
        saveJSON(await collectSnapshot(page,query=>read(token,query)))
       })}>Xuất tập đã lọc</button>
      </>}
      {selected&&<article><h2>Chi tiết</h2><dl>{Object.entries(selected).map(([k,v])=><div key={k}><dt>{k}</dt><dd><pre>{display(v)}</pre></dd></div>)}</dl></article>}
      {['A07','A08','A09','A14','A15'].includes(code)&&grants.includes('RELEASE_ADMIN')&&<details><summary>Đăng ký metadata cục bộ</summary>
       <p>Chỉ JSON metadata có nguồn và quyền sử dụng. Không nhận model nhị phân. ID đã có không thể ghi đè.</p>
       <label>JSON đã được rà nguồn<textarea rows={8} value={document} onChange={e=>setDocument(e.target.value)}/></label>
       <button disabled={busy||!!pending} onClick={()=>{try{
        const body=JSON.parse(document),epoch=generation.current
        if(!confirm('Đăng ký metadata này? Không kích hoạt model.'))return
        void run(async()=>{await api(base+'/catalog',token,'POST',body);if(epoch===generation.current){setDocument('');say('Đã đăng ký metadata.');await load()}},true)
       }catch{warn('JSON chưa hợp lệ.')}}}>Đăng ký</button>
      </details>}
      {['A11','A12'].includes(code)&&<section><h2>Thao tác phiên bản</h2>
       <label>Loại<select value={kind} onChange={e=>{setKind(e.target.value);select(null)}}><option>KN</option><option>PRODUCT</option></select></label>
       <label>ID<input value={subject} onChange={e=>{setSubject(e.target.value);select(null)}}/></label>
       <label>Mã lý do<input placeholder="SOURCE_REVIEWED" value={reason} onChange={e=>setReason(e.target.value)}/></label>
       <label>Document cho bản nháp<textarea rows={7} value={document} onChange={e=>setDocument(e.target.value)}/></label>
       {selected&&<div className="notice"><strong>Đối tượng đang xét · {String(selected.id)}</strong>
        <p>Revision {String(selected.revision)} · Digest {String(selected.digest)}. Đọc document và history ở phần chi tiết trước khi duyệt.</p>
        <p>Publish chốt bản nội bộ, không bật dịch vụ. Revoke ngăn dùng nguồn đã thu hồi. Rollback không mở lại nguồn hết quyền. Sửa draft buộc duyệt lại.</p>
        {document&&<details><summary>So bản hiện có và bản nháp</summary><pre>{JSON.stringify(selected.document,null,2)}</pre><hr/><pre>{document}</pre></details>}
       </div>}
       <p>Chu trình DRAFT → PENDING_REVIEW → APPROVED → PUBLISHED. Người lập và người duyệt khác nhau. Sửa nội dung làm hết hiệu lực duyệt cũ.</p>
       {['CREATE','EDIT','SUBMIT','APPROVE','REJECT','PUBLISH','REVOKE','ROLLBACK'].map(a=><button disabled={busy||!!pending||!(kind==='PRODUCT'?grants.includes('RELEASE_ADMIN'):grants.includes(['CREATE','EDIT','SUBMIT'].includes(a)?'KN_PREPARE':'KN_REVIEW'))||(!['CREATE','REVOKE','ROLLBACK'].includes(a)&&!selected?.document)} key={a} onClick={()=>{try{act(a)}catch(e){warn((e as Error).message)}}}>{a}</button>)}
      </section>}
      {code==='A08'&&<section><h2>So sánh hai run</h2><label>ID run thứ nhất<input value={first} onChange={e=>setFirst(e.target.value)}/></label>
       <label>ID run thứ hai<input value={second} onChange={e=>setSecond(e.target.value)}/></label>
       <button disabled={busy||!!pending} onClick={()=>void run(async()=>{
        const [a,b]=await Promise.all([read(token,{section:'catalog',kind:'evaluation',subject:first}),read(token,{section:'catalog',kind:'evaluation',subject:second})])
        const x=a.items[0]?.metadata as Entry,y=b.items[0]?.metadata as Entry
        if(!x||!y||!canCompare(x,y))throw Error('Hai run khác cohort, split, phiên bản metric hoặc policy. Chưa thể so xếp hạng.')
        setComparison({first:x,second:y})
       })}>So sánh</button>
      </section>}
      {code==='A14'&&<section><h2>So policy trên điểm tổng hợp</h2><p>SIMULATION_ONLY. Không sửa policy runtime.</p>
       <label>ID policy thứ nhất<input value={first} onChange={e=>setFirst(e.target.value)}/></label>
       <label>ID policy thứ hai<input value={second} onChange={e=>setSecond(e.target.value)}/></label>
       <label>Điểm giả định từ 0 đến100<input type="number" min="0" max="100" value={score} onChange={e=>setScore(e.target.value)}/></label>
       <button disabled={busy||!!pending||!grants.includes('RELEASE_ADMIN')} onClick={()=>{
        const payload={first,second,score:Number(score),idempotency_key:crypto.randomUUID()}
        void run(async()=>setComparison(await api(base+'/policy-comparisons',token,'POST',payload) as Entry),true)
       }}>Chạy mô phỏng</button>
      </section>}
      {comparison&&<pre>{display(comparison)}</pre>}
      {code==='A13'&&selected&&<section><h2>Rà phản hồi được giao</h2>
       <p>Đọc P1, input_revision và sources ở phần chi tiết trước khi kết luận. Nội dung hết hạn sẽ không mở được.</p>
       <label>Kết luận<select value={conclusion} onChange={e=>setConclusion(e.target.value)}>
        <option value="CONFIRMED">Đã xác nhận</option><option value="CORRECTION_NEEDED">Cần chỉnh sửa</option><option value="INSUFFICIENT_EVIDENCE">Chưa đủ căn cứ</option>
       </select></label><label>Lý do<textarea value={reason} onChange={e=>setReason(e.target.value)}/></label>
       <button disabled={busy||!!pending||!reader||selected.state==='RESOLVED'||!selected.p1} onClick={()=>{
        if(!reason.trim()){warn('Hãy nêu lý do.');return}
        const payload={expected_revision:selected.revision,reason,conclusion},id=selected.id,key=crypto.randomUUID()
        void run(async()=>{await api('/api/v1/scam/feedback/'+id+'/resolve',token,'POST',payload,key);say('Đã ghi kết luận, giữ nguyên P1.');await load()},true)
       }}>Ghi kết luận rà soát</button>
       <button disabled={busy||!!pending||!reader} onClick={()=>void run(async()=>{await api(base+'/feedback/'+selected.id+'/quarantine?revision='+selected.revision,token,'POST');say('Đã đánh dấu cần rà dữ liệu, chưa phải nhãn chuẩn.')},true)}>Đưa vào hàng rà dữ liệu</button>
      </section>}
      {code==='A15'&&<p>MFI live · NOT_RUN. Xem metadata phiên bản và hợp đồng đã đăng ký. Chưa gọi receiver.</p>}
      {['A07','A15','A17'].includes(code)&&<details><summary>Khả năng phục vụ hiện tại từ máy chủ</summary>
       {capability?<pre>{display(capability)}</pre>:<p>Chưa đọc được capability hiện tại. Không suy ra dịch vụ sẵn sàng từ metadata artifact.</p>}
      </details>}
      {code==='A17'&&<PilotControl key={token} token={token} canControl={grants.includes('RELEASE_ADMIN')}/>}
      {code==='A17'&&<p>Cấu hình AI và TTL chỉ đọc. Không có quyền bật model hoặc sửa thời hạn toàn cục từ giao diện này.</p>}
     </>}
     <details><summary>Tùy chọn phiên</summary><label><input type="checkbox" checked={remember} onChange={e=>{toggleRemember(e.target.checked);setFilters({})}}/> Nhớ bộ lọc trong phiên</label>
      <p>Chỉ nhớ lựa chọn lọc, không dùng nội dung để huấn luyện. Tắt để quên.</p></details>
    </section>}
   </main>
  </div>
 </div>
}
