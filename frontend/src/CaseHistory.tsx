import { useCallback, useEffect, useRef, useState } from 'react'
import { AssessmentEditor } from './AssessmentEditor'
import { CoreTimeline } from './CoreTimeline'
import type { Intake } from './assessment-api'
import { ApiError, request } from './agent-api'
import { casePath, downloadCase, feedback, readFeedback, readHistory } from './case-api'
import type { Feedback, HistoryItem, Page } from './case-api'

const categoryNames: Record<string,string>={INCORRECT_RESULT:'Kết quả cần kiểm tra',MISSING_CONTEXT:'Thiếu ngữ cảnh',OTHER:'Ý kiến khác'}
const conclusionNames: Record<string,string>={CONFIRMED:'Đã xác nhận',CORRECTION_NEEDED:'Cần chỉnh sửa',INSUFFICIENT_EVIDENCE:'Chưa đủ căn cứ'}
type Pending={path:string;body:unknown;key:string;requestId:string}
const time=(value:string)=>new Date(value).toLocaleString('vi-VN')

function FeedbackCard({item}:{item:Feedback}) {
  return <article className="answer">
    <h4>{categoryNames[item.category]}</h4>
    <p>{item.note}</p><p><strong>{item.status==='OPEN'?'Đang chờ rà soát':'Đã có kết luận'}</strong></p>
    <p className="hint">Tạo lúc {time(item.created_at)} · Đầu vào phiên bản {item.input_revision}</p>
    <details><summary>Mã phản hồi</summary><code>{item.feedback_id}</code></details>
    {item.status==='RESOLVED' && <div><p><strong>{conclusionNames[item.conclusion!]}</strong></p>
      <p>{item.reason}</p><p className="hint">Xử lý lúc {time(item.resolved_at!)}</p></div>}
  </article>
}

export function CaseHistory() {
  const [mode,setMode]=useState<'owner'|'reviewer'>('owner')
  const [credential,setCredential]=useState('')
  const [token,setToken]=useState('')
  const [history,setHistory]=useState<Page<HistoryItem>>({items:[],next_cursor:null})
  const [selected,setSelected]=useState<HistoryItem|null>(null)
  const [feedbacks,setFeedbacks]=useState<Page<Feedback>>({items:[],next_cursor:null})
  const [review,setReview]=useState<Feedback|null>(null)
  const [lookup,setLookup]=useState('')
  const [note,setNote]=useState('')
  const [category,setCategory]=useState('MISSING_CONTEXT')
  const [reason,setReason]=useState('')
  const [conclusion,setConclusion]=useState('INSUFFICIENT_EVIDENCE')
  const [label,setLabel]=useState('')
  const [pending,setPending]=useState<Pending|null>(null)
  const [deleting,setDeleting]=useState(false)
  const [stale,setStale]=useState(false)
  const [coreDirty,setCoreDirty]=useState(false)
  const onCoreDirty=useCallback((value:boolean)=>setCoreDirty(value),[])
  const [draft,setDraft]=useState(false)
  const onDraft=useCallback((value:boolean)=>setDraft(value),[])
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [notice,setNotice]=useState('')
  const lock=useRef(false)
  const generation=useRef(0)
  useEffect(()=>()=>{generation.current++},[])
  useEffect(()=>{
    if(!note&&!reason&&!pending)return
    const warn=(e:BeforeUnloadEvent)=>{e.preventDefault();e.returnValue=''}
    window.addEventListener('beforeunload',warn)
    return()=>window.removeEventListener('beforeunload',warn)
  },[note,reason,pending])

  function clearCase() {
    setSelected(null);setFeedbacks({items:[],next_cursor:null});setPending(null)
    setNote('');setReason('');setLabel('');setStale(false);setDeleting(false);setReview(null);setDraft(false);setCoreDirty(false)
  }
  function logout() {
    generation.current++;setToken('');setCredential('');setHistory({items:[],next_cursor:null})
    clearCase();setLookup('');setError('');setNotice('Đã ngắt kết nối.')
  }
  async function perform(work:()=>Promise<void>) {
    if(lock.current)return
    lock.current=true;setBusy(true);setError('');setNotice('')
    try{await work()}
    catch(e){
      if(e instanceof ApiError&&e.status===409){setStale(true);setPending(null)}
      if(e instanceof ApiError&&e.status===401){setToken('');setCredential('');clearCase();setHistory({items:[],next_cursor:null})}
      if(e instanceof ApiError&&e.status===404)clearCase()
      setError(e instanceof Error?e.message:'Không thể thực hiện thao tác.')
    }finally{lock.current=false;setBusy(false)}
  }
  async function refresh(tokenValue=token) {
    const current=generation.current
    const result=await readHistory(tokenValue)
    if(current!==generation.current)return
    setHistory(result)
    if(selected){
      const item=result.items.find(x=>x.request_id===selected.request_id)
      if(!item||item.expired){clearCase();return}
      if(item.input_revision!==selected.input_revision){setSelected(item);setStale(true);setNotice('Đầu vào đã thay đổi. Mở lại hồ sơ để xem phiên bản hiện hành.');return}
      setSelected(item);setLabel(item.label)
      setFeedbacks(await readFeedback(item.request_id,tokenValue))
      setStale(false)
    }
  }
  async function open(item:HistoryItem) {
    clearCase()
    if(item.expired){setNotice('Hồ sơ đã hết hạn. Bạn vẫn có thể xóa mục này.');setSelected(item);return}
    const current=generation.current
    const result=await readFeedback(item.request_id,token)
    if(current!==generation.current)return
    setSelected(item);setLabel(item.label);setFeedbacks(result)
  }
  async function submit(p:Pending) {
    setPending(p)
    const result=feedback(await request(p.path,token,'POST',p.body,p.key))
    if(result.request_id!==p.requestId)throw Error('Phản hồi thuộc hồ sơ khác.')
    setPending(null);setStale(false);setNote('');setReason('')
    if(mode==='owner'){
      const list=await readFeedback(p.requestId,token)
      setFeedbacks(list)
    }else setReview(result)
    setNotice('Đã lưu phản hồi.')
  }
  async function created(result:Intake) {
    clearCase()
    const latest=await readHistory(token)
    setHistory(latest)
    const item=latest.items.find(x=>x.request_id===result.request_id)
    if(item)await open(item)
    setNotice('Đã tạo assessment mới. Phiếu trước được giữ trong lịch sử.')
  }
  async function readReview(tokenValue=token) {
    const item=feedback(await request('/api/v1/scam/feedback/'+encodeURIComponent(lookup.trim()),tokenValue))
    if(item.feedback_id!==lookup.trim())throw Error('Mã phản hồi không khớp.')
    setReview(item);setStale(false);setPending(null)
  }
  return <section className="agent panel" aria-labelledby="history-title" aria-busy={busy}>
    <h2 id="history-title">Hồ sơ và phản hồi</h2>
    {!token?<form onSubmit={e=>{e.preventDefault();void perform(async()=>{
      const auth=credential.trim()
      if(mode==='owner')await refresh(auth)
      else await readReview(auth)
      setToken(auth);setCredential('')
    })}}>
      <label htmlFor="history-role">Vai trò</label>
      <select id="history-role" value={mode} disabled={busy} onChange={e=>{clearCase();setMode(e.target.value as 'owner'|'reviewer')}}>
        <option value="owner">Chủ hồ sơ</option><option value="reviewer">Người rà soát</option>
      </select>
      <label htmlFor="history-credential">Credential tài khoản</label>
      <input id="history-credential" name="history-credential" type="password" autoComplete="off" required value={credential}
        disabled={busy} onChange={e=>setCredential(e.target.value)} />
      {mode==='reviewer'&&<><label htmlFor="feedback-lookup">Mã phản hồi được giao</label>
        <input id="feedback-lookup" name="feedback-lookup" required autoComplete="off" value={lookup} onChange={e=>setLookup(e.target.value)} /></>}
      <button disabled={busy}>Mở {mode==='owner'?'lịch sử':'phản hồi'}</button>
    </form>:<div className="actions">
      <button disabled={busy||!!pending||coreDirty} onClick={()=>void perform(()=>mode==='owner'?refresh():readReview())}>Tải lại hồ sơ</button>
      <button className="secondary" disabled={busy} onClick={logout}>Đăng xuất hồ sơ</button>
    </div>}
    {error&&<p role="alert" className="error">{error}</p>}<p role="status" aria-live="polite">{notice}</p>
    {stale&&<p role="alert" className="error">Phiên bản đã thay đổi. Tải lại để đối chiếu trước khi ghi tiếp.</p>}
    {token&&mode==='owner'&&<>
      {!selected&&<AssessmentEditor key="new" token={token} parent={null} onDirty={onDraft} onCreated={created} />}
      <div className="case-layout">
      <nav aria-label="Lịch sử hồ sơ">
        <button disabled={busy||draft||coreDirty||!!pending||!!note} onClick={()=>clearCase()}>Nhập assessment khác</button>
        {!history.items.length&&<p>Chưa có hồ sơ thuộc tài khoản.</p>}
        {history.items.map(item=><div className="history-row" key={item.request_id}>
          <button className="secondary" disabled={busy||draft||coreDirty||!!pending||!!note} aria-current={selected?.request_id===item.request_id?'page':undefined}
            onClick={()=>void perform(()=>open(item))}>{item.label||item.request_id}</button>
          <p className="hint">{time(item.created_at)} · {item.expired?'Đã hết hạn':'Đầu vào v'+item.input_revision}</p>
        </div>)}
        {history.next_cursor&&<button disabled={busy||!!pending} onClick={()=>void perform(async()=>{
          const next=await readHistory(token,history.next_cursor!)
          setHistory({items:[...history.items,...next.items.filter(x=>!history.items.some(y=>x.request_id===y.request_id))],next_cursor:next.next_cursor})
        })}>Xem hồ sơ cũ hơn</button>}
      </nav>
      {selected&&<section aria-label="Chi tiết hồ sơ" className="case-detail">
        <h3>{selected.label||'Hồ sơ đầu tư'}</h3><code>{selected.request_id}</code>
        <p className="hint">Đầu vào phiên bản {selected.input_revision} · {selected.expires_at?'Hết hạn '+time(selected.expires_at):'Chưa có hạn dùng'}</p>
        {stale&&<button disabled={busy} onClick={()=>void perform(()=>open(selected))}>Mở phiên bản hiện hành</button>}
        <AssessmentEditor key={selected.request_id} token={token} parent={selected} onDirty={onDraft} onCreated={created} externalBlocked={coreDirty} />
        {!selected.expired&&<CoreTimeline key={selected.request_id+':'+selected.input_revision} token={token} requestId={selected.request_id}
          expiresAt={selected.expires_at} disabled={busy||draft||stale||!!pending||deleting} onDirty={onCoreDirty} onAuthLost={logout}
          onUnavailable={reason=>{generation.current++;clearCase();setNotice(reason==='EXPIRED'?'Hồ sơ đã hết hạn. Nội dung phiên đã được đóng.':'Phiên hoặc quyền truy cập không còn khả dụng. Nội dung hồ sơ đã được đóng.')}} />}
        {draft&&<p className="draft-warning" role="status">Đang sửa nội dung. Phản hồi của phiếu đã lưu tạm khóa.</p>}
        {!selected.expired&&<>
          <p>P1 tham chiếu <strong>{selected.p1?.calibrated_risk_score?.toFixed(2)??'Chưa có điểm'}</strong></p>
          <form onSubmit={e=>{e.preventDefault();void perform(async()=>{
            await request(casePath(selected.request_id),token,'PATCH',{label,expected_revision:selected.metadata_revision})
            await refresh();setNotice('Đã cập nhật tên hồ sơ.')
          })}}>
            <label htmlFor="case-label">Tên hồ sơ</label>
            <input id="case-label" name="case-label" autoComplete="off" maxLength={100} value={label}
              disabled={busy||draft||coreDirty||stale||!!pending} onChange={e=>setLabel(e.target.value)} />
            <button disabled={busy||draft||coreDirty||stale||!!pending||label===selected.label}>Lưu tên hồ sơ</button>
          </form>
          <button disabled={busy||draft||coreDirty||!!pending||stale} onClick={()=>void perform(async()=>{
            downloadCase(await request(casePath(selected.request_id)+'/export',token),selected.request_id)
            setNotice('Đã tải bản xuất JSON.')
          })}>Xuất hồ sơ JSON</button>
          {selected.p1&&<><h4>Gửi phản hồi</h4>
          <form onSubmit={e=>{e.preventDefault();void perform(()=>submit({
            path:casePath(selected.request_id)+'/feedback',body:{input_revision:selected.input_revision,category,note},
            key:crypto.randomUUID(),requestId:selected.request_id,
          }))}}>
            <label htmlFor="feedback-category">Nội dung cần rà soát</label>
            <select id="feedback-category" disabled={busy||draft||coreDirty||stale||!!pending} value={category} onChange={e=>setCategory(e.target.value)}>
              {Object.entries(categoryNames).map(([k,v])=><option key={k} value={k}>{v}</option>)}
            </select>
            <label htmlFor="feedback-note">Ý kiến của bạn</label>
            <textarea id="feedback-note" name="feedback-note" rows={4} maxLength={1000} required value={note}
              disabled={busy||draft||coreDirty||stale||!!pending} onChange={e=>setNote(e.target.value)} />
            <button disabled={busy||draft||coreDirty||stale||!!pending||!note.trim()}>Gửi phản hồi</button>
          </form>
          </>}
          {!selected.p1&&<p className="hint">Bạn có thể bổ sung đầu vào trong lúc chờ kết quả P1.</p>}
          <h4>Phản hồi của hồ sơ</h4>
          {!feedbacks.items.length&&<p>Chưa có phản hồi.</p>}
          {feedbacks.items.map(item=><div key={item.feedback_id}>
            {item.input_revision!==selected.input_revision&&<p className="hint">Phản hồi của phiên bản đầu vào trước.</p>}
            <FeedbackCard item={item} /></div>)}
          {feedbacks.next_cursor&&<button disabled={busy||!!pending} onClick={()=>void perform(async()=>{
            const more=await readFeedback(selected.request_id,token,feedbacks.next_cursor!)
            setFeedbacks({items:[...feedbacks.items,...more.items.filter(x=>!feedbacks.items.some(y=>x.feedback_id===y.feedback_id))],next_cursor:more.next_cursor})
          })}>Xem phản hồi cũ hơn</button>}
        </>}
        {!deleting?<button className="secondary" disabled={busy||draft||coreDirty||!!pending} onClick={()=>setDeleting(true)}>Xóa hồ sơ</button>:
          <div role="group" aria-label="Xác nhận xóa" className="delete-confirm"><p>Xóa hồ sơ sẽ xóa dữ liệu và lịch sử phản hồi liên quan.</p>
            <div className="actions"><button disabled={busy} onClick={()=>void perform(async()=>{
              await request(casePath(selected.request_id),token,'DELETE');clearCase()
              setHistory(await readHistory(token));setNotice('Đã xóa hồ sơ.')
            })}>Xác nhận xóa hồ sơ</button><button className="secondary" disabled={busy} onClick={()=>setDeleting(false)}>Giữ lại hồ sơ</button></div>
          </div>}
      </section>}
    </div></>}
    {token&&mode==='reviewer'&&review&&<section aria-label="Rà soát phản hồi">
      <FeedbackCard item={review} />
      {review.status==='OPEN'&&<form onSubmit={e=>{e.preventDefault();void perform(()=>submit({
        path:'/api/v1/scam/feedback/'+encodeURIComponent(review.feedback_id)+'/resolve',
        body:{expected_revision:review.revision,reason,conclusion},key:crypto.randomUUID(),requestId:review.request_id,
      }))}}>
        <label htmlFor="review-conclusion">Kết luận</label>
        <select id="review-conclusion" disabled={busy||draft||coreDirty||stale||!!pending} value={conclusion} onChange={e=>setConclusion(e.target.value)}>
          {Object.entries(conclusionNames).map(([k,v])=><option key={k} value={k}>{v}</option>)}
        </select>
        <label htmlFor="review-reason">Lý do</label><textarea id="review-reason" name="review-reason" rows={4} required maxLength={1000}
          disabled={busy||draft||coreDirty||stale||!!pending} value={reason} onChange={e=>setReason(e.target.value)} />
        <button disabled={busy||draft||coreDirty||stale||!!pending||!reason.trim()}>Lưu kết luận</button>
      </form>}
    </section>}
    {pending&&!stale&&<div className="retry"><p>Yêu cầu đang chờ xác nhận. Gửi lại dùng cùng mã và nội dung.</p>
      <button disabled={busy} onClick={()=>void perform(()=>submit(pending))}>Gửi lại phản hồi</button></div>}
  </section>
}
