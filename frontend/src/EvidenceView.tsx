import {markedSource,type Timeline,type Target} from './core-api'
import {referenceLabel} from './product-api'
export type Rights={target_id:string;release:string;current_source_status:string}
export function EvidenceView({timeline,target,rights}:{timeline:Timeline;target:Target;rights:Rights[]}){
  const evidence=timeline.targets.find(x=>x.target_id===target.target_id)?.evidence??[]
  const ref=target.reference_context
  const status=rights.find(x=>x.target_id===target.target_id&&x.release===ref?.release)?.current_source_status||'UNKNOWN'
  return <>
    <h3>Bằng chứng trong hồ sơ</h3>
    {!evidence.length&&<p>Chưa có đoạn bằng chứng được định vị cho khoản này.</p>}
    {evidence.map(({reference:r,availability})=>{
      const i=timeline.case_input.sources.findIndex(s=>s.source.source_id===r.source_id)
      const s=timeline.case_input.sources[i]
      if(!s||availability==='EXTERNAL')return <p key={r.evidence_id}>Không có nội dung gốc để hiển thị.</p>
      return <blockquote key={r.evidence_id}><small>Nguồn {i+1} · {s.provenance==='SIMULATED'?'Mô phỏng':s.provenance==='USER_REPORTED'?'Lời khai':'Người dùng cung cấp'}</small>
        <div className="raw">{markedSource(s.source.content,r).map((part,j)=>part.marked?<mark key={j}>{part.text}</mark>:part.text)}</div></blockquote>
    })}
    <h3>Căn cứ tham khảo</h3>
    {!ref?.citations.length?<p>Chưa có trích dẫn cho khoản này.</p>:<>
      <p>{referenceLabel(status)}</p>
      {status==='ACTIVE'&&ref.citations.map(c=><details key={c.chunk_id}><summary>{c.instrument_number} · {c.article}</summary>
        <p>{c.summary}</p><small>{c.official_url} · Hiệu lực từ {c.effective_from}</small></details>)}
    </>}
  </>
}
