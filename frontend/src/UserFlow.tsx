import {useEffect,useReducer,useRef,useState} from 'react'
import {ApiError,request} from './agent-api'
import {casePath,readHistory,downloadCase,feedback,type HistoryItem,type Page} from './case-api'
import {appendMessage,type PendingCore} from './core-api'
import {canUseCore,current,suggestKind,type Kind,isExpired,route,source,type Capability,type Draft,type Route} from './product-api'
import {prepare,mutate,loadFile,type FileView} from './user-session'
import {UserGuide} from './UserGuide'
import {SourceEditor,editable} from './SourceEditor'
import {AssessmentReport} from './AssessmentReport'
import {ContextPanel,type Operation} from './ContextPanel'
import './user.css'

const titles={'user-analysis':'Kiểm tra lời mời đầu tư','user-guide':'Hướng dẫn','user-context':'Bổ sung thông tin','user-history':'Lịch sử kiểm tra','user-reports':'Phiếu đánh giá'}
const menu=[['user-analysis','Kiểm tra'],['user-history','Lịch sử'],['user-guide','Hướng dẫn']] as const
type Job=(signal:AbortSignal)=>Promise<void>
const empty=():Page<HistoryItem>=>({items:[],next_cursor:null})
const date=(s:string)=>new Date(s).toLocaleString('vi-VN',{dateStyle:'medium',timeStyle:'short'})
export function UserFlow(){
  const [generation,reset]=useReducer((n:number)=>n+1,0)
  return <Workspace key={generation} reset={reset}/>
}
function Workspace({reset}:{reset:()=>void}){
  const [suggestions,allow]=useState(false),[recent,remember]=useState<Kind[]>([])
  const [page,setPage]=useState(route(location.hash)),[cap,setCap]=useState<Capability|null>(null)
  const [token,authorize]=useState(''),[access,setAccess]=useState('')
  const [file,show]=useState<FileView|null>(null),[list,setList]=useState(empty)
  const [rows,setRows]=useState<Draft[]>(()=>[source('message')]),[editing,edit]=useState(false)
  const [value,setValue]=useState(''),[note,setNote]=useState(''),[category,setCategory]=useState('MISSING_CONTEXT')
  const [comparison,compare]=useState('')
  const [busy,setBusy]=useState(false),[error,warn]=useState(''),[info,inform]=useState('')
  const [retry,setRetry]=useState<Job|null>(null)
  const epoch=useRef(0),lock=useRef(false),controller=useRef(new AbortController())
  const core=canUseCore(cap),t=file?.timeline,q=t?.receipt.result.targets.find(x=>x.pending_question_id)
  const active=page==='user-context'&&!q||page==='user-reports'&&!file?'user-analysis':page
  const dirty=!!(rows.some(x=>x.content||x.speaker)||value||note||retry)
  function disconnect(reason=''){
    controller.current.abort();epoch.current++
    history.replaceState(null,'','#user-analysis')
    reset()
    if(reason)window.setTimeout(()=>window.dispatchEvent(new CustomEvent('session-notice',{detail:reason})),0)
  }
  function go(next:Route){
    if(location.hash!=='#'+next)history.pushState(null,'','#'+next)
    setPage(next)
  }
  useEffect(()=>{
    const changed=()=>setPage(route(location.hash))
    const notice=(e:Event)=>warn((e as CustomEvent<string>).detail)
    window.addEventListener('popstate',changed);window.addEventListener('session-notice',notice)
    const abort=new AbortController()
    let counter=0
    const refresh=()=>{
      const uid=++counter
      void fetch('/api/v1/scam/capabilities',{signal:abort.signal,cache:'no-store'}).then(r=>r.ok?r.json():null)
      .then(c=>{
        if(uid!==counter||abort.signal.aborted)return
        const valid=typeof c?.release_id==='string'&&Array.isArray(c.capabilities)&&
          c.capabilities.every((p:Capability['capabilities'][number])=>typeof p?.name==='string'&&typeof p.state==='string')
        setCap(valid?c:null)
      }).catch(()=>{if(uid===counter&&!abort.signal.aborted)setCap(null)})
    }
    const start=setTimeout(refresh,0)
    window.addEventListener('focus',refresh)
    return ()=>{clearTimeout(start);window.removeEventListener("focus",refresh);epoch.current++;controller.current.abort();abort.abort();window.removeEventListener('popstate',changed);window.removeEventListener('session-notice',notice)}
  },[])
  useEffect(()=>{
    if(!token)return
    let disposed=false,checking=false
    const verify=async()=>{
      if(checking||disposed||document.hidden)return
      checking=true
      try{
        await readHistory(token)
      }catch(e){
        if(!disposed&&e instanceof ApiError&&[401,403,404,410].includes(e.status))
          disconnect('Quyền truy cập đã hết. Nội dung phiên đã được xóa.')
      }finally{checking=false}
    }
    const timer=setInterval(verify,30000)
    window.addEventListener('focus',verify)
    document.addEventListener('visibilitychange',verify)
    return ()=>{disposed=true;clearInterval(timer);window.removeEventListener('focus',verify);document.removeEventListener('visibilitychange',verify)}
  },[token])
  const previous=useRef<string|null>(null)
  const [change,setChange]=useState(false)
  useEffect(()=>{
    if(!cap){
      if(previous.current)setChange(true)
      previous.current=null
      return
    }
    const fingerprint=JSON.stringify([cap.release_id,cap.capabilities.map(p=>[p.name,p.state])])
    if(previous.current&&previous.current!==fingerprint)setChange(true)
    previous.current=fingerprint
  },[cap])
  useEffect(()=>{
    const leave=(e:BeforeUnloadEvent)=>{if(dirty||busy)e.preventDefault()}
    const hide=()=>{if(token||dirty)disconnect()}
    window.addEventListener('beforeunload',leave);window.addEventListener('pagehide',hide)
    return ()=>{window.removeEventListener('beforeunload',leave);window.removeEventListener('pagehide',hide)}
  },[dirty,busy,token])
  useEffect(()=>{
    if(!file?.item.expires_at)return
    const limit=Date.parse(file.item.expires_at)
    const check=()=>{if(!(limit>Date.now()))disconnect('Hồ sơ đã hết hạn. Hãy kết nối lại.')}
    const timer=setTimeout(check,Math.max(0,limit-Date.now()))
    document.addEventListener('visibilitychange',check)
    return ()=>{clearTimeout(timer);document.removeEventListener('visibilitychange',check)}
  },[file])
  useEffect(()=>{
    document.title=titles[active]+' · ENG01'
    document.getElementById(active==='user-context'?'prompt':'heading')?.focus()
  },[active,t?.state_version])
  useEffect(()=>{if(error)document.getElementById('problem')?.focus()},[error])
  function perform(job:Job,replay=false,saved?:()=>unknown){
    if(lock.current)return
    const ticket=++epoch.current
    lock.current=true;setBusy(true);warn('');inform('');if(replay)setRetry(null)
    const abort=new AbortController();controller.current=abort
    job(abort.signal).catch(e=>{
      if(abort.signal.aborted)return
      if(e instanceof ApiError&&[401,403,404,410].includes(e.status)&&token){
        disconnect('Phiên hoặc hồ sơ không còn khả dụng. Vui lòng kết nối lại.');return
      }
      const repeat=replay&&(!(e instanceof ApiError)||e.status>=500)
      if(repeat)setRetry(()=>job)
      const msg=e instanceof ApiError&&e.status===409?'Phiên đã thay đổi hoặc nội dung chưa khớp khoản đang hỏi. Kiểm tra thông tin trước khi gửi lại.':e.message
      warn((saved?.()?'Đã lưu nguồn chính. Chưa xác nhận đầy đủ phiên. ':'')+(msg||'Không thể xử lý yêu cầu.'))
    }).finally(()=>{if(current(ticket,epoch.current,0,0)){lock.current=false;setBusy(false)}})
  }
  function accept(v:FileView,ask=false,keepDraft=false){
    if(v.item.expired||isExpired(v.item.expires_at))throw new ApiError(410)
    if(file?.item.request_id===v.item.request_id&&(file.timeline?.state_version??0)>(v.timeline?.state_version??0))throw new ApiError(409)
    show(v);setValue('');compare('');if(!keepDraft)setNote('');edit(false)
    if(!keepDraft)setRows([source('message')])
    go(ask&&v.timeline?.receipt.result.targets.some(x=>x.pending_question_id)?'user-context':'user-reports')
  }
  function historyPage(more=false){
    perform(async signal=>{
      const data=await readHistory(token,more?list.next_cursor??undefined:undefined)
      signal.throwIfAborted()
      setList(more?{...data,items:[...list.items,...data.items]}:data);go('user-history')
    })
  }
  function open(item:HistoryItem){
    if(retry)return
    if(dirty&&!confirm('Mở hồ sơ sẽ bỏ nội dung chưa gửi. Tiếp tục?'))return
    perform(async signal=>{const v=await loadFile(token,item,signal);signal.throwIfAborted();accept(v)})
  }
  function reconcile(){
    if(!file)return
    perform(async signal=>{
      const latest=await loadFile(token,file.item,signal)
      signal.throwIfAborted()
      if(!latest.timeline||latest.timeline.state_version===file.timeline?.state_version){
        inform('Phiên chưa thay đổi. Kiểm tra lại khoản và nội dung vừa nhập.');return
      }
      accept(latest,false,true)
      compare(value)
      inform('Đã tải phiên mới. Nội dung cũ không được gửi lại tự động.')
    })
  }
  function remove(record:HistoryItem){
    if(!confirm('Xóa hồ sơ và phản hồi liên quan? Không thể hoàn tác.'))return
    perform(async signal=>{
      const deleted=await request(casePath(record.request_id),token,'DELETE') as {deleted:boolean}
      signal.throwIfAborted()
      if(!deleted.deleted)throw Error('Chưa xác nhận xóa.')
      if(file?.item.request_id===record.request_id){
        show(null);setValue('');setNote('');compare('')
        if(editing){edit(false);setRows([source('message')])}
      }
      setList(empty());go('user-history')
      const data=await readHistory(token);signal.throwIfAborted();setList(data);inform('Đã xóa hồ sơ.')
    })
  }
  function submit(){
    warn('')
    try{
      const task=prepare(rows,core,editing?file?.detail.assessment:undefined)
      if(!token)throw Error('Nhập mã truy cập và kết nối trước khi gửi.')
      perform(async signal=>{const v=await task.run(token,signal);signal.throwIfAborted();accept(v,true)},true,task.saved)
    }catch(e){warn((e as Error).message)}
  }
  function update(command:PendingCore|Operation){
    if(!file||!t)return
    if(editing){warn('Hãy hoàn tất hoặc hủy bản sửa đầu vào trước khi cập nhật phiếu.');return}
    const task=mutate(file,command)
    perform(async signal=>{
      const v=await task(token,signal);signal.throwIfAborted()
      accept(v,true,true)
    },true)
  }
  const command=(kind:'ANSWER'|'APPEND',body:Partial<PendingCore['body']>)=>{
    if(t)update({kind,requestId:t.request_id,caseId:t.case_input.case_id,key:crypto.randomUUID(),body:{expected_version:t.state_version,...body}})
  }
  function revise(){
    if(!file)return
    if(dirty&&!confirm("Sửa đầu vào sẽ thay nội dung nháp. Tiếp tục?"))return
    try{
      const projections=new Set(file.facts?.facts.map(f=>f.projection_source_id).filter(Boolean))
      const original=file.timeline?.case_input
      // Older CORE profiles expose generated answer messages but no /facts state.
      for(const m of original?.messages??[]){
        const id=m.source_id
        if(/^ans_[0-9]+$/.test(id)&&m.message_id==='m_'+id&&m.speaker==='Khách hàng'&&
          original?.sources.some(s=>s.source.source_id===id&&s.provenance==='USER_REPORTED')&&
          !original.events.some(e=>e.source_ids.includes(id))&&!original.web_snapshots.some(w=>w.text_source_id===id))
          projections.add(id)
      }
      const next=original?editable({...original,
        sources:original.sources.filter(s=>!projections.has(s.source.source_id)),
        messages:original.messages.filter(m=>!projections.has(m.source_id))}):file.detail.sources.map(s=>source(s.kind==='URL'?'url':'message',s.content))
      if(!next.length)throw Error('Không có nguồn gốc để sửa.')
      if(projections.size)inform('Chỉ sửa nguồn gốc. Lời khai bổ sung vẫn nằm trên phiếu trước.')
      setRows(next);edit(true);go('user-analysis')
    }catch(e){warn((e as Error).message)}
  }
  const item=file?.item
  return <div className="product">
    <header><div className="bar">
      <strong className="brand"><svg width="32" height="34" viewBox="0 0 32 34" aria-hidden="true"><path fill="currentColor" d="M16 0 30 5v11Q30 27 16 34 2 27 2 16V5Z"/><path stroke="white" strokeWidth="3" fill="none" d="m9 17 5 5 10-12"/></svg>ENG01</strong>
      <nav aria-label="Điều hướng chính">{menu.map(([key,label])=><button key={key} disabled={busy} aria-current={(active===key||(key==='user-analysis'&&['user-context','user-reports'].includes(active)))?'page':undefined}
        onClick={()=>{warn('');inform('');if(key==='user-history'&&token)historyPage();else go(key)}}>{label}</button>)}</nav>
      {token?<button id="disconnect" onClick={()=>disconnect()}>Ngắt kết nối</button>:<span className="mode">Phiên nội bộ</span>}
    </div></header>
    <main data-version={t?.state_version}>
      <div className="spread"><h1 id="heading" tabIndex={-1}>{editing&&active==='user-analysis'?'Sửa đầu vào':titles[active]}</h1>
        {file&&active!=='user-reports'&&<button disabled={busy} onClick={()=>go('user-reports')}>Xem phiếu hiện tại</button>}</div>
      {active==='user-analysis'&&<p className="lead">{core?'Đối chiếu từng khoản với tin gốc. Phiên thử nghiệm có thể bỏ sót hoặc hiểu sai ngữ cảnh.':'Bạn có thể chuẩn bị nội dung. Chưa xác nhận khả năng đánh giá theo khoản.'}</p>}
      {change&&<div className="notice" role="status">Khả năng xử lý đã thay đổi. Phiếu đã lưu giữ nguyên. Xem Hướng dẫn trước khi gửi tiếp.
        <button onClick={()=>setChange(false)}>Đã hiểu</button></div>}
      {!token&&active!=='user-guide'&&<form className="access row" onSubmit={e=>{
        e.preventDefault();const auth=access.trim()
        perform(async signal=>{const data=await readHistory(auth);signal.throwIfAborted();setList(data);authorize(auth);setAccess('')})
      }}><label>Mã truy cập hồ sơ<input type="password" id="access" required autoComplete="off" value={access} onChange={e=>setAccess(e.target.value)}/></label>
        <button disabled={busy}>Kết nối</button><small>Dùng mã đã được cấp. Chỉ giữ trong phiên này.</small></form>}
      {error&&<p id="problem" role="alert" tabIndex={-1}>{error}</p>}
      <div role="status">{busy?'Đang gửi yêu cầu…':info}</div>
      {file&&error.startsWith('Phiên đã thay đổi')&&<button disabled={busy} onClick={reconcile}>Đối chiếu phiên mới</button>}
      {comparison&&<div className="notice">Câu trả lời trước · {comparison}<button onClick={()=>compare('')}>Bỏ bản đối chiếu</button></div>}
      {retry&&<div className="row"><button disabled={busy} onClick={()=>perform(retry,true)}>Thử lại cùng yêu cầu</button>
        <button disabled={busy} onClick={()=>{if(confirm('Máy chủ có thể đã ghi dữ liệu. Kiểm tra lịch sử trước khi tạo lại.')){setRetry(null);historyPage()}}}>Bỏ yêu cầu chờ và xem lịch sử</button></div>}
      {active==='user-analysis'&&<SourceEditor rows={rows} suggestion={suggestKind(suggestions,recent)} set={next=>{
        if(suggestions&&next.length>rows.length)remember([...recent,next[next.length-1].kind].slice(-2))
        setRows(next);warn('')
      }} busy={busy||!!retry} core={core} connected={!!token} error={error} submit={submit}
        cancel={editing?()=>{edit(false);setRows([source('message')]);go('user-reports')}:undefined}/>}
      {active==='user-context'&&t&&q&&<ContextPanel timeline={t} target={q} value={value} set={setValue} busy={busy||!!retry} defer={()=>go('user-reports')}
        send={text=>command('ANSWER',{question_id:q.pending_question_id!,answer_value:text})}/>}
      {active==='user-guide'&&<UserGuide cap={cap}/>}
      {active==='user-history'&&token&&<section className="paper">
        {!list.items.length&&<p>Chưa có hồ sơ. Chọn Kiểm tra để bắt đầu.</p>}
        {list.items.map(x=><div key={x.request_id}><button className="record" disabled={busy||!!retry||x.expired||isExpired(x.expires_at)} onClick={()=>open(x)}>
          <strong>{x.label}</strong><span>{date(x.created_at)}</span><span>Bản nhập {x.input_revision}</span>
          <span>{x.expired||isExpired(x.expires_at)?'Đã hết hạn':x.p1?'Có kết quả':'Xem hồ sơ'}</span>
        </button>{(x.expired||isExpired(x.expires_at))&&<button data-delete-expired disabled={busy||!!retry} onClick={()=>remove(x)}>Xóa hồ sơ hết hạn</button>}</div>)}
        {list.next_cursor&&<button disabled={busy} onClick={()=>historyPage(true)}>Xem thêm</button>}
      </section>}
      {active==='user-reports'&&file&&item&&<fieldset className="layout" disabled={busy||!!retry}>
        <article className="paper" key={item.request_id+'-'+t?.state_version}>
          {t?<AssessmentReport t={t} state={file.facts} rights={file.rights} save={update} resume={()=>go('user-context')}
            append={(m,s)=>{try{command('APPEND',{case_input:appendMessage(t.case_input,m,s,crypto.randomUUID())})}catch(e){warn((e as Error).message)}}}/>:
            <><h2>Đã lưu đầu vào</h2><p>Chưa có phiên đánh giá theo khoản.</p><p>{file.detail.assessment.guidance}</p>
              {file.detail.sources.map(s=><p className="raw" key={s.source_id}>{s.content}</p>)}</>}
        </article>
        <aside><h2>{item.label}</h2><p>Bản nhập {item.input_revision} · {date(item.created_at)}</p>
          {item.expires_at&&<p>Nội dung hết hạn lúc {date(item.expires_at)}</p>}
          <p>Mức thấp vẫn có rủi ro. Cảnh báo cao chưa chứng minh gian lận.</p>
          <button onClick={revise}>Sửa đầu vào</button>
          <button onClick={()=>open(item)}>Tải lại phiếu</button>
          <button onClick={()=>{if(confirm('Tải tệp JSON gồm mã, nhãn, phiên bản và kết quả phân loại nếu có?'))perform(async signal=>{
            const data=await request(casePath(item.request_id)+'/export',token);signal.throwIfAborted();downloadCase(data,item.request_id)
          })}}>Xuất tóm tắt</button>
          {item.p1?<details><summary>Gửi phản hồi</summary>
            <label>Chủ đề<select value={category} onChange={e=>setCategory(e.target.value)}><option value="MISSING_CONTEXT">Thiếu ngữ cảnh</option><option value="INCORRECT_RESULT">Kết quả cần xem lại</option><option value="OTHER">Khác</option></select></label>
            <p>Ý kiến được gửi cho người rà soát, không tự thay đổi mức rủi ro.</p><label>Ý kiến<input maxLength={1000} value={note} onChange={e=>setNote(e.target.value)}/></label>
            <button disabled={!note.trim()} onClick={()=>{
              const key=crypto.randomUUID()
              perform(async signal=>{
                const result=feedback(await request(casePath(item.request_id)+'/feedback',token,'POST',{input_revision:item.input_revision,category,note},key))
                signal.throwIfAborted()
                if(result.request_id!==item.request_id)throw Error('Phản hồi sai hồ sơ.')
                setNote('');inform('Đã gửi để rà soát. Phản hồi không tự thay đổi kết quả.')
              },true)
            }}>Gửi phản hồi</button></details>:<p>Chưa có kết quả phân loại để phản hồi.</p>}
          <button className="quiet" onClick={()=>remove(item)}>Xóa hồ sơ</button>
        </aside>
      </fieldset>}
      <details className="preferences"><summary>Tùy chọn phiên</summary>
        <label><input type="checkbox" checked={suggestions} onChange={e=>{allow(e.target.checked);remember([])}}/> Gợi ý loại nguồn thường thêm</label>
        <p>Chỉ nhớ hai loại nguồn gần nhất trong phiên này. Không lưu nội dung để học và không đổi đánh giá. Tắt để quên ngay.</p>
      </details>
    </main>
  </div>
}
