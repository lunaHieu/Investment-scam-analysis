import {source,eventNames,type Draft,type Kind} from './product-api'
import type {CaseInput} from './core-api'
const names={message:'Tin nhắn',url:'Liên kết',event:'Sự kiện',snapshot:'Nội dung trang web'}
export function editable(c:CaseInput):Draft[]{
  return c.sources.map(({source:s,provenance})=>{
    const m=c.messages.find(x=>x.source_id===s.source_id)
    const w=c.web_snapshots.find(x=>x.text_source_id===s.source_id)
    const e=c.events.find(x=>x.source_ids.includes(s.source_id))
    if((e&&(e.source_ids.length!==1||m||w))||(!e&&provenance!=='USER_PROVIDED')||
       (m||e)?.occurred.precision==='INSTANT'||(m&&w)||c.messages.filter(x=>x.source_id===s.source_id).length>1||
       c.events.filter(x=>x.source_ids.includes(s.source_id)).length>1||c.web_snapshots.filter(x=>x.text_source_id===s.source_id).length>1)
      throw Error('Nguồn có liên kết phức tạp. Hãy bổ sung tin mới để giữ nguyên dữ kiện cũ.')
    return {...source(s.kind==='URL'?'url':e?'event':w?'snapshot':'message',s.content),id:s.source_id,
      speaker:m?.speaker??'',date:(m||e)?.occurred.on_date??'',event:e?.kind??'DEPOSIT_REPORTED',
      amount:e?.amount??'',currency:e?.currency??'VND',simulated:e?.provenance==='SIMULATED',urlId:w?.url_source_id??'none'}
  })
}
type Props={suggestion:Kind|null;rows:Draft[];set:(rows:Draft[])=>void;submit:()=>void;cancel?:()=>void;core:boolean;busy:boolean;connected:boolean;error:string}
export function SourceEditor({suggestion,rows,set,submit,cancel,core,busy,connected,error}:Props){
  const count=rows.reduce((n,r)=>n+(r.kind==='url'?0:Array.from(r.content).length),0)
  const urls=rows.filter(r=>r.kind==='url')
  return <div className="layout"><form className="paper" onSubmit={e=>{e.preventDefault();submit()}}>
    <fieldset disabled={busy}>
      {rows.map((r,i)=>{
        const patch=(data:Partial<Draft>)=>set(rows.map(x=>x===r?{...r,...data}:x))
        return <section className="source" key={r.id}>
          <div className="spread"><strong>{i+1}. {names[r.kind]}</strong>
            {rows.length>1&&<button type="button" className="quiet" onClick={()=>set(rows.filter(x=>x!==r).map(x=>x.urlId===r.id?{...x,urlId:'none'}:x))}>Bỏ nguồn {i+1}</button>}
          </div>
          {core&&r.kind==='message'&&<label>Người nói (nếu biết)<input id={'speaker-'+i} maxLength={160} placeholder="Ví dụ: Người tư vấn" value={r.speaker} onChange={e=>patch({speaker:e.target.value})}/></label>}
          {core&&['event','message'].includes(r.kind)&&<label>Ngày (nếu biết)<input type="date" value={r.date} onChange={e=>patch({date:e.target.value})}/></label>}
          {r.kind==='event'&&<>
            <label>Loại sự kiện<select value={r.event} onChange={e=>patch({event:e.target.value})}>{Object.entries(eventNames).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
            <div className="row"><label>Số tiền nếu có<input inputMode="decimal" value={r.amount} onChange={e=>patch({amount:e.target.value})}/></label>
            <label>Đơn vị<input value={r.currency} maxLength={10} onChange={e=>patch({currency:e.target.value.toUpperCase()})}/></label></div>
            <label><input type="checkbox" checked={r.simulated} onChange={e=>patch({simulated:e.target.checked})}/> Dữ liệu mô phỏng</label>
          </>}
          {r.kind==='snapshot'&&<label>Liên kết nguồn<select value={r.urlId||(urls.length===1?urls[0].id:'none')} onChange={e=>patch({urlId:e.target.value})}>
            <option value="none">Không liên kết</option>{urls.map(u=><option key={u.id} value={u.id}>{u.content}</option>)}</select></label>}
          <label className="wide">{r.kind==='url'?'Địa chỉ trang web':'Nội dung gốc'}
            <textarea id={'content-'+i} aria-describedby={error?'problem':'privacy'} rows={r.kind==='url'?2:i===0?7:3} value={r.content} spellCheck={false}
              placeholder={r.kind==='url'?'https://…':'Dán nguyên văn nội dung cần kiểm tra…'} onChange={e=>patch({content:e.target.value})}/>
          </label>
        </section>
      })}
      <div className="row">{(Object.keys(names) as Kind[]).filter(k=>core||((k==='url'||k==='message')&&!rows.some(x=>x.kind===k))).map(k=>
        <button className="add" type="button" key={k} onClick={()=>set([...rows,source(k)])}>Thêm {names[k].toLowerCase()}</button>)}</div>
      <div className="spread foot"><small>{count.toLocaleString('vi-VN')} / 10.000 ký tự</small>
        {cancel&&<button type="button" onClick={cancel}>Hủy sửa</button>}
        <button id="submit" className="primary">{cancel?'Tạo bản đánh giá mới':connected&&!core?'Lưu đầu vào':'Gửi kiểm tra'}</button>
      </div>
    </fieldset>
  </form><aside>
    <h2>Nguồn đã thêm</h2>
    <ol>{rows.map(r=><li key={r.id}>{names[r.kind]} {r.simulated?'· Mô phỏng':r.speaker||''}</li>)}</ol>
    <p>{core?'Tin và liên kết đầu tiên là nguồn chính. Phiên thử nghiệm nhận toàn bộ nguồn.':'Khi chưa mở phiên thử nghiệm, chỉ lưu một văn bản và một liên kết.'}</p>
    {core&&suggestion&&<div><p>Bạn vừa thêm loại nguồn này hai lần trong phiên.</p>
      <button type="button" disabled={busy} onClick={()=>set([...rows,source(suggestion)])}>Thêm tiếp {names[suggestion].toLowerCase()}</button></div>}
    <p id="privacy">Che mật khẩu, mã xác thực và số tài khoản trước khi gửi. Hệ thống không mở liên kết hay truy cập ngân hàng.</p>
    <p>Chỉ lưu bản nháp trong tab này. Tải lại sẽ mất nội dung chưa gửi.</p>
  </aside></div>
}
