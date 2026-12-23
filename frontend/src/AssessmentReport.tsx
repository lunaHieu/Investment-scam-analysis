import {useState} from 'react'
import type {Timeline} from './core-api'
import {riskText,cleanTarget,describe,eventNames,fieldNames} from './product-api'
import {Facts,type Operation,type State} from './ContextPanel'
import {EvidenceView,type Rights} from './EvidenceView'
const states={RUNNING:'Đang xử lý',NEEDS_INPUT:'Cần bổ sung thông tin',UNAVAILABLE:'Dịch vụ chưa sẵn sàng',INCONCLUSIVE:'Chưa đủ căn cứ',OUT_OF_SCOPE:'Ngoài phạm vi',COMPLETED:'Đã xử lý'}
export function AssessmentReport({t,rights,state,save,append,resume}:{t:Timeline;rights:Rights[];state:State|null;save:(op:Operation)=>void;append:(text:string,speaker:string)=>void;resume:()=>void}){
  const [index,choose]=useState(0),[message,setMessage]=useState(''),[speaker,setSpeaker]=useState('')
  const result=t.receipt.result,target=result.targets[index],c=t.case_input
  return <>
    <p className="eyeline">Thử nghiệm · Phiên bản {t.state_version} · {states[result.processing_status]}</p>
    {result.targets.some(x=>!!x.pending_question_id)&&<button className="primary" onClick={resume}>Tiếp tục trả lời</button>}
    <div className="row">{result.targets.map((x,i)=><button key={x.target_id} aria-pressed={i===index} onClick={()=>choose(i)}>{cleanTarget(x.target_id)}</button>)}</div>
    {target?<section key={target.target_id} data-status={target.processing_status}>
      <h2>{riskText(target.risk_level,target.risk_maturity,target.processing_status)}</h2>
      <p>{states[target.processing_status]}{target.risk_level==='LOW'?' · Mức thấp vẫn có rủi ro.':''}</p>
      {target.actions.filter(x=>x.lifecycle!=='REMOVE').map(a=><p key={a.action_id} className="notice">{a.message}</p>)}
      <h3>Vì sao có đánh giá này?</h3>
      <p id="reason">{describe(target.processing_reason,target.explanation)}</p>
      <details><summary>Chi tiết từ hệ thống</summary><p>{target.explanation}</p><small>Phiên bản xử lý · {result.config_version}</small></details>
      {!!target.missing_facts.length&&<p>Chưa rõ · {target.missing_facts.map(k=>fieldNames[k]||k).join(', ')}</p>}
      {!!target.conflicts.length&&<p>Mâu thuẫn · {target.conflicts.join(', ')}</p>}
      <EvidenceView timeline={t} target={target} rights={rights}/>
      {!state&&<p>Phiên này chưa hỗ trợ sửa từng lời khai. Bạn có thể tạo bản mới từ nguồn gốc.</p>}
      {state&&<Facts facts={state.facts} target={target.target_id} save={save}/>}
    </section>:<p>Chưa xác định được khoản cần đánh giá.</p>}
    <details><summary id="original">Nội dung gốc · {c.sources.length} nguồn</summary>
      {c.sources.map(({source:s,provenance:p},i)=>{
        const m=c.messages.find(x=>x.source_id===s.source_id)
        return <div key={s.source_id}><strong>{i+1}. {p==='SIMULATED'?'Mô phỏng':p==='USER_REPORTED'?'Lời khai':m?.speaker||'Người dùng cung cấp'}</strong>
          <small> {m?.occurred.on_date||m?.occurred.at||''}</small><p className="raw">{s.content}</p></div>
      })}
      {c.events.map(e=><p key={e.event_id}>{e.provenance==='SIMULATED'?'Mô phỏng':'Tự khai'} · {eventNames[e.kind]||e.kind} {e.amount} {e.currency} {e.occurred.on_date}</p>)}
    </details>
    {!result.session_closed&&<details><summary>Bổ sung tin nhắn</summary>
      <label>Người nói<input value={speaker} onChange={e=>setSpeaker(e.target.value)}/></label>
      <label>Nội dung<textarea value={message} onChange={e=>setMessage(e.target.value)}/></label>
      <button disabled={!message.trim()} onClick={()=>append(message,speaker)}>Gửi tin bổ sung</button>
    </details>}
  </>
}
