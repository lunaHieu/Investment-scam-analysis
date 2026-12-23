import {useEffect,useId,useMemo,useRef,useState} from 'react'
import {ApiError} from './agent-api'
import {readIntake} from './assessment-api'
import {appendMessage,markedSource,readTimeline,seedCase,sendCore} from './core-api'
import type {Timeline,Evidence,PendingCore,Processing,Risk,Message} from './core-api'

const states:Record<Processing,string>={RUNNING:'Đang xử lý',NEEDS_INPUT:'Cần bổ sung thông tin',
 COMPLETED:'Đã hoàn tất kiểm tra',UNAVAILABLE:'Chưa đủ thành phần xử lý',
 INCONCLUSIVE:'Chưa đủ căn cứ',OUT_OF_SCOPE:'Ngoài phạm vi đánh giá'}
const levels:Record<Risk,string>={LOW:'Thấp',MEDIUM:'Trung bình',HIGH:'Cao'}
const provenance=(value:string)=>({USER_PROVIDED:'Bạn cung cấp',USER_REPORTED:'Lời kể',SIMULATED:'Dữ liệu mô phỏng'}[value]??'Nguồn tham chiếu')
function declaredTime(m:Message){
 if(m.occurred.precision==='UNKNOWN')return 'Chưa rõ thời điểm'
 if(m.occurred.precision==='DATE')return m.occurred.on_date+' (chỉ biết ngày)'
 return m.occurred.at?new Date(m.occurred.at).toLocaleString('vi-VN'):'Chưa rõ thời điểm'
}

type CoreTimelineProps={
 token:string;requestId:string;expiresAt:string|null;disabled?:boolean;onDirty:(value:boolean)=>void;
 onAuthLost:()=>void;onUnavailable:(reason:'EXPIRED'|'NOT_FOUND')=>void}
export function CoreTimeline(props:CoreTimelineProps){
 return <CoreTimelineBody key={JSON.stringify([props.token,props.requestId])} {...props}/>
}
function CoreTimelineBody({token,requestId,expiresAt,disabled=false,onDirty,onAuthLost,onUnavailable}:CoreTimelineProps) {
 const uid=useId(),scope=useMemo(()=>Symbol(),[token,requestId])
 const scopeNow=useRef(scope);scopeNow.current=scope
 const [loaded,setLoaded]=useState<{scope:symbol;value:Timeline}|null>(null)
 const [ready,setReady]=useState(false)
 const [opened,setOpened]=useState(false),[missing,setMissing]=useState(false)
 const [busy,setBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState('')
 const [answer,setAnswer]=useState(''),[message,setMessage]=useState(''),[speaker,setSpeaker]=useState('')
 const [pending,setPending]=useState<PendingCore|null>(null),[needsReload,setNeedsReload]=useState(false)
 const [active,setActive]=useState<Evidence|null>(null),[expired,setExpired]=useState(false)
 const seen=useRef(false),minimumVersion=useRef(0),lock=useRef(false),generation=useRef(0)
 const controller=useRef<AbortController|null>(null),answerRef=useRef<HTMLTextAreaElement|null>(null)
 const sectionRef=useRef<HTMLElement|null>(null)
 const callbacks=useRef({onDirty,onAuthLost,onUnavailable});callbacks.current={onDirty,onAuthLost,onUnavailable}
 const deadline=expiresAt?Date.parse(expiresAt):NaN
 const view=loaded?.scope===scope&&!expired&&!pending&&!needsReload?loaded.value:null
 const question=view?.receipt.result.targets.find(t=>t.pending_question_id)
 const dirty=!!(answer.trim()||message.trim()||speaker.trim()||pending||busy)

 function clear(){
  generation.current++;controller.current?.abort();controller.current=null;lock.current=false
  setLoaded(null);setPending(null);setAnswer('');setMessage('');setSpeaker('');setActive(null);setBusy(false)
 }
 // A new owner/case gets a new keyed body. Effect replay must not erase a user command.
 // Keep controls unavailable until passive setup (including StrictMode replay) has settled.
 useEffect(()=>{
  setReady(true)
  return()=>{generation.current++;controller.current?.abort();lock.current=false;callbacks.current.onDirty(false)}
 },[])
 useEffect(()=>{
  if(!Number.isFinite(deadline)){setExpired(true);return}
  let timer:ReturnType<typeof setTimeout>
  const tick=()=>{
   const left=deadline-Date.now()
   if(left<=0){clear();setExpired(true);callbacks.current.onUnavailable('EXPIRED');return}
   timer=setTimeout(tick,Math.min(left,2147483000))
  }
  setExpired(false);tick();return()=>clearTimeout(timer)
 },[scope,deadline])
 useEffect(()=>{callbacks.current.onDirty(dirty)},[dirty])
 useEffect(()=>{
  if(!dirty)return
  const warn=(event:BeforeUnloadEvent)=>{event.preventDefault();event.returnValue=''}
  window.addEventListener('beforeunload',warn);return()=>window.removeEventListener('beforeunload',warn)
 },[dirty])
 useEffect(()=>{if(question?.pending_question_id)answerRef.current?.focus()},[question?.pending_question_id])
 useEffect(()=>{
  if(!active)return
  const item=[...(sectionRef.current?.querySelectorAll<HTMLElement>('[data-core-source]')??[])]
   .find(node=>node.dataset.coreSource===active.reference.source_id)
  item?.focus({preventScroll:true});item?.scrollIntoView({block:'center'})
 },[active])

 function begin(){
  if(!ready||lock.current||expired||disabled||!Number.isFinite(deadline)||deadline<=Date.now())return null
  lock.current=true;setBusy(true);setOpened(true);setError('');setNotice('')
  controller.current?.abort();controller.current=new AbortController()
  const n=++generation.current
  return {n,signal:controller.current.signal,live:()=>n===generation.current&&scopeNow.current===scope&&Date.now()<deadline}
 }
 function failed(cause:unknown){
  if(cause instanceof ApiError){
   if(cause.status===401||cause.status===403){clear();callbacks.current.onAuthLost();return}
   if(cause.status===404){const known=seen.current;clear();setMissing(true);setNeedsReload(false);setError('')
    if(known)callbacks.current.onUnavailable('NOT_FOUND');return}
   if(cause.status===409){
    setPending(null);setLoaded(null);setAnswer('');setActive(null);setNeedsReload(true)
    setError('Phiên đã thay đổi hoặc câu trả lời chưa thể ghi. Tải lại diễn biến để đối chiếu trước khi gửi tiếp.')
    return
   }
  }
  setError(cause instanceof Error?cause.message:'Chưa thể kết nối. Hãy thử lại.')
 }
 async function load(){
  const op=begin();if(!op)return
  try{
   const result=await readTimeline(token,requestId,op.signal)
   if(!op.live())return
   if(result.state_version<minimumVersion.current)throw Error('Phiên trả về đã cũ. Hãy tải lại diễn biến.')
   minimumVersion.current=result.state_version;seen.current=true
   setLoaded({scope,value:result});setMissing(false);setNeedsReload(false);setActive(null);setAnswer('')
  }catch(cause){if(op.live()&&!op.signal.aborted){setLoaded(null);setNeedsReload(true);failed(cause)}}
  finally{if(op.n===generation.current){lock.current=false;setBusy(false)}}
 }
 async function submit(proposal:PendingCore){
  const op=begin();if(!op)return
  setPending(proposal)
  try{
   const receipt=await sendCore(token,proposal,op.signal)
   if(!op.live())return
   seen.current=true;minimumVersion.current=Math.max(minimumVersion.current,receipt.state_version)
   setPending(null);setLoaded(null);setNeedsReload(true);setAnswer('');setMessage('');setSpeaker('');setActive(null)
   setNotice('Đã ghi nhận. Đang đọc diễn biến mới…')
   const result=await readTimeline(token,requestId,op.signal)
   if(!op.live())return
   if(result.state_version<minimumVersion.current)throw Error('Đã ghi nhận nhưng diễn biến chưa cập nhật. Hãy tải lại.')
   minimumVersion.current=result.state_version
   setLoaded({scope,value:result});setNeedsReload(false);setMissing(false);setNotice('Đã cập nhật diễn biến hồ sơ.')
  }catch(cause){if(op.live()&&!op.signal.aborted)failed(cause)}
  finally{if(op.n===generation.current){lock.current=false;setBusy(false)}}
 }
 async function start(){
  const op=begin();if(!op)return
  let proposal:PendingCore|undefined
  try{
   const {sources}=await readIntake(token,requestId)
   if(!op.live())return
   const input=seedCase(requestId,sources)
   proposal={kind:'START',requestId,caseId:input.case_id,key:crypto.randomUUID(),body:{expected_version:0,case_input:input}}
  }catch(cause){if(op.live())failed(cause)}
  finally{if(op.n===generation.current){lock.current=false;setBusy(false)}}
  if(proposal&&op.live())await submit(proposal)
 }
 function reply(value:string){
  if(!view||!question?.pending_question_id||!value.trim())return
  void submit({kind:'ANSWER',requestId,caseId:view.case_input.case_id,key:crypto.randomUUID(),
   body:{expected_version:view.state_version,question_id:question.pending_question_id,answer_value:value}})
 }
 function append(){
  if(!view)return
  try{
   const input=appendMessage(view.case_input,message,speaker,crypto.randomUUID())
   void submit({kind:'APPEND',requestId,caseId:input.case_id,key:crypto.randomUUID(),
    body:{expected_version:view.state_version,case_input:input}})
  }catch(cause){setError(cause instanceof Error?cause.message:'Chưa thể bổ sung tin.')}
 }
 const blocked=busy||disabled||!!pending||needsReload||expired
 return <section ref={sectionRef} className="core-timeline" data-testid="core-timeline" aria-label="Diễn biến hồ sơ" aria-busy={busy}>
  <div className="core-heading"><div><h3>Diễn biến hồ sơ</h3><p className="hint">Trạng thái, câu hỏi và bằng chứng theo từng khoản.</p></div>
   <span className="core-demo">Môi trường thử nghiệm</span></div>
  <p className="hint">Thông tin bạn cung cấp chưa được xác minh độc lập. Mức đánh giá không tự xác nhận một vụ lừa đảo.</p>
  {expired?<p role="status">{Number.isFinite(deadline)?'Hồ sơ đã hết hạn. Nội dung phiên đã được đóng.':'Chưa có thời hạn hợp lệ để mở phiên. Hãy tải lại hồ sơ.'}</p>:<div className="actions">
   <button type="button" disabled={!ready||busy||disabled||!!pending||(!needsReload&&!!(answer.trim()||message.trim()||speaker.trim()))}
    onClick={()=>void load()}>{busy?'Đang xử lý…':opened?'Tải lại diễn biến':'Mở diễn biến'}</button>
   {opened&&missing&&!seen.current&&<button type="button" className="secondary" disabled={busy||disabled}
    onClick={()=>void start()}>Khởi tạo từ hồ sơ này</button>}
  </div>}
  {missing&&<p className="hint" role="status" data-core-empty>Chưa có phiên xử lý, hồ sơ không còn khả dụng hoặc chức năng chưa được bật. Không có đánh giá mới để hiển thị.</p>}
  {error&&<p role="alert" className="error">{error}</p>}
  <p role="status" aria-live="polite">{notice}</p>
  {pending&&<div className="retry" data-core-retry><p>Chưa xác nhận lần gửi. Gửi lại giữ nguyên mã và nội dung, không tạo yêu cầu khác.</p>
   <button type="button" disabled={busy||disabled||expired} onClick={()=>void submit(pending)}>Gửi lại yêu cầu</button></div>}
  {view&&<>
   <div className="core-overall"><h4>{states[view.receipt.result.processing_status]}</h4>
    <p>{view.receipt.result.targets.some(t=>t.risk_maturity==='PROVISIONAL')?'Mức đánh giá tạm':'Mức đánh giá hồ sơ'}: <strong>{view.receipt.result.case_level?levels[view.receipt.result.case_level]:'Chưa xác định'}</strong>.</p>
    <p className="hint">Đã hỏi {view.receipt.result.turns_used}/{view.receipt.result.max_turns} lần · Phiên bản {view.state_version}</p></div>
   <div className="core-targets">{view.receipt.result.targets.map(target=><article className="core-target" key={target.target_id} aria-label={'Khoản '+target.target_id}>
    <div className="core-heading"><h4>{target.target_id==='DEFAULT_TARGET'?'Khoản chưa xác định':target.target_id}</h4>
     <span className="state">{target.risk_level?levels[target.risk_level]:'Chưa xác định'}</span></div>
    <p><strong>{target.risk_maturity==='PROVISIONAL'?'Đánh giá tạm':target.risk_maturity==='FINAL'?'Đã chốt trong phiên thử':'Chưa thể chốt'}</strong> · {states[target.processing_status]}</p>
    {target.processing_status==='UNAVAILABLE'&&<p className="hint">Chưa thể hoàn tất phần kiểm tra cần thiết. Hệ thống giữ trạng thái chưa chốt.</p>}
    {!!target.actions.length&&<div><h5>Khuyến nghị hiện có</h5><ul>{target.actions.map(a=><li key={a.action_id}>{a.lifecycle==='REMOVE'?'Đã dừng: ':''}{a.message}</li>)}</ul></div>}
    {!!target.removed_actions.length&&<details><summary>Khuyến nghị đã dừng</summary><ul>{target.removed_actions.map(a=><li key={a.action_id}>{a.message}</li>)}</ul></details>}
    {target.conflicts.length>0&&<p className="hint">Có dữ kiện chưa thống nhất, cần kiểm tra thêm.</p>}
    {target.reference_context&&<section className="core-reference" aria-label="Căn cứ tham chiếu">
     <h5>Căn cứ tham chiếu</h5>
     <p className="hint">Thông tin chung trong KN; chưa xác định áp dụng cho khoản này. Không phải bằng chứng xác minh vụ việc.</p>
     {target.reference_context.status==='NOT_NEEDED'?<p className="hint">Lượt này không cần tra cứu thêm căn cứ chung.</p>:
      target.reference_context.status==='NOT_CONFIGURED'?<p className="hint">Chưa cấu hình kho tham chiếu cho phiên này.</p>:
      target.reference_context.status==='UNAVAILABLE'?<p className="hint">Chưa truy xuất được căn cứ tham chiếu. Điều này không xác nhận hồ sơ an toàn.</p>:<>
       <p className="hint">Tra cứu theo ngày {target.reference_context.as_of} · Bản KN {target.reference_context.release}</p>
       {target.reference_context.status==='EMPTY'&&<p>Kho hiện có chưa trả về căn cứ phù hợp.</p>}
       {target.reference_context.status==='PARTIAL'&&<p>Chỉ có căn cứ cho một phần câu hỏi tham chiếu.</p>}
       <ul>{target.reference_context.citations.map(c=><li key={c.chunk_id}>
        <p><a href={c.official_url} target="_blank" rel="noopener noreferrer">{c.instrument} · {c.instrument_number} · {c.article}</a></p>
        <p className="hint">Mốc bắt đầu hiệu lực ghi trong KN: {c.effective_from}</p><blockquote>{c.summary}</blockquote>
       </li>)}</ul>
      </>}
    </section>}
    <h5>Bằng chứng của khoản</h5>
    {(view.targets.find(t=>t.target_id===target.target_id)?.evidence.length??0)===0&&<p className="hint">Chưa có đoạn bằng chứng phù hợp trong nội dung đã cung cấp.</p>}
    <ul className="core-evidence">{view.targets.find(t=>t.target_id===target.target_id)?.evidence.map((e,i)=><li key={e.reference.evidence_id+'-'+i}>
     <p className="hint">{provenance(e.reference.provenance)}</p>
     {e.availability==='AVAILABLE'?<><blockquote>{e.matched_text}</blockquote>
      <button type="button" className="secondary" onClick={()=>setActive(e)}>Xem trong tin gốc</button></>:<p>Nguồn ngoài nội dung hồ sơ; chưa có đoạn gốc để hiển thị tại đây.</p>}
    </li>)}</ul>
   </article>)}</div>
   {question&&<fieldset className="core-question"><legend>Bổ sung cho khoản {question.target_id==='DEFAULT_TARGET'?'chưa xác định':question.target_id}</legend>
    <form onSubmit={e=>{e.preventDefault();reply(answer)}}>
     <label htmlFor={uid+'-answer'}>{question.pending_question_prompt}</label>
     <textarea ref={answerRef} id={uid+'-answer'} name="core-answer" data-core-answer rows={3} maxLength={10000}
      autoComplete="off" value={answer} disabled={blocked} onChange={e=>setAnswer(e.target.value)} required />
     <div className="actions"><button disabled={blocked||!answer.trim()}>Gửi câu trả lời</button>
      <button type="button" className="secondary" disabled={blocked} onClick={()=>reply('UNKNOWN')}>Không biết</button></div>
    </form></fieldset>}
   <h4>Tin đã cung cấp</h4><p className="hint">Theo thứ tự được cung cấp; không tự suy thời điểm phát sinh.</p>
   {!view.case_input.messages.length&&<p className="hint">Chưa có tin nhắn để sắp thứ tự. Các nguồn khác được hiển thị bên dưới.</p>}
   <ol className="core-messages">{view.case_input.messages.map((m,index)=>{
    const source=view.case_input.sources.find(s=>s.source.source_id===m.source_id)!
    const selected=active?.reference.source_id===m.source_id?active.reference:undefined
    return <li key={m.message_id} tabIndex={-1} data-core-source={m.source_id}><h5>Tin {index+1} · {m.speaker??'Chưa rõ người nói'}</h5>
     <p className="hint">{declaredTime(m)} · {provenance(source.provenance)}</p>
     <pre>{markedSource(source.source.content,selected).map((part,i)=>part.marked?<mark key={i}>{part.text}</mark>:<span key={i}>{part.text}</span>)}</pre>
    </li>
   })}</ol>
   {view.case_input.sources.filter(s=>!view.case_input.messages.some(m=>m.source_id===s.source.source_id)).map(s=><article key={s.source.source_id} tabIndex={-1}
    className="core-source-extra" data-core-source={s.source.source_id}><h5>Nguồn bổ sung {s.source.kind==='URL'?'(URL)':''}</h5>
     <p className="hint">{provenance(s.provenance)}</p><pre>{markedSource(s.source.content,active?.reference.source_id===s.source.source_id?active.reference:undefined)
      .map((part,i)=>part.marked?<mark key={i}>{part.text}</mark>:<span key={i}>{part.text}</span>)}</pre></article>)}
   <details className="core-add"><summary>Bổ sung tin vào phiên này</summary>
    <p className="hint">Nếu biết, nêu rõ khoản đầu tư và người nói. Tin mới được đánh giá lại trong cùng phiên; số lượt hỏi không đặt lại.</p>
    <form onSubmit={e=>{e.preventDefault();append()}}>
     <label htmlFor={uid+'-speaker'}>Người nói (nếu biết)</label>
     <input id={uid+'-speaker'} name="core-speaker" autoComplete="off" maxLength={160} value={speaker} disabled={blocked} onChange={e=>setSpeaker(e.target.value)} />
     <label htmlFor={uid+'-message'}>Nội dung tin nhắn</label>
     <textarea id={uid+'-message'} name="core-message" data-core-message rows={4} autoComplete="off" maxLength={10000}
      value={message} disabled={blocked} onChange={e=>setMessage(e.target.value)} required />
     <button disabled={blocked||!message.trim()}>Bổ sung tin nhắn</button>
    </form>
   </details>
   {!!(answer.trim()||message.trim()||speaker.trim())&&!pending&&<button type="button" className="secondary" disabled={busy}
    onClick={()=>{setAnswer('');setMessage('');setSpeaker('')}}>Bỏ bản nháp bổ sung</button>}
  </>}
 </section>
}
