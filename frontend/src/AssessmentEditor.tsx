import { useEffect, useRef, useState } from 'react'
import { ApiError } from './agent-api'
import { createIntake, readIntake, sourceSegments } from './assessment-api'
import type { InputSource, Intake, PendingIntake } from './assessment-api'
import type { HistoryItem } from './case-api'

const names={CONTEXT_REVIEW_REQUIRED:'Cần bổ sung ngữ cảnh',MODEL_UNAVAILABLE:'Đang chờ thành phần phân tích',ABSTAINED:'Chưa đủ ngữ cảnh để đánh giá'}
export function AssessmentEditor({token,parent,onDirty,onCreated,externalBlocked=false}:{token:string;parent:HistoryItem|null;
 onDirty:(dirty:boolean)=>void;onCreated:(result:Intake)=>Promise<void>;externalBlocked?:boolean}) {
  const [text,setText]=useState('')
  const [url,setUrl]=useState('')
  const [original,setOriginal]=useState({text:'',url:''})
  const [sources,setSources]=useState<InputSource[]>([])
  const [stored,setStored]=useState<Intake|null>(null)
  const [pending,setPending]=useState<PendingIntake|null>(null)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [editing,setEditing]=useState(!parent)
  const [confirmed,setConfirmed]=useState(false)
  const lock=useRef(false)
  const current=useRef(0)
  const dirty=editing&&(text!==original.text||url!==original.url)
  useEffect(()=>{onDirty(dirty||!!pending)},[dirty,pending,onDirty])
  useEffect(()=>{
    if(!dirty&&!pending)return
    const warn=(e:BeforeUnloadEvent)=>{e.preventDefault();e.returnValue=''}
    window.addEventListener('beforeunload',warn)
    return()=>window.removeEventListener('beforeunload',warn)
  },[dirty,pending])
  useEffect(()=>{
    const version=++current.current
    if(parent?.assessment_state&&!parent.expired){
      setBusy(true)
      readIntake(token,parent.request_id).then(detail=>{
        if(current.current!==version)return
        setStored(detail.assessment);setSources(detail.sources)
        const input={text:detail.sources.find(s=>s.kind==='TEXT')?.content??'',url:detail.sources.find(s=>s.kind==='URL')?.content??''}
        setText(input.text);setUrl(input.url);setOriginal(input)
      }).catch(e=>{if(current.current===version)setError(e instanceof Error?e.message:'Không đọc được nguồn.')})
        .finally(()=>{if(current.current===version)setBusy(false)})
    }
    return()=>{current.current++;onDirty(false)}
  },[token,parent?.request_id,parent?.expired,parent?.assessment_state,onDirty])

  async function submit(value?:PendingIntake){
    if(lock.current)return
    lock.current=true;setBusy(true);setError('')
    const version=current.current
    try {
      const proposal=value??{key:crypto.randomUUID(),body:{
        ...(text.trim()?{text}:{}),...(url.trim()?{url:url.trim()}:{}),
        ...(parent?{parent_request_id:parent.request_id,expected_input_revision:parent.input_revision}:{}),
      }}
      setPending(proposal)
      const result=await createIntake(token,proposal)
      if(version!==current.current)return
      setPending(null);onDirty(false);setEditing(false);setConfirmed(false)
      await onCreated(result)
    }catch(e){
      if(version!==current.current)return
      if(e instanceof ApiError&&[401,404,409,422].includes(e.status))setPending(null)
      setError(e instanceof Error?e.message:'Không thể lưu assessment.')
    }finally{lock.current=false;if(version===current.current)setBusy(false)}
  }
  const blocked=busy||!!pending||externalBlocked
  return <section aria-label="Đầu vào assessment" className="assessment-editor">
    <h3>{parent?'Đầu vào và kết quả':'Tạo assessment mới'}</h3>
    {error&&<p className="error" role="alert">{error}</p>}
    {stored&&<div role="status"><strong>{names[stored.state]}</strong><p>{stored.guidance}</p>
      <p className="hint">{stored.word_count} từ · {stored.char_count} ký tự · {stored.has_url?'Có URL':'Chưa có URL'}</p>
      {stored.parent_request_id&&<p className="hint">Tạo từ hồ sơ {stored.parent_request_id}</p>}
    </div>}
    {sources.map(source=><details key={source.source_id} className="source-detail"><summary>Nguồn {source.kind==='TEXT'?'văn bản':'URL'} gốc</summary>
      <pre>{sourceSegments(source,stored?.result?.xai_tier1.evidence_spans??[]).map((part,i)=>
        part.marked?<mark key={i}>{part.text}</mark>:<span key={i}>{part.text}</span>)}</pre></details>)}
    {parent&&!parent.expired&&!editing&&<button disabled={busy||externalBlocked} className="secondary" onClick={()=>{setEditing(true);setConfirmed(false)}}>Sửa đầu vào thành assessment mới</button>}
    {editing&&!parent?.expired&&<form onSubmit={e=>{e.preventDefault();void submit()}}>
      {parent&&<p className="draft-warning" role="status">Bản nháp cho assessment mới. Kết quả trên phiếu trước chỉ áp dụng cho nội dung đã lưu.</p>}
      {parent&&!sources.length&&<p className="hint">Nhập nội dung mới để tạo phiên bản tiếp theo của hồ sơ này.</p>}
      <label htmlFor="assessment-text">Nội dung văn bản</label>
      <textarea id="assessment-text" name="assessment-text" rows={5} value={text} maxLength={10000}
        disabled={blocked} onChange={e=>setText(e.target.value)} />
      <label htmlFor="assessment-url">URL liên quan</label>
      <input id="assessment-url" name="assessment-url" type="url" autoComplete="off" spellCheck={false} maxLength={2048}
        value={url} disabled={blocked} onChange={e=>setUrl(e.target.value)} />
      <label className="confirm-intake"><input type="checkbox" checked={confirmed} disabled={blocked}
        onChange={e=>setConfirmed(e.target.checked)} />Tôi xác nhận lưu nội dung này thành assessment mới.</label>
      <button disabled={blocked||!confirmed||(!text.trim()&&!url.trim())||(!!parent&&!dirty)}>Tạo assessment mới</button>
      {parent&&<button type="button" className="secondary" disabled={blocked} onClick={()=>{
        setText(original.text);setUrl(original.url);setEditing(false);setConfirmed(false);setError('');onDirty(false)
      }}>Giữ phiếu đã lưu</button>}
    </form>}
    {pending&&<div className="retry"><p>Yêu cầu lưu đang chờ xác nhận.</p><button disabled={busy}
      onClick={()=>void submit(pending)}>Gửi lại assessment</button></div>}
  </section>
}
