import {useState} from 'react'
import {cleanTarget,describe,fieldNames as fields,answer,changeFact,type Fact} from './product-api'
import type {Target,Timeline} from './core-api'

type SavedFact=Fact & {valid_until?:string|null;projection_source_id?:string|null;value:string|boolean|null;status:string;case_id:string;owner_id:string}
export type State={facts:SavedFact[];case_id:string;owner_id:string;schema_version:string}
export type Operation={action:string;target_id:string;field:string;value:string|null;fact_id?:string}
export function ContextPanel({timeline:t,target:q,send,defer,busy,value,set}:{timeline:Timeline;target:Target;send:(s:string)=>void;defer:()=>void;busy:boolean;value:string;set:(s:string)=>void}){
  const r=t.receipt.result
  return <div className="layout"><form className="paper" onSubmit={e=>{e.preventDefault();if(value.trim())send(value)}}>
    <p className="eyeline">{cleanTarget(q.target_id)} · {r.turns_used} / {r.max_turns} lượt đã dùng</p>
    <h2 id="prompt" data-target={q.target_id} tabIndex={-1}>{q.pending_question_prompt?.replace(/^Khoản DEFAULT_TARGET: /,'')}</h2>
    <p>Cần làm rõ {fields[q.pending_question_field||'']?.toLowerCase()||'thông tin của khoản này'}. Phản hồi sẽ được lưu dưới dạng lời khai và có thể thay đổi đánh giá.</p>
    <label>Câu trả lời<textarea rows={4} value={value} onChange={e=>set(e.target.value)} disabled={busy}/></label>
    <div className="row"><button className="primary" disabled={busy||!value.trim()}>Gửi trả lời</button>
      <button type="button" disabled={busy} onClick={()=>send(answer('unknown'))}>Tôi không biết</button>
      <button type="button" disabled={busy} onClick={()=>send(answer('skip'))}>Bỏ qua</button>
      <button type="button" disabled={busy} onClick={defer}>Để sau</button></div>
    <small>“Để sau” giữ câu hỏi trong thời hạn hồ sơ. Hai lựa chọn còn lại gửi một lượt.</small>
  </form><aside><h2>Dữ kiện đang xét</h2><p>{describe(q.processing_reason,q.explanation)}</p>
    {q.missing_facts.map(k=><p key={k}>Chưa rõ · {fields[k]||k}</p>)}
    {q.conflicts.map(k=><p key={k}>Mâu thuẫn · {fields[k]||k}</p>)}
    <details><summary>Nguồn gốc</summary>{t.case_input.sources.map(s=><p key={s.source.source_id}>{s.source.content}</p>)}</details>
  </aside></div>
}
export function Facts({facts,target,save}:{facts:SavedFact[];target:string;save:(op:Operation)=>void}){
  const [field,setField]=useState('source'),[value,setValue]=useState(''),[edit,setEdit]=useState<Fact|null>(null)
  return <details><summary>Dữ kiện tự khai</summary><p>Khi sửa hoặc rút dữ kiện, hệ thống sẽ xét lại khoản đang chọn.</p>
    {facts.filter(f=>f.target_id===target&&f.status==='ACTIVE'&&(!f.valid_until||Date.parse(f.valid_until)>Date.now())).map(f=><div className="row" key={f.fact_id}>
      <span>{fields[f.field]||f.field} · {String(f.value??'Chưa rõ')}</span>
      <button onClick={()=>{setEdit(f);setField(f.field);setValue(String(f.value??''))}}>Sửa</button>
      <button onClick={()=>{if(confirm('Rút dữ kiện này và xét lại?'))save(changeFact('RETRACT',f))}}>Rút</button>
    </div>)}
    <label>Loại thông tin<select disabled={!!edit} value={field} onChange={e=>setField(e.target.value)}>{Object.entries(fields).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
    <label>Nội dung<input value={value} onChange={e=>setValue(e.target.value)}/></label>
    <button disabled={!value.trim()} onClick={()=>save(edit?changeFact('CORRECT',edit,value):{action:'ASSERT',field,value,target_id:target})}>{edit?'Lưu sửa đổi':'Thêm dữ kiện'}</button>
    {edit&&<button onClick={()=>{setEdit(null);setValue('')}}>Hủy</button>}
  </details>
}
